"""Six-slot Geneva kinematics, independent of Blender."""

import math
import unittest

from . import Spin
from .geneva import (
    EXT_CENTERS, EXT_CRANK, INT_CENTERS, INT_CRANK, LOOP, SLOTS, Geneva, ring_drive,
    star_plate, station_table,
)


class GenevaMathTests(unittest.TestCase):
    def test_six_slots_and_tangent_centers(self):
        self.assertEqual(SLOTS, 6)
        Geneva(Spin(), EXT_CRANK, EXT_CENTERS)
        Geneva(Spin(), INT_CRANK, INT_CENTERS, internal=True)
        with self.assertRaisesRegex(ValueError, "tangent"):
            Geneva(Spin(), EXT_CRANK, EXT_CENTERS + 0.05)

    def test_external_pin_stays_on_the_slot_centerline(self):
        drive = Spin()
        motion = Geneva(drive, EXT_CRANK, EXT_CENTERS)
        half = motion.half
        for i in range(25):
            phi = -half + (2 * half) * i / 24
            px, py = motion.pin(phi)
            rx, ry = px - EXT_CENTERS, py
            theta = motion._unwrapped(phi)
            self.assertAlmostEqual(rx * math.sin(theta) - ry * math.cos(theta), 0)
            self.assertGreater(rx * math.cos(theta) + ry * math.sin(theta), 0.16)

    def test_dwell_holds_and_a_turn_indexes_one_slot(self):
        drive = Spin()
        motion = Geneva(drive, EXT_CRANK, EXT_CENTERS)
        exit_angle = motion.angle(0.20)
        self.assertAlmostEqual(motion.angle(0.40), exit_angle)
        self.assertAlmostEqual(motion.angle(0.70), exit_angle)
        self.assertAlmostEqual(motion.angle(1) - motion.angle(0), -math.tau / SLOTS)
        loop = Geneva(LOOP, EXT_CRANK, EXT_CENTERS)
        self.assertAlmostEqual(loop.angle(1) - loop.angle(0), -math.tau)
        self.assertAlmostEqual(LOOP.angle(0), LOOP.angle(1))

    def test_internal_wheel_turns_with_the_driver(self):
        motion = Geneva(Spin(), INT_CRANK, INT_CENTERS, internal=True)
        self.assertGreater(motion.half, math.pi / 2)
        self.assertAlmostEqual(motion.angle(1) - motion.angle(0), math.tau / SLOTS)
        hold = motion.angle(0.40)
        self.assertAlmostEqual(motion.angle(0.55), hold)

    def test_three_constructions_keep_separate_moving_parts(self):
        for assembly in (star_plate(), station_table(), ring_drive()):
            names = {joint.child.name for joint in assembly.joints}
            self.assertEqual(len(assembly.joints), 2)
            self.assertEqual(len(names), 2)
            self.assertTrue(all(joint.motion is not None for joint in assembly.joints))
