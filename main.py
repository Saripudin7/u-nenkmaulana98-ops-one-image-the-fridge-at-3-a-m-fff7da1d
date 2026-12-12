#!/usr/bin/env python3
"""The Fridge at 3 A.M. -- the eggs are escaping.

One frame, one joke: while the milk carton on guard duty sleeps on
the middle shelf (clock hands at exactly 3:00), the eggs slip out of
their open carton. One lowers a spaghetti rope, one is halfway down
it clutching a tiny suitcase and staring straight at whoever just
opened the door, and one already made it to the shelf below and is
waving the others down. A slice of cake watches from the corner
with frosting on its face, pretending it saw nothing.

Pure Pillow, no network, fully deterministic: the scene is drawn at
2x and downscaled, with no randomness anywhere.
"""

import os
import shutil
import sys

try:
    from PIL import Image, ImageDraw
    HAVE_PIL = True
except ImportError:  # grader image may ship no Pillow
    HAVE_PIL = False

SIZE = 1024          # final image is SIZE x SIZE (gate cap: 1024x1024)
SS = 2               # supersample factor for smooth edges
INK = (27, 32, 48)   # near-black blue used for every outline


def _s(values):
    """Scale a coordinate tuple from scene space to supersampled space."""
    return tuple(v * SS for v in values)


class Canvas:
    """Thin wrapper so scene code works in 1024-space coordinates."""

    def __init__(self):
        self.img = Image.new("RGB", (SIZE * SS, SIZE * SS), (8, 11, 26))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def rr(self, box, radius, fill, outline=INK, width=7):
        self.d.rounded_rectangle(_s(box), radius=radius * SS, fill=fill,
                                 outline=outline, width=width * SS)

    def ell(self, box, fill, outline=INK, width=7):
        self.d.ellipse(_s(box), fill=fill, outline=outline, width=width * SS)

    def poly(self, pts, fill, outline=INK, width=7):
        flat = [c * SS for p in pts for c in p]
        self.d.polygon(flat, fill=fill)
        if outline and width:
            self.d.line(flat + flat[:2], fill=outline, width=width * SS,
                         joint="curve")

    def line(self, pts, fill, width=7):
        flat = [c * SS for p in pts for c in p]
        self.d.line(flat, fill=fill, width=width * SS, joint="curve")

    def arc(self, box, start, end, fill=INK, width=7):
        self.d.arc(_s(box), start, end, fill=fill, width=width * SS)

    def dot(self, cx, cy, r, fill=INK):
        self.ell((cx - r, cy - r, cx + r, cy + r), fill, outline=None, width=0)


def eyes_open(c, cx, cy, gap=26, r=13, look=(0, 0), scared=False):
    """Two big cartoon eyes; scared adds white sclera and tiny pupils."""
    for side in (-1, 1):
        ex = cx + side * gap
        if scared:
            c.ell((ex - r - 7, cy - r - 9, ex + r + 7, cy + r + 9),
                  (255, 255, 255), width=5)
            c.dot(ex + look[0], cy + look[1], 6)
        else:
            c.dot(ex + look[0], cy + look[1], r)
            c.dot(ex + look[0] + 4, cy + look[1] - 5, 4, (255, 255, 255))


def eyes_closed(c, cx, cy, gap=30):
    """Sleepy downward-curving closed eyes."""
    for side in (-1, 1):
        ex = cx + side * gap
        c.arc((ex - 20, cy - 14, ex + 20, cy + 16), 15, 165, width=8)


def cheeks(c, cx, cy, gap=52):
    for side in (-1, 1):
        ex = cx + side * gap
        c.ell((ex - 17, cy - 10, ex + 17, cy + 10), (255, 150, 150, 150),
              outline=None, width=0)


def zzz(c, x, y, scale=1.0, color=(170, 220, 255)):
    """A hand-drawn letter Z (no font dependency)."""
    w, h = 34 * scale, 38 * scale
    c.line([(x, y), (x + w, y), (x, y + h), (x + w, y + h)], color,
           width=max(4, int(8 * scale)))


