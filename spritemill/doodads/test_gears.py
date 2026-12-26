"""Gear-pair mesh math, refusals and study definitions, without Blender."""

import math
import unittest

from . import Spin
from .examples import EXAMPLES
from .gears import (
    COPLANAR, CORNER, CORNER_RADIUS_A, CORNER_RADIUS_B, CORNER_TEETH_A, CORNER_TEETH_B,
    FLAT_RADIUS_A, FLAT_RADIUS_B, FLAT_TEETH_A, FLAT_TEETH_B, RACK_RADIUS, RACK_TEETH,
    STUDIES, MeshSpin, Pair, RackTravel, box_clears_rim, check_pair, corner_pair,
    driven_offset, flat_pair, gear_pair, module_of, rack_drive, rack_outline,
    spur_outline, stand_boxes,
)


def _joint(part, socket):
    return next(joint for joint in part.joints if joint.socket == socket)


class PairCheckTests(unittest.TestCase):
    def test_study_modules_match(self):
        self.assertAlmostEqual(module_of(FLAT_RADIUS_A, FLAT_TEETH_A),
                               module_of(FLAT_RADIUS_B, FLAT_TEETH_B))
        self.assertAlmostEqual(module_of(CORNER_RADIUS_A, CORNER_TEETH_A),
                               module_of(CORNER_RADIUS_B, CORNER_TEETH_B))
        check_pair(FLAT_RADIUS_A, FLAT_RADIUS_B, FLAT_TEETH_A, FLAT_TEETH_B, COPLANAR)
        check_pair(CORNER_RADIUS_A, CORNER_RADIUS_B, CORNER_TEETH_A, CORNER_TEETH_B, CORNER)

    def test_same_builder_accepts_both_modes(self):
        flat = gear_pair(0.40, 0.30, 16, 12, "coplanar")
        corner = gear_pair(0.36, 0.36, 12, 12, "90")
        self.assertEqual(flat.name, "Flat pair")
        self.assertEqual(corner.name, "Corner pair")
        self.assertEqual(len(flat.joints), 2)
        self.assertEqual(len(corner.joints), 2)

    def test_refuses_non_positive_radius_or_teeth(self):
        with self.assertRaisesRegex(ValueError, "positive"):
            gear_pair(0.0, 0.30, 16, 12, "coplanar")
        with self.assertRaisesRegex(ValueError, "positive"):
            gear_pair(0.40, -0.30, 16, 12, "coplanar")
        with self.assertRaisesRegex(ValueError, "positive"):
            gear_pair(0.40, 0.30, 0, 12, "coplanar")
        with self.assertRaisesRegex(ValueError, "positive"):
            gear_pair(0.40, 0.30, 16, -12, "corner")

    def test_refuses_unshared_pitch(self):
        with self.assertRaisesRegex(ValueError, "cannot share a pitch"):
            gear_pair(0.40, 0.30, 16, 10, "coplanar")

    def test_refuses_a_mode_that_cannot_mesh(self):
        with self.assertRaisesRegex(ValueError, "mesh mode"):
            gear_pair(0.40, 0.30, 16, 12, "helical")
        with self.assertRaisesRegex(ValueError, "cannot place"):
            gear_pair(0.04, 0.03, 16, 12, "coplanar")

    def test_center_distance_and_ratio(self):
        pair = check_pair(0.40, 0.30, 16, 12, "coplanar")
        self.assertIsInstance(pair, Pair)
        self.assertAlmostEqual(pair.centers, 0.70)
        self.assertAlmostEqual(pair.ratio, -16 / 12)
        self.assertGreater(pair.centers - pair.outer_a, pair.root_b)
        self.assertGreater(pair.centers - pair.outer_b, pair.root_a)


class PoseTests(unittest.TestCase):
    def test_driven_gap_faces_the_drive_tooth(self):
        self.assertAlmostEqual(driven_offset(12), 0.5 - 0.5 / 12)
        motion = MeshSpin(Spin(), -16 / 12, driven_offset(12))
        self.assertAlmostEqual(motion.angle(0), math.tau * driven_offset(12))
        self.assertAlmostEqual(motion.angle(0.25) - motion.angle(0), 0.25 * math.tau * (-16 / 12))

    def test_rack_travel_matches_pitch_arc(self):
        travel = RackTravel(Spin(), 0.42)
        self.assertAlmostEqual(travel.displacement(0), 0)
        self.assertAlmostEqual(travel.displacement(0.25), 0.42 * math.pi / 2)

    def test_spur_tooth_and_rack_gap(self):
        outline = spur_outline(12, 0.42, 0.07)
        self.assertGreater(len(outline), 12 * 5)
        radii = [math.hypot(x, y) for x, y in outline]
        self.assertGreater(max(radii), 0.42)
        self.assertLess(min(radii), 0.42)
        rack = rack_outline(9, 0.068)
        gap = [y for x, y in rack if abs(x) < 0.06]
        self.assertTrue(gap)
        self.assertLess(max(gap), 0.01)
        self.assertGreater(max(y for _, y in rack), 0.05)


