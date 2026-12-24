"""Pure Python checks for the workshop definitions and their motion contract."""

import math
import unittest

from . import Joint, Part, Socket, Spin, Stroke
from .examples import CRANK, SLIDER, THROW, yoke


class MotionTests(unittest.TestCase):
    def test_stroke_is_peak_to_peak(self):
        stroke = Stroke(0.8)
        for phase, position in [(0, 0.4), (0.25, 0), (0.5, -0.4), (0.75, 0), (1, 0.4)]:
            self.assertAlmostEqual(stroke.displacement(phase), position)

    def test_reverse_and_offset(self):
        drive = Spin(-2, offset=0.25)
        self.assertAlmostEqual(drive.angle(0), math.pi / 2)
        self.assertAlmostEqual(drive.angle(0.125), 0)
        self.assertAlmostEqual(drive.angle(0.25), math.pi * 1.5)
        self.assertAlmostEqual(drive.angle(1), drive.angle(0))

    def test_yoke_reuses_parts_and_tracks_its_drive(self):
        drive = Spin(-3, 0.33)
        crank, slider = yoke(drive).joints
        self.assertIs(crank.child, CRANK)
        self.assertIs(slider.child, SLIDER)
        for i in range(65):
            phase = i / 64
            x = THROW * math.cos(drive.angle(phase))
            self.assertAlmostEqual(slider.motion.displacement(phase), x)

    def test_invalid_parameters(self):
        for invalid in (lambda: Spin(0), lambda: Spin(0.5), lambda: Spin(offset=math.inf),
                        lambda: Stroke(-1), lambda: Stroke(math.nan),
                        lambda: Socket("bad", axis=(0, 0, 0)),
                        lambda: Socket("bad", at=(0, math.inf, 0))):
            with self.assertRaises(ValueError):
                invalid()


class AttachmentTests(unittest.TestCase):
    def test_definition_cannot_be_rewired_by_its_caller(self):
        sockets = {"a": Socket("shaft"), "b": Socket("shaft")}
        joints = [Joint(name, CRANK, "hub") for name in sockets]
        pair = Part("Pair", None, sockets, joints)
        sockets.clear()
        joints.clear()
        self.assertEqual(len(pair.sockets), 2)
        self.assertEqual(len(pair.joints), 2)
        with self.assertRaisesRegex(ValueError, "already occupied"):
            Part("Motor", None, {"out": Socket("shaft")}, (Joint("out", pair, "a"),))

    def test_bad_connections_fail_before_rendering(self):
        sockets = {"drive": Socket("shaft")}
        valid = Joint("drive", CRANK, "hub")
        for joints, reason in [
            ((Joint("missing", CRANK, "hub"),), "unknown socket"),
            ((Joint("drive", CRANK, "missing"),), "unknown socket"),
            ((Joint("drive", SLIDER, "guide"),), "incompatible"),
            ((valid, valid), "already occupied"),
        ]:
            with self.assertRaisesRegex(ValueError, reason):
                Part("Stand", None, sockets, joints)
