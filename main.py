#!/usr/bin/env python3
"""Wordless sight gag: the world's worst guard dog proudly helps a tiny
raccoon raid the kitchen counter. Pure-stdlib procedural cartoon, rendered
at 2x and box-downsampled to a 1024x1024 PNG at /output/entry.png."""
import math
import os
import struct
import zlib

S = 2                 # supersample factor
W = 1024 * S          # canvas edge in device pixels
cv = bytearray(W * W * 3)

INK = (74, 44, 32)        # warm dark-brown outline
CREAM = (255, 243, 219)


def _row(y, x0, x1, col):
    if y < 0 or y >= W:
        return
    x0 = max(0, x0)
    x1 = min(W, x1)
    if x1 <= x0:
        return
    i = (y * W + x0) * 3
    cv[i:i + (x1 - x0) * 3] = bytes(col) * (x1 - x0)


def rect(x, y, w, h, col):
    for yy in range(int(y * S), int((y + h) * S)):
        _row(yy, int(x * S), int((x + w) * S), col)


def ellipse(cx, cy, rx, ry, col):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) >= 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _row(yy, int(cx - dx), int(cx + dx), col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def poly(pts, col):
    p = [(x * S, y * S) for x, y in pts]
    ys = [q[1] for q in p]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(p)):
            x1, y1 = p[i]
            x2, y2 = p[(i + 1) % len(p)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _row(yy, int(xs[i]), int(xs[i + 1]), col)


def capsule(x1, y1, x2, y2, r, col):
    """Thick round-capped line, stamped as a chain of discs."""
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(2, int(dist / max(2.0, r * 0.45)))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, col)


def arc(cx, cy, rx, ry, a0, a1, r, col):
    """Elliptical arc stroke; angles in degrees, 0 = east, clockwise."""
    steps = max(8, int(abs(a1 - a0) / 4))
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        pt = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            capsule(prev[0], prev[1], pt[0], pt[1], r, col)
        prev = pt


def ell_o(cx, cy, rx, ry, col, ow=5):
    ellipse(cx, cy, rx + ow, ry + ow, INK)
    ellipse(cx, cy, rx, ry, col)


def poly_o(pts, col, ow=5):
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        capsule(x1, y1, x2, y2, ow * 0.62, INK)
    poly(pts, col)


def rrect(x, y, w, h, r, col):
    rect(x + r, y, w - 2 * r, h, col)
    rect(x, y + r, w, h - 2 * r, col)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        circle(cx, cy, r, col)


def rrect_o(x, y, w, h, r, col, ow=5):
    rrect(x - ow, y - ow, w + 2 * ow, h + 2 * ow, r + ow, INK)
    rrect(x, y, w, h, r, col)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------- kitchen
