"""Check the pipe layout without a Blender runtime."""
from math import pi, sqrt
import unittest

from .pipes import pipe_run


class PipeTests(unittest.TestCase):
    def test_finish_preserves_layout(self):
        points = [(0, 0, 0), (0, 1, 0), (1, 1, 0)]
        reference = pipe_run("Reference", points)
        for key in ("rain-streaked-steel", "metal-b2", "sand-cast-iron"):
            run = pipe_run(key, points, finish=key)
            self.assertEqual(run.segments, reference.segments)
            self.assertEqual(run.fittings, reference.fittings)
        with self.assertRaisesRegex(ValueError, "finish"):
            pipe_run("Invalid", points, finish="missing")

    def test_relative_and_reversed(self):
        points = [(0, 0, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1)]
        forward = pipe_run("A", points)
        reverse = pipe_run("B", points[::-1])
        relative = pipe_run("C", origin=points[0], steps=[
            dict(direction=d, length=1) for d in ("+Z", "+X", "+Y")])
        self.assertEqual(forward.segments, relative.segments)
        self.assertEqual(forward.fittings, relative.fittings)
        self.assertEqual(forward.start_socket, reverse.end_socket)
        self.assertEqual(forward.end_socket, reverse.start_socket)
        self.assertAlmostEqual(forward.total_length, 3 + .14*(pi-4))

    def test_diagonal(self):
        run = pipe_run("Offset", [(0, 0, 0), (1, 0, 0), (2, 0, 1)], elbow="swept")
        self.assertAlmostEqual(run.total_length, 1+sqrt(2)+.14*(pi/4-2*(sqrt(2)-1)))

    def test_clearance(self):
        for radius in (.025, .1):
            limit = 2*(.14 + radius*.64)
            for gap in (.001, -.001):
                x = limit + gap
                points = [(0, 1, 0), (0, 0, 0), (x, 0, 0), (x, 1, 0)]
                if gap > 0:
                    self.assertEqual(len(pipe_run("U", points, radius=radius).segments), 3)
                else:
                    with self.assertRaisesRegex(ValueError, "U span 1"):
                        pipe_run("U", points, radius=radius)

    def test_bad_routes(self):
        for last in [(0, 0, 0), (1, 0, 0), (2, .3, 0), (float("inf"), 1, 0)]:
            with self.assertRaises(ValueError):
                pipe_run("Reject", [(0, 0, 0), (1, 0, 0), last])
        with self.assertRaisesRegex(ValueError, "overlap"):
            pipe_run("Short", [(0, 0, 0), (.1, 0, 0)],
                     unions=[dict(segment=0, fraction=.5)])
