from hilera import *
cm.LIDAR_TRUST_M = (.12, .90)
print('--- con LIDAR_TRUST_M hasta 0,90 m')
for d in (6, 12, 20):
    r = caso(d2=(0., d / 100)); print(f"lateral {d:+3d} | {r['estado']:12s} {r['cosechados']}/9 {r['por_arbol']} tronco {r['tronco_err_cm']} fin {r['fin_cm']}")
r = caso(d2=(-.25, 0.)); print(f"a lo largo -25 | {r['estado']:12s} {r['cosechados']}/9 {r['por_arbol']} tronco {r['tronco_err_cm']}")
