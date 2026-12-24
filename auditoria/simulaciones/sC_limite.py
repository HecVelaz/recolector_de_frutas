"""C: límite fijo de 24 s de drive_step según la distancia (avance a 0,10 m/s, reversa a 0,06)."""
from mundo import *
for mm in (800, 1500, 1800, 2000, 2100, 2150, 2200, 2300, 2400, -1000, -1300, -1350, -1400, -1500):
    w = Mundo(); r, m = correr(w, lambda m: m.drive_step('o', 'recto', mm))
    print(f'{mm:+6d} mm -> {w.t:5.1f} s, hizo {w.path*100:5.1f} cm {"  <-- " + str(r) if isinstance(r, Exception) else ""}')
