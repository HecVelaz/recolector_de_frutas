import math
import unittest
from pathlib import Path

from vision_3d import StereoReadings, make_origin, with_displacement


class VisionTest(unittest.TestCase):
    def test_expired_positions_and_disparity(self):
        now = 0.
        readings = StereoReadings(clock=lambda: now)
        self.assertEqual(readings.snapshot()['status'], 'waiting')
        readings.disparity()
        self.assertEqual(readings.snapshot()['status'], 'searching')
        readings.positions('camera', [(0.1, 0.05, 0.65), (0, 0, float('nan')), (0, 0, -1)])
        self.assertEqual(readings.snapshot()['lemons'], [{'x_m': .1, 'y_m': .05, 'z_m': .65}])
        now += 2.3
        self.assertEqual(readings.snapshot()['status'], 'searching')
        now += .3
        self.assertEqual(readings.snapshot()['status'], 'waiting')

    def sized(self, side_px, z=.7, u=320., images=3):
        """Un limón quieto visto `images` veces, de side_px de largo (la caja de YOLO sobra)."""
        now = [0.]
        readings = StereoReadings(clock=lambda: now[0])
        readings.set_camera([670., 0, 320., 0, 0, 670., 240., 0, 0, 0, 1., 0], 640, 480)
        for i in range(images):
            now[0] += .4
            readings.disparity()
            readings.detections((i, 0), [(u, 240., side_px * 1.2, side_px * 1.2, side_px)])
            readings.positions('camera', [((u - 320.) * z / 670., 0., z)], (i, 0))
        return readings.snapshot()['lemons'][0]

    def sized_without_blob(self):
        readings = StereoReadings(clock=lambda: 0.)
        readings.set_camera([670., 0, 320., 0, 0, 670., 240., 0, 0, 0, 1., 0], 640, 480)
        for i in range(5):
            readings.detections((i, 0), [(320., 240., 60., 60., None)])
            readings.positions('camera', [(0., 0., .7)], (i, 0))
        return readings.target_frame()[2][0]

    def test_the_two_real_lemons_that_yolo_boxed_alike(self):
        # 23/12, foto del robot (recorte): la caja daba 82 y 79 mm; con calibre, 70,9 y 52,2 de largo
        try:
            import cv2
            import numpy as np
        except ImportError:
            self.skipTest('sin OpenCV')
        from vision import lemon_length_px
        picture = cv2.imread(str(Path(__file__).with_name('limones_grande_chico.png')))
        sizes = [lemon_length_px(cv2, np, picture, box) * (z + .025) / 672 * 1000 for box, z in (
            ((56., 58., 59., 56.), .887), ((133., 61., 60., 58.), .810))]
        self.assertAlmostEqual(sizes[0], 70.9, delta=4.)
        self.assertAlmostEqual(sizes[1], 52.2, delta=4.)
        self.assertIsNone(lemon_length_px(cv2, np, picture[:, :, ::-1].copy(), (56., 58., 59., 56.)))   # no amarillo
        half = picture.copy()
        half[30:90, 50:62] = (40, 90, 40)   # una hoja por el medio
        self.assertIsNone(lemon_length_px(cv2, np, half, (56., 58., 59., 56.)))

    def test_lemons_seen_expires(self):
        now = [0.]
        readings = StereoReadings(clock=lambda: now[0])
        self.assertFalse(readings.lemons_seen())
        readings.positions('camera', [(0., 0., .7)])
        self.assertTrue(readings.lemons_seen())
        now[0] = 3.
        self.assertFalse(readings.lemons_seen())

    def test_size_does_not_depend_on_distance(self):
        for z in (.5, .7, 1.):
            px = 670. / (z + .025) / 1000
            self.assertEqual(self.sized(70 * px, z)['size'], 'grande')
            self.assertEqual(self.sized(70 * px, z)['size_mm'], 70)
            self.assertEqual(self.sized(52 * px, z)['size'], 'chico')

    def test_size_needs_reliable_samples(self):
        self.assertNotIn('size', self.sized(80., images=2))
        self.assertNotIn('size', self.sized(80., z=.40))           # profundidad falsa
        self.assertNotIn('size', self.sized(80., u=20.))           # cortado por el borde
        self.assertNotIn('size', self.sized_without_blob())        # verde o tapado: no se adivina

    def test_two_lemons_keep_their_own_size_and_a_bad_image_does_not_flip_it(self):
        readings = StereoReadings(clock=lambda: 0.)
        readings.set_camera([670., 0, 320., 0, 0, 670., 240., 0, 0, 0, 1., 0], 640, 480)
        big, small = (-.1, 0., .7), (.1, 0., .7)
        for i in range(5):
            height = 40. if i == 4 else 80.                        # la última, medio tapado por una hoja
            readings.detections((i, 0), [(320 - 67 / .7, 240., 90., 90., height), (320 + 67 / .7, 240., 88., 88., 48.)])
            readings.positions('camera', [big, small] if i % 2 else [small, big], (i, 0))
        _, _, lemons = readings.target_frame()
        self.assertEqual({p['x_m']: p['size'] for p in lemons}, {-.1: 'grande', .1: 'chico'})

    def test_boxes_of_another_image_are_ignored(self):
        readings = StereoReadings(clock=lambda: 0.)
        readings.set_camera([670., 0, 320., 0, 0, 670., 240., 0, 0, 0, 1., 0], 640, 480)
        for i in range(5):
            readings.detections((i, 0), [(320., 240., 60., 80., 65.)])
            readings.positions('camera', [(0., 0., .7)], (i, 1))
        self.assertNotIn('size', readings.target_frame()[2][0])

    def test_origin_uses_robot_center_and_tracks_signed_displacement(self):
        origin = make_origin((0, (-920, -5, 220), 0, 7), {'x_m': 3., 'y_m': 4., 'yaw_rad': math.pi / 2})
        self.assertAlmostEqual(origin['distance_m'], 1.)
        self.assertEqual(origin['at_marker'], {'x_m': 1., 'y_m': 0., 'yaw_deg': 90.})
        result = with_displacement(origin, {'x_m': 3., 'y_m': 5., 'yaw_rad': math.pi / 2})
        self.assertAlmostEqual(result['displacement']['x_m'], 1.)
        self.assertAlmostEqual(result['displacement']['y_m'], 0.)
