"""Hilera completa con run_row REAL: 3 árboles cada 80 cm, macetas 29,7 / 21 / 21 cm, lidar al medio de la 1 a 50 cm.
Brazo y visión simulados: ve los limones de frente (-10..38° y <= 1,1 m de J1); cosechar no mueve la base."""
from mundo import *
from unittest.mock import patch

def caso(d2=(0., 0.), track=1., drift=0., gyro_odom=False, radius=1., cual=1):
    w = Mundo(track=track, yaw_drift=drift, radius=radius)
    if gyro_odom:                                   # corrección propuesta: rumbo del giróscopo en la odometría
        base = w.step
        def step(dt):
            n = max(1, round(dt / .01))
            for _ in range(n):
                px, py, ox, oy = w.x, w.y, w.ox, w.oy; base(dt / n)
                w.ox, w.oy = ox + (w.x - px) * w.radius, oy + (w.y - py) * w.radius
                w.oyaw = math.atan2(math.sin(w.yaw), math.cos(w.yaw))
        w.step = step
    R = [r / 2000 for r in cm.POT_DIAMETERS_MM]; lat = .21 + .50 + R[0]      # lateral del tronco 1 al centro de giro
    trees = [(.196 + .8 * k + (d2[0] if k == cual else 0.), lat + (d2[1] if k == cual else 0.)) for k in range(3)]
    w.pots = [(x, y, r) for (x, y), r in zip(trees, R)]
    lemons = [(tx + .12 * math.sin(a), ty - .12 * math.cos(a), z, k) for k, (tx, ty) in enumerate(trees)
              for a, z in ((-.7, 190.), (0., 230.), (.7, 170.))]             # cara hacia el robot
    vivos, trunks, home = list(lemons), [], {}
    grasp = Mock(AGRUPAR_MM=35., DISPERSION_MAX=10., MIN_POSICIONES=3)
    grasp.limon_de_cara.side_effect = lambda tf, face, n, s: tuple(float(v) for v in face)
    true = lambda: {'x_m': w.x, 'y_m': w.y, 'yaw_rad': w.yaw}
    async def scan(owner, seconds):
        await asyncio.sleep(seconds); out = []
        for x, y, z, k in vivos:
            a = cm.world_to_arm((x, y, z), true()); r = math.hypot(a[0], a[1]); b = math.degrees(math.atan2(a[1], -a[0]))
            if r <= 1100 and -10 <= b <= 38: out.append(a)
        return [out] * 10 if out else None
    async def harvest(owner, n, g, tf, targets, results, name, trunk_world, around, row=False):
        for t in targets:
            p = cm.arm_to_world(t, true()); i = min(range(len(vivos)), key=lambda i: math.dist(vivos[i][:2], p[:2]) + abs(vivos[i][2] - t[2]) / 1000)
            vivos.pop(i); results.append((t, 'hecho'))
        await asyncio.sleep(60. * len(targets)); return len(targets)
    a2w = cm.arm_to_world
    def spy(p, odom):
        if p[2] == 0. and p[1] == cm.ROW_TRUNK_AHEAD_MM: trunks.append(a2w(p, true())[:2])   # tronco supuesto, en el mundo real
        return a2w(p, odom)
    def make(m):
        m.planners = lambda: (nav, grasp, None); m.scan_frames = scan; m.harvest_stop = harvest; m.arm_to_rest = AsyncMock(return_value=True)
        return m.run_row('o', 8., 3)
    view = lambda g, tf, f: (math.hypot(f[0], f[1]), math.degrees(math.atan2(f[1], -f[0])), cm.FLOOR_Z + f[2])
    with patch.object(cm, 'vision_view', view), patch.object(cm, 'arm_to_world', spy):
        r, m = correr(w, make)
    err = [(round((t[0] - T[0]) * 100), round((t[1] - T[1]) * 100)) for t, T in zip(trunks, trees)]
    return dict(estado=m.status['state'], tronco_err_cm=err, cosechados=9 - len(vivos), por_arbol=[3 - sum(v[3] == k for v in vivos) for k in range(3)],
                fin_cm=(round(w.x * 100), round(w.y * 100)), rumbo_fin=round(math.degrees(w.yaw), 1), min=round(w.t / 60, 1), msg=m.status['message'], log=w.log)
