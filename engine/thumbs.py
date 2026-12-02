"""Thumbnails 1280x720 for every video."""
import math, os
import bap, art
import songs  # registers extra sprites/themes
from bap import Renderer, paste, OUT

def thumb(fname, theme, lines, sub, heroes, layout="A", eyes="open", mouth=True, hero_color=(255, 255, 255)):
    W, H = 1280, 720
    R = Renderer(W, H, theme, None, brand=False); u = R.u
    fr = R.bg.copy()
    for i, (x, y, s) in enumerate([(0.1, 0.1, 0.8), (0.45, 0.06, 0.5)]): paste(fr, R.sp("cloud"), W * x, H * y, s * u)
    def hero(nm, x, y, size, ang=0):
        img = R.sp(nm) if nm != "duck" else R.sp("duck:open:1"); base = max(img.size) / art.RES
        if nm.startswith("veh:"):
            R.draw_vehicle(fr, nm[4:], x, y, size / 600, 0)
        else:
            paste(fr, img, x, y, size / base, angle=ang)
    def duck(x, y, sc, wing=55):
        R.draw_duck(fr, x, y, sc, 0.5, mouth, eyes=eyes, wing=wing)
    if layout == "A":
        paste(fr, R.spot((255, 255, 255)), W * 0.24, H * 0.56, 1.3 * u)
        duck(W * 0.23, H * 0.58, 1.5)
        ys = [0.16, 0.38] if len(lines) == 2 else [0.26]
        for ln, y in zip(lines, ys):
            img = art.rainbow_sprite(ln, int(165 * u)); paste(fr, img, W * 0.70, H * y, min(1, W * 0.56 / img.width))
        img = art.text_sprite(sub, int(80 * u), (40, 110, 210)); paste(fr, img, W * 0.70, H * (0.56 if len(lines) == 2 else 0.45), min(1, W * 0.55 / img.width))
        n = len(heroes)
        for i, nm in enumerate(heroes):
            hero(nm, W * (0.70 + (i - (n - 1) / 2) * min(0.115, 0.55 / n)), H * 0.81 + (i % 2) * 8, 150 * u * (1.25 if nm.startswith("veh") else 1), (i - 2) * 6)
    elif layout == "B":
        paste(fr, R.spot(hero_color), W * 0.30, H * 0.55, 1.4 * u)
        hero(heroes[0], W * 0.30, H * 0.56, 470 * u * (1.2 if heroes[0].startswith("veh") else 1), -6)
        for ln, y in zip(lines, [0.22, 0.47]):
            img = art.rainbow_sprite(ln, int(150 * u)); paste(fr, img, W * 0.72, H * y, min(1, W * 0.5 / img.width))
        img = art.text_sprite(sub, int(70 * u), (40, 110, 210)); paste(fr, img, W * 0.72, H * 0.66, min(1, W * 0.48 / img.width))
        duck(W * 0.86, H * 0.84, 0.7)
    elif layout == "C":
        n = len(heroes)
        for i, nm in enumerate(heroes):
            a = math.pi * (0.15 + 0.7 * i / max(1, n - 1)); x = W * 0.5 - math.cos(a) * W * 0.40; y = H * 0.62 - math.sin(a) * H * 0.44
            hero(nm, x, y, 170 * u * (1.3 if nm.startswith("veh") else 1), (i - n / 2) * 8)
        for ln, y in zip(lines, [0.40, 0.60] if len(lines) == 2 else [0.48]):
            img = art.rainbow_sprite(ln, int(150 * u)); paste(fr, img, W * 0.5, H * y, min(1, W * 0.62 / img.width))
        duck(W * 0.5, H * 0.92, 0.65)
        img = art.text_sprite(sub, int(58 * u), (40, 110, 210)); paste(fr, img, W * 0.80, H * 0.92, min(1, W * 0.36 / img.width))
    p = os.path.join(OUT, "thumbs", fname); os.makedirs(os.path.dirname(p), exist_ok=True)
    fr.convert("RGB").save(p, quality=92); return p

