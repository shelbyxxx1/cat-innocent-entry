import os
import struct
import sys
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + c[k] * a)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = bytes(c) * (min(W, x1) - max(0, x0))
        i = (y * W + max(0, x0)) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * (1 - t * t) ** 0.5
        for x in range(int(cx - dx), int(cx + dx) + 1):
            if a >= 1:
                put(x, y, c)
            else:
                blend(x, y, c, a)


def ring(cx, cy, rx, ry, thick, c, a=1.0):
    for y in range(int(cy - ry - thick), int(cy + ry + thick) + 1):
        for x in range(int(cx - rx - thick), int(cx + rx + thick) + 1):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if 0.72 < d < 1.28:
                if a >= 1:
                    put(x, y, c)
                else:
                    blend(x, y, c, a)


def poly(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                if a >= 1:
                    put(x, y, c)
                else:
                    blend(x, y, c, a)


def line(x1, y1, x2, y2, thick, c, a=1.0):
    steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
    for s in range(steps + 1):
        t = s / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, thick, thick, c, a)


def arc(cx, cy, rx, ry, a0, a1, thick, c):
    import math
    steps = 120
    for s in range(steps + 1):
        t = a0 + (a1 - a0) * s / steps
        ellipse(cx + rx * math.cos(t), cy + ry * math.sin(t), thick, thick, c)


# palette
WALL = (250, 238, 214)
WALL2 = (244, 224, 188)
FLOOR = (196, 140, 92)
FLOOR2 = (178, 122, 76)
ORANGE = (240, 140, 52)
ORANGE_D = (214, 108, 34)
CREAM = (255, 244, 222)
PINK = (248, 168, 168)
DARK = (74, 48, 36)
GOLD = (252, 200, 64)
GLASS = (168, 216, 232)
WATER = (96, 176, 224)
WATER_D = (64, 140, 200)

# room
for y in range(H):
    t = y / H
    c = tuple(int(WALL[i] * (1 - t) + WALL2[i] * t) for i in range(3))
    rect(0, y, W, y + 1, c)
rect(0, 700, W, H, FLOOR)
for i in range(6):
    rect(0, 700 + i * 56, W, 704 + i * 56, FLOOR2)
rect(0, 684, W, 702, (255, 250, 238))
# picture frame on wall, crooked
poly([(96, 120), (330, 96), (344, 300), (110, 326)], (150, 96, 58))
poly([(116, 140), (314, 120), (326, 284), (128, 306)], (214, 236, 244))
ellipse(220, 196, 52, 40, (252, 214, 110))
poly([(128, 306), (220, 220), (326, 284)], (140, 196, 140))
# rug
ellipse(500, 892, 430, 104, (206, 92, 84))
ellipse(500, 892, 372, 84, (224, 122, 108))
ellipse(500, 892, 300, 62, (236, 152, 132))

# water puddle spreading from bowl toward cat
ellipse(720, 856, 250, 52, WATER, 0.85)
ellipse(640, 880, 190, 40, WATER, 0.8)
ellipse(790, 830, 150, 34, WATER_D, 0.55)
ellipse(560, 902, 110, 26, WATER, 0.7)

# wet pawprint trail: bowl -> cat
def paw(cx, cy, s, ang):
    import math
    ca, sa = math.cos(ang), math.sin(ang)
    ellipse(cx, cy, 17 * s, 13 * s, WATER_D, 0.75)
    for dx, dy in [(-20, -14), (-7, -20), (7, -20), (20, -14)]:
        ellipse(cx + (dx * ca - dy * sa) * s, cy + (dx * sa + dy * ca) * s,
                7 * s, 9 * s, WATER_D, 0.75)

paw(726, 916, 1.05, -0.4)
paw(640, 884, 1.05, 0.4)
paw(560, 920, 1.05, -0.3)
paw(486, 888, 1.05, 0.3)

# tipped fishbowl on its side, right
ellipse(858, 742, 118, 118, GLASS, 0.45)
ring(858, 742, 118, 118, 7, (120, 190, 216))
ellipse(770, 742, 34, 84, (140, 204, 228), 0.8)
ring(770, 742, 34, 84, 6, (110, 180, 208))
ellipse(858, 800, 92, 44, WATER, 0.55)
arc(806, 676, 58, 58, 3.6, 5.2, 6, (255, 255, 255))
# gravel spilled
for gx, gy in [(742, 838), (706, 856), (768, 862), (724, 824), (688, 838)]:
    ellipse(gx, gy, 11, 8, (240, 120, 140))
    ellipse(gx + 16, gy + 8, 9, 7, (120, 200, 160))

