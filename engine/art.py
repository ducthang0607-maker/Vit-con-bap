"""Drawing assets for the Vịt Con Bắp channel. Everything is drawn from code (no third-party art)."""
import math, os, random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "assets", "Baloo2.ttf")
LANCZOS = Image.LANCZOS
RES, SS = 2, 2           # sprites rendered at 2x "scale 1"; extra 2x supersampling while drawing

# ============================================================== text
@lru_cache(None)
def font(size, weight="ExtraBold"):
    f = ImageFont.truetype(FONT, size); f.set_variation_by_name(weight); return f

@lru_cache(1024)
def text_sprite(s, size, color, stroke=(255, 255, 255), sw=None, shadow=True):
    f = font(size)
    sw = sw if sw is not None else max(4, size // 14)
    l, t, r, b = f.getbbox(s, stroke_width=sw)
    img = Image.new("RGBA", (r - l + 24, b - t + 24), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((12 - l + 4, 12 - t + 6), s, font=f, fill=(0, 0, 0, 70), stroke_width=sw, stroke_fill=(0, 0, 0, 70))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(img).text((12 - l, 12 - t), s, font=f, fill=color, stroke_width=sw, stroke_fill=stroke)
    return img

RAINBOW = [(235, 64, 52), (255, 150, 0), (240, 190, 0), (60, 170, 70), (40, 140, 230), (150, 80, 200)]

@lru_cache(128)
def rainbow_sprite(s, size, offset=0):
    f = font(size); sw = max(5, size // 12)
    asc, desc = f.getmetrics(); top = int(size * 0.35)
    w = int(f.getlength(s)) + 2 * sw + 24; h = top + asc + desc + 2 * sw; base_y = top + asc
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((12 + sw + 4, base_y + 6), s, font=f, fill=(0, 0, 0, 70), anchor="ls", stroke_width=sw, stroke_fill=(0, 0, 0, 70))
    img = sh.filter(ImageFilter.GaussianBlur(4)); d = ImageDraw.Draw(img)
    d.text((12 + sw, base_y), s, font=f, fill=(255, 255, 255), anchor="ls", stroke_width=sw, stroke_fill=(255, 255, 255))
    x, i = 12 + sw, offset
    for ch in s:
        if ch != " ":
            d.text((x, base_y), ch, font=f, fill=RAINBOW[i % len(RAINBOW)], anchor="ls"); i += 1
        x += f.getlength(ch)
    return img.crop(img.getbbox())

# ============================================================== primitives
def add_outline(img, n, color):
    pad = n + 2
    big = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0)); big.alpha_composite(img, (pad, pad))
    a = big.split()[3].point(lambda v: 255 if v > 60 else 0)
    for _ in range(n): a = a.filter(ImageFilter.MaxFilter(3))
    a = a.filter(ImageFilter.GaussianBlur(1))
    base = Image.new("RGBA", big.size, color + (0,)); base.putalpha(a); base.alpha_composite(big)
    return base

def make_sprite(w, h, fn, outline=7, ocolor=(80, 50, 30)):
    k = RES * SS
    img = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0)); fn(img, k)
    img = img.resize((w * RES, h * RES), LANCZOS)
    if outline: img = add_outline(img, outline * RES, ocolor)
    img.info["native"] = True
    return img

def native(img): img.info["native"] = True; return img

def E(img, k, box, fill, width=0, outline=None):
    ImageDraw.Draw(img).ellipse([v * k for v in box], fill=fill, outline=outline, width=int(width * k))
def RR(img, k, box, r, fill, width=0, outline=None):
    ImageDraw.Draw(img).rounded_rectangle([v * k for v in box], radius=r * k, fill=fill, outline=outline, width=int(width * k))
def P(img, k, pts, fill):
    ImageDraw.Draw(img).polygon([(x * k, y * k) for x, y in pts], fill=fill)
def LN(img, k, pts, fill, w):
    ImageDraw.Draw(img).line([(x * k, y * k) for x, y in pts], fill=fill, width=int(w * k), joint="curve")
def ARC(img, k, box, a0, a1, fill, w):
    ImageDraw.Draw(img).arc([v * k for v in box], a0, a1, fill=fill, width=int(w * k))
def layer(img): return Image.new("RGBA", img.size, (0, 0, 0, 0))
def clip_to(lay, mask_img):
    a = np.minimum(np.array(lay.split()[3]), np.array(mask_img.split()[3])); lay.putalpha(Image.fromarray(a)); return lay
def soft_shade(img, k, mask_box_fn, box, color, blur=28):
    """darker shade clipped to the shape drawn by mask_box_fn"""
    m = layer(img); mask_box_fn(m)
    s = layer(img); E(s, k, box, color)
    img.alpha_composite(clip_to(s.filter(ImageFilter.GaussianBlur(blur * k)), m))
def highlight(img, k, box, alpha=110):
    L = layer(img); E(L, k, box, (255, 255, 255, alpha)); img.alpha_composite(L.filter(ImageFilter.GaussianBlur(3 * k)))
def leaf(img, k, cx, cy, length, width, angle, color=(70, 170, 60)):
    n = int(length * k * 1.2); L = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = n / 2
    d.ellipse([c - length * k / 2, c - width * k / 2, c + length * k / 2, c + width * k / 2], fill=color)
    d.line([c - length * k / 2.3, c, c + length * k / 2.3, c], fill=(40, 120, 40), width=max(2, int(1.5 * k)))
    L = L.rotate(angle, resample=Image.BICUBIC); img.alpha_composite(L, (int(cx * k - c), int(cy * k - c)))
def stem(img, k, x1, y1, x2, y2, w=10, color=(110, 70, 40)):
    LN(img, k, [(x1, y1), (x2, y2)], color, w); E(img, k, (x2 - w / 2, y2 - w / 2, x2 + w / 2, y2 + w / 2), color)

DARK = (45, 32, 32)
def eyes(img, k, cx, cy, gap, w=34, h=48):
    for x in (cx - gap, cx + gap):
        E(img, k, (x - w / 2, cy - h / 2, x + w / 2, cy + h / 2), DARK)
        E(img, k, (x - w * 0.25, cy - h * 0.36, x + w * 0.1, cy - h * 0.06), (255, 255, 255))
        E(img, k, (x + w * 0.08, cy + h * 0.12, x + w * 0.28, cy + h * 0.28), (255, 255, 255))