def draw_fridge(c):
    d = c.d
    # interior: vertical night gradient
    for y in range(SIZE * SS):
        t = y / (SIZE * SS)
        col = (int(24 + 10 * t), int(42 + 8 * t), int(72 - 18 * t))
        d.line([(0, y), (SIZE * SS, y)], fill=col)
    # fridge frame
    c.rr((58, 42, 966, 982), 54, None, outline=(205, 226, 238), width=34)
    c.rr((58, 42, 966, 982), 54, None, outline=INK, width=6)
    c.rr((92, 76, 932, 948), 40, None, outline=INK, width=6)
    # bulb glow, top centre
    for r, a in ((330, 26), (240, 34), (160, 46), (95, 60)):
        c.ell((512 - r, 128 - r, 512 + r, 128 + r), (255, 226, 150, a),
              outline=None, width=0)
    # light cone down the middle
    c.poly([(452, 140), (572, 140), (800, 940), (224, 940)],
           (255, 232, 170, 30), outline=None, width=0)
    # bulb itself
    c.rr((486, 84, 538, 116), 8, (120, 140, 160), width=6)
    c.ell((472, 108, 552, 188), (255, 240, 180), width=7)
    c.dot(512, 148, 17, (255, 205, 90))
    # door-crack light spilling in from the right edge
    c.poly([(932, 76), (966, 76), (966, 948), (932, 948)],
           (255, 246, 205, 200), outline=None, width=0)
    c.poly([(932, 120), (932, 900), (700, 948), (760, 76)],
           (255, 246, 205, 42), outline=None, width=0)


def draw_clock(c):
    """Wall clock with hands at exactly 3:00."""
    cx, cy, r = 208, 222, 76
    c.ell((cx - r, cy - r, cx + r, cy + r), (245, 248, 250), width=8)
    for dx, dy in ((0, -58), (58, 0), (0, 58), (-58, 0)):
        c.dot(cx + dx, cy + dy, 7, (90, 110, 135))
    c.line([(cx, cy), (cx, cy - 52)], INK, width=10)        # minute: 12
    c.line([(cx, cy), (cx + 44, cy)], (214, 64, 64), width=12)  # hour: 3
    c.dot(cx, cy, 10, (214, 64, 64))


def draw_top_shelf(c):
    """Sleeping jam jar and bottle, minding their own business."""
    # jam jar
    c.rr((742, 238, 842, 352), 22, (196, 52, 84), width=7)
    c.rr((734, 208, 850, 246), 12, (240, 190, 70), width=7)
    eyes_closed(c, 792, 292, gap=24)
    c.arc((778, 300, 806, 324), 20, 160, width=6)
    zzz(c, 852, 196, 0.8)
    # bottle
    c.rr((600, 252, 668, 352), 18, (64, 150, 110), width=7)
    c.rr((618, 196, 650, 258), 10, (64, 150, 110), width=7)
    c.rr((612, 178, 656, 204), 8, (240, 190, 70), width=6)
    eyes_closed(c, 634, 300, gap=18)
    # shelf board
    c.rr((104, 350, 920, 380), 10, (168, 205, 224), width=6)
    c.line([(104, 392), (920, 392)], (0, 0, 0, 70), width=10)


def draw_milk_guard(c):
    """Milk carton on guard duty, fast asleep, spear still in hand."""
    # spear (toothpick with an olive flag) planted beside him
    c.line([(356, 700), (356, 398)], (222, 184, 120), width=11)
    c.poly([(356, 398), (356, 452), (414, 425)], (214, 64, 64), width=6)
    c.ell((336, 448, 376, 488), (110, 170, 70), width=6)   # olive
    c.dot(356, 468, 7, (170, 60, 60))
    # carton body with folded gable top
    c.poly([(150, 470), (230, 398), (310, 470)], (245, 248, 250), width=8)
    c.rr((150, 462, 310, 700), 14, (245, 248, 250), width=8)
    c.line([(150, 470), (310, 470)], INK, width=6)
    c.rr((214, 386, 246, 412), 6, (70, 130, 200), width=6)  # cap
    # blue label band + cow spot
    c.rr((150, 596, 310, 668), 10, (70, 130, 200), width=6)
    c.ell((258, 606, 302, 648), (245, 248, 250), outline=None, width=0)
    # sleepy face
    eyes_closed(c, 230, 528, gap=34)
    c.ell((216, 552, 244, 580), (120, 70, 70), width=5)     # open snore mouth
    cheeks(c, 230, 552, gap=60)
    # guard cap, slipped sideways
    c.poly([(168, 470), (196, 424), (282, 436), (300, 470)], (44, 74, 130),
           width=7)
    c.dot(240, 448, 9, (240, 190, 70))
    # arm drooping onto the spear, other arm limp
    c.line([(306, 560), (348, 596)], INK, width=13)
    c.dot(352, 600, 13, (245, 248, 250))
    c.line([(154, 566), (118, 632)], INK, width=13)
    c.dot(116, 638, 13, (245, 248, 250))
    # feet
    c.ell((168, 692, 224, 716), (44, 74, 130), width=6)
    c.ell((240, 692, 296, 716), (44, 74, 130), width=6)
    # snores drifting up
    zzz(c, 322, 330, 0.85)
    zzz(c, 372, 272, 1.15)
    zzz(c, 436, 196, 1.5)


