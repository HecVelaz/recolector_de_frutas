from hilera import *
print('--- maceta 3 más lejos (cm): regreso')
for d in (0, 8):
    r = caso(d2=(0., d / 100), cual=2); print(f"{d:+3d} | {r['estado']:12s} {r['cosechados']}/9 {r['por_arbol']} tronco {r['tronco_err_cm']} fin {r['fin_cm']} | {r['msg'][:170]}")
    print('   ', [l for l in r['log'] if 'costado' in l[1] or 'afuera)' in l[1]])