class StudyRegistryTests(unittest.TestCase):
    def test_three_named_constructions(self):
        self.assertEqual(set(STUDIES), {"gear-flat", "gear-corner", "gear-rack"})
        for name, assembly in STUDIES.items():
            self.assertIs(EXAMPLES[name], assembly)
            self.assertEqual(assembly.name, {
                "gear-flat": "Flat pair",
                "gear-corner": "Corner pair",
                "gear-rack": "Rack drive",
            }[name])
            self.assertIn("foot", assembly.sockets)
            self.assertGreaterEqual(len(assembly.joints), 2)

    def test_moving_parts_stay_separate(self):
        for assembly in STUDIES.values():
            names = [joint.child.name for joint in assembly.joints]
            self.assertEqual(len(names), len(set(names)))
            self.assertTrue(all(joint.motion is not None for joint in assembly.joints))

    def test_flat_and_corner_use_distinct_axes(self):
        flat = STUDIES["gear-flat"]
        self.assertEqual(flat.sockets["drive"].axis, (0, -1, 0))
        self.assertEqual(flat.sockets["driven"].axis, (0, -1, 0))
        self.assertNotEqual(flat.sockets["drive"].at, flat.sockets["driven"].at)
        corner = STUDIES["gear-corner"]
        self.assertEqual(corner.sockets["drive"].axis, (0, 0, 1))
        driven_axis = corner.sockets["driven"].axis
        self.assertAlmostEqual(driven_axis[2], 0)
        self.assertGreater(abs(driven_axis[0]) + abs(driven_axis[1]), 0.9)
        apex = corner.sockets["apex"].at
        drive = corner.sockets["drive"].at
        driven = corner.sockets["driven"].at
        self.assertAlmostEqual(drive[0], apex[0])
        self.assertAlmostEqual(drive[1], apex[1])
        # Axes cross at the apex: driven center sits on the driven axis from the apex.
        offset = (driven[0] - apex[0], driven[1] - apex[1], driven[2] - apex[2])
        self.assertAlmostEqual(offset[2], 0)

    def test_stands_stay_outside_the_rims(self):
        flat = check_pair(FLAT_RADIUS_A, FLAT_RADIUS_B, FLAT_TEETH_A, FLAT_TEETH_B, COPLANAR)
        for box in stand_boxes(flat):
            self.assertTrue(box_clears_rim(box[0], box[1],
                                           (-flat.centers / 2, 0.04, 0.20), flat.outer_a, (0, -1, 0),
                                           slab=0.06))
            self.assertTrue(box_clears_rim(box[0], box[1],
                                           (flat.centers / 2, 0.04, 0.20), flat.outer_b, (0, -1, 0),
                                           slab=0.06))
        corner = check_pair(CORNER_RADIUS_A, CORNER_RADIUS_B, CORNER_TEETH_A, CORNER_TEETH_B, CORNER)
        drive_at = STUDIES["gear-corner"].sockets["drive"].at
        driven_at = STUDIES["gear-corner"].sockets["driven"].at
        driven_axis = STUDIES["gear-corner"].sockets["driven"].axis
        for box in stand_boxes(corner):
            self.assertTrue(box_clears_rim(box[0], box[1], drive_at, corner.outer_a, (0, 0, 1)))
            self.assertTrue(box_clears_rim(box[0], box[1], driven_at, corner.outer_b, driven_axis))

    def test_study_gears_close_without_resetting_the_driven_finish(self):
        flat = STUDIES["gear-flat"]
        for socket, turns in (("drive", 4), ("driven", -3)):
            motion = _joint(flat, socket).motion
            steps = [motion.angle(i / 128) for i in range(129)]
            for a, b in zip(steps, steps[1:]):
                self.assertAlmostEqual(b - a, math.tau * turns / 128)

    def test_rack_study_reverses_in_the_guides(self):
        rack = STUDIES["gear-rack"]
        drive = _joint(rack, "drive").motion
        travel = _joint(rack, "track").motion
        for i in range(33):
            phase = i / 32
            self.assertAlmostEqual(travel.displacement(phase), drive.angle(phase) * RACK_RADIUS)
            self.assertLessEqual(abs(travel.displacement(phase)), .16)
        self.assertAlmostEqual(travel.displacement(0), travel.displacement(1))
        self.assertGreater(travel.displacement(.25), 0)
        self.assertLess(travel.displacement(.75), 0)

    def test_rack_is_not_a_second_wheel(self):
        rack = STUDIES["gear-rack"]
        self.assertEqual(_joint(rack, "drive").child.name, "Pinion")
        self.assertEqual(_joint(rack, "track").child.name, "Rack")
        self.assertIsInstance(_joint(rack, "track").motion, RackTravel)
        self.assertAlmostEqual(module_of(RACK_RADIUS, RACK_TEETH), 0.068)

    def test_factory_helpers_match_studies(self):
        self.assertEqual(flat_pair().name, STUDIES["gear-flat"].name)
        self.assertEqual(corner_pair().name, STUDIES["gear-corner"].name)
        self.assertEqual(rack_drive().name, STUDIES["gear-rack"].name)
