"""Mechanical checks independent of Blender and the preview frame rate."""

import math
import unittest
from dataclasses import replace

from . import Part, Socket, Spin
from .piston import AXLE, COIL, CROWN, ROD, SEAT, THROW, Lift, RodSwing


class SpringTests(unittest.TestCase):
    def test_honed_wire_is_scoped_to_the_complete_piston(self):
        from .piston import piston
        self.assertEqual(piston().springs[0].finish, "honed_wire")
        self.assertEqual(piston(spring_only=True).springs[0].finish, "satin")


    def test_round_wire_and_seated_ends(self):
        for length in (COIL.relaxed, 0.9, COIL.compressed):
            sections = list(COIL.sections(length))
            z = [point[2] for ring in sections for point in ring]
            self.assertAlmostEqual(min(z), 0)
            self.assertAlmostEqual(max(z), length)
            for ring in sections:
                center = tuple(sum(axis) / len(ring) for axis in zip(*ring))
                self.assertAlmostEqual(math.hypot(*center[:2]), COIL.diameter / 2)
                for point in ring:
                    self.assertAlmostEqual(math.dist(center, point), COIL.wire / 2)

    def test_reject_overtravel_and_binding(self):
        for length in (COIL.compressed - 0.02, COIL.relaxed + 0.02):
            with self.assertRaisesRegex(ValueError, "outside"):
                list(COIL.sections(length))
        with self.assertRaisesRegex(ValueError, "bind"):
            replace(COIL, wire=0.13)
        with self.assertRaisesRegex(ValueError, "distinct"):
            replace(COIL, lower=COIL.upper)

    def test_missing_or_incompatible_seats(self):
        with self.assertRaisesRegex(ValueError, "unknown spring attachment"):
            Part("Orphan", None, {}, springs=(COIL,))
        with self.assertRaisesRegex(ValueError, "expected a spring seat"):
            Part("Wrong", None, {"a": Socket("shaft"), "crown": Socket("spring")},
                 springs=(replace(COIL, lower=("a",)),))


class CrankSliderTests(unittest.TestCase):
    def test_wrist_stays_on_guide_in_both_directions(self):
        for drive in (Spin(), Spin(-2, 0.375)):
            lift = Lift(drive)
            swing = RodSwing(drive)
            for i in range(129):
                phase = i / 128
                t = drive.angle(phase)
                rod_angle = t + swing.angle(phase)
                height = ROD + lift.displacement(phase)
                self.assertAlmostEqual(-THROW * math.sin(t) - ROD * math.sin(rod_angle), 0)
                self.assertAlmostEqual(THROW * math.cos(t) + ROD * math.cos(rod_angle), height)
                gap = CROWN - (AXLE + height + SEAT)
                self.assertLess(COIL.compressed, gap)
                self.assertLess(gap, COIL.relaxed)

    def test_original_spring_travel_at_dead_centers(self):
        lift = Lift(Spin())
        for phase, length in ((0, 0.665), (0.5, 1.155), (1, 0.665)):
            pan = AXLE + ROD + lift.displacement(phase) + SEAT
            self.assertAlmostEqual(CROWN - pan, length)
