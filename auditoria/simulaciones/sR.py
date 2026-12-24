import sys, collections
from rodear import *
name, kw, seeds = {'r4': ('Rodear 4 paradas', dict(stops=4), 24), 'r2': ('Rodear 2 paradas', dict(stops=2), 30), 'r1': ('Rodear 1 parada', dict(stops=1), 40),
                   'rec': ('Recolector', dict(around=False, stops=1, n=4), 40)}[sys.argv[1]]
rs = [caso(k, **kw) for k in range(seeds)]
print(f"{name}: {seeds} corridas | estados {dict(collections.Counter(r['estado'] for r in rs))} | cosechados {sum(r['n']-r['quedan'] for r in rs)}/{sum(r['n'] for r in rs)}"
      f" | recorrido mediana {sorted(r['path'] for r in rs)[seeds//2]:.2f} m, max {max(r['path'] for r in rs):.2f} | reversa max {max(r['rev'] for r in rs):.2f} m"
      f" | centro de giro al tronco min {min(r['tronco'] for r in rs)*100:.0f} cm | duración max {max(r['min'] for r in rs):.0f} min")
print(' lejos del inicio al terminar (> 10 cm o > 6°):', [(k, r['fin']) for k, r in enumerate(rs) if math.hypot(*r['fin'][:2]) > 10 or abs(r['fin'][2]) > 6][:10])
for k, r in enumerate(rs):
    if r['estado'] != 'FINALIZADO': print(' ', k, r['estado'], r['msg'][:260])
if name.endswith('1 parada'): print(' recorridos:', [round(r['path'], 1) for r in rs])
