"""G: el filtro de «60 % de las imágenes» con un falso limón intermitente, con y sin otros limones a la vista.
collect_frames solo agrega una imagen cuando /limon/todos publica, y el localizador no publica sin limones."""
from mundo import *
import random
real, falso = (-.55, .2, .55), (-.40, .10, .60)
for otros in (True, False):
    acept = {}
    for p in (.1, .2, .3, .5):
        ok = 0
        for k in range(400):
            rnd = random.Random(k); frames = []
            for _ in range(20):                      # 8 s a ~2,5 imágenes/s
                pts = ([real] if otros else []) + ([falso] if rnd.random() < p else [])
                if pts: frames.append([tuple(v * 1000 + rnd.gauss(0, 3) for v in q) for q in pts])   # vacías: no se publican
            g = cm.group_lemons(frames, 35., cm.ORIGIN_MIN_VIEWS, min_fraction=cm.SCAN_STABLE_FRACTION)
            ok += any(math.dist(f, [v * 1000 for v in falso]) < 60 for f, n, s in g)
        acept[p] = f'{100 * ok / 400:.0f} %'
    print('con un limón real a la vista:' if otros else 'solo el falso a la vista:   ', {f'visto en {int(p*100)} % de las imágenes': v for p, v in acept.items()})
