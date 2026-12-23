#!/usr/bin/env python3
"""Zona teórica de agarre: qué limones (como los mide la visión: distancia a J1, ° adelante de J1, cm del piso) puede
agarrar el brazo con la pinza horizontal. Solo cálculo: no toca el robot.

    python3 zona_agarre.py [carpeta tools de 20-brazo-coordinado]

1) pose: cinematica.problemas() + la regla de la caja del firmware (CAJA_ARRIBA de config.h, que el modelo no tiene).
2) margen: sigue habiendo pose con el limón corrido ±MARGEN_MM en distancia y en altura.
3) plan: punta.planear_agarre completo (entrada, tirón, salida y canasta) desde el reposo y desde DESPLEGAR.

Tarda ~30 s en la notebook. Con OMP_NUM_THREADS=1 no se pisan los procesos."""
import contextlib, io, json, math, re, sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

TOOLS = Path(sys.argv[1] if len(sys.argv) > 1 else '~/Documentos/pruebas-esp32/20-brazo-coordinado/tools').expanduser()
sys.path.insert(0, str(TOOLS))
import numpy as np
import cinematica as k
import punta as p

MARGEN_MM = 20.
CONFIG = (TOOLS.parent / 'include/config.h').read_text()
CAJA = [(float(a), float(b)) for a, b in re.findall(
    r'\{([\d.]+)f, ([\d.]+)f\}', re.search(r'CAJA_ARRIBA\[\] = \{(.*?)\n\};', CONFIG, re.S)[1])]
CAJA_J1 = float(re.search(r'CAJA_J1_MIN = ([\d.]+)f', CONFIG)[1])

# inversa() de cinematica.py con la grilla de la semilla tabulada (30 veces más rápida); prueba() la compara
G2, G3 = np.arange(k.Q2_LIM[0], k.Q2_LIM[1] + .1, 2.), np.arange(k.Q3_LIM[0], k.Q3_LIM[1] + .1, 2.)
GRILLA = np.array([(a, b) for a in G2 for b in G3])
PUNTAS = np.array([k.modelo().plano(a, b)[0] for a, b in GRILLA])
inversa_original = k.inversa


def inversa(x, y, z, tol=.5):
    mod, objetivo = k.modelo(), np.array([math.hypot(x, y), z - k.H_HOMBRO])
    q = GRILLA[np.argmin(np.linalg.norm(PUNTAS - objetivo, axis=1))].copy()
    for _ in range(30):
        base = mod.plano(*q)[0]
        f = base - objetivo
        if np.linalg.norm(f) < 1e-3:
            break
        J = np.column_stack([(mod.plano(q[0] + a, q[1] + b)[0] - base) / 1e-3 for a, b in ((1e-3, 0), (0, 1e-3))])
        q = q - np.linalg.solve(J, f)
    err = float(np.linalg.norm(mod.plano(*q)[0] - objetivo))
    if err > tol:
        return None, [f'no llega: la punta queda a {err:.0f} mm del punto (fuera del alcance)']
    s = k.q1_encoder(math.degrees(math.atan2(y, -x))), float(q[0]), float(q[1])
    return s, k.problemas(*s)


k.inversa = inversa
choques_original = k.choques


def choques(puntos, paso=10.):
    """cinematica.choques() sin el bucle por muestra."""
    v = np.vstack([a + np.linspace(0, 1, max(2, int(np.linalg.norm(b - a) / paso)))[:, None] * (b - a)
                   for a, b in zip(puntos[:-1], puntos[1:])])
    x, y, z, g = *v.T, k.MARGEN
    def en(eje, lim):
        return (lim[0] - g <= eje) & (eje <= lim[1] + g)
    tapa = (en(y, (k.CAJA_Y[0], k.CAJA_Y_ANCHA)) & en(x, k.CAJA_X_ANGOSTA)
            | en(y, (k.CAJA_Y_ANCHA, k.CAJA_Y[1])) & en(x, k.CAJA_X_ANCHA))
    m = []
    if (tapa & (z < g) & (np.hypot(x, y) > 120)).any():
        m.append('choca con la caja')
    if (np.hypot(x - k.MASTIL[0], y - k.MASTIL[1]) < k.MASTIL[2] + g).any():
        m.append('choca con el mástil')
    if (z < -k.CAJA_ALTO + g).any():
        m.append('choca con el piso')
    return sorted(m)


k.choques = choques


def caja(q):
    return q[0] >= CAJA_J1 and q[1] >= CAJA[0][0] and q[2] > np.interp(q[1], *zip(*CAJA)) - k.MARGEN_FRANJA