def smile(img, k, cx, cy, w, color=DARK, lw=6):
    ARC(img, k, (cx - w / 2, cy - w / 2.4, cx + w / 2, cy + w / 2.4), 20, 160, color, lw)
def open_smile(img, k, cx, cy, w):
    L = layer(img); E(L, k, (cx - w / 2, cy - w * 0.55, cx + w / 2, cy + w * 0.45), (150, 40, 50))
    cut = layer(img); RR(cut, k, (cx - w, cy - w, cx + w, cy - 0.02 * w), 0, (0, 0, 0, 255))
    a = np.array(L.split()[3]).astype(int) - np.array(cut.split()[3]).astype(int)
    L.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    E(L, k, (cx - w * 0.22, cy + w * 0.12, cx + w * 0.22, cy + w * 0.42), (240, 110, 120))
    img.alpha_composite(clip_to(L, L.copy()))
def cheeks(img, k, cx, cy, gap, r=22):
    for x in (cx - gap, cx + gap): E(img, k, (x - r, cy - r * 0.65, x + r, cy + r * 0.65), (255, 140, 150, 190))
def cute_face(img, k, cx, cy, s=1.0, mouth="smile"):
    eyes(img, k, cx, cy, 52 * s, 34 * s, 48 * s); cheeks(img, k, cx, cy + 45 * s, 88 * s, 22 * s)
    if mouth == "open": open_smile(img, k, cx, cy + 50 * s, 56 * s)
    else: smile(img, k, cx, cy + 34 * s, 50 * s, lw=6 * s)

# ============================================================== fruits (500x500)
def draw_apple(img, k):
    stem(img, k, 250, 150, 262, 70, 16); leaf(img, k, 320, 95, 120, 55, 25)
    body = layer(img)
    for b in [(70, 140, 270, 440), (230, 140, 430, 440), (110, 250, 390, 470)]: E(body, k, b, (225, 35, 45))
    s = layer(img); E(s, k, (220, 150, 500, 540), (170, 15, 30, 90))
    body.alpha_composite(clip_to(s.filter(ImageFilter.GaussianBlur(28 * k)), body)); img.alpha_composite(body)
    highlight(img, k, (120, 190, 190, 300), 140)
def draw_banana(img, k):
    b = layer(img); E(b, k, (30, 0, 470, 430), (255, 215, 40))
    cut = layer(img); E(cut, k, (75, -190, 425, 270), (0, 0, 0, 255))
    a = np.array(b.split()[3]).astype(int) - np.array(cut.split()[3]).astype(int)
    b.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    s = layer(img); E(s, k, (60, 300, 460, 470), (220, 160, 0, 150))
    b.alpha_composite(clip_to(s.filter(ImageFilter.GaussianBlur(8 * k)), b))
    b = b.rotate(-18, resample=Image.BICUBIC, center=(250 * k, 250 * k), translate=(0, -60 * k)); img.alpha_composite(b)
    E(img, k, (55, 85, 90, 120), (110, 80, 40)); E(img, k, (436, 236, 470, 268), (110, 80, 40))
    highlight(img, k, (160, 330, 330, 365), 120)
def draw_orange(img, k):
    E(img, k, (55, 75, 445, 465), (255, 140, 20)); rnd = random.Random(3); dots = layer(img)
    for _ in range(70):
        x, y = rnd.uniform(90, 410), rnd.uniform(110, 430)
        if (x - 250) ** 2 + (y - 270) ** 2 < 180 ** 2: E(dots, k, (x - 4, y - 4, x + 4, y + 4), (230, 110, 10, 160))
    img.alpha_composite(dots)
    soft_shade(img, k, lambda m: E(m, k, (55, 75, 445, 465), (0, 0, 0, 255)), (200, 200, 520, 540), (220, 90, 0, 80))
    E(img, k, (238, 70, 262, 92), (90, 140, 50)); leaf(img, k, 300, 70, 110, 50, 20); highlight(img, k, (120, 140, 200, 230), 140)
def draw_watermelon(img, k):
    box = (25, 95, 475, 435); E(img, k, box, (80, 185, 75)); mask = layer(img); E(mask, k, box, (0, 0, 0, 255))
    st = layer(img); d = ImageDraw.Draw(st)
    for x0 in range(10, 500, 62):
        d.line([((x0 + 14 * math.sin(y / 30.0)) * k, y * k) for y in range(80, 450, 6)], fill=(30, 110, 40), width=22 * k)
    img.alpha_composite(clip_to(st, mask))
    soft_shade(img, k, lambda m: E(m, k, box, (0, 0, 0, 255)), (150, 260, 520, 480), (20, 80, 25, 110), 10)
    stem(img, k, 250, 100, 255, 70, 12); highlight(img, k, (90, 140, 200, 210), 140)
def draw_grapes(img, k):
    stem(img, k, 250, 110, 262, 45, 14); leaf(img, k, 315, 70, 130, 60, 15, (90, 170, 60))
    for n, y in [(4, 140), (4, 205), (3, 270), (3, 330), (2, 390), (1, 445)]:
        w = (n - 1) * 78
        for i in range(n):
            x = 250 - w / 2 + i * 78; r = 46
            E(img, k, (x - r, y - r, x + r, y + r), (135, 55, 175), 3, (95, 30, 130))
            E(img, k, (x - r * 0.55, y - r * 0.6, x - r * 0.1, y - r * 0.2), (255, 255, 255, 150))

# ---- Vietnamese fruits (500x500)
def _shade(img, k, body, box, color, blur=28):
    s = layer(img); E(s, k, box, color); body.alpha_composite(clip_to(s.filter(ImageFilter.GaussianBlur(blur * k)), body))
def smooth(pts, n=14):
    """closed Catmull-Rom curve through pts"""
    out = []; m = len(pts)
    for i in range(m):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        for j in range(n):
            t = j / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2
                                    + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    return out
def _rot(pts, ang, cx=250, cy=250):
    a = math.radians(ang); c, s_ = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s_, cy + (x - cx) * s_ + (y - cy) * c) for x, y in pts]
