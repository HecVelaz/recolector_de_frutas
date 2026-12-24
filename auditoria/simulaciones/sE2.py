from hilera import *
print('--- lo mismo con el rumbo del giróscopo en la odometría')
for t in (1.05, 1.10, .90):
    r = caso(track=t, gyro_odom=True); print(f"trocha real/cfg {t:.2f} | {r['estado']:12s} {r['cosechados']}/9 {r['por_arbol']} | tronco {r['tronco_err_cm']} | fin {r['fin_cm']} cm, {r['rumbo_fin']}°")
print('--- ruedas desparejas: desvío no visto por las ruedas (°/m)')
for d in (2., 4.):
    for g in (False, True):
        r = caso(drift=math.radians(d), gyro_odom=g); print(f"{d:.0f}°/m giróscopo={g!s:5} | {r['estado']:12s} {r['cosechados']}/9 {r['por_arbol']} | tronco {r['tronco_err_cm']} | fin {r['fin_cm']} cm, {r['rumbo_fin']}°")
