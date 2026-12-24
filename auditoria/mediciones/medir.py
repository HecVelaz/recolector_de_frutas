#!/usr/bin/env python3
"""Mediciones de la auditoría sobre las misiones grabadas en la Pi. Solo lee: no usa ROS ni mueve nada.

Desde la PC, sin copiar nada a la Pi y sin ninguna misión en curso:

    ssh r2d2@100.116.96.71 'nice -n 19 python3 - pinza 2026-12-23T14:00' < medir.py

Primero va la medición; después, si hace falta, desde y hasta cuándo (hora local). Sin fechas, las misiones de hoy.
"""
import bisect, contextlib, io, json, math, re, sqlite3, statistics as st, struct, sys, time
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

CASA = Path.home()
MISIONES = CASA / 'arturito-bridge-0.4.0/data/missions'     # DATOS en app/robot-bridge/arrancar_pi.sh
HERRAMIENTAS = [str(CASA / 'scripts' / p / 'tools') for p in ('20-brazo-coordinado', '27-aruco-arbol')]
CON_LIMON_A, VACIA_A = 1., .2                               # GRIP_YES_A y GRIP_NO_A de collection_mission.py


# --- lectura de las grabaciones ---------------------------------------------------------------------------------------

def misiones():
    """[(inicio, carpeta de la grabación, [(t, estado, mensaje)])] de las que arrancaron entre DESDE y HASTA."""
    out = []
    for j in MISIONES.glob('*.json'):
        try:
            ev = [(datetime.fromisoformat(e['timestamp']).timestamp(), e['state'], e['message'])
                  for e in json.loads(j.read_text('utf-8'))]
        except (ValueError, KeyError, TypeError):
            print(f'{j.name}: registro ilegible, la salteo', file=sys.stderr)
            continue
        if ev and DESDE <= ev[0][0] < HASTA:
            out.append((ev[0][0], j.with_suffix(''), ev))
    return sorted(out)


def leer(carpeta, *temas):
    """Por cada tema, [(t, bytes)]; vacío si no se grabó."""
    archivo = next(carpeta.glob('*.db3'), None)
    if archivo is None:
        return [[] for _ in temas]
    try:
        db = sqlite3.connect(f'file:{archivo}?mode=ro&immutable=1', uri=True)
        ids = dict(db.execute('select name, id from topics'))
        consulta = 'select timestamp, data from messages where topic_id=? order by timestamp'
        return [[(t * 1e-9, b) for t, b in db.execute(consulta, (ids.get(n, -1),))] for n in temas]
    except sqlite3.DatabaseError as e:
        print(f'{carpeta.name}: {e}, la salteo', file=sys.stderr)
        return [[] for _ in temas]


# Los mensajes están en CDR: 4 bytes de encabezado y, desde ahí, cada número alineado a su tamaño.
def alinear(o, n): return o + (4 - o) % n
def tras_texto(b, o): return o + 4 + struct.unpack_from('<I', b, o)[0]
def cuerpo(b, n): return alinear(tras_texto(b, 12), n)      # después del Header (sello y frame_id)
def cantidad(b): return struct.unpack_from('<I', b, cuerpo(b, 4))[0]
def giro_z(b): return struct.unpack_from('<d', b, cuerpo(b, 8) + 15 * 8)[0]     # sensor_msgs/Imu


def sello(b):
    s, ns = struct.unpack_from('<iI', b, 4)
    return s + ns * 1e-9


def odometria(b):
    """(rumbo, avance, giro) de un nav_msgs/Odometry."""
    o = alinear(tras_texto(b, cuerpo(b, 4)), 8)
    qz, qw = struct.unpack_from('<2d', b, o + 5 * 8)
    v = struct.unpack_from('<6d', b, o + 43 * 8)
    return 2 * math.atan2(qz, qw), v[0], v[5]


def puntos(b):
    """[(x, y, z)] en m de un geometry_msgs/PoseArray."""
    o = alinear(cuerpo(b, 4) + 4, 8)
    return [struct.unpack_from('<3d', b, o + 56 * i) for i in range(cantidad(b))]


def estado_brazo(b):
    """(pulso de la pinza, amperes, [q1, q2, q3]) de /brazo/estado, o None."""
    d = dict(p.split('=', 1) for p in b[8:tras_texto(b, 4) - 1].decode('utf-8', 'replace').split(';') if '=' in p)
    try:
        return int(d['pz']), float(d.get('ia', 'nan')), [float(v) for v in d['q'].split(',')]
    except (KeyError, ValueError):
        return None


def herramientas_brazo():
    sys.dont_write_bytecode = True
    sys.path[:0] = HERRAMIENTAS
    import cinematica, punta
    return cinematica, punta


def callado(f, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*a, **k)