def draw_mango(img, k):
    # like a fat kidney bean: round shoulder on top-right, body tapering to a soft rounded tip at the bottom-left
    pts = [(300, 70), (370, 95), (420, 160), (430, 245), (400, 330), (340, 400), (260, 445), (175, 462),
           (115, 448), (95, 410), (125, 370), (180, 330), (215, 270), (225, 190), (245, 115)]
    body = layer(img); P(body, k, smooth(pts), (255, 205, 45))
    _shade(img, k, body, (190, -40, 430, 190), (120, 185, 55, 230), 45)      # green near the stem
    _shade(img, k, body, (330, 120, 560, 380), (245, 120, 40, 190), 45)      # orange blush
    img.alpha_composite(body)
    stem(img, k, 290, 80, 300, 40, 14); leaf(img, k, 355, 45, 140, 55, 15, (60, 155, 60))
    highlight(img, k, (305, 140, 355, 230), 130)
def _scale(img, k, x, y, ang, size=1.0, base=(245, 95, 155), tip=(135, 200, 60)):
    pts = [(-34, 18), (0, 30), (34, 18), (14, -30), (0, -62), (-14, -30)]
    a = math.radians(ang); c, s_ = math.cos(a), math.sin(a)
    tr = lambda p: (x + (p[0] * c - p[1] * s_) * size, y + (p[0] * s_ + p[1] * c) * size)
    L = layer(img); P(L, k, smooth([tr(p) for p in pts], 8), base)
    P(L, k, smooth([tr(p) for p in [(-12, -26), (12, -26), (0, -62)]], 8), tip); img.alpha_composite(L)
def draw_dragonfruit(img, k):
    # whole fruit (back, left) -------------------------------------------------
    cx, cy, rx, ry = 190, 230, 150, 190
    for i in range(9):  # scales sticking out of the rim
        a = -math.pi / 2 + (i - 4) * 0.62
        _scale(img, k, cx + rx * 0.9 * math.cos(a), cy + ry * 0.9 * math.sin(a), math.degrees(a) + 90, 1.25)
    body = layer(img); E(body, k, (cx - rx, cy - ry, cx + rx, cy + ry), (230, 40, 120))
    _shade(img, k, body, (cx, cy, cx + 300, cy + 330), (160, 15, 85, 150), 30); img.alpha_composite(body)
    for x, y in [(140, 150), (230, 130), (120, 260), (200, 240), (150, 350)]: _scale(img, k, x, y, -8, 0.95)
    highlight(img, k, (95, 110, 150, 190), 110)
    # half cut open (front, right): white flesh with tiny black seeds ---------
    hx, hy, hr = 345, 345, 125
    E(img, k, (hx - hr, hy - hr * 1.1, hx + hr, hy + hr * 1.1), (235, 50, 130))
    E(img, k, (hx - hr + 14, hy - hr * 1.1 + 14, hx + hr - 14, hy + hr * 1.1 - 14), (252, 250, 244))
    rnd = random.Random(5)
    for _ in range(90):
        a = rnd.uniform(0, 2 * math.pi); r = math.sqrt(rnd.random()) * (hr - 28)
        x, y = hx + r * math.cos(a), hy + r * 1.1 * math.sin(a); E(img, k, (x - 4, y - 4, x + 4, y + 4), (30, 30, 35))
def draw_coconut(img, k):
    body = layer(img); E(body, k, (75, 120, 425, 470), (95, 180, 70))
    _shade(img, k, body, (230, 260, 540, 580), (40, 110, 40, 170), 34); img.alpha_composite(body)
    E(img, k, (165, 108, 335, 168), (240, 236, 200)); E(img, k, (190, 120, 310, 156), (225, 215, 170))
    LN(img, k, [(262, 138), (300, 22), (365, 22)], (240, 90, 120), 20)                  # straw
    highlight(img, k, (125, 200, 195, 290), 120)
