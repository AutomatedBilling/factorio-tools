"""Linkage checks in tile coordinates, without requiring Blender."""
from math import cos, hypot, pi, sin, tau
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch

from .slider_crank import DESIGNS, STUDIES, Design, GUIDE, RAM, ROD_Y, slider_crank


class SliderCrankTests(TestCase):
    def test_inputs(self):
        slider_crank(.47, 1.29, stroke=.94, phase=.682)
        for args in ((.70, 1.29), (.12, 1), (.4, .8), (0, 1), (.4, -1),
                     (.4, 1.2, .8), (.4, 1.2, -.81), (float("inf"), 2)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                slider_crank(*args, layout="upright")
        for options in (dict(stroke=.88), dict(form="oval"), dict(layout="tilted")):
            with self.assertRaises(ValueError):
                slider_crank(.4, 1.2, **options)
        for form in ("arm", "disc", "wheel"):
            slider_crank(.4, 1.2, -.3, layout="bed", form=form)

    def test_exact_dead_centers(self):
        for d in DESIGNS.values():
            a, b = d.dead_centers
            self.assertAlmostEqual(d.wrist(a), d.low)
            self.assertAlmostEqual(d.wrist(b), d.high)
            self.assertEqual(abs(a-b-pi) < 1e-10, d.offset == 0)
            for t in (a, b):
                self.assertAlmostEqual(sin(d.tilt(t)-t), 0)
        self.assertGreater(Design(.4, 1.3, .52, layout="bed").travel, .8)

    def test_mounted_definitions(self):
        # Seek in phase, include both endpoints and analytical extrema.
        # 0.5 degree samples supplement the swept radius and axial bounds.
        for key, d in DESIGNS.items():
            fixture = STUDIES[key]
            base = fixture.joints[0].child
            axle, track = base.joints
            throw, = axle.child.joints
            wrist = track.child.sockets["wrist"]
            self.assertEqual(wrist.axis, throw.child.sockets["small"].axis)
            self.assertEqual(wrist.at, (0, ROD_Y, 0))
            self.assertEqual(axle.child.sockets["throw"].at, (d.r, ROD_Y, 0))
            self.assertEqual(throw.child.sockets["small"].at, (d.length, 0, 0))
            phases = [i/720 for i in range(721)]
            phases.extend(t/tau - d.phase for t in d.dead_centers)
            for phase in phases:
                t = axle.motion.angle(phase)
                u = t + throw.motion.angle(phase)
                x, z = d.r*cos(t), d.r*sin(t)
                w = track.motion.displacement(phase)
                self.assertAlmostEqual(x+d.length*cos(u), w)
                self.assertAlmostEqual(z+d.length*sin(u), base.sockets["track"].at[2])
                self.assertGreaterEqual(hypot(w, d.offset), d.r + .32)
                self.assertGreater(d.guide-GUIDE/2, w+.16)
                self.assertGreater(w+d.ram, d.guide+GUIDE/2+.50)
                self.assertGreaterEqual(w, d.low-1e-10)
                self.assertLessEqual(w, d.high+1e-10)

    def test_built_eyes_and_bore(self):
        # Inspect actual primitive arguments. Overlap at both ends joins
        # shank to eyes without plugging a journal bore.
        for name, d in DESIGNS.items():
            work = Mock()
            base = STUDIES[name].joints[0].child
            crank, slide = base.joints
            with patch.dict("sys.modules", {"core.ironwork": work}):
                for part in (base, crank.child, slide.child, crank.child.joints[0].child):
                    part.build(SimpleNamespace(iron=object(), sand_cast=object(), honed=object(),
                                               wear=object(), black=object(), burnished=object(),
                                               seam_finishes=(object(), object(), ())))
            def shapes(kind, label):
                return [c.args[1:] for c in getattr(work, kind).call_args_list
                        if c.args[0] == label]
            (mid, size, *_), = shapes("box", "Square shank")
            self.assertEqual(size[1], size[2])
            eyes = shapes("ring", "Rod eye")
            pins = shapes("cylinder", "Journal")
            self.assertEqual(len(eyes), 2)
            self.assertEqual({a[0][0] for a in pins}, {0, d.r})
            for center, outer, bore, depth, *_ in eyes:
                end = abs(mid[0] - center[0]) - size[0]/2
                self.assertLess(end, outer)
                self.assertGreater(end, bore)
                for pos, radius, span, *_ in pins:
                    self.assertLess(radius, bore*.99)
                    self.assertLess(abs(pos[1]-ROD_Y)+depth/2, span/2)
            if d.layout == "inline":
                shoes = shapes("box", "Mounting shoe")
                anchors = shapes("cylinder", "Anchor")
                self.assertEqual(len(shoes), 2)
                self.assertEqual(len(anchors), 8)
                for (x, y, _), (w, h, _), *_ in shoes:
                    corners = {(ax > x, ay > y) for (ax, ay, _), r, *_ in anchors
                               if abs(ax-x)+r < w/2 and abs(ay-y)+r < h/2}
                    self.assertEqual(len(corners), 4)
                (mid, radius, depth, _, axis, *_), = shapes("cylinder", "Round ram")
                self.assertEqual(axis, (1, 0, 0))
                self.assertLess(mid[0]-depth/2, shapes("cylinder", "Wrist boss")[0][1])
                self.assertEqual(len(shapes("ring", "Bushing flange")), 2)
                for label in ("Guide sleeve", "Bushing flange"):
                    for pos, outer, bore, length, _, guide_axis, *_ in shapes("ring", label):
                        self.assertEqual(guide_axis, axis)
                        self.assertEqual(pos[1:], mid[1:])
                        self.assertAlmostEqual(bore-radius, .01)
                continue
            (mid, size, *_), = shapes("box", "Square ram")
            self.assertEqual(size[1:], (RAM, RAM))
            self.assertLess(mid[0]-size[0]/2, shapes("cylinder", "Wrist boss")[0][1])
            for axis, label in ((1, "Keeper"), (2, "Guide cheek")):
                for pos, dims, *_ in shapes("box", label):
                    gap = abs(pos[axis] - (0 if axis == 1 else d.offset)) - dims[axis]/2
                    self.assertAlmostEqual(gap - RAM/2, .01)
