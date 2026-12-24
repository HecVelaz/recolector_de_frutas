"""F: error del tronco estimado con los limones del primer escaneo (Rodear árbol) contra la posición real, con el
lidar dentro de su ventana. Limones sembrados en la copa (10-14 cm del tronco) del lado que ve la cámara."""
from mundo import *
import random, statistics
random.seed(1); D = 606.; real = (-D, 191.)      # lidar al medio de la maceta: 19,1 cm delante de J1
for n in (1, 2, 3, 5):
    ey, ex, none = [], [], 0
    for _ in range(4000):
        lem = []
        for _ in range(n):
            a = math.radians(random.uniform(-80, 80)); r = random.uniform(100, 140)   # cara de la copa hacia el robot
            lem.append((real[0] + r * math.cos(a), real[1] + r * math.sin(a), 150.))
        t = cm.estimate_trunk(lem)
        if t is None: none += 1; continue
        ey.append(t[1] - real[1]); ex.append(t[0] - real[0])
    ab = sorted(abs(v) for v in ey)
    print(f'{n} limon(es): error a lo largo: mediana {statistics.median(ab):4.0f} mm, p90 {ab[int(.9*len(ab))]:4.0f}, max {ab[-1]:4.0f}'
          f' | nominal del lidar: 0 +- ~{int(148.5*.7)} mm posible | sin estimación {none}')