def draw_starfruit(img, k):
    def star(r1, r2, cy=255):
        return [(250 + (r1 if i % 2 == 0 else r2) * math.cos(-math.pi / 2 + i * math.pi / 5),
                 cy + (r1 if i % 2 == 0 else r2) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
    body = layer(img); P(body, k, star(235, 120), (235, 205, 40))
    _shade(img, k, body, (210, 230, 560, 560), (190, 150, 0, 120), 30); img.alpha_composite(body)
    P(img, k, star(185, 95), (252, 236, 130))
    for i in range(5):
        a = -math.pi / 2 + i * 2 * math.pi / 5
        LN(img, k, [(250, 255), (250 + 150 * math.cos(a), 255 + 150 * math.sin(a))], (240, 215, 80), 6)
        x, y = 250 + 55 * math.cos(a), 255 + 55 * math.sin(a); E(img, k, (x - 11, y - 16, x + 11, y + 16), (150, 100, 40))
    highlight(img, k, (215, 95, 255, 150), 120)
def _hairy_ball(img, k, cx, cy, r, n=30, rot=0.0):
    pts = []
    for i in range(n):  # spiky, slightly curled fringe as ONE clean shape
        a = rot + i / n * 2 * math.pi
        pts += [(cx + r * math.cos(a), cy + r * math.sin(a)),
                (cx + (r + r * 0.30) * math.cos(a + 0.16), cy + (r + r * 0.30) * math.sin(a + 0.16)),
                (cx + r * math.cos(a + 0.10), cy + r * math.sin(a + 0.10))]
    P(img, k, pts, (230, 60, 65))
    for i in range(n):  # green tips
        a = rot + i / n * 2 * math.pi + 0.16; x, y = cx + r * 1.27 * math.cos(a), cy + r * 1.27 * math.sin(a)
        E(img, k, (x - 6, y - 6, x + 6, y + 6), (140, 200, 70))
    body = layer(img); E(body, k, (cx - r, cy - r, cx + r, cy + r), (222, 45, 55))
    _shade(img, k, body, (cx, cy, cx + 2 * r, cy + 2 * r), (150, 10, 30, 140), 26); img.alpha_composite(body)
    for i in range(18):  # little soft hairs on the skin
        a = i * 2.4; d = (r - 22) * math.sqrt((i + 0.5) / 18); x, y = cx + d * math.cos(a), cy + d * math.sin(a)
        ARC(img, k, (x - 14, y - 14, x + 14, y + 14), 200, 330, (245, 110, 105), 5)
def draw_rambutan(img, k):
    _hairy_ball(img, k, 190, 200, 130)                                   # whole one (back)
    highlight(img, k, (115, 115, 160, 175), 110)
    cx, cy, r = 345, 375, 88                                             # peeled one (front)
    _hairy_ball(img, k, cx, cy, r, 22, 0.2)
    flesh = (cx - 70, cy - 150, cx + 70, cy + 5)
    E(img, k, flesh, (250, 249, 240))
    soft_shade(img, k, lambda m: E(m, k, flesh, (0, 0, 0, 255)), (cx - 10, cy - 90, cx + 140, cy + 80), (205, 210, 195, 170), 22)
    highlight(img, k, (cx - 45, cy - 125, cx - 12, cy - 70), 190)
    shell = layer(img); E(shell, k, (cx - r, cy - r, cx + r, cy + r), (215, 45, 55))
    cut = layer(img); RR(cut, k, (cx - r - 5, cy - r - 5, cx + r + 5, cy - 30), 0, (0, 0, 0, 255))
    al = np.array(shell.split()[3]).astype(int) - np.array(cut.split()[3]).astype(int)
    shell.putalpha(Image.fromarray(np.clip(al, 0, 255).astype(np.uint8))); img.alpha_composite(shell)
    E(img, k, (cx - 80, cy - 40, cx + 80, cy - 20), (175, 30, 40))
    for i in range(7):
        a2 = math.pi * (0.15 + i * 0.1); x, y = cx + (r - 25) * math.cos(a2), cy + 10 + (r - 45) * math.sin(a2)
        ARC(img, k, (x - 13, y - 13, x + 13, y + 13), 200, 330, (245, 110, 105), 5)

# ============================================================== mascot Bắp (400x480)
YEL, YEL_D, ORA, ORA_D = (255, 208, 45), (245, 178, 25), (255, 140, 40), (230, 105, 25)
def duck_body(img, k, tint=None):
    y, yd = (tint or (YEL, YEL_D))
    E(img, k, (115, 425, 190, 470), ORA); E(img, k, (210, 425, 285, 470), ORA)
    E(img, k, (60, 240, 340, 450), y); E(img, k, (125, 300, 275, 440), (255, 240, 170) if not tint else (255, 255, 255, 90))
    wl = layer(img); E(wl, k, (30, 285, 110, 395), yd)
    img.alpha_composite(wl.rotate(-20, center=(70 * k, 340 * k), resample=Image.BICUBIC))
    for box in [(172, 18, 200, 75), (193, 5, 221, 68), (214, 18, 242, 75)]: E(img, k, box, (250, 160, 30))
    E(img, k, (90, 50, 310, 270), y)
def duck_face(eyes_mode, beak_open):
    def fn(img, k):
        E(img, k, (108, 175, 150, 205), (255, 140, 150, 200)); E(img, k, (250, 175, 292, 205), (255, 140, 150, 200))
        if eyes_mode == "open":
            for x in (140, 225):
                E(img, k, (x, 115, x + 36, 168), DARK)
                E(img, k, (x + 9, 123, x + 22, 137), (255, 255, 255)); E(img, k, (x + 22, 147, x + 28, 154), (255, 255, 255))
        elif eyes_mode == "happy":
            for x in (140, 225): ARC(img, k, (x, 128, x + 36, 162), 200, 340, DARK, 6)
        elif eyes_mode == "wide":   # surprised
            for x in (136, 221):
                E(img, k, (x, 108, x + 44, 170), (255, 255, 255), 4, DARK); E(img, k, (x + 12, 124, x + 32, 152), DARK)
        elif eyes_mode == "squeeze":  # about to sneeze / laughing hard
            for x in (140, 225):
                LN(img, k, [(x, 128), (x + 34, 142), (x, 156)] if x == 140 else [(x + 36, 128), (x + 2, 142), (x + 36, 156)], DARK, 6)
        if beak_open:
            E(img, k, (175, 182, 225, 232), (150, 40, 50)); E(img, k, (185, 205, 215, 228), (240, 110, 120))
            E(img, k, (163, 160, 237, 194), ORA); E(img, k, (172, 212, 228, 236), ORA_D)
        else:
            E(img, k, (174, 186, 226, 210), ORA_D); E(img, k, (163, 166, 237, 200), ORA)
        E(img, k, (180, 170, 200, 180), (255, 200, 150, 180))
    return fn
def duck_wing(img, k):
    E(img, k, (120, 80, 215, 180), YEL_D)
def build_duck(tint=None):
    base = make_sprite(400, 480, lambda i, k: duck_body(i, k, tint))
    pad = (base.width - 400 * RES) // 2; v = {}
    for em in ("open", "happy", "wide", "squeeze"):
        for bo in (True, False):
            face = make_sprite(400, 480, duck_face(em, bo), outline=0)
            s = base.copy(); s.alpha_composite(face, (pad, pad)); v[(em, bo)] = native(s)
    wing = make_sprite(260, 260, duck_wing, outline=6)
    return v, wing

# ============================================================== animals (500x500, head-centred)
def draw_cat(img, k):
    c, cd = (255, 170, 80), (235, 130, 50)
    P(img, k, [(95, 210), (115, 50), (225, 140)], c); P(img, k, [(405, 210), (385, 50), (275, 140)], c)
    P(img, k, [(120, 180), (128, 90), (190, 140)], (255, 170, 170)); P(img, k, [(380, 180), (372, 90), (310, 140)], (255, 170, 170))
    E(img, k, (70, 110, 430, 440), c)
    for dx in (-40, 0, 40): RR(img, k, (240 + dx, 125, 260 + dx, 175), 10, cd)
    E(img, k, (175, 300, 325, 400), (255, 225, 190))
    eyes(img, k, 250, 255, 70, 38, 52); cheeks(img, k, 250, 330, 120, 24)
    P(img, k, [(236, 312), (264, 312), (250, 328)], (240, 110, 130))
    ARC(img, k, (212, 315, 252, 355), 10, 170, DARK, 5); ARC(img, k, (248, 315, 288, 355), 10, 170, DARK, 5)
    for sgn in (-1, 1):
        for dy in (-12, 10):
            LN(img, k, [(250 + sgn * 95, 335 + dy * 0.3), (250 + sgn * 175, 330 + dy)], DARK, 4)
def draw_dog(img, k):
    c = (215, 160, 105)
    E(img, k, (40, 120, 150, 340), (140, 90, 55)); E(img, k, (350, 120, 460, 340), (140, 90, 55))
    E(img, k, (90, 100, 410, 430), c)
    E(img, k, (270, 180, 360, 280), (185, 125, 75))
    E(img, k, (165, 275, 335, 405), (250, 225, 195))
    eyes(img, k, 250, 235, 62, 36, 50)
    E(img, k, (218, 280, 282, 322), DARK); E(img, k, (230, 286, 250, 298), (255, 255, 255, 160))
    ARC(img, k, (205, 300, 250, 350), 20, 160, DARK, 5); ARC(img, k, (250, 300, 295, 350), 20, 160, DARK, 5)
    RR(img, k, (236, 338, 266, 380), 14, (240, 110, 120)); cheeks(img, k, 250, 330, 115, 22)
def draw_cow(img, k):
    for sgn in (-1, 1):
        x = 250 + sgn * 95; P(img, k, [(x - 22, 140), (x + 22, 140), (x + sgn * 25, 55)], (240, 220, 160))
        E(img, k, (250 + sgn * 150 - 60, 165, 250 + sgn * 150 + 60, 225), (250, 250, 250))
        E(img, k, (250 + sgn * 150 - 35, 180, 250 + sgn * 150 + 35, 212), (255, 185, 190))
    head = (100, 110, 400, 440); E(img, k, head, (252, 252, 252))
    sp = layer(img); E(sp, k, (85, 110, 200, 230), (40, 40, 45)); E(sp, k, (330, 240, 430, 330), (40, 40, 45))
    m = layer(img); E(m, k, head, (0, 0, 0, 255)); img.alpha_composite(clip_to(sp, m))
    E(img, k, (135, 300, 365, 430), (255, 185, 190))
    E(img, k, (185, 345, 220, 380), (215, 120, 135)); E(img, k, (280, 345, 315, 380), (215, 120, 135))
    eyes(img, k, 250, 240, 62, 36, 50); smile(img, k, 250, 395, 60, (200, 100, 115), 5)
def draw_chicken(img, k):
    for i, c in enumerate([(240, 80, 60), (250, 160, 40), (60, 150, 90)]):
        lw = layer(img); E(lw, k, (360, 170, 450, 330), c)
        img.alpha_composite(lw.rotate(-25 + i * 28, center=(380 * k, 330 * k), resample=Image.BICUBIC))
    for box in [(185, 55, 240, 125), (222, 38, 278, 115), (260, 55, 315, 125)]: E(img, k, box, (230, 50, 50))
    E(img, k, (95, 105, 405, 455), (255, 248, 235))
    E(img, k, (70, 290, 150, 400), (240, 225, 205)); E(img, k, (350, 290, 430, 400), (240, 225, 205))
    eyes(img, k, 250, 240, 62, 34, 48); cheeks(img, k, 250, 300, 110, 22)
    P(img, k, [(222, 275), (278, 275), (250, 318)], (255, 160, 30)); E(img, k, (236, 308, 264, 350), (230, 60, 60))
def draw_pig(img, k):
    c = (255, 182, 195)
    P(img, k, [(100, 190), (120, 80), (205, 140)], (240, 140, 160)); P(img, k, [(400, 190), (380, 80), (295, 140)], (240, 140, 160))
    E(img, k, (80, 110, 420, 435), c)
    E(img, k, (180, 270, 320, 365), (255, 150, 170)); E(img, k, (210, 300, 238, 335), (200, 90, 115)); E(img, k, (262, 300, 290, 335), (200, 90, 115))
    eyes(img, k, 250, 225, 70, 34, 46); cheeks(img, k, 250, 310, 125, 24); smile(img, k, 250, 380, 60, (200, 90, 115), 5)
def draw_goat(img, k):
    for sgn in (-1, 1):
        ARC(img, k, (250 + sgn * 70 - 70, 30, 250 + sgn * 70 + 70, 170), 180 if sgn < 0 else 270, 270 if sgn < 0 else 360, (170, 150, 130), 26)
        L = layer(img); E(L, k, (250 + sgn * 150 - 70, 180, 250 + sgn * 150 + 70, 230), (235, 232, 222))
        img.alpha_composite(L.rotate(sgn * 18, center=((250 + sgn * 150) * k, 205 * k), resample=Image.BICUBIC))
    P(img, k, [(220, 410), (280, 410), (250, 490)], (215, 200, 170))
    E(img, k, (130, 100, 370, 440), (245, 243, 236))
    E(img, k, (180, 310, 320, 425), (255, 215, 210)); E(img, k, (215, 345, 240, 365), (190, 120, 120)); E(img, k, (260, 345, 285, 365), (190, 120, 120))
    eyes(img, k, 250, 235, 55, 32, 46); smile(img, k, 250, 392, 50, (180, 110, 110), 5)
def draw_frog(img, k):
    g, gd = (120, 205, 90), (85, 165, 65)
    for x in (165, 335):
        E(img, k, (x - 72, 85, x + 72, 225), g); E(img, k, (x - 50, 105, x + 50, 205), (255, 255, 255))
        E(img, k, (x - 22, 128, x + 22, 182), DARK); E(img, k, (x - 14, 134, x, 150), (255, 255, 255))
    E(img, k, (55, 160, 445, 440), g)
    for b in [(110, 340, 140, 370), (360, 330, 395, 362), (300, 390, 325, 415)]: E(img, k, b, gd)
    ARC(img, k, (130, 220, 370, 370), 25, 155, (40, 90, 40), 8); cheeks(img, k, 250, 300, 140, 26)

# ============================================================== shapes with faces (500x500)
def shape_fn(kind, color):
    dark = tuple(int(c * 0.75) for c in color)
    def draw(img, k):
        m = layer(img)
        if kind == "circle": E(m, k, (55, 55, 445, 445), color)
        elif kind == "square": RR(m, k, (70, 70, 430, 430), 40, color)
        elif kind == "rect": RR(m, k, (20, 130, 480, 390), 36, color)
        elif kind == "triangle":
            P(m, k, [(250, 35), (470, 440), (30, 440)], color)
        elif kind == "star":
            pts = []
            for i in range(10):
                r = 235 if i % 2 == 0 else 105; a = -math.pi / 2 + i * math.pi / 5
                pts.append((250 + r * math.cos(a), 265 + r * math.sin(a)))
            P(m, k, pts, color)
        elif kind == "heart":
            E(m, k, (40, 70, 265, 300), color); E(m, k, (235, 70, 460, 300), color)
            P(m, k, [(50, 230), (450, 230), (250, 465)], color)
        img.alpha_composite(m)
        s = layer(img); E(s, k, (200, 230, 560, 560), dark + (120,))
        img.alpha_composite(clip_to(s.filter(ImageFilter.GaussianBlur(30 * k)), m))
        hl = {"triangle": (190, 170, 240, 230), "star": (215, 120, 255, 170)}.get(kind, (110, 120, 190, 180))
        highlight(img, k, hl, 130)
        cy = {"triangle": 315, "star": 270, "heart": 225, "rect": 245}.get(kind, 245)
        sc = {"star": 0.72, "triangle": 0.85}.get(kind, 1.0)
        cute_face(img, k, 250, cy, sc)
    return draw

# ============================================================== vehicles (600x400, facing right)
def wheel_fn(img, k):
    E(img, k, (2, 2, 98, 98), (55, 55, 62)); E(img, k, (24, 24, 76, 76), (200, 205, 215))
    for a in range(0, 360, 90):
        x, y = 50 + 17 * math.cos(math.radians(a)), 50 + 17 * math.sin(math.radians(a))
        E(img, k, (x - 6, y - 6, x + 6, y + 6), (120, 125, 135))
    E(img, k, (42, 42, 58, 58), (90, 95, 105))
def window(img, k, box, r=16):
    RR(img, k, box, r, (170, 225, 255)); hl = layer(img)
    x0, y0, x1, y1 = box
    P(hl, k, [(x0 + (x1 - x0) * 0.15, y0), (x0 + (x1 - x0) * 0.45, y0), (x0 + (x1 - x0) * 0.2, y1), (x0, y1)], (255, 255, 255, 110))
    m = layer(img); RR(m, k, box, r, (0, 0, 0, 255)); img.alpha_composite(clip_to(hl, m))
def draw_firetruck(img, k):
    red, redd = (225, 45, 45), (185, 25, 30)
    RR(img, k, (30, 150, 430, 330), 22, red); RR(img, k, (410, 100, 585, 330), 30, red)
    RR(img, k, (30, 270, 585, 300), 4, (250, 250, 250)); RR(img, k, (570, 285, 598, 325), 8, (170, 170, 180))
    window(img, k, (455, 125, 565, 215)); eyes(img, k, 512, 168, 26, 22, 32)
    for x in range(70, 420, 70): RR(img, k, (x, 175, x + 50, 250), 10, redd)
    RR(img, k, (60, 105, 400, 118), 5, (200, 200, 210)); RR(img, k, (60, 132, 400, 145), 5, (200, 200, 210))
    for x in range(75, 400, 40): RR(img, k, (x, 105, x + 9, 145), 3, (200, 200, 210))
    RR(img, k, (440, 70, 500, 100), 12, (60, 140, 255)); E(img, k, (548, 240, 578, 265), (255, 230, 120))
def draw_police(img, k):
    RR(img, k, (30, 195, 585, 325), 45, (245, 246, 252)); RR(img, k, (140, 110, 455, 225), 50, (245, 246, 252))
    window(img, k, (170, 130, 290, 205), 18); window(img, k, (305, 130, 430, 205), 18)
    eyes(img, k, 367, 168, 26, 22, 32)
    RR(img, k, (30, 245, 585, 272), 4, (40, 90, 210))
    RR(img, k, (230, 82, 300, 112), 10, (235, 50, 50)); RR(img, k, (300, 82, 370, 112), 10, (50, 110, 245))
    E(img, k, (548, 215, 578, 240), (255, 230, 120)); RR(img, k, (565, 280, 598, 318), 8, (170, 170, 180))
def draw_bus(img, k):
    y, yd = (255, 200, 30), (235, 165, 20)
    RR(img, k, (20, 90, 585, 325), 34, y); RR(img, k, (20, 255, 585, 280), 3, yd)
    for x in range(50, 420, 90): window(img, k, (x, 120, x + 72, 195), 12)
    RR(img, k, (430, 120, 480, 300), 10, (150, 200, 235)); LN(img, k, [(455, 122), (455, 298)], (100, 150, 190), 4)
    window(img, k, (495, 118, 570, 215), 16); eyes(img, k, 532, 165, 20, 20, 30)
    E(img, k, (550, 235, 578, 260), (255, 240, 160)); RR(img, k, (565, 285, 598, 322), 8, (170, 170, 180))
def draw_excavator(img, k):
    y, yd = (255, 195, 30), (225, 155, 15)
    RR(img, k, (50, 295, 430, 385), 45, (70, 70, 78))
    LN(img, k, [(290, 220), (420, 85), (540, 190)], yd, 44)
    LN(img, k, [(290, 220), (420, 85), (540, 190)], y, 30)
    P(img, k, [(505, 180), (595, 200), (585, 290), (520, 300), (500, 250)], (90, 90, 100))
    for x in range(518, 590, 22): P(img, k, [(x, 296), (x + 14, 296), (x + 7, 318)], (90, 90, 100))
    RR(img, k, (70, 215, 360, 300), 24, y); RR(img, k, (110, 120, 290, 240), 26, y)
    window(img, k, (180, 140, 275, 220), 16); eyes(img, k, 228, 182, 24, 20, 30)
    RR(img, k, (70, 260, 360, 275), 4, yd)
def draw_train(img, k):
    RR(img, k, (200, 175, 545, 315), 40, (225, 55, 60)); RR(img, k, (40, 100, 240, 315), 22, (50, 120, 220))
    RR(img, k, (25, 85, 255, 112), 10, (35, 90, 180)); window(img, k, (75, 130, 205, 215), 14)
    eyes(img, k, 140, 170, 26, 22, 32)
    RR(img, k, (420, 95, 480, 185), 8, (50, 50, 58)); RR(img, k, (405, 80, 495, 108), 10, (50, 50, 58))
    for x in (290, 360): RR(img, k, (x, 185, x + 20, 305), 8, (255, 210, 60))
    P(img, k, [(540, 270), (598, 330), (540, 330)], (90, 90, 100)); E(img, k, (535, 195, 575, 235), (255, 235, 140))
    RR(img, k, (20, 300, 560, 330), 10, (60, 60, 70))

VEHICLE_WHEELS = {  # (x, y, radius) in base sprite coords
    "firetruck": [(140, 335, 50), (480, 335, 50)],
    "police": [(150, 330, 46), (470, 330, 46)],
    "bus": [(130, 330, 48), (470, 330, 48)],
    "excavator": [(105, 340, 28), (185, 340, 28), (265, 340, 28), (345, 340, 28)],
    "train": [(110, 335, 44), (260, 335, 44), (410, 335, 44)],
}
VEHICLE_DRAW = {"firetruck": draw_firetruck, "police": draw_police, "bus": draw_bus, "excavator": draw_excavator, "train": draw_train}

# ============================================================== misc
def draw_star(img, k, c=(255, 205, 40)):
    pts = []
    for i in range(10):
        r = 48 if i % 2 == 0 else 21; a = -math.pi / 2 + i * math.pi / 5
        pts.append(((50 + r * math.cos(a)) * k, (52 + r * math.sin(a)) * k))
    ImageDraw.Draw(img).polygon(pts, fill=c)
def draw_cloud(img, k):
    for box in [(20, 60, 140, 140), (80, 20, 200, 130), (150, 45, 270, 140), (40, 90, 250, 150)]: E(img, k, box, (255, 255, 255))
def draw_bush(img, k):
    for box in [(20, 120, 220, 300), (130, 40, 370, 280), (280, 110, 480, 300), (60, 170, 440, 310)]: E(img, k, box, (90, 185, 80))
    for box in [(160, 80, 230, 140), (320, 150, 370, 190), (80, 200, 130, 240)]: E(img, k, box, (130, 215, 110))
    for x, y in [(120, 160), (250, 110), (390, 190), (300, 240)]: E(img, k, (x - 14, y - 14, x + 14, y + 14), (255, 120, 160))
def draw_box(img, k):
    RR(img, k, (40, 120, 460, 400), 14, (215, 160, 100)); RR(img, k, (40, 120, 460, 160), 8, (190, 135, 80))
    RR(img, k, (215, 120, 285, 400), 4, (240, 200, 120))
    P(img, k, [(40, 120), (0, 70), (210, 70), (240, 120)], (230, 180, 120)); P(img, k, [(460, 120), (500, 70), (290, 70), (260, 120)], (230, 180, 120))
def draw_bubble(img, k):
    E(img, k, (5, 5, 195, 195), (200, 235, 255, 90), 6, (150, 210, 255, 230))
    E(img, k, (40, 35, 85, 70), (255, 255, 255, 220)); E(img, k, (120, 140, 150, 160), (255, 255, 255, 150))
    rb = layer(img); ARC(rb, k, (20, 20, 180, 180), 200, 260, (255, 150, 220, 160), 8); img.alpha_composite(rb)
def draw_flower(img, k):
    stem(img, k, 100, 300, 100, 150, 12, (70, 160, 60)); leaf(img, k, 130, 240, 80, 34, -30)
    for a in range(0, 360, 60):
        x, y = 100 + 45 * math.cos(math.radians(a)), 110 + 45 * math.sin(math.radians(a))
        E(img, k, (x - 32, y - 32, x + 32, y + 32), (255, 130, 170))
    E(img, k, (72, 82, 128, 138), (255, 215, 60))
def draw_note(img, k, c=(120, 90, 220)):
    E(img, k, (10, 110, 70, 160), c); RR(img, k, (58, 20, 72, 140), 4, c); P(img, k, [(58, 20), (110, 50), (110, 75), (72, 50)], c)
def draw_feather(img, k):
    L = layer(img); E(L, k, (10, 30, 70, 150), (255, 215, 70)); LN(L, k, [(40, 30), (40, 160)], (235, 170, 40), 4)
    img.alpha_composite(L)
def draw_backpack(img, k):
    RR(img, k, (20, 20, 180, 220), 40, (60, 140, 235)); RR(img, k, (45, 120, 155, 200), 20, (40, 110, 200)); ARC(img, k, (50, 0, 150, 70), 180, 360, (40, 110, 200), 12)

def make_spot(color, size=700):
    y, x = np.mgrid[0:size, 0:size]
    r = np.sqrt((x - size / 2) ** 2 + (y - size / 2) ** 2) / (size / 2)
    a = np.clip(1 - r, 0, 1) ** 0.8 * 255
    pastel = tuple(int(c + (255 - c) * 0.45) for c in color)
    img = Image.new("RGBA", (size, size), pastel + (0,)); img.putalpha(Image.fromarray(a.astype(np.uint8))); return img

BG_THEMES = {
    "meadow": ((150, 215, 255), (225, 245, 255), (150, 215, 110), (125, 200, 95), True),
    "sunset": ((255, 170, 150), (255, 230, 170), (140, 205, 110), (110, 185, 90), True),
    "stage": ((70, 40, 130), (150, 80, 170), (90, 50, 140), (70, 35, 120), False),
    "mint": ((170, 235, 215), (235, 255, 245), (150, 215, 110), (125, 200, 95), True),
    "lilac": ((205, 190, 255), (245, 235, 255), (150, 215, 110), (125, 200, 95), True),
}
def make_background(W, H, theme="meadow"):
    top, bot, h1, h2, sun = BG_THEMES[theme]
    y = np.linspace(0, 1, H)[:, None]
    sky = (np.array(top) * (1 - y) + np.array(bot) * y)[:, None, :].repeat(W, 1).reshape(H, W, 3)
    bg = Image.fromarray(sky.astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(bg); s = min(W, H)
    if sun:
        glow = Image.new("RGBA", bg.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([W - s * 0.30, -s * 0.12, W + s * 0.02, s * 0.20], fill=(255, 240, 150, 160))
        bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(s * 0.03)))
        d.ellipse([W - s * 0.22, -s * 0.05, W - s * 0.05, s * 0.12], fill=(255, 225, 80))
    else:
        rnd = random.Random(5)
        for _ in range(int(W * 0.05)):
            x, yy, r = rnd.uniform(0, W), rnd.uniform(0, H * 0.7), rnd.uniform(1, 3) * s / 1080
            d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, rnd.randint(120, 255)))
    d.ellipse([-W * 0.3, H * 0.72, W * 0.75, H * 1.5], fill=h1); d.ellipse([W * 0.35, H * 0.76, W * 1.4, H * 1.5], fill=h2)
    rnd = random.Random(7)
    for _ in range(int(W * 0.03)):
        fx, fy = rnd.uniform(0, W), rnd.uniform(H * 0.84, H)
        c = rnd.choice([(255, 255, 255), (255, 220, 80), (255, 150, 180)]); r = s * 0.006
        d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=c)
    return bg

