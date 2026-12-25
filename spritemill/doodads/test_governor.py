"""Governor definitions and still-pose math, independent of Blender."""

import math
import unittest

from . import Spin
from .examples import EXAMPLES
from .governor import (
    PORTER, SPECS, STAND_BOXES, STUDIES, WATT, WATT_DRIVE_TEETH, WATT_PINION_TEETH,
    CollarLift, ball_swing, box_clears_ball_spin, check_spec, check_stand,
)


def _walk(part):
    yield part
    for joint in part.joints:
        yield from _walk(joint.child)


def _named(part, fragment):
    return [item for item in _walk(part) if fragment in item.name]


class GovernorDefinitionTests(unittest.TestCase):
    def test_review_set_is_watt_and_porter(self):
        self.assertEqual(set(STUDIES), {"governor-watt", "governor-porter"})
        self.assertNotIn("governor-crossed", STUDIES)
        self.assertNotIn("governor-crossed", EXAMPLES)
        for name, assembly in STUDIES.items():
            self.assertIs(EXAMPLES[name], assembly)
            self.assertEqual(assembly.name, name)
            self.assertIn("foot", assembly.sockets)
            self.assertIn("drive", assembly.sockets)

    def test_each_study_keeps_moving_parts_and_sockets(self):
        for name, assembly in STUDIES.items():
            spindle = assembly.joints[0].child
            self.assertEqual(assembly.joints[0].socket, "drive")
            self.assertIsInstance(assembly.joints[0].motion, Spin)
            names = {joint.socket for joint in spindle.joints}
            self.assertEqual(names, {"hinge-left", "hinge-right", "collar"})
            self.assertEqual(spindle.sockets["hinge-left"].kind, "pin")
            self.assertEqual(spindle.sockets["hinge-right"].kind, "pin")
            self.assertEqual(spindle.sockets["collar"].kind, "slide")
            arms = [joint.child for joint in spindle.joints if joint.socket.startswith("hinge")]
            self.assertEqual(len(arms), 2)
            for arm in arms:
                self.assertIn("hinge", arm.sockets)
                self.assertIn("link", arm.sockets)
                self.assertIn("ball", arm.sockets)
                self.assertEqual(len(arm.joints), 1)
                link = arm.joints[0].child
                self.assertIn("upper", link.sockets)
                self.assertIn("lower", link.sockets)
            collar = next(joint.child for joint in spindle.joints if joint.socket == "collar")
            self.assertIn("slide", collar.sockets)
            self.assertIn("lug-left", collar.sockets)
            self.assertIn("lug-right", collar.sockets)
            self.assertIsInstance(
                next(joint.motion for joint in spindle.joints if joint.socket == "collar"),
                CollarLift,
            )
            self.assertEqual(len(_named(assembly, "arm")), 2)
            self.assertEqual(len(_named(assembly, "link")), 2)

    def test_porter_is_the_loaded_collar(self):
        self.assertTrue(PORTER.loaded)
        self.assertFalse(WATT.loaded)
        porter = STUDIES["governor-porter"]
        collar = next(joint.child for joint in porter.joints[0].child.joints
                      if joint.socket == "collar")
        self.assertGreater(collar.sockets["lug-left"].at[0] * -1, 0.24)

    def test_watt_drive_uses_light_gears(self):
        self.assertGreaterEqual(WATT_DRIVE_TEETH, 10)
        self.assertGreaterEqual(WATT_PINION_TEETH, 8)
        self.assertLessEqual(WATT_DRIVE_TEETH, 16)
        self.assertLessEqual(WATT_PINION_TEETH, 14)


class GovernorPoseTests(unittest.TestCase):
    def test_specs_close_the_still_linkage(self):
        for spec in SPECS.values():
            still_z, rest_z = check_spec(spec)
            self.assertGreater(still_z, rest_z)
            lift = CollarLift(rest_z, still_z)
            self.assertAlmostEqual(lift.displacement(0), still_z - rest_z)
            self.assertAlmostEqual(lift.displacement(0.7), lift.displacement(0))
            for side in (-1, 1):
                tip = spec.link_tip(side, spec.still, still_z)
                pin = spec.collar_pin(side, still_z)
                self.assertAlmostEqual(tip[0], pin[0])
                self.assertAlmostEqual(tip[1], pin[1])
                self.assertAlmostEqual(tip[2], pin[2])
                upper = spec.attach_pin(side, spec.still)
                self.assertAlmostEqual(math.dist(upper, pin), spec.link)

    def test_still_balls_are_partway_out_and_clear_of_the_shaft(self):
        for spec in SPECS.values():
            for side in (-1, 1):
                rest = spec.ball(side, spec.rest)
                still = spec.ball(side, spec.still)
                self.assertGreater(abs(still[0]), abs(rest[0]))
                self.assertGreater(still[2], rest[2])
                self.assertGreater(abs(still[0]) - spec.ball_r, spec.shaft_r + 0.03)
                self.assertGreater(spec.still, spec.rest)
                self.assertLess(spec.still, math.pi / 2)

    def test_watt_arms_open_from_near_the_shaft(self):
        left = WATT.hinge(-1)
        right = WATT.hinge(1)
        self.assertLess(left[0], 0)
        self.assertGreater(right[0], 0)
        self.assertLess(WATT.hinge_x, 0.08)
        self.assertGreater(WATT.arm, PORTER.arm)
        self.assertGreater(WATT.hinge_z, PORTER.hinge_z)
        self.assertGreater(WATT.ball_r, PORTER.ball_r)

    def test_stands_clear_the_spinning_balls(self):
        for spec in SPECS.values():
            self.assertTrue(check_stand(spec))
            _, outer, _, _ = ball_swing(spec)
            for name, center, size in STAND_BOXES[spec.key]:
                self.assertTrue(
                    box_clears_ball_spin(spec, center, size),
                    f"{spec.key} {name} enters the ball spin path",
                )
                nearest = min(
                    math.hypot(x, y - 0.02)
                    for x in (center[0] - size[0] / 2, center[0] + size[0] / 2)
                    for y in (center[1] - size[1] / 2, center[1] + size[1] / 2)
                )
                self.assertGreater(nearest, outer)

    def test_old_watt_standards_would_block_the_spin(self):
        start, end = (0.52, 0.10, -0.80), (0.22, 0.10, 1.28)
        blocked = False
        inner, outer, z0, z1 = ball_swing(WATT)
        for i in range(17):
            t = i / 16
            x = start[0] + t * (end[0] - start[0])
            y = start[1] + t * (end[1] - start[1])
            z = start[2] + t * (end[2] - start[2])
            radius = math.hypot(x, y - 0.02)
            if z0 <= z <= z1 and inner < radius < outer:
                blocked = True
        self.assertTrue(blocked)
        self.assertFalse(box_clears_ball_spin(WATT, (0.37, 0.10, 0.24), (0.38, 0.09, 2.08)))

    def test_old_porter_post_would_block_the_spin(self):
        blocked = box_clears_ball_spin(PORTER, (0.0, 0.38, 0.32), (0.10, 0.10, 2.00))
        self.assertFalse(blocked)

    def test_porter_links_meet_lugs_outside_the_weight(self):
        still_z, _ = check_spec(PORTER)
        pin = PORTER.collar_pin(1, still_z)
        self.assertGreater(pin[0], 0.25)
        self.assertAlmostEqual(pin[2], still_z + PORTER.lug_z)
        ball = PORTER.ball(1, PORTER.still)
        self.assertGreater(ball[0], pin[0])
        self.assertAlmostEqual(PORTER.attach, PORTER.arm)
