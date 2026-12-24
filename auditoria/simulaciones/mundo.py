"""Arnés de la auditoría: la CollectionMission REAL de app/robot-bridge contra una base simulada con reloj virtual.
Verdad del mundo: pose (x, y, yaw), macetas (círculos), limones. La odometría puede tener error de trocha/radio."""
import asyncio, math, os, sys, tempfile, types
from pathlib import Path
from unittest.mock import Mock, AsyncMock
os.environ['ROS_AUTOMATIC_DISCOVERY_RANGE'] = 'LOCALHOST'   # no usa ROS; por la regla de simulación aislada
sys.dont_write_bytecode = True
S = Path(__file__).resolve().parents[3]                    # la carpeta que tiene los dos repos
TMP = tempfile.TemporaryDirectory(prefix='arturito-sim-')   # se borra sola al terminar
sys.path[:0] = [str(S / 'recolector_de_frutas/app/robot-bridge'), str(S / 'pruebas-esp32/27-aruco-arbol/tools'),
                str(S / 'pruebas-esp32/20-brazo-coordinado/tools')]
import collection_mission as cm
import ir_a_parada as nav
REAL_SLEEP = asyncio.sleep
ACC_V, ACC_W = .30, 1.5


class Mundo:
    def __init__(self, pots=(), track=1., radius=1., background=2.22, yaw_drift=0.):
        self.t = 0.; self.x = self.y = self.yaw = 0.; self.ox = self.oy = self.oyaw = 0.; self.gyro = 0.
        self.v = self.w = 0.; self.cmd = (0., 0.); self.pots = pots; self.track, self.radius = track, radius
        self.background, self.yaw_drift = background, yaw_drift
        self.path = self.turned = self.reverse = 0.; self.min_trunk = math.inf; self.log = []

    def step(self, dt):
        n = max(1, round(dt / .01)); h = dt / n
        for _ in range(n):
            self.v += max(-ACC_V * h, min(ACC_V * h, self.cmd[0] - self.v))
            self.w += max(-ACC_W * h, min(ACC_W * h, self.cmd[1] - self.w))
            w = self.w + self.yaw_drift * self.v          # desvío de rumbo por metro (rad/m): ruedas desparejas
            mid = self.yaw + w * h / 2
            self.x += self.v * h * math.cos(mid); self.y += self.v * h * math.sin(mid); self.yaw += w * h; self.gyro += w * h
            ow = self.w * self.track; om = self.oyaw + ow * h / 2    # lo que miden las ruedas
            self.ox += self.v * self.radius * h * math.cos(om); self.oy += self.v * self.radius * h * math.sin(om)
            self.oyaw = math.atan2(math.sin(self.oyaw + ow * h), math.cos(self.oyaw + ow * h))
            self.path += abs(self.v) * h; self.turned += abs(w) * h; self.reverse += max(0., -self.v) * h
            for tx, ty, r in self.pots: self.min_trunk = min(self.min_trunk, math.dist((self.x, self.y), (tx, ty)))
            self.t += h

    def lidar(self):
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        px, py = self.x + c * .196 - s * .21, self.y + s * .196 + c * .21; dx, dy = -s, c
        best = self.background
        for tx, ty, r in self.pots:
            fx, fy = tx - px, ty - py; along = fx * dx + fy * dy; side2 = fx * fx + fy * fy - along * along
            if along > 0 and side2 < r * r: best = min(best, along - math.sqrt(r * r - side2))
        return best

    def odom(self):
        return {'x_m': self.ox, 'y_m': self.oy, 'yaw_rad': self.oyaw, 'linear_m_s': self.v, 'angular_rad_s': self.w}

    def snapshot(self):
        def src(key, value): return {'key': key, 'status': 'fresh', 'age_ms': 10, 'value': value}
        lid = self.lidar()
        return {'arm_state': 'q=3,5.7,63.4;e=3,3,3;c=111;pz=500;ia=0.0', 'base_state': 'ARMADA seguridad=ok',
                'sources': [src('odom', self.odom()), src('imu', {'gyro_yaw_rad': self.gyro}),
                            src('range_front', {'kind': 'out_of_range'}), src('range_left', {'kind': 'out_of_range'}),
                            src('range_right', {'kind': 'out_of_range'}),
                            src('range_lidar_left', {'kind': 'distance', 'meters': lid})]}


def mision(world):
    control = Mock(); control.owner = 'o'; control.open = AsyncMock(); control.arm_ready.return_value = True
    control.snapshot.side_effect = world.snapshot
    def velocity(owner, v, w): world.cmd = (v, w)
    control.mission_velocity.side_effect = velocity
    m = cm.CollectionMission(control, Mock(), tempfile.mkdtemp(dir=TMP.name), str(S / 'pruebas-esp32/27-aruco-arbol/tools'))
    m.deadline = m.run_until = math.inf; m.stage = ''; m.avoid = True
    m.start_recording = AsyncMock(return_value=None); m.save_log = lambda: None
    old = m.update
    def update(state, message): world.log.append((round(world.t, 1), message)); old(state, message)
    m.update = update
    return m


def correr(world, make):
    """Corre la corrutina make(m) con reloj virtual; devuelve (resultado o excepción, misión)."""
    async def vsleep(d, *a):
        world.step(d) if d else None
        await REAL_SLEEP(0)
    m = mision(world); cm.monotonic = lambda: world.t
    async def go():
        asyncio.sleep = vsleep
        try: return await make(m)
        except Exception as e: return e
        finally: asyncio.sleep = REAL_SLEEP
    return asyncio.run(go()), m