def mediana(v): return st.median(v) if v else math.nan
def hora(t): return datetime.fromtimestamp(t).strftime('%d/%m %H:%M:%S')
def sin_numeros(s): return re.sub(r'\d[\d.,]*', '#', s)
def corta(carpeta): return carpeta.name.split('-', 1)[-1][:8]


# --- mediciones -------------------------------------------------------------------------------------------------------

def tiempos():
    """H47: segundos por limón, por qué se cortaron las misiones y cuánto tarda cada etapa."""
    M, cosechas, motivos, etapas = misiones(), [], Counter(), defaultdict(list)
    for _, _, ev in M:
        t, estado, mensaje = ev[-1]
        m = re.search(r'(\d+) limón\(es\) en la canasta de (\d+) visto|Recolector: (\d+) de (\d+) limón', mensaje)
        if estado == 'FINALIZADO' and m:
            cosechas.append((t - ev[0][0], *(int(x) for x in m.groups() if x)))
        if estado == 'RECUPERACION':
            motivos[sin_numeros(mensaje)[:105]] += 1
        for (a, _, mensaje), (b, _, _) in zip(ev, ev[1:]):
            etapas[sin_numeros(re.sub(r'^Árbol \d+: ', '', mensaje))[:60]].append(b - a)
    print(f'{len(M)} misiones, así terminaron:', dict(Counter(ev[-1][1] for _, _, ev in M)))
    s, dentro, vistos = (sum(c[i] for c in cosechas) for i in range(3)) if cosechas else (0, 0, 0)
    print(f'{len(cosechas)} cosechas terminadas: {s:.0f} s, {dentro} limones en la canasta de {vistos} vistos'
          + (f' = {s / dentro:.0f} s por limón' if dentro else ''))
    for motivo, n in motivos.most_common():
        print(f'  cortada {n}: {motivo}')
    print('total s | veces | mediana s | etapa')
    for etapa, v in sorted(etapas.items(), key=lambda x: -sum(x[1]))[:20]:
        print(f'{sum(v):7.0f} | {len(v):5d} | {st.median(v):9.1f} | {etapa}')


def pinza():
    """H54 y H55: corriente con la pinza cerrada y cuánto se corrió el limón de donde se lo había medido."""
    k, p = herramientas_brazo()
    import numpy as np
    tf, filas = callado(p.cargar_tf_agarre), []
    en_brazo = lambda c: np.array(callado(p.limon_de_cara, tf, 1000 * np.array(c), 5, 1., usar_ajuste=False)[:3], float)
    for _, carpeta, ev in misiones():
        crudo, limones = leer(carpeta, '/brazo/estado', '/limon/todos')
        E = [(t, *e) for t, b in crudo if (e := estado_brazo(b))]
        P = [(t, c) for t, b in limones for c in puntos(b)]
        for i in range(1, len(E)):
            if E[i][1] != p.AGARRAR_PINZA_US or E[i - 1][1] == E[i][1]:
                continue                                    # solo cuando la pinza pasa a cerrada
            t = E[i][0]
            medidas = [e[0] for e in ev if e[0] < t and 'midiendo el lim' in e[2]]
            if not medidas:
                continue
            ini = medidas[-1]
            fin = max(ini + 4, next((e[0] for e in ev if e[0] > ini + .5), ini + 7))
            grupos = []                                     # limones medidos antes de entrar, separados a 5 cm
            for _, c in (x for x in P if ini <= x[0] <= fin):
                g = next((g for g in grupos if math.dist(c, [st.median(v) for v in zip(*g)]) < .05), None)
                g.append(c) if g else grupos.append([c])
            grupos = sorted(grupos, key=len, reverse=True)[:4]
            punta = np.array(k.directa(*E[i][3])[0], float)
            corrido = None
            if grupos:
                medido = min((en_brazo([st.median(v) for v in zip(*g)]) for g in grupos),
                             key=lambda m: np.linalg.norm((m - punta)[:2]))         # al que fue la punta
                u = np.array([*medido[:2], 0.]) / np.linalg.norm(medido[:2])
                d = [en_brazo(c) - medido for tc, c in P if t + .3 <= tc < t + 3.1]
                d = [(x @ u, x @ [-u[1], u[0], 0.], x[2]) for x in d if np.linalg.norm(x) < 75]
                corrido = [round(st.median(v)) for v in zip(*d)] if d else None
            amperes = mediana([e[2] for e in E[i:] if 1. <= e[0] - t < 3.])
            clase = ('con limón' if amperes > CON_LIMON_A else 'vacía' if amperes < VACIA_A
                     else 'sin dato' if math.isnan(amperes) else 'dudosa')
            filas.append((clase, amperes, corrido))
            print(f'{hora(t)} {corta(carpeta)} | {amperes:5.2f} A {clase:9} | punta {[round(x) for x in punta]} mm |',
                  f'después el limón quedó a {corrido} mm' if corrido else 'después no se lo vio')
    print(f'{len(filas)} cierres. Corrimiento: [adelante, izquierda, arriba] de donde se lo había medido')
    for clase in ('con limón', 'vacía', 'dudosa', 'sin dato'):
        A = [a for c, a, _ in filas if c == clase]
        D = sorted(d[0] for c, _, d in filas if c == clase and d)
        if A:
            print(f'  {clase}: {len(A)}, de {min(A):.2f} a {max(A):.2f} A | hacia adelante: {D} mm')


