"""Draws Bobby Horizon's icon: a 32x32 pixel-art map of chunks, with the near ones lit
(seen) and far ones dimmed (cached), and a down arrow (saved), upscaled to 256x256."""
import sys
from PIL import Image, ImageDraw

N = 32
img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
d = ImageDraw.Draw(img)

# Rounded dark backdrop.
d.rounded_rectangle([0, 0, N - 1, N - 1], radius=5, fill=(28, 36, 48, 255))

# 5x5 chunk grid, 5px cells with 1px gaps, starting at (3, 3).
grass = (98, 168, 64, 255)
grass_dim = (52, 92, 46, 255)
edge = (70, 128, 48, 255)
edge_dim = (38, 66, 36, 255)
for gy in range(5):
    for gx in range(5):
        x0, y0 = 3 + gx * 5, 3 + gy * 5
        near = abs(gx - 2) <= 1 and abs(gy - 2) <= 1
        d.rectangle([x0, y0, x0 + 3, y0 + 3], fill=grass if near else grass_dim)
        d.line([x0, y0 + 3, x0 + 3, y0 + 3], fill=edge if near else edge_dim)

# The player's chunk.
d.rectangle([13, 13, 16, 16], fill=(236, 214, 120, 255))

# A save arrow in the bottom-right corner, on a cyan disc.
d.ellipse([20, 20, 30, 30], fill=(64, 196, 222, 255))
d.rectangle([24, 22, 26, 25], fill=(255, 255, 255, 255))
d.polygon([(22, 25), (28, 25), (25, 28)], fill=(255, 255, 255, 255))

out = img.resize((256, 256), Image.NEAREST)
out.save(sys.argv[1], optimize=True)
