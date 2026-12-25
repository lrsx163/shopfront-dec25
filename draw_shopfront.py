"""Draw BYTE & BEAN, a coffee-cup shopfront, at 600x800 (3x supersampled)."""
import math
from PIL import Image, ImageDraw, ImageFont

S = 3
W, H = 600 * S, 800 * S
img = Image.new("RGB", (W, H), (38, 166, 178))
d = ImageDraw.Draw(img, "RGBA")


def X(v):
    return v * S


def box(a, b, c, e):
    return [X(a), X(b), X(c), X(e)]


def font(size, serif=False):
    name = "DejaVuSerif-Bold.ttf" if serif else "DejaVuSans-Bold.ttf"
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{name}", int(size * S))


def text(cx, cy, s, size, fill, serif=False, spacing=0):
    f = font(size, serif)
    if spacing:
        widths = [d.textlength(ch, font=f) for ch in s]
        total = sum(widths) + spacing * S * (len(s) - 1)
        x = X(cx) - total / 2
        for ch, w in zip(s, widths):
            d.text((x, X(cy)), ch, font=f, fill=fill, anchor="lm")
            x += w + spacing * S
    else:
        d.text((X(cx), X(cy)), s, font=f, fill=fill, anchor="mm")


def rr(a, b, c, e, r, fill, outline=None, width=1):
    d.rounded_rectangle(box(a, b, c, e), radius=X(r), fill=fill,
                        outline=outline, width=int(width * S))


def ellipse(a, b, c, e, fill, outline=None, width=1):
    d.ellipse(box(a, b, c, e), fill=fill, outline=outline, width=int(width * S))


def poly(points, fill, outline=None, width=1):
    pts = [(X(x), X(y)) for x, y in points]
    d.polygon(pts, fill=fill)
    if outline:
        d.line(pts + [pts[0]], fill=outline, width=int(width * S), joint="curve")


def line(points, fill, width=3):
    d.line([(X(x), X(y)) for x, y in points], fill=fill,
           width=int(width * S), joint="curve")


def arch(cx, top, bottom, half_w, fill, outline=None, width=4):
    # arched window/door: semicircle top + rectangle body
    ellipse(cx - half_w, top, cx + half_w, top + 2 * half_w, fill)
    d.rectangle(box(cx - half_w, top + half_w, cx + half_w, bottom), fill=fill)
    if outline:
        d.arc(box(cx - half_w, top, cx + half_w, top + 2 * half_w),
              180, 360, fill=outline, width=int(width * S))
        line([(cx - half_w, top + half_w), (cx - half_w, bottom)], outline, width)
        line([(cx + half_w, top + half_w), (cx + half_w, bottom)], outline, width)
        line([(cx - half_w, bottom), (cx + half_w, bottom)], outline, width)