def giros():
    """H41 y H34: en cada giro de más de 60°, lo que dice el giróscopo, lo que giró y lo que anotan las ruedas."""
    quieta = lambda tramo: all(abs(o[2]) < .001 and abs(o[3]) < .002 for o in tramo)
    G = []
    for _, carpeta, _ in misiones():
        odom, imu = leer(carpeta, '/odom', '/imu/data_raw')
        if len(odom) < 50 or len(imu) < 50:
            continue
        od = [(t, *odometria(b)) for t, b in odom]          # t, rumbo, avance, giro
        angulo, previo, ti, g = 0., None, [], []
        for t, b in imu:
            s = sello(b)
            if previo is not None and 0 < s - previo < .5:
                angulo += giro_z(b) * (s - previo)
            previo = s
            ti.append(t)
            g.append(angulo)
        rumbo = [od[0][1]]
        for a, b in zip(od, od[1:]):
            rumbo.append(rumbo[-1] + math.remainder(b[1] - a[1], math.tau))
        giroscopo = lambda i, j: (g[min(len(g) - 1, bisect.bisect_left(ti, od[j][0]))]
                                  - g[min(len(g) - 1, bisect.bisect_left(ti, od[i][0]))])
        deriva = lambda i, j: giroscopo(i, j) / (od[j][0] - od[i][0])
        reposo = [deriva(i, i + 20) for i in range(0, len(od) - 20, 20) if quieta(od[i:i + 21])]
        if not reposo:
            continue
        sesgo, tramo = st.median(reposo), None
        for i, o in enumerate(od):
            if abs(o[3]) > .05:
                tramo = (tramo[0] if tramo else i, i)
            elif tramo and o[0] - od[tramo[1]][0] > .8:     # terminó el giro
                a, b = max(0, tramo[0] - 3), min(len(od) - 1, tramo[1] + 12)
                tramo, dura, crudo = None, od[b][0] - od[a][0], giroscopo(a, b)
                if abs(crudo) > math.radians(60):
                    antes = [d for d in (deriva(j - 25, j) for j in range(37, a, 12) if quieta(od[j - 37:j + 1]))
                             if abs(d) < math.radians(1.5)]
                    G.append((*map(math.degrees, (crudo, crudo - sesgo * dura, rumbo[b] - rumbo[a])), dura,
                              math.degrees(abs(st.median(antes) - sesgo) * dura) if antes else None))
    for lado, v in (('izquierda', [x for x in G if x[0] > 0]), ('derecha', [x for x in G if x[0] < 0])):
        if v:
            crudo, real, ruedas, dura = (st.median(x[i] for x in v) for i in range(4))
            print(f'{lado}: {len(v)} giros de {dura:.1f} s | giróscopo {crudo:+.1f}° |',
                  f'giró {real:+.1f}° (sin el sesgo) |',
                  f'ruedas {ruedas:+.1f}°, {st.median(x[2] / x[1] for x in v):.3f} veces lo que giró')
    con = [x[4] for x in G if x[4] is not None]
    print(f'{len(G)} giros. Corrección de H41 (medir el sesgo quieto, antes del giro): se pudo en {len(con)}'
          + (f' y difiere hasta {max(con):.2f}° de usar el de toda la misión' if con else ''))


def vision():
    """H45: imágenes por segundo que analiza YOLO en los escaneos y cuántas con limón llegan a tener posición 3D."""
    n = dura = analizadas = con_3d = con_limon = ubicadas = 0
    for _, carpeta, ev in misiones():
        escaneos = [(a, b) for (a, _, m), (b, _, _) in zip(ev, ev[1:])
                    if 'escaneo' in m and 'quieto' in m and b - a > 6]
        if not escaneos:
            continue
        yolo, limones = leer(carpeta, '/yolo/detecciones', '/limon/todos')
        for a, b in escaneos if yolo else []:
            y = [(round(sello(m), 3), cantidad(m)) for t, m in yolo if a <= t <= b]
            en_3d = {round(sello(m), 3) for t, m in limones if a <= t <= b + 1}
            n, dura, analizadas, con_3d = n + 1, dura + b - a, analizadas + len(y), con_3d + len(en_3d)
            con_limon += sum(c > 0 for _, c in y)
            ubicadas += sum(c > 0 and s in en_3d for s, c in y)
    print(f'{n} escaneos'
          + (f': YOLO {analizadas / dura:.2f} imágenes/s, con posición 3D {con_3d / dura:.2f}/s' if n else ''))
    if con_limon:
        porcentaje = 100 * ubicadas / con_limon
        print(f'de {con_limon} imágenes con limón, {ubicadas} tuvieron posición 3D ({porcentaje:.0f} %)')


