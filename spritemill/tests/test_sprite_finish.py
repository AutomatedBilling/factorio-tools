"""Moving sprites must not pick up stationary pixel detail during export."""
import unittest
from PIL import Image, ImageDraw

from core.sprites import finish_color


class SpriteFinishTests(unittest.TestCase):
    def test_translated_fold_has_identical_shading(self):
        def patch(x):
            image = Image.new("RGBA", (44, 28))
            ImageDraw.Draw(image).rectangle((x, 3, x+20, 23), fill=(40, 42, 46, 255))
            result = finish_color(image)
            return result.crop((x-1, 2, x+22, 25))

        first = patch(2)
        self.assertEqual(first.tobytes(), patch(15).tobytes())
        self.assertEqual(first.getpixel((0, 0))[3], 0)
        self.assertEqual(first.getpixel((10, 10)), (35, 37, 41, 255))
        self.assertEqual(first.getpixel((1, 10)), (27, 29, 33, 255))

    def test_legacy_still_grain_preserved(self):
        image = Image.new("RGBA", (32, 32), (40, 42, 46, 255))
        self.assertGreater(len(finish_color(image, screen_grain=True).crop((2, 2, 30, 30)).getcolors()), 1)
