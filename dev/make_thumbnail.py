"""Builds thumbnail.png (144 x 144, shown in Factorio's mod list and on the mod portal):
four of the mod's buildings over a starfield.

Usage: python3 dev/make_thumbnail.py OUTPUT.png     (needs `pip install pillow`)
"""
import os
import random
import sys

from PIL import Image, ImageDraw

MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONS = os.path.join(MOD, "space-age", "graphics", "icons")
SIZE = 144

img = Image.new("RGBA", (SIZE, SIZE), (16, 18, 28, 255))
d = ImageDraw.Draw(img)
random.seed(7)
for _ in range(60):
    x, y, b = random.randrange(SIZE), random.randrange(SIZE), random.randint(70, 200)
    d.point((x, y), fill=(b, b, min(255, b + 30), 255))

# Icon files hold a 64 x 64 icon followed by its smaller mipmaps; only the first is used.
places = [("foundry", 4, 4), ("electromagnetic-plant", 76, 4),
          ("cryogenic-plant", 4, 76), ("biochamber", 76, 76)]
for name, x, y in places:
    icon = Image.open(os.path.join(ICONS, name + ".png")).convert("RGBA").crop((0, 0, 64, 64))
    img.alpha_composite(icon, (x, y))

img.convert("RGB").save(sys.argv[1])
