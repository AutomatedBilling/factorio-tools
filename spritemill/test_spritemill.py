"""Regression tests for the local pipeline. No Blender, game or mod required."""

import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PIL import Image

from buildings.miners import auger_animation
import check
from vehicles.forest_crawler import crawler_export
import make
from core import preview
from core.sprites import crop_and_shift
from core.subjects import CRAWLER_ROW, MINER_ROW, STEEL, SUBJECTS


class PipelineTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_all_furnaces_compare_against_their_own_tier(self):
        with patch.object(preview, "paste_entity") as paste, patch.object(preview, "save_preview") as save:
            for key in ("ducts", "drum", "crown", "bands", "jacket", "pipes", "cairn", "arch"):
                with self.subTest(key=key):
                    tier = "stone" if key in ("cairn", "arch") else "steel"
                    preview.compare(key, make.OUTPUT, self.root)
                    self.assertEqual(paste.call_args.args[3], f"{tier}-furnace")
                    self.assertEqual(save.call_args.args[1].name, f"{key}-beside-{tier}.png")

    def test_south_drill_uses_separate_frame_sizes(self):
        stem = "burner-mining-drill"
        for shadow, height in ((False, 174), (True, 137)):
            suffix = "-shadow" if shadow else ""
            atlas = Image.new("RGBA", (348, height * 2))
            atlas.putpixel((173, height - 1), (1, 2, 3, 255))
            atlas.save(self.root / f"{stem}-S{suffix}.png")
            frame = preview.layer(self.root, stem, shadow)
            self.assertEqual(frame.size, (174, height))
            self.assertEqual(frame.getpixel((173, height - 1)), (1, 2, 3, 255))

    def test_unapproved_rows_use_only_drafts(self):
        drafts = make.PREVIEW / "drafts"
        for command, row in (("miner-sheet", MINER_ROW), ("crawler-sheet", CRAWLER_ROW)):
            with self.subTest(command=command), patch.object(preview, "sheet") as sheet:
                self.assertTrue(all(SUBJECTS[key].draft_only for key in row))
                make.make(command)
                sheet.assert_called_once_with(command, drafts, drafts)

    def test_crawler_review_keeps_game_scale_separate_from_detail(self):
        for key in CRAWLER_ROW:
            stem = SUBJECTS[key].stem
            Image.new("RGBA", (768, 768), "red").save(self.root / f"{stem}-detail.png")
        with patch.object(preview, "paste_subject") as paste:
            preview.sheet("crawler-sheet", self.root, self.root)
            self.assertEqual([c.args[-1] for c in paste.call_args_list], list(CRAWLER_ROW))
        with Image.open(self.root / "crawler-game-size.png") as small, \
                Image.open(self.root / "crawler-blockouts.png") as large:
            self.assertEqual(large.width, 4 * small.width)
            self.assertNotEqual(small.getpixel((50, 50)), (255, 0, 0))
            self.assertEqual(large.getpixel((200, 200)), (255, 0, 0))

    def test_odd_crop_round_trips_to_same_pixel(self):
        image = Image.new("RGBA", (100, 100))
        image.putpixel((37, 72), (0, 0, 0, 255))
        cropped, shift = crop_and_shift(image, threshold=8)
        self.assertEqual(preview.position((50, 50), shift, cropped), (33, 68))

    def test_crawler_turntable_keeps_pivot_and_compensates_only_body_height(self):
        for n, cols in ((16, 4), (64, 8)):
            frames = []
            for i in range(n):
                frame = Image.new("RGBA", (48, 48))
                frame.putpixel((16 + i % 16, 24), (i, 0, 0, 255))
                frames.append(frame)
            path = self.root / "head.png"
            spec = crawler_export.pack(frames, path, 17.5)
            self.assertIn("util.by_pixel(0.000, 17.750)", spec)
            with Image.open(path) as sheet:
                self.assertEqual(sheet.size, (24 * cols, 9 * cols))
                for i in range(n):
                    row, col = divmod(i, cols)
                    self.assertEqual(sheet.getpixel((col * 24 + 4 + i % 16, row * 9 + 4))[0], i)
            shadow = crawler_export.pack(frames, self.root / "shadow.png", 0)
            self.assertIn("util.by_pixel(0.000, 0.250)", shadow)

    def test_crawler_shadow_joins_a_short_gap_and_leaves_a_wide_one(self):
        near = Image.new("RGBA", (64, 20))
        far = Image.new("RGBA", (64, 20))
        for image, gap in ((near, 8), (far, 28)):
            pixels = image.load()
            for y in range(6, 14):
                for x in range(4, 12):
                    pixels[x, y] = (0, 0, 0, 255)
                for x in range(12 + gap, 20 + gap):
                    pixels[x, y] = (0, 0, 0, 255)
        joined = crawler_export.bridge_shadow(near, max_gap=18)
        left = crawler_export.bridge_shadow(far, max_gap=18)
        self.assertTrue(any(joined.getpixel((x, y))[3] for x in range(12, 20) for y in range(6, 14)))
        self.assertFalse(any(left.getpixel((x, y))[3] for x in range(12, 40) for y in range(20)))

    def test_crawler_draft_and_production_use_separate_export_path(self):
        with patch.object(crawler_export, "export") as export, patch.object(make, "publish") as publish:
            for draft in (True, False):
                make.make("crawler", draft=draft)
                export.assert_called_with(make.BLENDER, draft)
            publish.assert_not_called()

    def test_motion_uses_one_window_for_all_poses(self):
        frames = [Image.new("RGBA", (64, 64)) for _ in range(2)]
        frames[0].putpixel((10, 21), (1, 2, 3, 255))
        frames[1].putpixel((43, 40), (1, 2, 3, 255))
        bounds, shift = auger_animation.window(frames, 8)
        self.assertEqual(bounds, (6, 17, 48, 45))
        self.assertEqual(preview.position((32, 32), shift, frames[0].crop(bounds)), bounds[:2])
        frames[1].putpixel((63, 40), (0, 0, 0, 255))
        with self.assertRaisesRegex(ValueError, "clipped"):
            auger_animation.window(frames, 8)

    def test_shadow_cleanup_keeps_thin_connected_edges(self):
        shadow = Image.new("RGBA", (16, 16))
        for point in ((2, 3), (6, 6), (7, 7)):
            shadow.putpixel(point, (0, 0, 0, 240))
        auger_animation.remove_specks(shadow)
        self.assertEqual(shadow.getbbox(), (6, 6, 8, 8))
        self.assertEqual(shadow.getpixel((6, 6))[3], 240)

    def test_wrong_format_or_mode_is_not_silently_converted(self):
        path = self.root / "color.png"
        for mode, fmt in (("LA", "PNG"), ("RGBA", "TIFF")):
            with self.subTest(mode=mode, fmt=fmt):
                Image.new(mode, (64, 64)).save(path, format=fmt)
                with self.assertRaisesRegex(ValueError, "RGBA PNG"):
                    check.check_color(path)

    def test_mismatched_lua_and_walk_line_fail(self):
        stem = SUBJECTS["drum"].stem
        for suffix in (".png", "-shadow.png", "-icon.png", ".lua"):
            shutil.copy2(make.OUTPUT / (stem + suffix), self.root)
        with self.assertRaisesRegex(ValueError, "bottom"):
            check.check_bundle(self.root, stem, SUBJECTS["crate"].profile)
        path = self.root / (stem + ".lua")
        path.write_text(path.read_text().replace("scale = 0.5", "scale = 1"))
        with self.assertRaisesRegex(ValueError, "Lua"):
            check.check_bundle(self.root, stem, STEEL)

    def test_missing_pass_cannot_reuse_or_replace_existing_output(self):
        old = self.root / "iron-crate.png"
        old.write_bytes(b"keep")
        with patch.object(make, "OUTPUT", self.root), patch.object(make, "run_blender"), \
                patch.object(make, "publish") as publish:
            with self.assertRaises(FileNotFoundError):
                make.make("crate")
            publish.assert_not_called()
        self.assertEqual(old.read_bytes(), b"keep")

    def test_draft_does_not_publish_to_mod_or_output(self):
        def fake_blender(key, folder):
            for suffix in ("-raw.png", "-shadow-raw.png"):
                shutil.copy2(original / (SUBJECTS[key].stem + suffix), folder)

        original = make.OUTPUT
        mod = self.root / "mod"
        mod.mkdir()
        (mod / "info.json").write_text("{}")
        with patch.multiple(make, PREVIEW=self.root, OUTPUT=self.root / "out", MOD_ROOT=mod,
                            run_blender=fake_blender), patch.object(preview, "compare"):
            make.make("crate", draft=True)
        self.assertFalse((self.root / "out").exists())
        self.assertEqual(list(mod.iterdir()), [mod / "info.json"])
        check.check_bundle(self.root / "drafts", "iron-crate", SUBJECTS["crate"].profile)


if __name__ == "__main__":
    unittest.main()