def kitchen():
    # warm wall, gentle vertical gradient
    top, bot = (255, 233, 199), (255, 205, 150)
    for y in range(0, 850):
        rect(0, y, 1024, 1, mix(top, bot, y / 850))
    # floor boards
    rect(0, 850, 1024, 174, (176, 116, 74))
    for i, y in enumerate(range(850, 1024, 44)):
        rect(0, y, 1024, 5, (146, 90, 54))
        for x in range((i * 173) % 340, 1024, 340):
            rect(x, y, 5, 44, (146, 90, 54))
    rect(0, 844, 1024, 8, (146, 90, 54))

    # night window, upper left: the intruder's way in, left wide open
    rrect_o(52, 52, 252, 292, 18, (43, 62, 110), 7)
    circle(238, 118, 34, (255, 240, 190))          # moon
    circle(222, 106, 30, (43, 62, 110))            # crescent bite
    for sx, sy, sr in ((96, 96, 5), (150, 150, 4), (104, 210, 4),
                       (196, 196, 5), (262, 238, 4), (140, 282, 4)):
        circle(sx, sy, sr, (255, 246, 205))
    rect(52, 190, 252, 10, (122, 78, 48))          # frame bars
    rect(168, 52, 10, 292, (122, 78, 48))
    poly_o([(52, 52), (118, 52), (96, 344), (52, 344)], (214, 84, 84), 5)
    poly_o([(304, 52), (248, 52), (268, 344), (304, 344)], (214, 84, 84), 5)
    # tiny paw prints trailing from the sill across the wall/floor
    for px, py in ((330, 372), (392, 420), (448, 478)):
        ellipse(px, py, 13, 10, (196, 150, 105))
        for dx, dy in ((-14, -12), (0, -16), (14, -12)):
            circle(px + dx, py + dy, 5, (196, 150, 105))

    # backsplash tiles behind the counter
    rect(452, 268, 572, 282, (187, 222, 205))
    for x in range(452, 1024, 72):
        rect(x, 268, 4, 282, (160, 200, 182))
    for y in range(268, 550, 72):
        rect(452, y, 572, 4, (160, 200, 182))

    # pendant lamp over the counter, warm pool of light
    capsule(806, 0, 806, 92, 5, INK)
    poly_o([(748, 168), (864, 168), (830, 92), (782, 92)], (232, 122, 74), 5)
    circle(806, 176, 20, (255, 226, 140))
    ellipse(806, 196, 130, 26, (255, 226, 160))

    # cabinets + counter slab (counter top surface at y = 550)
    rect(470, 592, 554, 258, (104, 158, 138))
    for x in (500, 668, 836):
        rrect_o(x, 622, 140, 196, 12, (92, 144, 124), 4)
        circle(x + 118, 720, 9, (240, 198, 110))
    rrect_o(438, 546, 586, 48, 14, (196, 132, 80), 6)
    rect(452, 552, 558, 10, (222, 162, 104))       # slab highlight

    # step ladder leaning on the counter: the raccoon's staircase,
    # held steady by the dog (drawn here, paw lands on it later)
    for lx in (512, 612):
        capsule(lx, 880, lx + 34, 560, 13, INK)
        capsule(lx, 880, lx + 34, 560, 8, (150, 98, 58))
    for i, sy in enumerate((800, 720, 640)):
        sx = 512 + (880 - sy) * 34 / 320
        capsule(sx, sy, sx + 100, sy, 11, INK)
        capsule(sx, sy, sx + 100, sy, 6, (176, 120, 70))


def cookie(cx, cy, r):
    ell_o(cx, cy, r, r * 0.92, (222, 164, 96), 4)
    for dx, dy in ((-0.4, -0.3), (0.35, -0.45), (0.05, 0.1),
                   (-0.45, 0.4), (0.45, 0.35)):
        circle(cx + dx * r, cy + dy * r, max(3, r * 0.16), (96, 54, 34))


def heart(cx, cy, s, col=(240, 106, 128)):
    circle(cx - s * 0.42, cy - s * 0.25, s * 0.52, col)
    circle(cx + s * 0.42, cy - s * 0.25, s * 0.52, col)
    poly([(cx - s * 0.88, cy - s * 0.05), (cx + s * 0.88, cy - s * 0.05),
          (cx, cy + s * 0.95)], col)


def sparkle(cx, cy, s, col=(255, 196, 64)):
    poly([(cx, cy - s), (cx + s * 0.28, cy - s * 0.28), (cx + s, cy),
          (cx + s * 0.28, cy + s * 0.28), (cx, cy + s),
          (cx - s * 0.28, cy + s * 0.28), (cx - s, cy),
          (cx - s * 0.28, cy - s * 0.28)], col)


