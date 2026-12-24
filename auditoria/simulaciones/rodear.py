"""run_scan / harvest_stop REALES (reubicación, arco, lidar, regreso) con brazo y visión simulados y ruido."""
from mundo import *
from unittest.mock import patch
import random

def caso(seed, stops=4, around=True, n=6, track=1., row=False, lidar0=None, vision_ok=1.):
    rnd = random.Random(seed); w = Mundo(track=track); lid = lidar0 if lidar0 is not None else rnd.uniform(.22, .58)
    T = (.196 + rnd.uniform(-.08, .08), .21 + lid + .1485); w.pots = [(*T, .1485)]
    vivos = []
    for _ in range(n):
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(.10, .15); vivos.append((T[0] + r * math.cos(a), T[1] + r * math.sin(a), rnd.uniform(110, 300)))
    todos = len(vivos); grasp = Mock(AGRUPAR_MM=35., DISPERSION_MAX=10., MIN_POSICIONES=3, VERIFICAR_MM=60., REPOSO=(3., 5.7, 63.4), DESPLEGAR=(95., 8., 84.))
    grasp.limon_de_cara.side_effect = lambda tf, face, k, s: tuple(float(v) for v in face)
    true = lambda: {'x_m': w.x, 'y_m': w.y, 'yaw_rad': w.yaw}
    def ve():
        out = []
        for x, y, z in vivos:
            a = cm.world_to_arm((x, y, z), true()); r = math.hypot(a[0], a[1]); b = math.degrees(math.atan2(a[1], -a[0]))
            cara = (x - T[0]) * (w.x - T[0]) + (y - T[1]) * (w.y - T[1]) > -.004        # no ve la cara de atrás de la copa
            if 380 <= r <= 1100 and -10 <= b <= 38 and cara and rnd.random() < vision_ok: out.append(tuple(v + rnd.gauss(0, 4) for v in a))
        return out
    async def scan(owner, seconds):
        await asyncio.sleep(max(seconds, .4)); o = ve(); return [o] * 10 if o else None
    async def measure(owner, g, tf, near=None, enough=None, views=None):
        await asyncio.sleep(2.5); o = ve()
        if views is not None: views.update({l: view(None, None, l) for l in o})
        return o
    view = lambda g, tf, f: (math.hypot(f[0], f[1]), math.degrees(math.atan2(f[1], -f[0])), cm.FLOOR_Z + f[2])
    async def pick(owner, g, lemon, results):
        await asyncio.sleep(60.); p = cm.arm_to_world(lemon, true()); r = math.hypot(lemon[0], lemon[1])
        if not (510 <= r <= 660 and math.degrees(math.atan2(lemon[1], -lemon[0])) >= 8): results.append((lemon, 'sin plan: sim')); return 0
        near = [v for v in vivos if math.dist(v[:2], p[:2]) < .03]
        if near and rnd.random() < .8: vivos.remove(near[0])
        results.append((lemon, 'hecho')); return 1
    async def plan(owner, o, s, lemon, basket):
        await asyncio.sleep(3.); r = math.hypot(lemon[0], lemon[1])
        return ([1], []) if 510 <= r <= 660 and math.degrees(math.atan2(lemon[1], -lemon[0])) >= 8 else (None, ['lejos'])
    def make(m):
        m.planners = lambda: (nav, grasp, None); m.scan_frames, m.measure_lemons, m.pick_here, m.grasp_plan = scan, measure, pick, plan
        m.arm_to_rest = AsyncMock(return_value=True); m.run_until = w.t + 180.; w.m = m
        return m.run_scan('o', 5, 8., around, stops)
    with patch.object(cm, 'vision_view', view):
        r, m = correr(w, make)
    return dict(estado=m.status['state'], msg=m.status['message'], quedan=len(vivos), n=todos, path=w.path, rev=w.reverse, min=w.t / 60, tronco=w.min_trunk,
                fin=(round(w.x * 100), round(w.y * 100), round(math.degrees(math.atan2(math.sin(w.yaw), math.cos(w.yaw))))), log=w.log)