# ============================================================== song props
def draw_tooth(img, k):
    m = layer(img)
    RR(m, k, (60, 40, 440, 300), 120, (255, 255, 255))
    E(m, k, (70, 200, 230, 470), (255, 255, 255)); E(m, k, (270, 200, 430, 470), (255, 255, 255))
    RR(m, k, (90, 180, 410, 330), 60, (255, 255, 255))
    img.alpha_composite(m)
    s = layer(img); E(s, k, (250, 150, 560, 520), (190, 210, 235, 140))
    img.alpha_composite(clip_to(s.filter(ImageFilter.GaussianBlur(30 * k)), m))
    highlight(img, k, (110, 70, 190, 140), 200)
    cute_face(img, k, 250, 200, 1.0, "open")
def draw_toothbrush(img, k):
    RR(img, k, (20, 70, 360, 115), 22, (60, 150, 240)); RR(img, k, (330, 60, 480, 120), 20, (60, 150, 240))
    for x in range(345, 470, 18): RR(img, k, (x, 18, x + 12, 66), 5, (240, 250, 255))
    for x in range(345, 470, 36): RR(img, k, (x, 18, x + 12, 66), 5, (140, 220, 255))
    for i, x in enumerate(range(350, 470, 30)): E(img, k, (x - 6, 0 + (i % 2) * 6, x + 28, 30 + (i % 2) * 6), (255, 255, 255))
    E(img, k, (380, 2, 410, 20), (130, 220, 200))
