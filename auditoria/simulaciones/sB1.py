from hilera import *
print('--- maceta 2 más lejos de la línea (cm): lidar esperado = 54,4 + d')
for d in (0, 3, 5, 6, 8, 12, -8):
    r = caso(d2=(0., d / 100)); print(f"{d:+3d} | {r['estado']:12s} cosecha {r['cosechados']}/9 {r['por_arbol']} | error del tronco (a lo largo, costado) {r['tronco_err_cm']} | {r['msg'][:0]}")
r = caso(d2=(0., .08)); print(r['msg'][:1100]); print([l for l in r['log'] if 'rbol 2' in l[1] or 'maceta' in l[1]][:40])
