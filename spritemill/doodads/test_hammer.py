"""Impact-hammer definitions, sockets and still-pose math, without Blender."""

import math
import unittest

from .hammer import (
    HOUSE_LIFT, HOUSE_SPRING, MALLET_CROWN_R, MALLET_SEAT_R, MALLET_SPRING, MALLET_SPRINGS, MALLET_SWING, RAM_LIFT,
    RAM_ROD, RAM_SPRING, STAMP_LIFT, STAMP_SPRING, STUDIES, StillSlide, StillSwing,
    StillTurn, housed, housed_gap, housed_spring_length, mallet, mallet_gap,
    mallet_spring_length, ram_pin_world, ram_rod_length, ram_wrist_world, side_ram,
    ram_gap, ram_spring_length, snail_outline, stamp, stamp_gap, stamp_spring_length,
)


def _joint(part, socket):
    return next(joint for joint in part.joints if joint.socket == socket)


class StudyRegistryTests(unittest.TestCase):
    def test_four_named_constructions(self):
        self.assertEqual(
            set(STUDIES),
            {"hammer-stamp", "hammer-ram", "hammer-housed", "hammer-mallet"},
        )
        for name, assembly in STUDIES.items():
            self.assertEqual(assembly, STUDIES[name])
            self.assertTrue(assembly.joints)
            expected = 2 if name == "hammer-mallet" else 1
            self.assertEqual(len(assembly.springs), expected)
            self.assertTrue(all(spring.finish == "satin" for spring in assembly.springs))

    def test_moving_parts_stay_separate(self):
        for assembly in STUDIES.values():
            names = [joint.child.name for joint in assembly.joints]
            self.assertEqual(len(names), len(set(names)))
            self.assertGreaterEqual(len(assembly.joints), 2)
            self.assertTrue(all(joint.motion is not None for joint in assembly.joints))


class GuidedHammerTests(unittest.TestCase):
    def test_stamp_and_housed_travel_on_a_vertical_guide(self):
        for factory, lift in ((stamp, STAMP_LIFT), (housed, HOUSE_LIFT)):
            assembly = factory()
            ram = _joint(assembly, "guide")
            self.assertEqual(assembly.sockets["guide"].kind, "slide")
            self.assertEqual(assembly.sockets["guide"].axis, (0, 0, 1))
            self.assertEqual(ram.via, "axis")
            self.assertIsInstance(ram.motion, StillSlide)
            self.assertAlmostEqual(ram.motion.displacement(0), lift)
            self.assertAlmostEqual(ram.motion.displacement(0.7), lift)

    def test_side_ram_travels_on_a_horizontal_guide(self):
        assembly = side_ram()
        ram = _joint(assembly, "guide")
        self.assertEqual(assembly.sockets["guide"].axis, (-1, 0, 0))
        self.assertAlmostEqual(ram.motion.displacement(0), RAM_LIFT)
        self.assertGreater(ram_gap(RAM_LIFT), 0.28)
        self.assertGreater(ram_gap(0), 0.08)
        self.assertLess(ram_gap(-RAM_LIFT), 0.08)

    def test_side_ram_driving_arm_meets_the_wrist(self):
        assembly = side_ram()
        crank = _joint(assembly, "cam").child
        arm = _joint(crank, "throw")
        self.assertEqual(crank.name, "Drive arm")
        self.assertEqual(arm.child.name, "Driving arm")
        self.assertIsInstance(arm.motion, StillSwing)
        self.assertAlmostEqual(ram_rod_length(), RAM_ROD)
        wrist, pin = ram_wrist_world(), ram_pin_world()
        self.assertLess(pin[0], wrist[0])
        self.assertGreater(wrist[0] - pin[0], 0.12)

    def test_raised_heads_leave_daylight_above_the_work(self):
        self.assertGreater(stamp_gap(), 0.30)
        self.assertGreater(housed_gap(), 0.24)
        self.assertGreater(stamp_gap(0), 0.08)
        self.assertGreater(housed_gap(0), 0.06)
        self.assertLess(stamp_gap(-STAMP_LIFT), 0.08)
        self.assertLess(housed_gap(-HOUSE_LIFT), 0.08)

    def test_guided_springs_stay_in_range_through_the_stroke(self):
        cases = (
            (STAMP_SPRING, stamp_spring_length, STAMP_LIFT),
            (RAM_SPRING, ram_spring_length, RAM_LIFT),
            (HOUSE_SPRING, housed_spring_length, HOUSE_LIFT),
        )
        for spring, length_at, lift in cases:
            for pose in (-lift, 0, lift):
                length = length_at(pose)
                self.assertGreaterEqual(length, spring.compressed)
                self.assertLessEqual(length, spring.relaxed)
            self.assertLess(length_at(lift), length_at(-lift))