def draw_soap(img, k):
    RR(img, k, (30, 80, 370, 250), 60, (255, 170, 200))
    highlight(img, k, (70, 100, 180, 140), 160)
    for x, y, r in [(80, 70, 34), (140, 50, 26), (330, 75, 30), (290, 45, 20)]:
        E(img, k, (x - r, y - r, x + r, y + r), (240, 250, 255), 3, (180, 220, 255))
    cute_face(img, k, 200, 165, 0.8)
def draw_drop(img, k):
    P(img, k, [(60, 0), (110, 100), (10, 100)], (90, 180, 255)); E(img, k, (8, 60, 112, 166), (90, 180, 255))
    E(img, k, (28, 90, 52, 125), (255, 255, 255, 200))
def draw_germ(img, k):
    for a in range(0, 360, 40):
        x, y = 150 + 118 * math.cos(math.radians(a)), 150 + 118 * math.sin(math.radians(a))
        E(img, k, (x - 28, y - 28, x + 28, y + 28), (140, 205, 70))
    E(img, k, (35, 35, 265, 265), (150, 215, 80))
    for b in [(70, 180, 100, 210), (200, 80, 225, 105), (190, 200, 215, 225)]: E(img, k, b, (120, 185, 60))
    for x in (110, 190):
        E(img, k, (x - 26, 105, x + 26, 160), (255, 255, 255)); E(img, k, (x - 10, 122, x + 12, 150), DARK)
    ARC(img, k, (115, 165, 185, 215), 200, 340, DARK, 6)
    LN(img, k, [(82, 95), (128, 108)], DARK, 6); LN(img, k, [(218, 95), (172, 108)], DARK, 6)
