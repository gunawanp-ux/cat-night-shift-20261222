"""One Image: A Cat Working the Night Shift at a Convenience Store.

Draws one square 1024x1024 picture with PIL (supersampled 2x, then
downscaled) and writes it to /output/entry.png. The joke in one glance:
Miso the orange tabby, in a tiny uniform and cap, running the whole
store alone at 3 a.m. — paw on the scanner, eyelids at half mast,
a can of tuna on the belt and a hand-written NO REFUNDS sign.
"""
import os
import random

from PIL import Image, ImageDraw, ImageFont

S = 2            # supersample factor
W = 1024 * S     # working canvas; final image is 1024x1024


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        try:
            return ImageFont.truetype(path, size * S)
        except OSError:
            pass
    try:
        return ImageFont.load_default(size=size * S)
    except TypeError:
        return ImageFont.load_default()


class Canvas:
    """Thin wrapper so every coordinate below is in final-image pixels."""

    def __init__(self):
        self.img = Image.new("RGB", (W, W), (18, 46, 54))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def _b(self, box):
        return [c * S for c in box]

    def rect(self, box, fill, outline=None, width=1):
        self.d.rectangle(self._b(box), fill=fill, outline=outline,
                         width=width * S)

    def rrect(self, box, radius, fill, outline=None, width=1):
        self.d.rounded_rectangle(self._b(box), radius=radius * S, fill=fill,
                                 outline=outline, width=width * S)

    def ell(self, box, fill, outline=None, width=1):
        self.d.ellipse(self._b(box), fill=fill, outline=outline,
                       width=width * S)

    def poly(self, pts, fill, outline=None, width=1):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=fill,
                       outline=outline, width=width * S)

    def line(self, pts, fill, width=1):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill,
                    width=max(1, width * S), joint="curve")

    def arc(self, box, start, end, fill, width=1):
        self.d.arc(self._b(box), start, end, fill=fill, width=width * S)

    def text(self, xy, s, size, fill, anchor="mm"):
        self.d.text((xy[0] * S, xy[1] * S), s, font=font(size), fill=fill,
                    anchor=anchor)


INK = (38, 32, 40)
CREAM = (255, 243, 214)
ORANGE = (243, 156, 62)
ORANGE_D = (214, 116, 38)
CREAM_FUR = (255, 226, 178)
TEAL = (20, 140, 140)
TEAL_D = (13, 96, 104)
PINK = (244, 114, 182)


def backdrop(c):
    # wall gradient, darker toward the floor
    for y in range(1024):
        t = y / 1024
        c.rect([0, y, 1024, y + 1],
               (int(16 + 14 * t), int(48 + 22 * t), int(58 + 24 * t)))
    # fluorescent tubes
    for x in (90, 430, 770):
        c.rrect([x, 26, x + 190, 44], 9, (210, 245, 240))
        c.rrect([x - 14, 44, x + 204, 92], 20, (190, 240, 230, 46))
    # night window, right
    c.rrect([716, 84, 992, 404], 14, (10, 18, 48), outline=(8, 60, 66), width=8)
    c.line([(854, 88), (854, 400)], (8, 60, 66), 6)
    rng = random.Random(3)
    for _ in range(46):
        x, y = rng.uniform(730, 980), rng.uniform(96, 392)
        r = rng.uniform(1.2, 3.0)
        c.ell([x - r, y - r, x + r, y + r], (255, 250, 200, 210))
    c.ell([892, 112, 958, 178], (250, 240, 190))          # moon
    c.ell([872, 100, 932, 166], (10, 18, 48))              # crescent bite
    # neon OPEN sign in the window
    c.rrect([748, 228, 952, 296], 16, None, outline=PINK, width=5)
    c.text((850, 263), "OPEN", 46, (255, 170, 215))
    # wall clock: 3:00 sharp
    c.ell([612, 92, 706, 186], CREAM, outline=INK, width=6)
    for ang in range(0, 360, 30):
        import math
        x1 = 659 + 36 * math.sin(math.radians(ang))
        y1 = 139 - 36 * math.cos(math.radians(ang))
        x2 = 659 + 42 * math.sin(math.radians(ang))
        y2 = 139 - 42 * math.cos(math.radians(ang))
        c.line([(x1, y1), (x2, y2)], INK, 3)
    c.line([(659, 139), (659, 106)], INK, 6)               # minute hand up
    c.line([(659, 139), (686, 139)], (200, 60, 60), 7)     # hour hand on 3
    c.ell([653, 133, 665, 145], INK)


