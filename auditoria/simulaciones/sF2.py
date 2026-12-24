"""F2: tronco de Rodear: limones solos, nominal del lidar (191) y limones acotados a 191 +- 100, con el lidar en cualquier punto de la maceta."""
from mundo import *
import random
random.seed(2)
for n in (1, 2, 4):
    e = {'limones': [], 'nominal 191': [], 'acotado': []}
    for _ in range(4000):
        off = random.uniform(-110, 110); real = (-606., 191. + off)
        lem = [(real[0] + r * math.cos(a), real[1] + r * math.sin(a), 150.) for a, r in ((math.radians(random.uniform(-80, 80)), random.uniform(100, 140)) for _ in range(n))]
        t = cm.estimate_trunk(lem) or cm.TRUNK_STOP_MM
        e['limones'].append(abs(t[1] - real[1])); e['nominal 191'].append(abs(191 - real[1])); e['acotado'].append(abs(min(291, max(91, t[1])) - real[1]))
    print(n, 'limon(es):', {k: f'mediana {sorted(v)[2000]:.0f}, p90 {sorted(v)[3600]:.0f}, max {max(v):.0f} mm' for k, v in e.items()})