def draw_rainbow(img, k):  # canvas 900x520
    cols = [(235, 64, 52), (255, 150, 0), (250, 210, 0), (60, 175, 75), (40, 140, 230), (75, 60, 180), (150, 80, 200)]
    for i, c in enumerate(cols):
        r = 430 - i * 38
        ARC(img, k, (450 - r, 460 - r, 450 + r, 460 + r), 180, 360, c, 40)
    for x in (70, 830):
        for dx, dy, rr in [(-50, 0, 60), (0, -30, 70), (50, 0, 60), (0, 20, 60)]:
            E(img, k, (x + dx - rr, 440 + dy - rr, x + dx + rr, 440 + dy + rr), (255, 255, 255))
def draw_moon(img, k):
    m = layer(img); E(m, k, (40, 40, 360, 360), (255, 225, 110))
    cut = layer(img); E(cut, k, (150, 0, 430, 300), (0, 0, 0, 255))
    a = np.array(m.split()[3]).astype(int) - np.array(cut.split()[3]).astype(int); m.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    img.alpha_composite(m)
    for x in (110, 175): ARC(img, k, (x - 22, 230, x + 22, 262), 20, 160, DARK, 5)
    smile(img, k, 150, 292, 40, DARK, 5); cheeks(img, k, 142, 280, 55, 16)