def bean(cx, cy, rx, ry, angle, fill=(94, 52, 32), crease=(255, 226, 178)):
    layer = Image.new("RGBA", (int(rx * 4 * S), int(ry * 4 * S)), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    w, h = layer.size
    ld.ellipse([w / 2 - rx * S, h / 2 - ry * S, w / 2 + rx * S, h / 2 + ry * S],
               fill=fill + (255,))
    pts = []
    for i in range(21):
        t = -1 + i / 10
        pts.append((w / 2 + math.sin(t * 2.2) * rx * 0.38 * S,
                    h / 2 + t * ry * 0.82 * S))
    ld.line(pts, fill=crease + (255,), width=int(3 * S))
    layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.paste(layer, (int(X(cx) - layer.width / 2), int(X(cy) - layer.height / 2)), layer)


def steam(cx, top, height, phase, colour=(255, 250, 235, 235)):
    pts = []
    for i in range(61):
        t = i / 60
        pts.append((cx + math.sin(t * 5.2 + phase) * 13 * (0.4 + t),
                    top + height * t))
    for wdt, alpha in [(13, 70), (8, 140), (4.5, 235)]:
        c = colour[:3] + (alpha,)
        d.line([(X(x), X(y)) for x, y in pts], fill=c,
               width=int(wdt * S), joint="curve")


# ---- sky: teal-to-peach gradient, sun, clouds, binary sparkles ----
top_c, bot_c = (24, 132, 154), (255, 205, 140)
for y in range(int(X(660))):
    t = y / X(660)
    d.line([(0, y), (W, y)],
           fill=tuple(int(top_c[i] + (bot_c[i] - top_c[i]) * t ** 1.4) for i in range(3)))
ellipse(468, 34, 562, 128, (255, 214, 92))
ellipse(482, 48, 548, 114, (255, 232, 140))
for cx, cy, sc in [(88, 74, 1.0), (150, 52, 0.7), (420, 108, 0.65)]:
    for dx, dy, r in [(-38, 6, 24), (0, -8, 32), (38, 6, 25), (0, 12, 30)]:
        ellipse(cx + (dx - r) * sc, cy + (dy - r * 0.62) * sc,
                cx + (dx + r) * sc, cy + (dy + r * 0.62) * sc,
                (255, 248, 232, 225))
for x, y, s in [(52, 168, "0"), (66, 196, "1"), (528, 188, "1"),
                (544, 218, "0"), (36, 252, "1"), (552, 286, "0")]:
    text(x, y, s, 20, (255, 255, 255, 150))

# ---- pavement ----
d.rectangle(box(0, 648, 600, 800), fill=(92, 82, 104))
d.rectangle(box(0, 648, 600, 672), fill=(126, 112, 132))
for i in range(7):
    x = i * 100
    line([(x, 672), (x - 42, 800)], (70, 60, 82), 3)
for y in (706, 748):
    line([(0, y), (600, y)], (70, 60, 82), 3)
ellipse(70, 650, 530, 700, (45, 38, 58, 120))  # building shadow

# ---- steam above the lid ----
steam(228, 18, 104, 0.4)
steam(300, 8, 116, 2.4)
steam(372, 18, 104, 4.2)

# ---- the cup building ----
# body: tapered takeaway cup
poly([(118, 196), (482, 196), (445, 662), (155, 662)],
     (255, 241, 214), outline=(72, 42, 34), width=5)
# soft shading stripes on the cup
for x0, x1, col in [(118, 168, (246, 218, 178)), (432, 482, (246, 218, 178))]:
    poly([(x0, 200), (x1, 200), (x1 - 30, 658), (x0 + 30, 658)], col)
# lid roof
rr(98, 150, 502, 204, 22, (16, 92, 104), outline=(10, 58, 68), width=5)
rr(150, 122, 450, 158, 18, (22, 116, 128), outline=(10, 58, 68), width=5)
rr(262, 100, 338, 128, 12, (16, 92, 104), outline=(10, 58, 68), width=4)
line([(118, 184), (482, 184)], (255, 196, 92), 6)

# ---- sign sleeve across the cup ----
rr(104, 222, 496, 348, 26, (146, 58, 44), outline=(72, 42, 34), width=5)
rr(118, 234, 482, 336, 20, None, outline=(255, 205, 120), width=3)
text(300, 272, "BYTE & BEAN", 42, (255, 244, 214), serif=True)
text(300, 316, "COFFEE FOR HUMANS + ROBOTS", 17.5, (255, 205, 120), spacing=1.2)

# ---- striped awning ----
awning_y = 372
for i in range(10):
    x0 = 128 + i * 34.4
    col = (232, 92, 70) if i % 2 == 0 else (255, 241, 214)
    poly([(x0, awning_y), (x0 + 34.4, awning_y),
          (x0 + 30, awning_y + 42), (x0 + 4, awning_y + 42)], col,
         outline=(72, 42, 34), width=2)
    ellipse(x0 + 2, awning_y + 30, x0 + 32, awning_y + 58, col,
            outline=(72, 42, 34), width=2)
line([(124, awning_y), (476, awning_y)], (72, 42, 34), 5)

# string lights under the awning
for i in range(9):
    x = 150 + i * 37.5
    y = 434 + math.sin(i / 8 * math.pi) * 8
    line([(x, 428), (x, y)], (72, 42, 34), 2)
    ellipse(x - 6, y, x + 6, y + 13, (255, 205, 92), outline=(146, 90, 30), width=1.5)

# ---- left window: robot barista holding a cup ----
arch(196, 452, 620, 46, (255, 214, 140), outline=(72, 42, 34), width=5)
arch(196, 462, 612, 37, (255, 233, 178))
# robot head
rr(168, 492, 224, 548, 16, (64, 170, 184), outline=(20, 80, 92), width=4)
line([(196, 492), (196, 474)], (20, 80, 92), 4)
ellipse(189, 462, 203, 476, (232, 92, 70), outline=(72, 42, 34), width=2)
ellipse(178, 508, 192, 524, (20, 50, 60))
ellipse(200, 508, 214, 524, (20, 50, 60))
ellipse(182, 511, 187, 516, (255, 255, 255))
ellipse(204, 511, 209, 516, (255, 255, 255))
d.arc(box(184, 524, 208, 544), 15, 165, fill=(20, 50, 60), width=int(4 * S))
ellipse(170, 526, 182, 536, (255, 150, 130, 200))
ellipse(210, 526, 222, 536, (255, 150, 130, 200))
# robot body + tray with cup
rr(176, 548, 216, 592, 10, (232, 92, 70), outline=(72, 42, 34), width=3)
ellipse(190, 558, 202, 570, (255, 205, 92))
line([(160, 596), (232, 596)], (94, 52, 32), 5)
poly([(184, 566), (208, 566), (204, 594), (188, 594)], (255, 255, 255),
     outline=(72, 42, 34), width=2.5)
rr(182, 560, 210, 568, 3, (146, 58, 44))

# ---- right window: cakes and beans ----
arch(404, 452, 620, 46, (255, 214, 140), outline=(72, 42, 34), width=5)
arch(404, 462, 612, 37, (255, 233, 178))
for shelf_y in (540, 592):
    line([(368, shelf_y), (440, shelf_y)], (94, 52, 32), 5)
# cake dome
d.arc(box(376, 492, 432, 548), 180, 360, fill=(64, 170, 184), width=int(4 * S))
ellipse(398, 484, 410, 496, (232, 92, 70))
rr(382, 520, 426, 540, 5, (255, 150, 170), outline=(146, 58, 80), width=2.5)
rr(382, 508, 426, 522, 5, (255, 241, 214), outline=(146, 58, 80), width=2.5)
ellipse(396, 498, 412, 512, (214, 48, 72))
# croissants / buns on lower shelf
for cx in (386, 404, 422):
    ellipse(cx - 13, 564, cx + 13, 590, (232, 160, 84),
            outline=(146, 90, 30), width=2.5)
    d.arc(box(cx - 8, 566, cx + 8, 588), 200, 340,
          fill=(146, 90, 30), width=int(2.5 * S))
bean(404, 610, 9, 13, 18)

# ---- centre door with the number ----
arch(300, 446, 662, 44, (16, 116, 128), outline=(10, 58, 68), width=5)
arch(300, 458, 650, 35, (22, 140, 152))
# door glass with a glowing cup
arch(300, 472, 556, 24, (255, 233, 178), outline=(10, 58, 68), width=3.5)
poly([(286, 508), (314, 508), (310, 540), (290, 540)], (255, 255, 255),
     outline=(72, 42, 34), width=2.5)
rr(284, 501, 316, 509, 3, (146, 58, 44))
bean(300, 524, 6, 8.5, 15)
# number plaque
rr(268, 566, 332, 612, 12, (255, 205, 92), outline=(72, 42, 34), width=4)
text(300, 590, "42", 36, (72, 42, 34), serif=True)
ellipse(326, 622, 338, 634, (255, 205, 92), outline=(72, 42, 34), width=2)
text(300, 640, "OPEN", 15, (255, 244, 214), spacing=2)

# cup base band
poly([(154, 646), (446, 646), (445, 662), (155, 662)], (146, 58, 44))
line([(154, 646), (446, 646)], (72, 42, 34), 3)

# ---- pavement props: menu board, planters, bean trail ----
poly([(52, 676), (122, 676), (132, 772), (42, 772)], (58, 44, 40),
     outline=(30, 22, 20), width=3)
rr(58, 684, 116, 764, 6, (255, 244, 214))
text(87, 700, "TODAY", 15, (146, 58, 44))
text(87, 722, "PIXEL", 16, (72, 42, 34))
text(87, 742, "LATTE", 16, (72, 42, 34))
bean(87, 758, 6, 8, 20)
for cx in (168, 432):
    poly([(cx - 30, 680), (cx + 30, 680), (cx + 22, 726), (cx - 22, 726)],
         (200, 96, 64), outline=(110, 52, 34), width=3)
    for dx, dy, r in [(-18, -16, 15), (0, -26, 18), (18, -16, 15), (0, -8, 16)]:
        ellipse(cx + dx - r, 680 + dy - r * 0.7, cx + dx + r, 680 + dy + r * 0.7,
                (52, 150, 92), outline=(30, 100, 58), width=2)
    for dx, dy in [(-12, -24), (10, -30), (2, -14)]:
        ellipse(cx + dx - 5, 680 + dy - 5, cx + dx + 5, 680 + dy + 5,
                (255, 120, 150))
bean(248, 716, 10, 14, 30)
bean(300, 738, 10, 14, -18)
bean(352, 716, 10, 14, 42)

img = img.resize((600, 800), Image.LANCZOS)
img.save("entry.png", optimize=True)
print("wrote entry.png", img.size)
