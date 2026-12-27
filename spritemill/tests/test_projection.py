"""Projection regression tests. No game, saved assets or Blender needed."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from PIL import Image
import check
from core.subjects import MINER, SUBJECTS, Subject
from core.sprites import LEGACY_PROJECTIONS, downsample, resize_sprite, validate_resize


class ProjectionTests(unittest.TestCase):
    def test_building_camera_does_not_inherit_chest_angle(self):
        self.assertEqual(Subject("new-building", MINER).elevation_deg, 50)
        self.assertEqual(SUBJECTS["crate"].elevation_deg, 31)
        self.assertEqual(SUBJECTS["auger-static"].elevation_deg, 31)

    def test_uniform_rectangle_and_padding(self):
        raw = Image.new("RGBA", (640,384), "white")
        scaled = downsample(raw)
        self.assertEqual(scaled.size,(160,96))
        canvas = Image.new("RGBA",(192,272))
        canvas.paste(scaled,(16,88))
        self.assertEqual(canvas.getbbox(),(16,88,176,184))

    def test_tolerance_both_directions(self):
        for height in (99,100,101):
            validate_resize((1000,1000),(100,height))
        for height in (98,102):
            with self.assertRaisesRegex(ValueError,"aspect deviation"):
                validate_resize((1000,1000),(100,height))

    def test_legacy_is_explicit_and_size_locked(self):
        for name,(source,target) in LEGACY_PROJECTIONS.items():
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    validate_resize(source,target)
                with self.assertWarnsRegex(UserWarning,name):
                    resize_sprite(Image.new("RGBA",source),target,legacy=name)
                with self.assertRaises(ValueError):
                    validate_resize(source,(target[0]+1,target[1]),legacy=name)

    def test_bad_middle_frame_fails(self):
        for i in range(3):
            im = Image.new("RGBA",(400,420 if i==1 else 400))
            if i==1:
                with self.assertRaisesRegex(ValueError,"Nonuniform"):
                    resize_sprite(im,(100,100))
            else:
                resize_sprite(im,(100,100))

    def test_new_exporter_cannot_bypass_check(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            for name in ("make","auger_animation","helve_sizes","watermill_review"):
                (root/(name+".py")).touch()
            (root/"sprites.py").write_text("def resize_sprite(): pass")
            (root/"nested").mkdir()
            (root/"nested"/"new_export.py").write_text("frame.resize((192,272))")
            with self.assertRaisesRegex(ValueError,"new_export.py:1"):
                check.check_export_paths(root)
