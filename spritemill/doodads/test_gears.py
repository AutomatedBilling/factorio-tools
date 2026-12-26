import unittest
from math import dist, pi
from .gears import gear_pair


class GearTests(unittest.TestCase):
    def test_spacing_and_phase(self):
        for scale in (.04, .06):
            for n in (12, 15, 20):
                pair = gear_pair(scale*n, scale*15, n, 15, "coplanar")
                a, b = (pair.sockets[k] for k in ("input", "output"))
                self.assertAlmostEqual(dist(a.at, b.at), scale*(n+15))
                self.assertAlmostEqual(pair.joints[1].roll, pi+pi/15)

    def test_crossing(self):
        for a, b in ((12, 24), (18, 18), (24, 12), (120, 12), (12, 120)):
            pair = gear_pair(.05*a, .05*b, a, b, "bevel")
            for key, distance in (("input", .05*b), ("output", .05*a)):
                seat = pair.sockets[key]
                self.assertEqual(seat.at, tuple(distance*x for x in seat.axis))

    def test_refusals(self):
        for args in ((.9,.6,18,14,"coplanar"), (0,.6,18,12,"bevel"),
                     (.9,.6,18,0,"bevel"), (.9,.6,18,12,"unknown"),
                     (6.1,.6,122,12,"bevel"), (.9,.6,18,12.5,"coplanar")):
            with self.assertRaises(ValueError):
                gear_pair(*args)

    def test_shared_face_width(self):
        for mode in ("bevel", "coplanar"):
            pair = gear_pair(2.7, .27, 120, 12, mode, face_width=.135)
            for joint in pair.joints:
                self.assertEqual(joint.child.build.args[3], .135)
            for bad in (0, -.1, .14, float("nan")):
                with self.assertRaises(ValueError):
                    gear_pair(2.7, .27, 120, 12, mode, face_width=bad)

    def test_geared_motion(self):
        for mode in ("coplanar", "bevel"):
            for a, b in ((16,16), (24,12), (120,12), (12,120), (18,14)):
                pair = gear_pair(.04*a, .04*b, a, b, mode)
                left, right = (j.motion for j in pair.joints)
                self.assertEqual(left.turns*a, -right.turns*b)
                for drive in (left, right):
                    self.assertEqual(drive.angle(0), drive.angle(1))
