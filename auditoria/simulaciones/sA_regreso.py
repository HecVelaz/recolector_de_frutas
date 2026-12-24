"""A: regreso de «Rodear árbol» con pocas paradas. Tronco a 60 cm de J1; el Móvil quedó girado `off` grados respecto del
primer escaneo (reubicación, o un solo pulso de encoder). Mide lo que recorre go_to_stop tal como lo llama run_scan."""
from mundo import *
pulso = math.degrees(2 * math.pi * .075 / (11 * 4 * 189) / .40)
print(f'1 pulso de encoder = {pulso:.4f} deg de rumbo')
for stops in (1, 2, 3):
    for off in (0., pulso, -pulso, 5., -5., 20., -20.):
        w = Mundo(); trunk_start = cm.TRUNK_STOP_MM
        trunk = cm.arm_to_world((*trunk_start, 0.), w.odom())[:2]; w.pots = [(*trunk, .1485)]
        # la parada en la que está: girado (stops-1)*90° alrededor del tronco, más el desvío
        a = (stops - 1) * math.pi / 2; c, s = math.cos(a), math.sin(a)
        dx, dy = w.x - trunk[0], w.y - trunk[1]
        w.x = w.ox = trunk[0] + c * dx - s * dy; w.y = w.oy = trunk[1] + s * dx + c * dy
        w.yaw = w.oyaw = math.atan2(math.sin(a - math.radians(off)), math.cos(a - math.radians(off)))
        r, m = correr(w, lambda m: m.go_to_stop('o', nav, trunk, 0., trunk_start, 'Volviendo al lugar del primer escaneo', ccw=stops == cm.TREE_STOPS))
        print(f'paradas={stops} rumbo que falta={off:+8.4f} -> recorre {w.path:5.2f} m, gira {math.degrees(w.turned):6.0f} deg, {w.t:5.0f} s, '
              f'{len(w.log)} saltos {"ERROR " + repr(r)[:90] if isinstance(r, Exception) else ""}')