FR = ["fruit:apple", "fruit:banana", "fruit:orange", "fruit:watermelon", "fruit:grapes"]
JOBS = [
    ("01-mau-sac_A.jpg", "meadow", ["BÉ HỌC", "MÀU SẮC"], "Learn Colors", FR, "A", "open"),
    ("01-mau-sac_B.jpg", "meadow", ["MÀU GÌ", "ĐÂY?"], "Red? Yellow? Green?", ["fruit:apple"], "B", "wide", True, (225, 35, 45)),
    ("01-mau-sac_C.jpg", "meadow", ["5 MÀU SẮC"], "Song ngữ Việt – Anh", FR, "C", "happy"),
    ("02-xe-co.jpg", "mint", ["XE GÌ", "ĐÂY?"], "Vehicles for Kids", ["veh:firetruck"], "B", "wide", True, (225, 45, 45)),
    ("03-con-vat.jpg", "meadow", ["CON GÌ", "KÊU THẾ?"], "Animal Sounds", ["animal:cat", "animal:dog", "animal:cow", "animal:pig", "animal:frog"], "A", "wide"),
    ("04-dem-so.jpg", "lilac", ["ĐẾM 1 - 10"], "Let's Count!", ["fruit:apple", "animal:cat", "shape:star", "animal:pig", "animal:frog", "fruit:orange"], "C", "happy"),
    ("05-hinh-khoi.jpg", "sunset", ["HÌNH", "KHỐI"], "Learn Shapes", ["shape:circle", "shape:square", "shape:triangle", "shape:star", "shape:heart"], "A", "open"),
    ("06-trai-cay-viet-nam.jpg", "sunset", ["TRÁI CÂY", "VIỆT NAM"], "Xoài • Thanh long • Dừa • Khế", ["fruit:mango", "fruit:dragonfruit", "fruit:coconut", "fruit:starfruit", "fruit:rambutan"], "A", "happy"),
    ("song-01-vit-con-bap.jpg", "meadow", ["VỊT CON", "BẮP"], "Bap the Duckling Song", ["animal:cat", "animal:dog", "animal:pig", "animal:frog"], "A", "happy"),
    ("song-02-dung-dang-dung-de.jpg", "sky", ["DUNG DĂNG", "DUNG DẺ"], "Đồng dao cho bé", ["animal:goat", "animal:frog", "animal:chicken", "animal:cat"], "A", "happy"),
    ("song-03-be-danh-rang.jpg", "mint", ["BÉ ĐÁNH", "RĂNG"], "Brush Your Teeth Song", ["tooth"], "B", "happy", True, (120, 200, 255)),
    ("song-04-rua-tay.jpg", "sky", ["RỬA TAY", "SẠCH SẼ"], "Wash Your Hands", ["soap"], "B", "happy", True, (255, 170, 200)),
    ("song-05-nong-trai-vui-ve.jpg", "meadow", ["NÔNG TRẠI", "VUI VẺ"], "Farm Animal Song", ["animal:cow", "animal:pig", "animal:chicken", "animal:dog", "animal:goat", "animal:cat"], "C", "happy"),
    ("song-06-xe-cuu-hoa.jpg", "mint", ["XE CỨU", "HỎA"], "Fire Truck Song", ["veh:firetruck"], "B", "wide", True, (225, 45, 45)),
    ("song-07-cau-vong-oi.jpg", "sky", ["CẦU VỒNG", "ƠI!"], "Rainbow Song", ["rainbow"], "B", "happy", True, (255, 220, 120)),
    ("song-08-dem-sao.jpg", "night", ["ĐẾM SAO"], "Counting Stars", ["moon", "shape:star", "shape:star", "shape:star", "shape:star"], "C", "wide"),
    ("song-09-an-trai-cay.jpg", "lilac", ["ĂN TRÁI", "CÂY"], "Yummy Fruits Song", FR[:4], "A", "happy"),
    ("song-10-ngu-ngon-nhe.jpg", "night", ["NGỦ NGON", "NHÉ"], "Lullaby", ["moon"], "B", "happy", False, (255, 225, 110)),
]

if __name__ == "__main__":
    import sys
    for j in JOBS:
        if len(sys.argv) < 2 or j[0].startswith(sys.argv[1]): print(thumb(*j))
