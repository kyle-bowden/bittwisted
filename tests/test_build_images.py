import random
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, "tools")
import build_images  # noqa: E402


class BuildImagesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.out = self.tmp / "out"

    def make(self, w, h, name="a.jpg", noisy=False):
        img = Image.new("RGB", (w, h), (90, 120, 200))
        if noisy:
            sw, sh = w // 32, h // 32
            small = Image.frombytes(
                "RGB", (sw, sh), random.Random(1).randbytes(sw * sh * 3)
            )
            img = small.resize((w, h), Image.BICUBIC)
        p = self.tmp / name
        img.save(p)
        return p

    def names(self):
        return sorted(p.name for p in self.out.iterdir())

    def test_writes_webp_and_jpg_per_width(self):
        build_images.build(self.make(2000, 1500), self.out)
        self.assertEqual(len(self.names()), 6)
        with Image.open(self.out / "a-960.webp") as im:
            self.assertEqual(im.size, (960, 720))

    def test_never_upscales(self):
        build_images.build(self.make(700, 700), self.out)
        self.assertEqual(
            self.names(), ["a-480.jpg", "a-480.webp", "a-700.jpg", "a-700.webp"]
        )

    def test_source_width_pair_between_targets(self):
        build_images.build(self.make(720, 405), self.out)
        self.assertEqual(
            self.names(), ["a-480.jpg", "a-480.webp", "a-720.jpg", "a-720.webp"]
        )

    def test_tiny_source_one_pair(self):
        build_images.build(self.make(300, 200), self.out)
        self.assertEqual(self.names(), ["a-300.jpg", "a-300.webp"])

    def test_strips_exif_and_applies_orientation(self):
        img = Image.new("RGB", (800, 600), (10, 200, 30))
        exif = Image.Exif()
        exif[0x0112] = 6
        exif[0x010F] = "Make"
        p = self.tmp / "a.jpg"
        img.save(p, exif=exif)
        build_images.build(p, self.out)
        for f in self.out.iterdir():
            with Image.open(f) as im:
                self.assertGreater(im.height, im.width)
                self.assertEqual(len(im.getexif()), 0)
                self.assertNotIn("exif", im.info)

    def test_outputs_under_350kb(self):
        build_images.build(self.make(3456, 4608, noisy=True), self.out)
        for f in self.out.iterdir():
            self.assertLess(f.stat().st_size, 350 * 1024, f.name)

    def test_cli_skips_gif(self):
        src = self.tmp / "src"
        src.mkdir()
        Image.new("RGB", (600, 300)).save(src / "x.png")
        Image.new("P", (50, 50)).save(src / "y.gif")
        self.assertEqual(build_images.main([str(src), str(self.out)]), 0)
        self.assertTrue(all(n.startswith("x-") for n in self.names()))


if __name__ == "__main__":
    unittest.main()