# ------------------------------------------------------------------- dog
def dog():
    tan, dark, cream = (232, 168, 96), (150, 96, 52), CREAM
    # wagging tail curled up behind the body + motion arcs
    arc(210, 742, 92, 128, 128, 252, 27, INK)
    arc(210, 742, 92, 128, 128, 252, 19, tan)
    for rr in (138, 172):
        arc(210, 742, rr, rr + 34, 188, 244, 6, (196, 140, 92))
    # hind feet planted proudly apart
    ell_o(232, 918, 74, 34, tan, 6)
    ell_o(436, 918, 74, 34, tan, 6)
    for fx in (196, 232, 400, 436):
        capsule(fx, 902, fx, 928, 4, INK)
    # barrel body, chest puffed out
    ell_o(334, 692, 158, 212, tan, 7)
    ell_o(352, 716, 104, 162, cream, 0)
    # arm A: stretched right, paw steadying the ladder for the thief
    capsule(452, 636, 548, 664, 40, INK)
    capsule(452, 636, 548, 664, 32, tan)
    ell_o(562, 668, 42, 36, tan, 6)
    for fx in (540, 566, 590):
        capsule(fx, 644, fx - 4, 676, 4, INK)
    # arm B: raised high, offering one more cookie up to the counter
    capsule(446, 560, 566, 452, 40, INK)
    capsule(446, 560, 566, 452, 32, tan)
    ell_o(580, 442, 40, 36, tan, 6)
    cookie(606, 408, 34)
    # floppy ears
    ell_o(196, 402, 52, 118, dark, 6)
    ell_o(478, 402, 52, 118, dark, 6)
    ellipse(200, 420, 26, 82, (178, 122, 72))
    ellipse(474, 420, 26, 82, (178, 122, 72))
    # big dopey head
    ell_o(337, 392, 162, 146, tan, 7)
    ellipse(337, 300, 120, 62, (244, 190, 122))     # forehead sheen
    # guard cap, tilted at a jaunty, useless angle
    poly_o([(238, 300), (268, 206), (420, 196), (452, 286),
            (398, 262), (292, 272)], (52, 72, 128), 6)
    ell_o(392, 292, 96, 22, (38, 54, 100), 5)      # brim swung sideways
    circle(344, 232, 21, (255, 205, 84))           # shiny badge
    sparkle(344, 232, 13, (255, 240, 190))
    # muzzle, huge grin, tongue lolling with pride
    ell_o(345, 470, 104, 70, cream, 5)
    ell_o(345, 434, 42, 28, (58, 40, 36), 4)       # nose
    ellipse(330, 424, 14, 8, (150, 128, 120))
    arc(345, 452, 78, 56, 18, 162, 9, INK)         # grin
    poly_o([(316, 506), (376, 506), (368, 592), (324, 592)],
           (244, 128, 148), 5)                     # tongue
    capsule(346, 522, 346, 574, 4, (214, 96, 120))
    # eyes: wide, shining, gazing up at his partner in crime
    for ex in (272, 404):
        ell_o(ex, 368, 34, 40, (255, 255, 255), 5)
        circle(ex + 16, 348, 16, (44, 32, 28))
        circle(ex + 21, 341, 6, (255, 255, 255))
    arc(272, 316, 40, 22, 195, 330, 8, INK)        # delighted brows
    arc(404, 316, 40, 22, 210, 345, 8, INK)
    ellipse(232, 452, 30, 18, (248, 168, 140))     # blush
    ellipse(458, 452, 30, 18, (248, 168, 140))
    # red collar with a gold bone tag: on duty, technically
    arc(337, 512, 128, 62, 24, 156, 17, INK)
    arc(337, 512, 128, 62, 24, 156, 11, (214, 64, 64))
    circle(337, 586, 17, (255, 205, 84))
    circle(320, 578, 10, (255, 205, 84))
    circle(320, 594, 10, (255, 205, 84))
    circle(354, 578, 10, (255, 205, 84))
    circle(354, 594, 10, (255, 205, 84))
    heart(150, 268, 30)
    heart(528, 238, 22)
    heart(486, 168, 16, (248, 150, 166))