AJUSTE = {n: c[0] for n, c in json.loads(p.AJUSTE_JSON.read_text())['coef'].items()}   # hoy son constantes (mm)
assert all(not any(c[1:]) for c in json.loads(p.AJUSTE_JSON.read_text())['coef'].values())


def agarre(dist, ang, alto):
    """Lo que mide la visión (mm, °, mm del piso) -> punto que se le pide a la pinza (como punta.limon_de_cara)."""
    a = math.radians(ang)
    u, izq = np.array([-math.cos(a), math.sin(a)]), np.array([-math.sin(a), -math.cos(a)])
    xy = u * (dist + p.AGARRAR_ADELANTE + AJUSTE['adelante']) + izq * (p.AGARRAR_IZQUIERDA + AJUSTE['izquierda'])
    return float(xy[0]), float(xy[1]), (alto - p.ALT_A) / p.ALT_B + AJUSTE['arriba']


def pose(dist, ang, alto):
    q, mot = inversa(*agarre(dist, ang, alto))
    return ['no llega'] if q is None else mot + (['regla de la caja'] if caja(q) else [])


def evaluar(v):
    """(v, motivo de la pose o '', margen ok, plan ok, motivo del plan)"""
    d, a, h = v
    mot = pose(d, a, h)
    if mot:
        return v, mot[0], False, False, ''
    margen = not any(pose(d + i, a, h + j) for i, j in ((MARGEN_MM, 0), (-MARGEN_MM, 0), (0, MARGEN_MM), (0, -MARGEN_MM)))
    with contextlib.redirect_stdout(io.StringIO()):
        for s in (p.REPOSO, p.DESPLEGAR):
            pasos, m = p.planear_agarre(s, agarre(d, a, h), True)
            if pasos is None:
                return v, '', margen, False, m[0]
            for nombre, qs in pasos:
                if nombre in ('entrar de frente', 'tirar', 'arrastrar con J1', 'salir de frente') and any(map(caja, qs)):
                    return v, '', margen, False, f'{nombre}: regla de la caja'
    return v, '', margen, True, ''


def prueba():
    for x, y, z in ((-520, 190, 150), (-480, 60, 80), (-430, 420, 260), (-700, 100, 200)):
        a, b = inversa_original(x, y, z), inversa(x, y, z)
        assert (a[0] is None) == (b[0] is None) and (a[0] is None or np.allclose(a[0], b[0], atol=.02)), (a, b)
    azar = np.random.default_rng(0)
    for _ in range(300):
        pts = k.directa(azar.uniform(3, 150), azar.uniform(3, 47), azar.uniform(3, 118))[1]
        assert choques(pts) == choques_original(pts)
    p.AJUSTE.update(coef=json.loads(p.AJUSTE_JSON.read_text())['coef'], n=3)
    R, t = np.array(json.loads(p.TF_ARUCO.read_text())['R']), np.array(json.loads(p.TF_ARUCO.read_text())['t'])
    cara = (56.2, -37., 758.2)   # punto 1 de ajuste_app_20261222_aruco.csv
    x, y, z = p.ajc.camara_a_cinematica(R, t, cara, p.RADIO_LIMON)
    with contextlib.redirect_stdout(io.StringIO()):
        real = p.limon_de_cara((R, t), cara, 9, 1.)
    mio = agarre(math.hypot(x, y), math.degrees(math.atan2(y, -x)), p.ALT_A + p.ALT_B * z)
    assert np.allclose(real, mio, atol=1.), (real, mio)


if __name__ == '__main__':
    prueba()
    DIST, ALTO, ANG = range(440, 681, 20), range(620, 319, -20), (30, 46)
    with Pool(3) as pool:
        res = {r[0]: r for r in pool.map(evaluar, [(d, a, h) for a in ANG for h in ALTO for d in DIST], chunksize=20)}
    for a in ANG:
        print(f'\n{a}° adelante de J1   # plan y margen ±{MARGEN_MM / 10:.0f} cm · + plan sin margen · o pose sin plan · . no llega')
        print('  alto\\dist ' + ' '.join(f'{d // 10}' for d in DIST))
        for h in ALTO:
            print(f'  {h // 10:7d}   ' + ' '.join(' ' + ('.' if m else '#' if g and pl else '+' if pl else 'o')
                                                 for _, m, g, pl, _ in (res[d, a, h] for d in DIST)))
    print('\nmotivos sin plan:', Counter((v[1], re.sub(r'[-\d.]+', 'N', r[4])[:75]) for v, r in res.items() if r[4]).most_common(12))
    print('motivos sin pose:', Counter(re.sub(r'[-\d.]+', 'N', r[1])[:50] for r in res.values() if r[1]).most_common(8))
