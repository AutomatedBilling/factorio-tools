"""Slider-crank pose, refusal and clearance checks. No Blender."""

import math
import unittest

from .examples import EXAMPLES
from .slider_crank import (
    LAYOUTS, STUDIES, STILL, check_pose, dead_centers, layout_for, slider_crank,
    solve_pose, stroke_span,
)


def _walk(part):
    yield part
    for joint in part.joints:
        yield from _walk(joint.child)


class PoseTests(unittest.TestCase):
    def test_rod_length_stays_constant_and_slider_stays_on_the_guide(self):
        for crank, rod, offset in ((0.20, 0.68, 0.0), (0.20, 0.72, 0.28), (0.19, 0.66, 0.0)):
            for i in range(36):
                pose = solve_pose(math.tau * i / 36, crank, rod, offset)
                self.assertAlmostEqual(pose.rod_length, rod)
                self.assertAlmostEqual(pose.slider[1], offset)
                dx = pose.slider[0] - pose.pin[0]
                dy = pose.slider[1] - pose.pin[1]
                self.assertAlmostEqual(math.hypot(dx, dy), rod)

    def test_inline_stroke_is_twice_the_crank(self):
        lo, hi = stroke_span(0.20, 0.68, 0.0)
        self.assertAlmostEqual(hi - lo, 0.40, places=3)
        inner, outer = dead_centers(0.20, 0.68, 0.0)
        self.assertAlmostEqual(solve_pose(inner, 0.20, 0.68).slider[0], lo, places=3)
        self.assertAlmostEqual(solve_pose(outer, 0.20, 0.68).slider[0], hi, places=3)

    def test_offset_stroke_is_uneven(self):
        inner, outer = dead_centers(0.20, 0.72, 0.28)
        self.assertGreater(abs(inner - math.pi), 0.05)
        lo, hi = stroke_span(0.20, 0.72, 0.28)
        self.assertGreater(hi - lo, 0.40)


class RefusalTests(unittest.TestCase):
    def test_rejects_nonpositive_lengths(self):
        with self.assertRaisesRegex(ValueError, "positive"):
            slider_crank(0.0, 0.68)
        with self.assertRaisesRegex(ValueError, "positive"):
            slider_crank(0.20, -0.1)

    def test_rejects_crank_longer_than_half_the_rod(self):
        with self.assertRaisesRegex(ValueError, "half the connecting rod"):
            slider_crank(0.40, 0.70)

    def test_rejects_unreachable_offset(self):
        with self.assertRaisesRegex(ValueError, "full crank turn"):
            layout_for(0.20, 0.68, 0.50, "offset-drive")

    def test_caller_lengths_build(self):
        part = slider_crank(0.18, 0.64, 0.16, construction="offset-drive")
        self.assertEqual(part.name, "Offset drive")
        self.assertEqual({joint.child.name for joint in part.joints}, {"Round crank", "Square slider"})


class StudyTests(unittest.TestCase):
    def test_three_named_constructions(self):
        self.assertEqual(set(STUDIES), {"inline-drive", "offset-drive", "low-bed"})
        for name, assembly in STUDIES.items():
            self.assertIs(EXAMPLES[name], assembly)
            names = {joint.child.name for joint in assembly.joints}
            self.assertEqual(names, {"Round crank", "Square slider"})
            crank = next(joint.child for joint in assembly.joints if joint.child.name == "Round crank")
            self.assertEqual(crank.joints[0].child.name, "Connecting rod")
            self.assertIn("foot", assembly.sockets)

    def test_clearance_at_dead_centers_and_two_more_angles(self):
        for name, layout in LAYOUTS.items():
            inner, outer = dead_centers(layout.crank, layout.rod, layout.offset)
            angles = (inner, outer, STILL.angle(0), math.pi / 2, 3 * math.pi / 2)
            self.assertGreaterEqual(len(angles), 4)
            for theta in angles:
                pose = check_pose(layout, theta)
                self.assertAlmostEqual(pose.rod_length, layout.rod)
                self.assertAlmostEqual(pose.slider[1], layout.offset)