def egg(c, cx, cy, w=150, h=185, fill=(255, 243, 214)):
    c.ell((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2), fill, width=8)


def draw_egg_carton(c):
    """Open carton on the middle shelf; three eggs still in it."""
    # lid flipped open behind, leaning back
    c.poly([(428, 612), (452, 428), (856, 428), (876, 612)],
           (88, 178, 178), width=8)
    c.poly([(462, 592), (482, 458), (824, 458), (842, 592)],
           (64, 148, 150), width=6)
    for cx in (548, 652, 756):  # lid cups
        c.ell((cx - 42, 478, cx + 42, 540), (88, 178, 178), width=5)
    # two eggs still inside, one shushing, one looking out
    egg(c, 545, 575)
    eyes_open(c, 545, 560, look=(6, 2))
    c.line([(545, 596), (545, 624)], INK, width=8)          # finger to lips
    c.dot(545, 592, 10, (255, 243, 214))
    c.arc((528, 584, 562, 606), 20, 160, width=6)
    cheeks(c, 545, 592, gap=46)
    egg(c, 672, 568)
    eyes_open(c, 672, 552, look=(10, 4))
    c.arc((652, 576, 692, 604), 200, 340, width=7)          # worried mouth
    cheeks(c, 672, 584, gap=46)
    # carton base with cup bumps
    c.poly([(420, 618), (884, 618), (856, 712), (448, 712)],
           (108, 196, 196), width=8)
    for cx in (505, 610, 715, 815):
        c.arc((cx - 46, 622, cx + 46, 690), 0, 180, width=6)
    c.line([(420, 618), (884, 618)], INK, width=7)


def draw_escape(c):
    """Leader egg on the carton rim feeding out the spaghetti rope,
    one egg halfway down it, one already landed below."""
    # spaghetti rope: two wavy strands from rim to lower shelf
    rope = [(838, 636), (858, 700), (842, 766), (852, 830), (836, 902)]
    c.line(rope, (244, 205, 120), width=13)
    c.line([(x - 13, y) for x, y in rope], (214, 170, 88), width=6)
    # landed egg on the lower shelf, waving them down, scarf on
    egg(c, 545, 848, w=140, h=172)
    c.poly([(490, 886), (600, 886), (592, 918), (498, 918)],
           (214, 64, 64), width=6)
    c.poly([(584, 912), (620, 906), (614, 946), (580, 942)],
           (214, 64, 64), width=6)
    eyes_open(c, 545, 842, look=(8, -8))
    c.arc((523, 852, 567, 890), 15, 165, width=8)           # big grin
    cheeks(c, 545, 866, gap=48)
    c.line([(483, 838), (427, 782)], INK, width=13)         # waving arm up
    c.dot(423, 776, 14, (255, 243, 214))
    c.line([(605, 852), (645, 886)], INK, width=13)
    c.dot(649, 890, 13, (255, 243, 214))
    c.ell((491, 922, 541, 944), (70, 130, 200), width=6)    # shoes
    c.ell((551, 922, 601, 944), (70, 130, 200), width=6)
    # climbing egg, frozen mid-rope, staring at the viewer
    egg(c, 778, 768, w=138, h=170)
    eyes_open(c, 778, 744, gap=27, r=15, look=(0, 0), scared=True)
    c.ell((764, 782, 792, 812), (120, 70, 70), width=5)     # 'o' mouth
    cheeks(c, 778, 786, gap=50)
    c.line([(828, 724), (852, 690)], INK, width=13)         # gripping rope
    c.dot(854, 686, 14, (255, 243, 214))
    c.line([(726, 786), (700, 826)], INK, width=13)         # clutching case
    c.dot(696, 830, 13, (255, 243, 214))
    # tiny suitcase dangling from his hand, clear of the landed egg
    c.rr((640, 826, 728, 902), 12, (160, 96, 56), width=7)
    c.line([(640, 864), (728, 864)], INK, width=6)
    c.arc((666, 800, 702, 836), 180, 360, width=8)
    c.rr((672, 854, 696, 876), 4, (240, 190, 70), width=5)
    c.line([(742, 848), (806, 848)], INK, width=12)         # legs wrapped
    c.ell((800, 836, 848, 860), (214, 64, 64), width=6)
    # leader egg perched on the carton rim, bandana, holding the rope
    egg(c, 812, 540, w=146, h=180)
    c.poly([(742, 496), (882, 496), (874, 448), (750, 448)],
           (214, 64, 64), width=7)                          # bandana
    c.poly([(874, 462), (918, 492), (880, 512)], (214, 64, 64), width=6)
    c.dot(812, 472, 10, (255, 255, 255))
    eyes_open(c, 812, 532, look=(7, 6))
    c.line([(772, 500), (800, 512)], INK, width=9)          # determined brows
    c.line([(852, 500), (824, 512)], INK, width=9)
    c.arc((790, 556, 834, 584), 200, 340, width=7)          # gritted mouth
    cheeks(c, 812, 562, gap=50)
    c.line([(868, 576), (846, 630)], INK, width=13)         # feeding rope out
    c.dot(844, 636, 14, (255, 243, 214))
    c.line([(756, 580), (712, 622)], INK, width=13)
    c.dot(708, 626, 13, (255, 243, 214))