def draw_tree(img, k):
    RR(img, k, (210, 330, 290, 610), 20, (150, 100, 60))
    for box in [(40, 120, 260, 340), (160, 20, 380, 240), (250, 120, 470, 340), (110, 180, 400, 400)]: E(img, k, box, (85, 175, 75))
    for x, y in [(140, 190), (300, 110), (380, 250), (230, 300)]: E(img, k, (x - 20, y - 20, x + 20, y + 20), (235, 60, 60))
def draw_sun(img, k):
    for a in range(0, 360, 30):
        x, y = 200 + 165 * math.cos(math.radians(a)), 200 + 165 * math.sin(math.radians(a))
        E(img, k, (x - 26, y - 26, x + 26, y + 26), (255, 190, 40))
    E(img, k, (65, 65, 335, 335), (255, 215, 60)); cute_face(img, k, 200, 190, 0.9, "open")
def draw_cloud_sleep(img, k):
    for box in [(20, 110, 200, 260), (110, 40, 330, 250), (260, 90, 460, 260), (40, 160, 440, 290)]: E(img, k, box, (245, 245, 255))
def draw_house(img, k):
    RR(img, k, (70, 200, 430, 450), 10, (255, 235, 200)); P(img, k, [(40, 215), (250, 40), (460, 215)], (230, 90, 80))
    RR(img, k, (210, 320, 290, 450), 10, (170, 110, 70)); window(img, k, (110, 260, 180, 330), 8); window(img, k, (320, 260, 390, 330), 8)