class HelveMalletTests(unittest.TestCase):
    def test_head_swings_on_a_hinge_not_a_slide(self):
        assembly = mallet()
        helve = _joint(assembly, "hinge")
        self.assertEqual(assembly.sockets["hinge"].kind, "shaft")
        self.assertEqual(assembly.sockets["hinge"].axis, (0, -1, 0))
        self.assertNotIn("guide", assembly.sockets)
        self.assertIsInstance(helve.motion, StillSwing)
        self.assertAlmostEqual(helve.motion.angle(0), MALLET_SWING)
        self.assertEqual(helve.child.sockets["hinge"].kind, "shaft")
        self.assertNotIn("axis", helve.child.sockets)

    def test_raised_head_travels_in_an_arc(self):
        raised = mallet_gap(MALLET_SWING)
        strike = mallet_gap(0.06)
        self.assertGreater(raised, 0.28)
        self.assertLess(strike, 0.10)
        from .hammer import hinge_point, MALLET_HEAD_DROP, MALLET_HELVE
        high = hinge_point((MALLET_HELVE, 0.0, -MALLET_HEAD_DROP), MALLET_SWING)
        low = hinge_point((MALLET_HELVE, 0.0, -MALLET_HEAD_DROP), 0.06)
        self.assertGreater(high[2], low[2])
        self.assertNotAlmostEqual(high[0], low[0])

    def test_mallet_spring_loads_the_swing(self):
        for seat, crown, spring in (
            (None, None, MALLET_SPRINGS[0]),
            (MALLET_SEAT_R, MALLET_CROWN_R, MALLET_SPRINGS[1]),
        ):
            kwargs = {} if seat is None else {"seat": seat, "crown": crown}
            raised = mallet_spring_length(MALLET_SWING, **kwargs)
            strike = mallet_spring_length(0.06, **kwargs)
            self.assertGreaterEqual(raised, spring.compressed)
            self.assertLessEqual(strike, spring.relaxed)
            self.assertLess(raised, strike)
        self.assertEqual(len(MALLET_SPRINGS), 2)

    def test_snail_cam_has_a_radial_break(self):
        outline = snail_outline(0.13, 0.36)
        radii = [math.hypot(x, y) for x, y in outline]
        self.assertAlmostEqual(radii[0], 0.13, places=5)
        self.assertGreater(max(radii), 0.34)
        self.assertGreater(radii[-1], radii[0] + 0.15)
        assembly = mallet()
        cam = _joint(assembly, "cam")
        self.assertEqual(cam.child.name, "Mallet cam")

    def test_still_cams_hold_a_fixed_turn(self):
        for assembly in STUDIES.values():
            cam = _joint(assembly, "cam")
            self.assertIsInstance(cam.motion, StillTurn)
            self.assertAlmostEqual(cam.motion.angle(0), cam.motion.angle(1))
            self.assertEqual(cam.child.sockets["hub"].kind, "shaft")


class SpringSeatTests(unittest.TestCase):
    def test_each_study_binds_two_spring_seats(self):
        expected = {
            "hammer-stamp": [(("guide", "pan"), ("crown",))],
            "hammer-ram": [(("guide", "pan"), ("crown",))],
            "hammer-housed": [(("guide", "pan"), ("crown",))],
            "hammer-mallet": [
                (("hinge", "seat_l"), ("crown_l",)),
                (("hinge", "seat_r"), ("crown_r",)),
            ],
        }
        for name, pairs in expected.items():
            owner = STUDIES[name]
            self.assertEqual(len(owner.springs), len(pairs))
            for spring, paths in zip(owner.springs, pairs):
                self.assertEqual((spring.lower, spring.upper), paths)
                for path in paths:
                    part = owner
                    for socket in path[:-1]:
                        part = _joint(part, socket).child
                    self.assertEqual(part.sockets[path[-1]].kind, "spring")

    def test_coil_wire_stays_round_at_the_still_lengths(self):
        lengths = (
            (STAMP_SPRING, stamp_spring_length()),
            (RAM_SPRING, ram_spring_length()),
            (HOUSE_SPRING, housed_spring_length()),
            (MALLET_SPRINGS[0], mallet_spring_length()),
            (MALLET_SPRINGS[1], mallet_spring_length(seat=MALLET_SEAT_R, crown=MALLET_CROWN_R)),
        )
        for spring, length in lengths:
            sections = list(spring.sections(length))
            z = [point[2] for ring in sections for point in ring]
            self.assertAlmostEqual(min(z), 0)
            self.assertAlmostEqual(max(z), length)
            for ring in sections:
                center = tuple(sum(axis) / len(ring) for axis in zip(*ring))
                self.assertAlmostEqual(math.hypot(*center[:2]), spring.diameter / 2)
