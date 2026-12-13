#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted kitchen robot hoists its first sourdough.

Pure standard library. Draws one deterministic 1024x1024 PNG to
/output/entry.png: a tiny earnest robot, white with flour from a tipped
bag, one eye squinting with pride, both arms lifting a gloriously
lopsided loaf that leans as if about to slide off its board.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H and alpha > 0:
        i = (y * W + x) * 3
        a = min(1.0, alpha)
        px[i] = int(px[i] * (1 - a) + color[0] * a)
        px[i + 1] = int(px[i + 1] * (1 - a) + color[1] * a)
        px[i + 2] = int(px[i + 2] * (1 - a) + color[2] * a)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, int(y0)), min(H, int(y1))):
        for x in range(max(0, int(x0)), min(W, int(x1))):
            blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    reach = int(max(rx, ry)) + 2
    for y in range(int(cy - reach), int(cy + reach + 1)):
        for x in range(int(cx - reach), int(cx + reach + 1)):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            d = u * u + v * v
            if d <= 1.0:
                edge = min(1.0, (1.0 - math.sqrt(d)) * min(rx, ry) * 0.9 + 0.5)
                blend(x, y, color, alpha * edge)


def rrect(x0, y0, x1, y1, r, color, alpha=1.0):
    rect(x0 + r, y0, x1 - r, y1, color, alpha)
    rect(x0, y0 + r, x1, y1 - r, color, alpha)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, color, alpha)


def poly(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(nodes[i], y, nodes[i + 1], y + 1, color, alpha)


def thick_line(x1, y1, x2, y2, width, color, alpha=1.0):
    steps = int(math.hypot(x2 - x1, y2 - y1)) + 1
    for s in range(steps + 1):
        t = s / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                width / 2, width / 2, color, alpha)


def arc(cx, cy, rx, ry, a0, a1, width, color, alpha=1.0):
    steps = 90
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a),
                width / 2, width / 2, color, alpha)


def sparkle(cx, cy, size, color, alpha=0.9):
    poly([(cx, cy - size), (cx + size * 0.22, cy - size * 0.22),
          (cx + size, cy), (cx + size * 0.22, cy + size * 0.22),
          (cx, cy + size), (cx - size * 0.22, cy + size * 0.22),
          (cx - size, cy), (cx - size * 0.22, cy - size * 0.22)], color, alpha)


# palette: warm kitchen, cream metal, terracotta, golden crust
CREAM = (246, 231, 205)
WALL_TOP = (250, 222, 178)
WALL_BOT = (238, 183, 128)
WOOD = (146, 92, 52)
WOOD_D = (112, 66, 38)
METAL = (196, 216, 222)
METAL_D = (122, 152, 164)
METAL_DD = (74, 102, 116)
FACE = (38, 54, 66)
EYE = (255, 196, 86)
APRON = (214, 96, 72)
APRON_D = (178, 72, 54)
CRUST = (196, 122, 54)
CRUST_L = (232, 168, 92)
CRUST_D = (150, 84, 36)
FLOUR = (255, 252, 244)
CHEEK = (244, 150, 128)
LEAF = (96, 148, 92)