# --------------------------------------------------------------- raccoon
def raccoon():
    grey, dark, light = (140, 146, 158), (70, 74, 88), (226, 228, 232)
    # striped tail curling triumphantly behind, on the counter
    arc(906, 448, 66, 100, -100, 92, 34, INK)
    arc(906, 448, 66, 100, -100, 92, 26, grey)
    for a in (-66, -30, 8, 46, 80):
        t = math.radians(a)
        circle(906 + 66 * math.cos(t), 448 + 100 * math.sin(t), 14, dark)
    # loot sack, overflowing, clutched at his side
    poly_o([(884, 548), (896, 452), (976, 452), (992, 548)],
           (178, 138, 92), 6)
    arc(936, 456, 44, 20, 0, 180, 8, INK)
    cookie(912, 442, 26)
    cookie(952, 436, 28)
    cookie(934, 414, 24)
    # round little body sitting on the counter (top surface y=550)
    ell_o(782, 462, 96, 92, grey, 6)
    ell_o(782, 486, 58, 62, light, 0)
    ell_o(706, 540, 40, 20, dark, 5)               # feet kicked out
    ell_o(858, 540, 40, 20, dark, 5)
    # arm stuffing a cookie into the sack
    capsule(852, 452, 908, 486, 24, INK)
    capsule(852, 452, 908, 486, 17, grey)
    circle(914, 490, 19, dark)
    # arm raised in victory, cookie held high
    capsule(716, 440, 648, 356, 24, INK)
    capsule(716, 440, 648, 356, 17, grey)
    circle(644, 350, 19, dark)
    cookie(632, 306, 36)
    sparkle(588, 262, 20)
    sparkle(684, 240, 14)
    # ears
    poly_o([(716, 300), (724, 232), (778, 272)], grey, 6)
    poly_o([(848, 300), (840, 232), (786, 272)], grey, 6)
    poly([(730, 286), (734, 252), (762, 274)], (240, 180, 190))
    poly([(834, 286), (830, 252), (802, 274)], (240, 180, 190))
    # head with the classic bandit mask
    ell_o(782, 330, 92, 80, grey, 6)
    ellipse(782, 316, 96, 40, dark)                # mask band
    ellipse(782, 330, 96, 40, dark)
    ell_o(782, 372, 52, 36, light, 0)              # snout
    # cheeks stuffed absolutely full
    ell_o(716, 376, 38, 34, light, 4)
    ell_o(848, 376, 38, 34, light, 4)
    ell_o(782, 356, 17, 12, (44, 38, 40), 3)       # nose
    arc(782, 368, 34, 24, 24, 156, 7, INK)         # smug grin
    cookie(782, 402, 20)                           # one more, mid-bite
    # blissful eyes inside the mask, squeezed shut with joy
    arc(738, 322, 22, 16, 180, 360, 7, (255, 255, 255))
    arc(826, 322, 22, 16, 180, 360, 7, (255, 255, 255))
    ellipse(700, 356, 18, 11, (248, 168, 160))     # blush
    ellipse(864, 356, 18, 11, (248, 168, 160))


# ----------------------------------------------------------------- props
def props():
    # cookie jar tipped on its side, mouth open toward the thief,
    # cookies visible through the glass and spilling out
    poly_o([(592, 470), (688, 456), (698, 540), (600, 548)],
           (205, 235, 238), 6)
    ell_o(694, 498, 17, 44, (238, 250, 250), 5)    # open mouth rim
    cookie(636, 492, 23)
    cookie(664, 522, 21)
    cookie(622, 526, 19)
    capsule(606, 482, 600, 532, 5, (255, 255, 255))  # glass shine
    ell_o(566, 532, 34, 14, (214, 84, 84), 5)      # lid, discarded
    cookie(726, 528, 24)
    cookie(664, 540, 20)
    for cx, cy in ((700, 512), (742, 500), (620, 520)):
        circle(cx, cy, 5, (160, 104, 58))          # crumbs
    # a lone cookie balanced on the dog's cap: he has not noticed
    cookie(300, 188, 24)
    # dropped cookie at the dog's feet, saved for later
    cookie(520, 934, 28)
    cookie(96, 948, 24)


def save_png(path):
    out = bytearray()
    for y in range(1024):
        out.append(0)
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        for x in range(1024):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            for c in range(3):
                out.append((cv[i0 + c] + cv[i0 + 3 + c] +
                            cv[i1 + c] + cv[i1 + 3 + c]) // 4)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(out), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    kitchen()
    raccoon()
    dog()
    props()
    try:
        os.makedirs("/output", exist_ok=True)
        save_png("/output/entry.png")
    except OSError:
        save_png("entry.png")


if __name__ == "__main__":
    main()
