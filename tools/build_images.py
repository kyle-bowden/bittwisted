"""Build responsive WebP + JPEG renditions of source images.

Usage: python3 tools/build_images.py <src_dir> <out_dir>
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps

WIDTHS = (480, 960, 1600)
MAX_BYTES = 340 * 1024  # stay under the checker's 350 KB limit
EXTENSIONS = {".jpg", ".jpeg", ".png"}


def _save(img, path, fmt, quality):
    """Save at `quality`, lowering it if the file would be too heavy."""
    while True:
        if fmt == "WEBP":
            img.save(path, "WEBP", quality=quality)
        else:
            img.save(path, "JPEG", quality=quality, progressive=True, optimize=True)
        if path.stat().st_size <= MAX_BYTES or quality <= 30:
            return
        quality -= 6


def _target_widths(src_w, widths):
    ws = [w for w in widths if w <= src_w]
    if not ws:
        return [src_w]
    if min(widths) < src_w < max(widths) and src_w not in widths:
        ws.append(src_w)
    return sorted(ws)


def build(src, out_dir, widths=WIDTHS):
    src, out_dir = Path(src), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as opened:
        img = ImageOps.exif_transpose(opened)
        if img.mode not in ("RGB", "L"):
            img = img.convert("RGB")
        img.load()
    written = []
    for w in _target_widths(img.width, widths):
        h = max(1, round(img.height * w / img.width))
        scaled = img if w == img.width else img.resize((w, h), Image.LANCZOS)
        clean = Image.new(scaled.mode, scaled.size)  # drops all metadata
        clean.paste(scaled)
        for ext, fmt, quality in ((".webp", "WEBP", 80), (".jpg", "JPEG", 82)):
            path = out_dir / ("%s-%d%s" % (src.stem, w, ext))
            _save(clean, path, fmt, quality)
            written.append(path)
    return written


def main(argv):
    if len(argv) != 2:
        print("usage: build_images.py <src_dir> <out_dir>", file=sys.stderr)
        return 2
    src_dir, out_dir = Path(argv[0]), Path(argv[1])
    for src in sorted(src_dir.iterdir()):
        if src.suffix.lower() in EXTENSIONS:
            for p in build(src, out_dir):
                print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
