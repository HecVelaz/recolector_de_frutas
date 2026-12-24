from hilera import *
print('--- error de trocha (rumbo por ruedas) | fin: cuánto se aparta del inicio (cm) y rumbo final')
for t in (1., 1.03, 1.05, 1.10, .95, .90):
    r = caso(track=t); print(f"trocha real/cfg {t:.2f} | {r['estado']:12s} {r['cosechados']}/9 {r['por_arbol']} | tronco {r['tronco_err_cm']} | fin {r['fin_cm']} cm, {r['rumbo_fin']}°")