def cortes():
    """H04: misiones cortadas por perder el control o por datos viejos, y pausas de más de 0,2 s en la IMU."""
    M, cortadas = misiones(), 0
    for t, carpeta, ev in M:
        motivo = next((m for _, e, m in ev if e == 'RECUPERACION'
                       and re.search('interrumpió el control|dejó de confirmar|TOO_OLD', m)), None)
        cortadas += motivo is not None
        I = [(a, sello(b)) for a, b in leer(carpeta, '/imu/data_raw')[0]]
        pausas = [(b[0] - a[0], b[1] - a[1]) for a, b in zip(I, I[1:]) if b[0] - a[0] > .2]
        tarde = ', '.join(f'{x:.2f}' for x, y in pausas if y < .1)      # la placa mandó: se demoró del lado de la Pi
        muda = ', '.join(f'{x:.2f}' for x, y in pausas if y >= .1)      # la placa no mandó, o se perdió en el camino
        if motivo or pausas:
            print(hora(t), corta(carpeta) + (f' | la IMU llegó tarde: {tarde} s' if tarde else '')
                  + (f' | faltó la IMU: {muda} s' if muda else '') + (f' | CORTADA: {motivo[-95:]}' if motivo else ''))
    print(f'{len(M)} misiones, {cortadas} cortadas por perder el control o por datos viejos')


def perdidas():
    """H44: segundos con imágenes perdidas en la visión, por día, y paquetes UDP descartados."""
    dias = defaultdict(list)
    for f in sorted((CASA / 'logs').glob('start_limon_*.log')):
        texto = f.read_text('utf-8', 'replace')
        inicio = re.search(r'\[(\d{10}\.\d+)\]', texto)      # si no hay ninguno, no llegó a arrancar
        if not inicio or not DESDE <= float(inicio[1]) < HASTA:
            continue
        avisos = re.findall(r'synchronized\..*?\n.*?Image messages received:\s+(\d+)\n'
                            r'.*?CameraInfo messages received:\s+(\d+)', texto)
        dias[hora(float(inicio[1]))[:5]].append(
            (len(avisos), sum(int(a) for a, _ in avisos), sum(int(b) for _, b in avisos)))
    for dia, v in dias.items():
        s, llegaron, de = (sum(x[i] for x in v) for i in range(3))
        print(f'{dia}: {len(v)} corridas, {sum(x[0] > 0 for x in v)} con pérdida | {s} s perdiendo'
              + (f'; en ellos llegaron {llegaron} de {de} imágenes' if s else ''))
    nombres, valores = (x.split() for x in Path('/proc/net/snmp').read_text().splitlines() if x.startswith('Udp:'))
    print(f'UDP descartado por buffer lleno: {dict(zip(nombres, valores))["RcvbufErrors"]} paquetes en',
          f'{float(Path("/proc/uptime").read_text().split()[0]) / 3600:.1f} h desde que arrancó la Pi')


def plan():
    """H47: cuánto tarda el planificador del brazo en la Pi. Solo calcula: no mueve nada."""
    k, p = herramientas_brazo()
    t = time.perf_counter()
    for i in range(8):
        k.inversa(-520., 180. + i, 170.)
    print(f'una inversa: {(time.perf_counter() - t) / 8 * 1e3:.0f} ms')
    for limon in ((-520., 180., 170.), (-560., 220., 230.), (-480., 120., 120.)):
        t = time.perf_counter()
        ok = callado(p.planear_agarre_tol, p.REPOSO, limon, True)[0]
        print(f'plan para el limón en {limon} mm: {time.perf_counter() - t:.2f} s{"" if ok else ", sin solución"}')


MEDICIONES = {f.__name__: f for f in (tiempos, pinza, giros, vision, cortes, perdidas, plan)}

if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] not in MEDICIONES:
        sys.exit(__doc__ + ''.join(f'\n  {n:9} {f.__doc__}' for n, f in MEDICIONES.items()))
    fechas = [datetime.fromisoformat(a).timestamp() for a in sys.argv[2:4]]
    DESDE = fechas[0] if fechas else datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    HASTA = fechas[1] if len(fechas) > 1 else math.inf
    MEDICIONES[sys.argv[1]]()