def shelves(c):
    """Snack shelves filling the back wall, left of the window."""
    rng = random.Random(11)
    palette = [(232, 84, 84), (245, 180, 60), (90, 190, 110), (80, 150, 230),
               (240, 120, 180), (150, 110, 220), (240, 230, 120)]
    c.rrect([28, 96, 592, 470], 10, (24, 74, 82))
    for row, top in enumerate((116, 232, 348)):
        x = 48
        while x < 540:
            w = rng.choice((34, 42, 50, 58))
            h = rng.choice((64, 76, 88))
            col = rng.choice(palette)
            if rng.random() < 0.3:                          # bottle
                c.rrect([x + 6, top + 92 - h, x + w - 6, top + 92], 10, col)
                c.rect([x + w // 2 - 6, top + 84 - h, x + w // 2 + 6,
                        top + 96 - h], (240, 240, 240))
                c.rect([x + 6, top + 58, x + w - 6, top + 78], CREAM)
            else:                                           # packet / box
                c.rrect([x, top + 92 - h, x + w, top + 92], 5, col)
                c.ell([x + w / 2 - 11, top + 44, x + w / 2 + 11, top + 66],
                      CREAM)
                c.rect([x + 5, top + 74, x + w - 5, top + 84], (0, 0, 0, 60))
            x += w + 10
        c.rect([36, top + 92, 584, top + 104], (12, 52, 60))   # shelf board
        for tx in range(70, 560, 82):                          # price tags
            c.rrect([tx, top + 106, tx + 44, top + 124], 3, (250, 240, 180))
            c.text((tx + 22, top + 115), "99", 13, (120, 90, 30))


