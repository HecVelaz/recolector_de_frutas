from hilera import *
print('--- maceta 2 corrida a lo largo (cm)')
for d in (-25, -15, 15, 25, 35):
    r = caso(d2=(d / 100, 0.)); print(f"{d:+3d} | {r['estado']:12s} cosecha {r['cosechados']}/9 {r['por_arbol']} | error del tronco {r['tronco_err_cm']} fin {r['fin_cm']}")
