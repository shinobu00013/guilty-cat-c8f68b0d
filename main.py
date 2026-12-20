#!/usr/bin/env python3
"""Interrogation spotlight falls on a very innocent cat.

Draws one flat-poster PNG: a ginger tabby frozen in a lamp's light cone,
one paw raised in surrender, the other stained brown, beside a toppled
mug whose coffee puddle carries a trail of paw prints straight back to
the suspect. Pure PIL shapes, deterministic, no external assets.
"""
import math
import os

from PIL import Image, ImageDraw

S = 2            # supersample factor, downscaled at the end
W = H = 1024

INK = (43, 30, 38)
WALL = (38, 74, 84)
WALL_D = (30, 60, 70)
TABLE = (122, 79, 52)
TABLE_D = (96, 60, 40)
FUR = (232, 140, 62)
FUR_D = (196, 102, 40)
CREAM = (252, 231, 199)
PINK = (240, 128, 148)
COFFEE = (74, 42, 26)
COFFEE_L = (110, 68, 40)
MUG = (216, 64, 64)
MUG_D = (172, 44, 48)
LIGHT = (255, 226, 150)
SWEAT = (140, 210, 240)


def sc(v):
    return v * S


class Pen:
    def __init__(self, img):
        self.d = ImageDraw.Draw(img, "RGBA")

    def ell(self, box, fill, outline=INK, width=7):
        b = [sc(v) for v in box]
        self.d.ellipse(b, fill=fill, outline=outline,
                       width=sc(width) if outline else 1)

    def poly(self, pts, fill, outline=INK, width=7, joint="curve"):
        p = [(sc(x), sc(y)) for x, y in pts]
        self.d.polygon(p, fill=fill)
        if outline:
            self.d.line(p + [p[0]], fill=outline, width=sc(width),
                        joint=joint)

    def line(self, pts, fill=INK, width=7):
        p = [(sc(x), sc(y)) for x, y in pts]
        self.d.line(p, fill=fill, width=sc(width), joint="curve")
        r = sc(width) / 2
        for x, y in (p[0], p[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def arc(self, box, a0, a1, fill=INK, width=7):
        self.d.arc([sc(v) for v in box], a0, a1, fill=fill,
                   width=sc(width))

    def blob(self, cx, cy, rx, ry, wobble, seed, fill, outline=INK,
             width=6):
        pts = []
        for i in range(48):
            t = 2 * math.pi * i / 48
            w = 1 + wobble * math.sin(seed + 3 * t) \
                + 0.5 * wobble * math.sin(seed * 2 + 5 * t)
            pts.append((cx + rx * w * math.cos(t),
                        cy + ry * w * math.sin(t)))
        self.poly(pts, fill, outline, width)


def paw_print(p, cx, cy, size, angle, fill):
    """One small print: a pad plus four toes, rotated by angle."""
    ca, sa = math.cos(angle), math.sin(angle)

    def rot(x, y):
        return (cx + x * ca - y * sa, cy + x * sa + y * ca)

    pad = [rot(size * math.cos(t), size * 0.8 * math.sin(t))
           for t in [2 * math.pi * i / 24 for i in range(24)]]
    p.poly(pad, fill, outline=None)
    for dx, dy in ((-1.15, -0.95), (-0.42, -1.35), (0.42, -1.35),
                   (1.15, -0.95)):
        tx, ty = rot(dx * size, dy * size)
        p.ell([tx - size * 0.34, ty - size * 0.46,
               tx + size * 0.34, ty + size * 0.46], fill, outline=None)


def backdrop(p):
    p.d.rectangle([0, 0, sc(W), sc(H)], fill=WALL)
    for x in range(0, W, 128):                     # wall panels
        p.line([(x, 0), (x, 780)], fill=WALL_D, width=5)
    # crooked picture frame, knocked askew by recent events
    p.poly([(96, 150), (300, 118), (322, 292), (118, 324)], (240, 220, 180))
    p.poly([(126, 176), (282, 150), (298, 272), (142, 298)], (150, 196, 205),
           outline=None)
    p.ell([196, 196, 252, 252], (250, 205, 90), outline=None)   # sun
    p.poly([(142, 298), (210, 240), (258, 298)], (96, 150, 110),
           outline=None)
    # wall clock, hands at the exact minute of the crime
    p.ell([742, 108, 890, 256], CREAM)
    p.line([(816, 182), (816, 132)], width=8)
    p.line([(816, 182), (858, 206)], width=8)
    p.ell([806, 172, 826, 192], MUG, outline=None)
    # table top and its front edge
    p.d.rectangle([0, sc(772), sc(W), sc(880)], fill=TABLE)
    p.d.rectangle([0, sc(880), sc(W), sc(H)], fill=TABLE_D)
    p.line([(0, 772), (W, 772)], width=8)
    p.line([(0, 880), (W, 880)], width=6)
    for x in range(64, W, 170):
        p.line([(x, 880), (x - 30, H)], fill=(80, 50, 34), width=5)


def spotlight(p):
    # hanging interrogation lamp
    p.line([(512, 0), (512, 84)], width=8)
    p.poly([(428, 150), (596, 150), (548, 80), (476, 80)], (52, 52, 66))
    p.ell([472, 132, 552, 172], LIGHT)
    cone = [(452, 158), (572, 158), (884, 884), (140, 884)]
    p.poly(cone, LIGHT + (58,), outline=None)
    p.ell([150, 796, 884, 918], LIGHT + (70,), outline=None)


def mug_and_coffee(p):
    # spilled puddle spreading toward the table edge, with drips
    p.blob(742, 852, 236, 52, 0.13, 1.7, COFFEE)
    p.blob(700, 844, 150, 34, 0.16, 4.2, COFFEE_L, outline=None)
    p.poly([(924, 856), (950, 856), (944, 928), (930, 928)], COFFEE,
           outline=None)
    p.ell([930, 932, 946, 954], COFFEE, outline=None)
    p.blob(560, 884, 66, 20, 0.2, 2.9, COFFEE)
    # the mug itself, knocked onto its side, mouth facing the puddle
    p.arc([788, 612, 922, 746], -96, 118, fill=INK, width=34)   # handle
    p.arc([788, 612, 922, 746], -96, 118, fill=MUG, width=22)
    p.poly([(692, 676), (862, 714), (842, 826), (674, 788)], MUG)
    p.ell([636, 668, 724, 796], MUG_D)                    # open mouth
    p.ell([654, 686, 706, 778], COFFEE)                   # last dregs
    p.ell([666, 700, 694, 740], COFFEE_L, outline=None)
    # a paw print stamped on the mug's flank, in coffee
    paw_print(p, 782, 752, 17, 0.5, COFFEE)
    # steam curls rising off the spill, clear of the mug's flank
    for x, ph in ((596, 0.0), (906, 2.6)):
        pts = [(x + 15 * math.sin(ph + t / 24), 836 - t)
               for t in range(0, 104, 8)]
        p.line(pts, fill=(255, 255, 255, 190), width=8)
    # evidence trail: pale prints pressed through the dark puddle,
    # marching from the mug straight to the suspect's soaked paw
    for cx, cy, size, ang in ((700, 862, 17, -1.2), (628, 842, 16, -1.5),
                              (566, 868, 15, -1.1)):
        paw_print(p, cx, cy, size, ang, (168, 116, 72))


def cat(p):
    # tail curled tight around the haunches, tip twitching
    p.line([(238, 856), (168, 812), (176, 724), (248, 690)],
           fill=FUR, width=52)
    p.line([(238, 856), (168, 812), (176, 724), (248, 690)],
           fill=FUR_D, width=52)
    p.line([(238, 856), (176, 818), (182, 740)], fill=FUR, width=40)
    for x, y in ((140, 668), (118, 716), (128, 768)):     # twitch marks
        p.line([(x, y), (x - 26, y + 10)], width=6)
    # sitting body: wide haunches, upright chest
    p.blob(392, 712, 196, 168, 0.03, 0.6, FUR)
    p.ell([300, 556, 492, 856], FUR)
    p.ell([336, 630, 456, 838], CREAM, outline=None)      # chest bib
    for x, y, ln in ((252, 700, 54), (246, 762, 60), (532, 700, 54),
                     (538, 762, 60)):                     # flank stripes
        p.line([(x, y), (x + (ln if x < 392 else -ln), y + 16)],
               fill=FUR_D, width=13)
    # hind paws peeking out at the base
    p.ell([238, 824, 352, 880], FUR)
    p.ell([438, 824, 548, 880], FUR)
    for x in (282, 312, 482, 512):
        p.line([(x, 838), (x, 866)], width=5)
    # left foreleg raised high in surrender, clear of the head, pads out
    p.line([(330, 652), (206, 506)], fill=INK, width=66)
    p.line([(330, 652), (206, 506)], fill=FUR, width=54)
    p.ell([126, 384, 238, 508], FUR)
    p.ell([156, 438, 210, 496], PINK, outline=None)       # main pad
    for cx, cy in ((150, 420), (182, 406), (214, 420)):
        p.ell([cx - 14, cy - 18, cx + 14, cy + 18], PINK, outline=None)
    for x, y in ((104, 356), (88, 414), (96, 472)):       # tremble marks
        p.line([(x, y), (x - 24, y + 8)], width=6)
    # right foreleg planted on the table, paw soaked in coffee
    p.line([(470, 648), (486, 812)], fill=FUR, width=58)
    p.ell([428, 798, 546, 866], FUR)
    p.blob(488, 838, 52, 26, 0.18, 3.3, COFFEE, outline=None)
    for x in (462, 492, 520):
        p.line([(x, 816), (x, 846)], width=5)

    # ---- head: airplane ears, huge side-eye, wobbly guilty mouth
    p.poly([(300, 356), (188, 368), (252, 472)], FUR)     # left ear flat
    p.poly([(282, 384), (226, 388), (258, 448)], PINK, outline=None)
    p.poly([(488, 356), (600, 368), (536, 472)], FUR)     # right ear flat
    p.poly([(506, 384), (562, 388), (530, 448)], PINK, outline=None)
    p.ell([244, 300, 544, 600], FUR)
    for x in (352, 394, 436):                             # forehead stripes
        p.line([(x, 318), (x, 366)], fill=FUR_D, width=13)
    p.ell([312, 470, 476, 592], CREAM, outline=None)      # muzzle
    # eyes: whites wide, pupils slid hard away from the mug (to the left)
    for cx in (330, 458):
        p.ell([cx - 52, 398, cx + 52, 506], (255, 255, 255))
        p.ell([cx - 52, 404, cx - 6, 470], (70, 140, 90), outline=None)
        p.ell([cx - 44, 416, cx - 16, 460], INK, outline=None)
        p.ell([cx - 40, 420, cx - 28, 434], (255, 255, 255), outline=None)
    # inner brows lifted in the classic guilty arch
    p.line([(282, 384), (344, 362)], width=9)
    p.line([(506, 384), (444, 362)], width=9)
    # nose and a mouth doing its best impression of innocence
    p.poly([(378, 500), (412, 500), (395, 524)], PINK)
    p.arc([352, 512, 396, 552], 20, 160, width=7)
    p.arc([394, 512, 438, 552], 20, 160, width=7)
    p.ell([386, 540, 404, 560], INK, outline=None)        # tiny 'oops' dot
    # coffee splatter on cheek and chest: the evidence he cannot hide
    for cx, cy, r in ((486, 540, 9), (508, 566, 6), (468, 572, 5),
                      (428, 700, 8), (402, 736, 6), (448, 756, 5)):
        p.ell([cx - r, cy - r, cx + r, cy + r], COFFEE, outline=None)
    for cx in (300, 490):                                # guilty blush
        p.ell([cx - 30, 528, cx + 30, 562], PINK + (120,), outline=None)
    # drooping whiskers, three a side
    for dy, bend in ((0, 6), (26, 20), (52, 36)):
        p.line([(318, 506 + dy), (216, 500 + dy + bend)], width=5)
        p.line([(472, 506 + dy), (574, 500 + dy + bend)], width=5)
    # sweat drops flying off the suspect
    for cx, cy, r in ((212, 386, 17), (584, 372, 15), (250, 300, 13),
                      (548, 292, 12)):
        p.poly([(cx, cy - r * 1.7), (cx - r, cy + r * 0.6),
                (cx + r, cy + r * 0.6)], SWEAT)
        p.ell([cx - r, cy - r * 0.4, cx + r, cy + r * 1.4], SWEAT,
               outline=None)


def render():
    img = Image.new("RGB", (W * S, H * S), WALL)
    p = Pen(img)
    backdrop(p)
    spotlight(p)
    mug_and_coffee(p)
    cat(p)
    return img.resize((W, H), Image.LANCZOS)


def main():
    img = render()
    for target in ("/output/entry.png", "entry.png"):
        try:
            folder = os.path.dirname(target)
            if folder:
                os.makedirs(folder, exist_ok=True)
            img.save(target, "PNG")
            print(target)
            return
        except OSError:
            continue
    raise SystemExit("no writable output path")


if __name__ == "__main__":
    main()
