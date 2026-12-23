#!/usr/bin/env python3
"""¿El ajuste fino constante sirve en toda la zona? Lee un CSV de ajuste_app.py y dice, para cada dirección, si el error es
parecido en todos los puntos o cambia con la distancia, la altura o el ángulo. No cambia nada.

    python3 comparar_ajuste.py ajuste_app_zona_20261223.csv      (sin archivo: solo la autoprueba)"""
import csv, math, sys
import numpy as np

TOL_MM = 15.    # criterio propuesto (23/12), no medido: apartarse más que esto del promedio ya es un problema
MEJORA = .7     # la tendencia tiene que bajar el error con puntos no usados al menos 30 %; con 6 puntos, menos es azar
VARIABLES = ('distancia', 'altura', 'ángulo')


def loo(X, y):
    """Error típico (mm) prediciendo cada punto con los demás."""
    e = []
    for i in range(len(y)):
        m = np.arange(len(y)) != i
        c = np.linalg.lstsq(X[m], y[m], rcond=None)[0]
        e.append(X[i] @ c - y[i])
    return float(np.sqrt(np.mean(np.square(e))))


def decidir(V, y):
    """(veredicto, detalle) de una dirección. V: distancia cm, altura cm, ángulo °; y: corrección medida, mm."""
    desvio = np.abs(y - y.mean()).max()
    uno = np.ones(len(y))
    base = loo(uno[:, None], y)
    err = [loo(np.column_stack([uno, v - v.mean()]), y) for v in V.T]
    j = int(np.argmin(err))
    X = np.column_stack([uno, V[:, j] - V[:, j].mean()])
    c = np.linalg.lstsq(X, y, rcond=None)[0]
    resto = np.abs(X @ c - y).max()
    detalle = (f'promedio {y.mean() / 10:+.1f} cm, el peor se aparta {desvio / 10:.1f}; error constante ±{base / 10:.1f}, '
               f'con {VARIABLES[j]} ±{err[j] / 10:.1f} ({c[1]:+.1f} mm por {"°" if j == 2 else "cm"}, peor {resto / 10:.1f})')
    if desvio <= TOL_MM:
        return 'CONSTANTE', detalle
    if err[j] <= MEJORA * base and resto <= TOL_MM:
        return f'CAMBIA CON {VARIABLES[j].upper()}', detalle
    return 'DISPERSO', detalle


def main(ruta):
    f = [[float(x) for x in r[1:]] for r in list(csv.reader(open(ruta)))[1:] if r]
    if len(f) < 5:
        sys.exit(f'hay {len(f)} puntos: hacen falta 5 o más')
    a = np.array(f)
    V = np.column_stack([np.hypot(a[:, 0], a[:, 1]) / 10, a[:, 9] / 10, np.degrees(np.arctan2(a[:, 1], -a[:, 0]))])
    print(' n  dist  alto  áng | adelante  izquierda  arriba (cm, respecto del promedio)')
    for i, (v, d) in enumerate(zip(V, a[:, 10:13] - a[:, 10:13].mean(0)), 1):
        print(f'{i:2d} {v[0]:5.1f} {v[1]:5.1f} {v[2]:4.0f} | ' + '  '.join(f'{x / 10:+8.1f}' for x in d)
              + ('   <-- más de 1,5' if np.abs(d).max() > TOL_MM else ''))
    for n, y in zip(('adelante', 'izquierda', 'arriba'), a[:, 10:13].T):
        print('{}: {}\n   {}'.format(n, *decidir(V, y)))


def prueba():
    V = np.array([[55, 45, 25], [51, 38, 15], [51, 52, 35], [60, 54, 15], [60, 38, 32], [56, 56, 25], [55, 45, 25]], float)
    ruido = np.array([3, -4, 2, -3, 4, -2, 1.])
    assert decidir(V, -26 + ruido)[0] == 'CONSTANTE'
    assert decidir(V, -26 + 5 * (V[:, 0] - 55) + ruido)[0] == 'CAMBIA CON DISTANCIA'
    assert decidir(V, 4 + 2.5 * (V[:, 1] - 45) + ruido)[0] == 'CAMBIA CON ALTURA'
    assert decidir(V, np.array([0, 30, -5, 0, -30, 5, 0.]))[0] == 'DISPERSO'
    print('autoprueba OK; correlación entre variables en los puntos previstos:',
          np.corrcoef(V[:6].T)[np.triu_indices(3, 1)].round(2), '(dist-alto, dist-áng, alto-áng)')


if __name__ == '__main__':
    main(sys.argv[1]) if len(sys.argv) > 1 else prueba()