def draw_cake(c):
    """Little layered cake in the corner, frosting on its face,
    pretending it saw nothing."""
    c.ell((150, 896, 440, 940), (200, 216, 228), width=6)   # plate
    c.rr((192, 812, 398, 906), 18, (255, 196, 214), width=8)
    c.line([(192, 862), (398, 862)], (244, 140, 175), width=14)
    c.rr((184, 782, 406, 836), 24, (255, 250, 252), width=8)  # frosting cap
    c.ell((269, 734, 321, 786), (214, 40, 70), width=6)     # cherry
    c.line([(295, 738), (320, 712)], (90, 140, 70), width=7)
    c.dot(285, 752, 7, (255, 255, 255))
    # guilty sideways glance + frosting smear on cheek
    eyes_open(c, 282, 872, gap=25, r=11, look=(9, -3))
    c.line([(282, 898), (312, 898)], INK, width=7)          # flat mouth
    c.ell((318, 874, 354, 900), (255, 250, 252), outline=None, width=0)
    cheeks(c, 282, 894, gap=46)


def draw_shelves(c):
    c.rr((104, 700, 920, 732), 10, (168, 205, 224), width=6)
    c.line([(104, 744), (920, 744)], (0, 0, 0, 70), width=10)
    c.rr((104, 930, 920, 948), 8, (140, 182, 204), width=6)


def render():
    c = Canvas()
    draw_fridge(c)
    draw_clock(c)
    draw_top_shelf(c)
    draw_cake(c)
    draw_egg_carton(c)
    draw_milk_guard(c)
    draw_shelves(c)      # shelf fronts first...
    draw_escape(c)       # ...so the climbing egg crosses in front of them
    return c.img.resize((SIZE, SIZE), Image.LANCZOS)


def validate(img, path):
    """Gate check: at most 1024x1024 pixels and 1 MiB on disk."""
    if img.width > 1024 or img.height > 1024:
        raise ValueError(f"image too large: {img.size}")
    size = os.path.getsize(path)
    if size > 1024 * 1024:
        raise ValueError(f"file too large: {size} bytes")
    return size


def copy_shipped(path):
    """Stdlib fallback: ship the pre-rendered frame beside main.py."""
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    shutil.copyfile(src, path)
    if os.path.getsize(path) > 1024 * 1024:
        raise ValueError("file too large")
    print(f"wrote {path} (shipped frame)")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    if not HAVE_PIL:
        copy_shipped(path)
        return
    img = render()
    img.save(path, format="PNG", optimize=True)
    validate(img, path)
    print(f"wrote {path} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