def cat(c):
    # tail curling up on the left, striped
    c.line([(252, 700), (168, 660), (140, 540), (176, 452)], ORANGE, 46)
    for p in ((158, 596), (146, 528), (162, 472)):
        c.line([(p[0] - 20, p[1] + 8), (p[0] + 20, p[1] - 8)], ORANGE_D, 13)
    c.ell([152, 420, 204, 472], CREAM_FUR)                  # tail tip
    # body in a tiny teal uniform vest
    c.ell([238, 520, 574, 790], ORANGE)
    c.poly([(286, 560), (406, 640), (526, 560), (560, 790), (252, 790)],
           TEAL)
    c.poly([(356, 596), (406, 648), (456, 596), (440, 790), (372, 790)],
           CREAM_FUR)                                       # chest fur V
    c.line([(406, 648), (406, 790)], TEAL_D, 5)
    for y in (686, 726, 766):                               # buttons
        c.ell([398, y - 7, 414, y + 7], (250, 220, 120))
    # name tag
    c.rrect([282, 596, 372, 634], 7, CREAM, outline=INK, width=3)
    c.text((327, 615), "MISO", 24, INK)
    c.ell([292, 602, 304, 614], (220, 60, 60))              # tag pin
    # ears
    c.poly([(292, 372), (272, 238), (392, 316)], ORANGE, outline=INK, width=4)
    c.poly([(520, 372), (540, 238), (420, 316)], ORANGE, outline=INK, width=4)
    c.poly([(300, 344), (292, 272), (362, 318)], (248, 170, 170))
    c.poly([(512, 344), (520, 272), (450, 318)], (248, 170, 170))
    # head
    c.ell([252, 282, 560, 590], ORANGE, outline=INK, width=4)
    # tabby stripes on the forehead and cheeks
    for x in (356, 406, 456):
        c.line([(x, 300), (x + (406 - x) // 6, 352)], ORANGE_D, 13)
    for pts in ([(268, 452), (322, 462)], [(544, 452), (490, 462)],
                [(276, 500), (326, 502)], [(536, 500), (486, 502)]):
        c.line(pts, ORANGE_D, 11)
    # muzzle
    c.ell([330, 462, 482, 576], CREAM_FUR)
    # sleepy half-lidded eyes, looking straight at the customer
    for cx in (342, 470):
        c.ell([cx - 34, 408, cx + 34, 466], (255, 255, 255))
        c.ell([cx - 17, 420, cx + 17, 466], (46, 120, 80))
        c.ell([cx - 7, 428, cx + 7, 464], INK)
        c.ell([cx + 3, 424, cx + 13, 436], (255, 255, 255))
        c.poly([(cx - 38, 402), (cx + 38, 402), (cx + 38, 438),
                (cx - 38, 444)], ORANGE)                    # heavy eyelid
        c.line([(cx - 38, 442), (cx + 38, 436)], INK, 6)    # lid line
        c.line([(cx - 40, 482), (cx + 40, 482)], (190, 110, 50), 5)  # eye bag
    # nose and flat, done-with-this mouth
    c.poly([(390, 492), (422, 492), (406, 512)], (232, 110, 140),
           outline=INK, width=3)
    c.line([(406, 512), (406, 528)], INK, 5)
    c.arc([366, 512, 406, 546], 20, 160, INK, 5)
    c.arc([406, 512, 446, 546], 20, 160, INK, 5)
    # whiskers, one drooping
    for pts in ([(322, 500), (212, 482)], [(322, 524), (216, 534)],
                [(490, 500), (600, 482)], [(490, 524), (596, 540)]):
        c.line(pts, (255, 250, 235), 4)
    # staff cap, worn slightly crooked
    c.poly([(282, 330), (316, 248), (496, 248), (530, 330)], TEAL,
           outline=INK, width=4)
    c.rrect([262, 318, 550, 352], 16, TEAL_D, outline=INK, width=4)
    c.ell([382, 262, 430, 310], CREAM)
    c.text((406, 287), "24h", 24, TEAL_D)
    # left paw resting on the counter, chin-duty done
    c.line([(300, 640), (252, 706)], ORANGE, 52)
    c.ell([206, 676, 298, 732], ORANGE, outline=INK, width=4)
    for x in (232, 254):
        c.line([(x, 700), (x, 724)], ORANGE_D, 5)


def counter_and_till(c):
    # counter front + top
    c.rect([0, 712, 1024, 1024], (14, 84, 92))
    c.rect([0, 712, 1024, 742], (250, 190, 80))
    for x in range(40, 1000, 120):
        c.rect([x, 770, x + 64, 980], (10, 66, 74))
    c.rrect([-10, 668, 1034, 716], 12, (238, 226, 200), outline=INK, width=4)
    # hand-written sign taped to the counter front
    c.poly([(330, 806), (694, 790), (700, 928), (336, 944)], CREAM,
           outline=INK, width=4)
    c.rrect([472, 778, 556, 806], 4, (250, 240, 180, 200))
    c.text((515, 848), "NO REFUNDS.", 44, INK)
    c.text((515, 900), "— MISO, NIGHT SHIFT", 27, (160, 60, 60))
    # register, right
    c.rrect([700, 512, 952, 676], 18, (52, 58, 72), outline=INK, width=5)
    c.rrect([728, 402, 924, 530], 14, (52, 58, 72), outline=INK, width=5)
    c.rrect([746, 420, 906, 512], 8, (170, 240, 190))
    c.text((826, 452), "TUNA  x1", 26, (20, 70, 40))
    c.text((826, 490), "TOTAL 3.00", 24, (20, 70, 40))
    for r in range(3):                                      # keys
        for col in range(5):
            x, y = 728 + col * 44, 540 + r * 40
            c.rrect([x, y, x + 36, y + 32], 6,
                    (250, 190, 80) if (r, col) == (2, 4) else (210, 216, 228))
    # receipt curling out of the top
    c.poly([(770, 402), (826, 402), (840, 316), (800, 292), (762, 330)],
           (255, 255, 250), outline=INK, width=3)
    for i, y in enumerate((352, 332, 314)):
        c.line([(778, y), (818 - i * 4, y - 6)], (170, 170, 170), 4)
    # scanner plate with red glow, tuna can on it
    c.rrect([548, 648, 716, 694], 10, (40, 44, 56), outline=INK, width=4)
    c.rrect([566, 656, 698, 686], 8, (120, 20, 30))
    for x in range(580, 700, 24):
        c.line([(x, 660), (x - 8, 682)], (255, 90, 90), 5)
    c.rrect([596, 584, 672, 656], 8, (90, 170, 220), outline=INK, width=4)
    c.ell([596, 572, 672, 600], (205, 215, 225), outline=INK, width=4)
    c.ell([616, 606, 652, 638], CREAM)                      # fish label
    c.poly([(652, 622), (668, 610), (668, 634)], CREAM)
    c.ell([622, 618, 630, 626], INK)
    # Miso's right paw flat on the scanner, mid-beep
    c.line([(520, 620), (596, 648)], ORANGE, 50)
    c.ell([566, 620, 652, 676], ORANGE, outline=INK, width=4)
    for x in (592, 614, 636):
        c.line([(x, 646), (x, 668)], ORANGE_D, 5)
    for r in (26, 44):                                      # beep rings
        c.arc([634 - r, 606 - r, 634 + r, 606 + r], -60, 40,
              (255, 90, 90), 5)
    # the rest of the 3 a.m. basket, left of the scanner
    c.poly([(96, 676), (112, 584), (196, 584), (212, 676)], (240, 120, 60),
           outline=INK, width=4)                            # noodle cup
    c.ell([108, 570, 200, 598], CREAM, outline=INK, width=4)
    c.text((154, 632), "RAMEN", 22, CREAM)
    c.poly([(226, 676), (226, 596), (258, 566), (290, 596), (290, 676)],
           (245, 245, 240), outline=INK, width=4)           # milk carton
    c.poly([(226, 596), (290, 596), (290, 630), (226, 630)], (80, 150, 230))
    c.text((258, 656), "MILK", 18, INK)
    c.poly([(330, 676), (372, 600), (414, 676)], (250, 250, 246),
           outline=INK, width=4)                            # onigiri
    c.rrect([352, 640, 392, 676], 4, (30, 60, 44))
    # steam curling off the ramen: somebody's dinner, not hers
    for x in (132, 162):
        c.arc([x - 14, 512, x + 14, 566], 270, 90, (255, 255, 255, 170), 6)


def main() -> None:
    c = Canvas()
    backdrop(c)
    shelves(c)
    cat(c)
    counter_and_till(c)
    img = c.img.resize((1024, 1024), Image.LANCZOS)
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
    except OSError:
        os.makedirs("output", exist_ok=True)
        path = "output/entry.png"
    img.save(path, optimize=True)
    print(path, img.size, os.path.getsize(path))


if __name__ == "__main__":
    main()
