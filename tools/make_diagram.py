"""Draws docs/images/how-it-works.svg: the server's view distance and Bobby Horizon's cached ring.

Usage: python3 tools/make_diagram.py docs/images/how-it-works.svg
"""
import sys

N = 17          # chunks per side
CELL = 22       # px per chunk
GAP = 2
SERVER = 3      # server view distance, in chunks
BOBBY = 7       # Bobby's distance, in chunks
OX, OY = 40, 40
W = OX * 2 + N * CELL + 330
H = OY * 2 + N * CELL

c = N // 2
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       'font-family="-apple-system, Segoe UI, Helvetica, Arial, sans-serif">',
       f'<rect width="{W}" height="{H}" rx="14" fill="#1c2430"/>']
for gz in range(N):
    for gx in range(N):
        d = max(abs(gx - c), abs(gz - c))
        if d == 0:
            fill = "#ecd678"
        elif d <= SERVER:
            fill = "#62a840"
        elif d <= BOBBY:
            fill = "#3f7a8c"
        else:
            fill = "#2a3340"
        x, y = OX + gx * CELL, OY + gz * CELL
        out.append(f'<rect x="{x}" y="{y}" width="{CELL - GAP}" height="{CELL - GAP}" rx="3" fill="{fill}"/>')


def ring(r, color, dash=""):
    x = OX + (c - r) * CELL - GAP
    s = (2 * r + 1) * CELL + GAP
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<rect x="{x}" y="{x - OX + OY}" width="{s}" height="{s}" rx="5" fill="none" '
               f'stroke="{color}" stroke-width="2.5"{extra}/>')


ring(SERVER, "#a8e07c")
ring(BOBBY, "#7fd3e8", "7 5")

lx = OX + N * CELL + 34
items = [
    ("#ecd678", "You"),
    ("#62a840", "Chunks the server sends (its view distance)"),
    ("#3f7a8c", "Chunks Bobby Horizon keeps and loads from"),
    (None, "its cache, up to Bobby's distance"),
    ("#2a3340", "Not kept (past Bobby's distance)"),
]
y = OY + 20
out.append(f'<text x="{lx}" y="{y}" fill="#ffffff" font-size="18" font-weight="600">How it works</text>')
y += 36
for color, label in items:
    if color:
        out.append(f'<rect x="{lx}" y="{y - 14}" width="18" height="18" rx="3" fill="{color}"/>')
        out.append(f'<text x="{lx + 28}" y="{y}" fill="#d7dee8" font-size="13">{label}</text>')
        y += 30
    else:
        out.append(f'<text x="{lx + 28}" y="{y - 12}" fill="#d7dee8" font-size="13">{label}</text>')
        y += 12
y += 16
for line in [
    "When a chunk leaves the server's view,",
    "Bobby Horizon saves it on your computer.",
    "Next time you come near, it shows the saved",
    "chunk until the server sends the real one.",
]:
    out.append(f'<text x="{lx}" y="{y}" fill="#9aa6b5" font-size="13">{line}</text>')
    y += 20
out.append("</svg>")
open(sys.argv[1], "w").write("\n".join(out) + "\n")