def kitchen():
    for y in range(H):
        t = y / H
        c = tuple(int(WALL_TOP[i] * (1 - t) + WALL_BOT[i] * t) for i in range(3))
        rect(0, y, W, y + 1, c)
    # arched window with morning light, left
    rrect(66, 84, 330, 470, 120, (255, 240, 205))
    rrect(86, 104, 310, 450, 104, (255, 226, 160))
    ellipse(198, 250, 150, 190, (255, 244, 196), 0.55)
    rect(188, 110, 208, 450, (232, 196, 140))
    rect(90, 262, 306, 282, (232, 196, 140))
    poly([(120, 470), (560, 1024), (300, 1024), (40, 560)], (255, 238, 190), 0.16)
    # shelf with jars, right
    rect(690, 238, 980, 262, WOOD)
    rect(690, 262, 980, 274, WOOD_D)
    for jx, jc, jh in ((724, (222, 170, 96), 104), (812, (186, 96, 72), 82),
                       (892, (120, 160, 140), 118)):
        rrect(jx, 238 - jh, jx + 62, 238, 12, jc)
        rrect(jx - 4, 238 - jh - 18, jx + 66, 238 - jh + 4, 8, WOOD_D)
        ellipse(jx + 31, 238 - jh // 2, 18, 24, FLOUR, 0.35)
    # hanging plant
    thick_line(918, 0, 918, 92, 5, WOOD_D)
    poly([(872, 92), (964, 92), (946, 158), (890, 158)], APRON)
    for ang in (-0.9, -0.45, 0.0, 0.45, 0.9):
        ellipse(918 + 52 * math.sin(ang), 168 + 26 * abs(math.sin(ang)),
                17, 40, LEAF, 0.95, rot=ang)
    # counter
    rect(0, 806, W, H, WOOD)
    rect(0, 806, W, 836, (172, 112, 66))
    for gy in (872, 930, 984):
        rect(0, gy, W, gy + 5, WOOD_D, 0.45)
    ellipse(512, 872, 330, 42, (90, 52, 30), 0.35)


def flour_mess():
    # tipped flour bag, lower left, spilling toward the robot
    poly([(96, 812), (238, 742), (330, 812), (300, 884), (130, 884)],
         (226, 196, 150))
    poly([(238, 742), (330, 812), (268, 820), (210, 772)], (204, 170, 122))
    ellipse(292, 806, 66, 30, FLOUR)
    ellipse(360, 848, 120, 30, FLOUR, 0.95)
    ellipse(300, 878, 170, 34, FLOUR, 0.9)
    ellipse(640, 880, 210, 36, FLOUR, 0.85)
    ellipse(820, 856, 120, 28, FLOUR, 0.8)
    # dust puffs and footprints in the flour
    for fx, fy, fr in ((398, 742, 26), (640, 726, 20), (712, 782, 30),
                       (330, 680, 16), (760, 660, 15)):
        ellipse(fx, fy, fr, fr * 0.62, FLOUR, 0.5)
    for fx, fy in ((430, 902), (478, 922), (566, 918), (612, 900)):
        ellipse(fx, fy, 20, 11, (232, 214, 188), 0.9, rot=0.4)


def robot():
    cx = 512
    # stubby legs and boots standing in flour
    thick_line(cx - 62, 742, cx - 74, 830, 44, METAL_D)
    thick_line(cx + 62, 742, cx + 78, 830, 44, METAL_D)
    ellipse(cx - 82, 848, 58, 26, METAL_DD)
    ellipse(cx + 88, 848, 58, 26, METAL_DD)
    ellipse(cx - 82, 836, 52, 18, FLOUR, 0.75)
    ellipse(cx + 88, 836, 52, 18, FLOUR, 0.75)
    # round belly body
    ellipse(cx, 648, 168, 158, METAL)
    ellipse(cx - 52, 596, 96, 104, (222, 238, 242), 0.8)
    ellipse(cx + 96, 700, 74, 92, METAL_D, 0.55)
    # apron, dusted white
    poly([(cx - 118, 560), (cx + 118, 560), (cx + 140, 768),
          (cx + 70, 800), (cx - 70, 800), (cx - 140, 768)], APRON)
    poly([(cx - 118, 560), (cx + 118, 560), (cx + 126, 640),
          (cx - 126, 640)], APRON_D, 0.55)
    rrect(cx - 58, 686, cx + 58, 762, 18, APRON_D)
    ellipse(cx, 700, 40, 22, FLOUR, 0.85)          # flour handprint on pocket
    for hx in (-30, -10, 10, 30):
        ellipse(cx + hx, 672, 8, 15, FLOUR, 0.85)
    for fx, fy, fr in ((cx - 92, 612, 34), (cx + 88, 596, 26),
                       (cx - 40, 760, 40), (cx + 104, 724, 30)):
        ellipse(fx, fy, fr, fr * 0.55, FLOUR, 0.65)
    thick_line(cx - 96, 566, cx - 128, 470, 13, APRON_D)   # apron straps
    thick_line(cx + 96, 566, cx + 128, 470, 13, APRON_D)
    # arms raised high, hoisting the board
    thick_line(cx - 140, 600, cx - 244, 330, 52, METAL)
    thick_line(cx + 140, 600, cx + 244, 330, 52, METAL)
    thick_line(cx - 140, 600, cx - 244, 330, 52, FLOUR, 0.35)
    ellipse(cx - 252, 318, 40, 34, METAL_D)        # mittens under board
    ellipse(cx + 252, 318, 40, 34, METAL_D)
    ellipse(cx - 252, 306, 34, 22, FLOUR, 0.8)
    ellipse(cx + 252, 306, 34, 22, FLOUR, 0.8)
    # head: big, earnest, flour-dusted
    ellipse(cx - 172, 408, 34, 52, METAL_D)        # ear dials
    ellipse(cx + 172, 408, 34, 52, METAL_D)
    ellipse(cx - 172, 408, 16, 26, EYE)
    ellipse(cx + 172, 408, 16, 26, EYE)
    rrect(cx - 168, 252, cx + 168, 556, 118, METAL)
    ellipse(cx - 70, 330, 104, 92, (228, 242, 246), 0.85)
    ellipse(cx + 112, 470, 66, 76, METAL_D, 0.45)
    # flour cap piled on top of the head, sliding to one side
    ellipse(cx - 36, 252, 132, 52, FLOUR)
    ellipse(cx + 66, 268, 84, 40, FLOUR)
    ellipse(cx - 120, 282, 46, 34, FLOUR, 0.95)
    ellipse(cx + 138, 330, 26, 48, FLOUR, 0.8)
    # antenna peeking out sideways, tipped with dough
    thick_line(cx + 160, 300, cx + 222, 252, 10, METAL_DD)
    ellipse(cx + 228, 248, 16, 16, APRON)
    # face screen
    rrect(cx - 132, 322, cx + 132, 512, 84, FACE)
    ellipse(cx - 52, 372, 76, 44, (70, 96, 112), 0.7)
    # left eye: wide and shining up at the loaf
    ellipse(cx - 62, 404, 30, 38, EYE)
    ellipse(cx - 62, 404, 15, 20, (255, 226, 150))
    ellipse(cx - 72, 390, 8, 10, FLOUR)
    # right eye: squinting shut with pride (happy arc)
    arc(cx + 64, 414, 34, 26, math.pi * 1.08, math.pi * 1.92, 13, EYE)
    # flour smear across the face, like war paint
    ellipse(cx + 18, 352, 96, 26, FLOUR, 0.85, rot=-0.16)
    ellipse(cx - 104, 452, 30, 18, FLOUR, 0.7, rot=0.5)
    # cheeks and a huge proud grin
    ellipse(cx - 104, 462, 30, 18, CHEEK, 0.85)
    ellipse(cx + 104, 462, 30, 18, CHEEK, 0.85)
    arc(cx, 440, 52, 40, math.pi * 0.12, math.pi * 0.88, 13, FLOUR)
    ellipse(cx + 58, 486, 12, 8, FLOUR, 0.9)       # crumb on the chin


def loaf_and_board():
    cx = 512
    # board tilted: the loaf is winning
    poly([(cx - 300, 260), (cx + 306, 218), (cx + 318, 254),
          (cx - 288, 298)], WOOD)
    poly([(cx - 288, 298), (cx + 318, 254), (cx + 318, 268),
          (cx - 288, 312)], WOOD_D)
    ellipse(cx + 300, 236, 20, 13, WOOD_D)
    # lopsided sourdough: one fat cheek, one sagging shoulder, leaning right
    ellipse(cx + 36, 162, 238, 118, CRUST, rot=-0.07)
    ellipse(cx - 96, 184, 128, 92, CRUST_L, rot=-0.05)
    ellipse(cx + 168, 178, 118, 84, CRUST, rot=-0.12)
    ellipse(cx + 238, 210, 66, 52, CRUST_D, rot=-0.2)   # sagging droop
    ellipse(cx - 30, 100, 168, 66, CRUST_L, 0.9, rot=-0.06)
    ellipse(cx + 120, 124, 96, 48, (240, 188, 116), 0.8, rot=-0.1)
    # scored slashes, opening like a grin
    for sx, sy, sr in ((-128, 130, 0.5), (-28, 106, 0.42), (78, 114, 0.5),
                       (176, 144, 0.62)):
        ellipse(cx + sx, sy, 52, 15, (250, 226, 178), 0.95, rot=sr)
        ellipse(cx + sx, sy + 7, 46, 9, CRUST_D, 0.55, rot=sr)
    # flour dusting still on the crust
    for fx, fy, fr in ((-170, 162, 40), (30, 76, 52), (196, 162, 34)):
        ellipse(cx + fx, fy, fr, fr * 0.42, FLOUR, 0.55, rot=-0.1)
    # steam curls of triumph
    for sx, phase in ((-120, 0.0), (10, 1.4), (140, 2.6)):
        for s in range(46):
            t = s / 45
            x = cx + sx + 26 * math.sin(phase + t * 5.2)
            y = 84 - t * 62
            ellipse(x, y, 13 - 6 * t, 17 - 7 * t, FLOUR, 0.34 * (1 - t) + 0.08)
    sparkle(cx - 300, 120, 30, EYE)
    sparkle(cx + 316, 96, 24, EYE)
    sparkle(cx + 286, 196, 17, (255, 226, 150))


def save_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * W * 3:(y + 1) * W * 3])

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    kitchen()
    flour_mess()
    robot()
    loaf_and_board()
    save_png("/output/entry.png")


if __name__ == "__main__":
    main()