# goldfish flopping on the floor
ellipse(668, 762, 56, 30, (250, 150, 40))
poly([(716, 762), (764, 726), (764, 798)], (240, 120, 30))
ellipse(634, 752, 9, 9, (255, 255, 255))
ellipse(632, 752, 5, 5, DARK)
arc(612, 766, 14, 10, 2.6, 3.9, 4, (200, 90, 20))
arc(668, 700, 70, 26, 3.5, 5.9, 5, WATER_D)
arc(668, 716, 48, 18, 3.5, 5.9, 4, WATER_D)
ellipse(596, 706, 8, 8, WATER)
ellipse(736, 700, 7, 7, WATER)

# ---- the cat: sitting tall, serene, halo ----
CX = 392
# tail curling around front
arc(CX + 40, 806, 196, 78, 0.15, 2.9, 30, ORANGE)
arc(CX + 40, 806, 196, 78, 0.5, 0.72, 30, ORANGE_D)
arc(CX + 40, 806, 196, 78, 1.15, 1.37, 30, ORANGE_D)
arc(CX + 40, 806, 196, 78, 1.8, 2.02, 30, ORANGE_D)
# body
ellipse(CX, 660, 168, 196, ORANGE)
ellipse(CX, 706, 104, 140, CREAM)
# haunches
ellipse(CX - 138, 792, 74, 92, ORANGE)
ellipse(CX + 138, 792, 74, 92, ORANGE)
# front legs + paws together, prim
rect(CX - 52, 700, CX - 8, 862, ORANGE)
rect(CX + 8, 700, CX + 52, 862, ORANGE)
ellipse(CX - 30, 866, 34, 20, CREAM)
ellipse(CX + 30, 866, 34, 20, CREAM)
line(CX - 30, 852, CX - 30, 872, 3, ORANGE_D)
line(CX + 30, 852, CX + 30, 872, 3, ORANGE_D)
# body stripes
for sx, sy in [(-140, 600), (-150, 660), (140, 600), (150, 660)]:
    line(CX + sx, sy, CX + sx * 0.72, sy + 16, 9, ORANGE_D)
# ears
poly([(CX - 118, 330), (CX - 96, 196), (CX - 18, 282)], ORANGE)
poly([(CX + 118, 330), (CX + 96, 196), (CX + 18, 282)], ORANGE)
poly([(CX - 96, 312), (CX - 86, 232), (CX - 40, 286)], PINK)
poly([(CX + 96, 312), (CX + 86, 232), (CX + 40, 286)], PINK)
# head
ellipse(CX, 396, 148, 128, ORANGE)
ellipse(CX, 452, 92, 66, CREAM)
# forehead stripes
for dx in (-44, 0, 44):
    line(CX + dx, 282, CX + dx, 322, 8, ORANGE_D)
# closed, serene eyes
arc(CX - 62, 392, 30, 18, 0.25, 2.9, 6, DARK)
arc(CX + 62, 392, 30, 18, 0.25, 2.9, 6, DARK)
# raised innocent brows
arc(CX - 62, 352, 28, 12, 3.4, 6.0, 5, ORANGE_D)
arc(CX + 62, 352, 28, 12, 3.4, 6.0, 5, ORANGE_D)
# nose + tiny smug mouth
poly([(CX - 13, 438), (CX + 13, 438), (CX, 454)], (232, 110, 130))
arc(CX - 16, 456, 17, 12, 0.2, 2.6, 5, DARK)
arc(CX + 16, 456, 17, 12, 0.5, 2.95, 5, DARK)
# whiskers
for dy, tilt in [(-8, -14), (4, 0), (16, 14)]:
    line(CX - 84, 442 + dy, CX - 196, 442 + dy + tilt, 4, (255, 255, 255))
    line(CX + 84, 442 + dy, CX + 196, 442 + dy + tilt, 4, (255, 255, 255))
# blush
ellipse(CX - 104, 448, 26, 14, PINK, 0.65)
ellipse(CX + 104, 448, 26, 14, PINK, 0.65)
# halo, slightly tilted, glowing
ring(CX + 6, 196, 96, 26, 9, GOLD)
ring(CX + 6, 196, 96, 26, 4, (255, 232, 150))
for sx, sy in [(CX + 168, 132), (CX + 196, 214), (CX - 176, 300)]:
    line(sx - 14, sy, sx + 14, sy, 5, GOLD)
    line(sx, sy - 14, sx, sy + 14, 5, GOLD)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
