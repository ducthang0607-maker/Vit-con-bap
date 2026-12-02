"""Learning videos for Vịt Con Bắp. Usage: python3 videos.py <name> [--stills 1,2,3]"""
import sys
from bap import Seg, Video, render

# ------------------------------------------------------------------ builders
def item_seg(it, q, wait=2.2):
    veh = it["sprite"].startswith("veh:")
    ev = [("q", "vi", q, wait), ("nvi", "vi", it["vi"] + "!", 0.25), ("nen", "en", it["en"] + "!", 0.6)]
    if it.get("snd"): ev.append(("snd", "sfx", it["snd"], 0.35, 0.8))
    ev += [("bvi", "vi", it["say"], 0.3), ("ben", "en", it["big_en"] + "!", 0.6),
           ("rvi", "vi", it["rep"], 0.3), ("ren", "en", it.get("rep_en") or ", ".join([it["big_en"]] * 3) + "!", 1.1)]
    return Seg("item", ev, lead=1.0 if veh else 0.6, item=it)

def title_seg(title, sub, items, vi, en):
    return Seg("title", [("a", "vi", vi, 0.2), ("b", "en", en, 0.6)], lead=0.25, title=title, sub=sub, items=items)

def outro_seg(long=True, vi="Bé giỏi quá! Hôm nay bé học giỏi lắm!"):
    if long:
        ev = [("a", "vi", vi, 0.3), ("b", "en", "Great job!", 0.5),
              ("c", "vi", "Hẹn gặp lại các bạn trong bài học sau nhé! Tạm biệt!", 0.3), ("d", "en", "Bye bye!", 2.2)]
    else:
        ev = [("a", "vi", "Bé giỏi quá!", 0.2), ("b", "en", "Great job!", 0.3), ("d", "en", "Bye bye!", 1.6)]
    return Seg("outro", ev, lead=0.4)

def review_seg(items, qs, intro="Bây giờ, mình cùng ôn lại nhé!"):
    ev = [("intro", "vi", intro, 0.2), ("introen", "en", "Let's review!", 0.6)]
    for i, (iid, q, a, qen) in enumerate(qs):
        it = next(x for x in items if x["id"] == iid)
        ev += [(f"q{i}", "vi", q, 2.6), (f"a{i}", "vi", a, 0.25), (f"e{i}", "en", it.get("rev_en", it["en"]) + "!", 1.0)]
    return Seg("review", ev, lead=0.5, items=items, qs=qs)

def it(id, sprite, vi, en, color, big_vi, big_en, say, rep, rep_en=None, **kw):
    d = dict(id=id, sprite=sprite, vi=vi, en=en, color=color, big_vi=big_vi, big_en=big_en, say=say, rep=rep, rep_en=rep_en); d.update(kw); return d

# ------------------------------------------------------------------ 1. colors
COLORS = [
    it("apple", "fruit:apple", "Quả táo", "Apple", (225, 35, 45), "ĐỎ", "Red", "Quả táo có màu đỏ.", "Đỏ! Đỏ! Màu đỏ!", rlabel="ĐỎ • Red", rev_en="Red"),
    it("banana", "fruit:banana", "Quả chuối", "Banana", (240, 180, 0), "VÀNG", "Yellow", "Quả chuối có màu vàng.", "Vàng! Vàng! Màu vàng!", rlabel="VÀNG • Yellow", rev_en="Yellow"),
    it("orange", "fruit:orange", "Quả cam", "Orange", (255, 130, 0), "CAM", "Orange", "Quả cam có màu cam.", "Cam! Cam! Màu cam!", rlabel="CAM • Orange", rev_en="Orange"),
    it("watermelon", "fruit:watermelon", "Quả dưa hấu", "Watermelon", (45, 160, 60), "XANH LÁ", "Green", "Quả dưa hấu có màu xanh lá.", "Xanh lá! Xanh lá! Màu xanh lá!", rlabel="XANH LÁ • Green", rev_en="Green"),
    it("grapes", "fruit:grapes", "Chùm nho", "Grapes", (140, 60, 185), "TÍM", "Purple", "Chùm nho có màu tím.", "Tím! Tím! Màu tím!", rlabel="TÍM • Purple", rev_en="Purple"),
]
def colors(short=False):
    items = COLORS[:3] if short else COLORS
    segs = [title_seg("Bé Học Màu Sắc", "Learn Colors with Fruits", [c["sprite"] for c in COLORS],
                      "Bé ơi! Cùng vịt con Bắp học màu sắc nhé!", "Let's learn colors!")]
    segs += [item_seg(c, "Đây là quả gì nhỉ?" if c["id"] != "grapes" else "Còn đây là quả gì nhỉ?") for c in items]
    if not short:
        segs.append(review_seg(COLORS, [("banana", "Quả nào màu vàng nhỉ?", "Đúng rồi! Quả chuối màu vàng!", "Which one is yellow?"),
                                         ("apple", "Còn quả nào màu đỏ?", "Giỏi quá! Quả táo màu đỏ!", "Which one is red?"),
                                         ("grapes", "Quả nào màu tím nhỉ?", "Đúng rồi! Chùm nho màu tím!", "Which one is purple?"),
                                         ("watermelon", "Thế quả nào màu xanh lá?", "Tuyệt vời! Quả dưa hấu màu xanh lá!", "Which one is green?")]))
    segs.append(outro_seg(not short, "Bé giỏi quá! Hôm nay bé đã biết năm màu sắc rồi!"))
    return Video("01-mau-sac" + ("-short" if short else ""), segs, *((1080, 1920) if short else (1920, 1080)), theme="meadow",
                 header="Bé Học Màu Sắc • Learn Colors", music=dict(seed=11, bpm=100), needs=[c["sprite"] for c in COLORS])

# ------------------------------------------------------------------ 2. vehicles
VEH = [
    it("firetruck", "veh:firetruck", "Xe cứu hỏa", "Fire truck", (225, 45, 45), "O E O E", "Nee-naw", "Xe cứu hỏa kêu o e, o e!",
       "Xe cứu hỏa đi dập lửa! Giỏi quá!", "Fire truck! Fire truck!", snd="siren", reveal=0.6),
    it("police", "veh:police", "Xe cảnh sát", "Police car", (50, 110, 230), "Í O Í O", "Wee-woo", "Xe cảnh sát kêu í o, í o!",
       "Xe cảnh sát bảo vệ mọi người!", "Police car! Police car!", snd="police", reveal=0.6),
    it("bus", "veh:bus", "Xe buýt", "Bus", (255, 190, 20), "BÍP BÍP", "Beep beep", "Xe buýt kêu bíp bíp!",
       "Xe buýt chở các bạn đi học!", "Bus, bus, bus!", snd="horn", reveal=0.55, tcolor=(235, 145, 0)),
    it("excavator", "veh:excavator", "Máy xúc", "Excavator", (250, 180, 20), "RỪM RỪM", "Vroom vroom", "Máy xúc kêu rừm rừm!",
       "Máy xúc đào đất thật là giỏi!", "Dig, dig, dig!", snd="engine", reveal=0.55, tcolor=(225, 135, 0)),
    it("train", "veh:train", "Tàu hỏa", "Train", (225, 55, 60), "TU TU!", "Choo choo", "Tàu hỏa kêu tu tu, xình xịch xình xịch!",
       "Tàu hỏa chạy trên đường ray!", "Choo choo! Choo choo!", snd="train", reveal=0.25),
]
def vehicles(short=False):
    items = [VEH[0], VEH[2], VEH[4]] if short else VEH
    segs = [title_seg("Xe Gì Đây?", "Vehicles for Kids", [v["sprite"] for v in VEH], "Bé ơi! Xe gì đang tới thế nhỉ?", "Let's learn vehicles!")]
    segs += [item_seg(v, "Xe gì đây nhỉ?") for v in items]
    if not short:
        segs.append(review_seg(VEH, [("bus", "Xe nào kêu bíp bíp nhỉ?", "Đúng rồi! Xe buýt kêu bíp bíp!", "Which one goes beep beep?"),
                                     ("firetruck", "Xe nào đi dập lửa?", "Giỏi quá! Xe cứu hỏa đi dập lửa!", "Which one puts out fires?"),
                                     ("train", "Xe nào kêu tu tu?", "Đúng rồi! Tàu hỏa kêu tu tu!", "Which one goes choo choo?"),
                                     ("excavator", "Xe nào đào đất?", "Tuyệt vời! Máy xúc đào đất!", "Which one digs?")]))
    segs.append(outro_seg(not short, "Bé giỏi quá! Bé đã biết năm loại xe rồi!"))
    return Video("02-xe-co" + ("-short" if short else ""), segs, *((1080, 1920) if short else (1920, 1080)), theme="mint",
                 header="Xe Gì Đây? • Vehicles", music=dict(seed=21, bpm=112, key=2, prog="bounce", drums=True),
                 needs=[v["sprite"] for v in VEH] + ["wheel"], music_gain=0.13)

# ------------------------------------------------------------------ 3. animals
ANI = [
    it("cat", "animal:cat", "Con mèo", "Cat", (255, 165, 70), "MEO MEO", "Meow", "Con mèo kêu meo meo!", "Meo meo! Meo meo!", "Meow, meow!", talks=True, tcolor=(235, 120, 30)),
    it("dog", "animal:dog", "Con chó", "Dog", (200, 140, 90), "GÂU GÂU", "Woof woof", "Con chó kêu gâu gâu!", "Gâu gâu! Gâu gâu!", "Woof, woof!", talks=True, tcolor=(170, 100, 50)),
    it("cow", "animal:cow", "Con bò", "Cow", (255, 180, 190), "ỤM BÒ", "Moo", "Con bò kêu ụm bò!", "Ụm bò! Ụm bò!", "Moo, moo!", talks=True, tcolor=(90, 90, 105)),
    it("chicken", "animal:chicken", "Con gà trống", "Rooster", (235, 70, 60), "Ò Ó O", "Cock-a-doodle-doo", "Con gà trống gáy ò ó o!", "Ò ó o! Ò ó o!", "Cock-a-doodle-doo!", talks=True),
    it("pig", "animal:pig", "Con heo", "Pig", (245, 140, 165), "ỤT ỊT", "Oink oink", "Con heo kêu ụt ịt!", "Ụt ịt! Ụt ịt!", "Oink, oink!", talks=True, tcolor=(225, 90, 130)),
    it("goat", "animal:goat", "Con dê", "Goat", (190, 170, 150), "BE BE", "Baa", "Con dê kêu be be!", "Be be! Be be!", "Baa, baa!", talks=True, tcolor=(140, 110, 90)),
    it("frog", "animal:frog", "Con ếch", "Frog", (100, 190, 80), "ỘP ỘP", "Ribbit", "Con ếch kêu ộp ộp!", "Ộp ộp! Ộp ộp!", "Ribbit, ribbit!", talks=True, tcolor=(60, 150, 50)),
    it("duck", "duck:open:0", "Con vịt", "Duck", (255, 200, 40), "QUẠC QUẠC", "Quack quack", "Còn mình là vịt, mình kêu quạc quạc!", "Quạc quạc! Quạc quạc!", "Quack, quack!", talks=True, tcolor=(235, 150, 0), sprite_scale=0.9),
]
def animals(short=False):
    items = [ANI[0], ANI[1], ANI[4]] if short else ANI
    segs = [title_seg("Con Gì Kêu Thế?", "Animal Sounds", [a["sprite"] for a in ANI[:7]], "Bé ơi! Con gì đang kêu thế nhỉ?", "Let's learn animal sounds!")]
    segs += [item_seg(a, "Con gì đây nhỉ?" if a["id"] != "duck" else "Còn bạn này là ai nhỉ?") for a in items]
    if not short:
        rev = [ANI[i] for i in (0, 1, 2, 4, 6)]
        segs.append(review_seg(rev, [("dog", "Con nào kêu gâu gâu?", "Đúng rồi! Con chó kêu gâu gâu!", "Who says woof woof?"),
                                     ("frog", "Con nào kêu ộp ộp?", "Giỏi quá! Con ếch kêu ộp ộp!", "Who says ribbit?"),
                                     ("cow", "Con nào kêu ụm bò?", "Đúng rồi! Con bò kêu ụm bò!", "Who says moo?"),
                                     ("pig", "Còn con nào kêu ụt ịt?", "Tuyệt vời! Con heo kêu ụt ịt!", "Who says oink oink?")]))
    segs.append(outro_seg(not short, "Bé giỏi quá! Bé đã biết tiếng kêu của tám con vật rồi!"))
    v = Video("03-con-vat" + ("-short" if short else ""), segs, *((1080, 1920) if short else (1920, 1080)), theme="meadow",
              header="Con Gì Kêu Thế? • Animal Sounds", music=dict(seed=31, bpm=104, key=-3, prog="sweet"),
              needs=[a["sprite"] for a in ANI if a["sprite"].startswith("animal")])
    return v

# ------------------------------------------------------------------ 4. counting
VI_NUM = ["", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín", "mười"]
EN_NUM = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"]
COUNT = [(1, "duck", "con vịt", "duck"), (2, "fruit:apple", "quả táo", "apples"), (3, "animal:cat", "con mèo", "cats"),
         (4, "fruit:orange", "quả cam", "oranges"), (5, "shape:star", "ngôi sao", "stars"), (6, "animal:chicken", "con gà", "chickens"),
         (7, "shape:heart", "trái tim", "hearts"), (8, "fruit:banana", "quả chuối", "bananas"), (9, "animal:pig", "con heo", "pigs"),
         (10, "animal:frog", "con ếch", "frogs")]
NUM_COL = [(235, 64, 52), (255, 140, 0), (230, 170, 0), (60, 170, 70), (40, 140, 230), (150, 80, 200), (240, 90, 150),
           (20, 160, 160), (235, 64, 52), (255, 140, 0)]
def count_seg(n, sprite, noun, en_noun):
    w = VI_NUM[n]
    ev = [("nvi", "vi", f"Số {w}!", 0.3), ("nen", "en", EN_NUM[n] + "!", 0.5)]
    for i in range(1, n + 1): ev.append((f"c{i-1}", "vi", VI_NUM[i].capitalize() + "!", 0.18))
    en_sum = f"{EN_NUM[n]} {en_noun}!" if n > 1 else "One duck!"
    ev += [("sum", "vi", f"Có {w} {noun}!", 0.3), ("sumen", "en", en_sum, 1.0)]
    return Seg("count", ev, lead=0.5, n=n, sprite=sprite, color=NUM_COL[n - 1], en_word=EN_NUM[n],
               sum_label=f"{n} {noun} • {EN_NUM[n]} {en_noun if n > 1 else 'duck'}")
def counting(short=False):
    nums = COUNT[:5] if short else COUNT
    segs = [title_seg("Bé Học Đếm Số", "Count from 1 to 10", ["fruit:apple", "animal:cat", "shape:star", "animal:pig", "animal:frog"],
                      "Bé ơi! Cùng Bắp đếm từ một đến mười nhé!" if not short else "Bé ơi! Cùng Bắp đếm số nhé!", "Let's count!")]
    segs += [count_seg(*c) for c in nums]
    segs.append(outro_seg(not short, "Bé giỏi quá! Bé đã đếm được đến mười rồi!" if not short else "Bé giỏi quá!"))
    return Video("04-dem-so" + ("-short" if short else ""), segs, *((1080, 1920) if short else (1920, 1080)), theme="lilac",
                 header="Bé Học Đếm • Let's Count", music=dict(seed=41, bpm=96, key=5, prog="pop"),
                 needs=list({c[1] for c in COUNT if c[1] != "duck"}))

# ------------------------------------------------------------------ 5. shapes
SHP = [
    it("circle", "shape:circle", "Hình tròn", "Circle", (235, 60, 60), "HÌNH TRÒN", "Circle", "Hình tròn lăn tròn, lăn tròn!", "Tròn! Tròn! Hình tròn!", action="roll", reveal=0.1),
    it("square", "shape:square", "Hình vuông", "Square", (50, 130, 235), "HÌNH VUÔNG", "Square", "Hình vuông nhảy lên, nhảy lên!", "Vuông! Vuông! Hình vuông!", action="jump", reveal=0.1),
    it("triangle", "shape:triangle", "Hình tam giác", "Triangle", (60, 175, 80), "TAM GIÁC", "Triangle", "Hình tam giác xoay vòng, xoay vòng!", "Tam giác! Tam giác! Hình tam giác!", action="spin", reveal=0.1),
    it("rect", "shape:rect", "Hình chữ nhật", "Rectangle", (255, 140, 30), "CHỮ NHẬT", "Rectangle", "Hình chữ nhật trượt qua, trượt lại!", "Chữ nhật! Chữ nhật! Hình chữ nhật!", action="slide", reveal=0.1),
    it("star", "shape:star", "Ngôi sao", "Star", (240, 185, 10), "NGÔI SAO", "Star", "Ngôi sao lấp lánh, lấp lánh!", "Ngôi sao! Ngôi sao! Lấp lánh!", action="twinkle", reveal=0.1, tcolor=(230, 160, 0)),
    it("heart", "shape:heart", "Trái tim", "Heart", (240, 90, 150), "TRÁI TIM", "Heart", "Trái tim đập thình thịch, thình thịch!", "Trái tim! Trái tim! Bé yêu bố mẹ!", "Heart, heart, heart!", action="beat", reveal=0.1),
]
def shapes(short=False):
    items = [SHP[0], SHP[4], SHP[5]] if short else SHP
    segs = [title_seg("Bé Học Hình Khối", "Learn Shapes", [s["sprite"] for s in SHP], "Bé ơi! Cùng Bắp học hình khối nhé!", "Let's learn shapes!")]
    segs += [item_seg(s, "Đây là hình gì nhỉ?") for s in items]
    if not short:
        segs.append(review_seg(SHP, [("star", "Đâu là ngôi sao nhỉ?", "Đúng rồi! Đây là ngôi sao!", "Where is the star?"),
                                     ("circle", "Đâu là hình tròn?", "Giỏi quá! Đây là hình tròn!", "Where is the circle?"),
                                     ("triangle", "Đâu là hình tam giác?", "Đúng rồi! Hình tam giác!", "Where is the triangle?"),
                                     ("heart", "Còn trái tim ở đâu?", "Tuyệt vời! Đây là trái tim!", "Where is the heart?")]))
    segs.append(outro_seg(not short, "Bé giỏi quá! Bé đã biết sáu hình khối rồi!"))
    return Video("05-hinh-khoi" + ("-short" if short else ""), segs, *((1080, 1920) if short else (1920, 1080)), theme="sunset",
                 header="Bé Học Hình • Shapes", music=dict(seed=51, bpm=108, key=-1, prog="bounce"), needs=[s["sprite"] for s in SHP])

# ------------------------------------------------------------------ 6. Vietnamese fruits
# Bé trả lời được lâu hơn: dừng 3 giây sau mỗi câu hỏi (cách của Ms Rachel)
VNF = [
    it("mango", "fruit:mango", "Quả xoài", "Mango", (255, 175, 30), "NGỌT LỊM", "Sweet", "Quả xoài chín vàng, ăn ngọt lịm!",
       "Xoài! Xoài! Quả xoài!", "Mango, mango!", rlabel="QUẢ XOÀI • Mango", tcolor=(235, 130, 0)),
    it("dragonfruit", "fruit:dragonfruit", "Quả thanh long", "Dragon fruit", (232, 52, 125), "MÀU HỒNG", "Pink",
       "Quả thanh long vỏ màu hồng, có tai xanh xanh!", "Thanh long! Thanh long!", "Dragon fruit!", rlabel="THANH LONG • Dragon fruit"),
    it("coconut", "fruit:coconut", "Quả dừa", "Coconut", (80, 170, 60), "MÁT LẠNH", "Yummy", "Quả dừa có nước dừa mát lạnh! Uống ngon quá!",
       "Dừa! Dừa! Quả dừa!", "Coconut, coconut!", rlabel="QUẢ DỪA • Coconut", tcolor=(50, 140, 40)),
    it("starfruit", "fruit:starfruit", "Quả khế vàng", "Star fruit", (240, 200, 30), "NGÔI SAO", "A star", "Quả khế cắt ra, giống hình ngôi sao!",
       "Quả khế, quả khế, ngôi sao vàng!", "Star fruit!", rlabel="QUẢ KHẾ • Star fruit", tcolor=(225, 160, 0)),
    it("rambutan", "fruit:rambutan", "Quả chôm chôm", "Rambutan", (222, 45, 55), "CÓ LÔNG", "Hairy", "Quả chôm chôm màu đỏ, có lông mềm mềm!",
       "Chôm chôm! Chôm chôm!", "Rambutan, rambutan!", rlabel="CHÔM CHÔM • Rambutan"),
]
def vnfruits(short=False):
    items = [VNF[0], VNF[3], VNF[4]] if short else VNF
    segs = [title_seg("Trái Cây Việt Nam", "Vietnamese Fruits", [f["sprite"] for f in VNF],
                      "Bé ơi! Cùng Bắp đi chợ, xem trái cây Việt Nam nhé!", "Let's learn fruits!")]
    segs += [item_seg(f, "Đây là quả gì nhỉ? Bé nói to nào!", 3.0) for f in items]
    if not short:
        segs.append(review_seg(VNF, [("starfruit", "Quả nào giống ngôi sao nhỉ?", "Đúng rồi! Quả khế giống ngôi sao!", "Which one looks like a star?"),
                                     ("rambutan", "Quả nào có lông mềm mềm?", "Giỏi quá! Quả chôm chôm có lông!", "Which one is hairy?"),
                                     ("coconut", "Quả nào có nước mát lạnh?", "Đúng rồi! Quả dừa có nước mát!", "Which one has cool water?"),
                                     ("dragonfruit", "Quả nào màu hồng nhỉ?", "Tuyệt vời! Quả thanh long màu hồng!", "Which one is pink?"),
                                     ("mango", "Còn quả nào chín vàng, ngọt lịm?", "Đúng rồi! Quả xoài ngọt lịm!", "Which one is sweet and yellow?")]))
    segs.append(outro_seg(not short, "Bé giỏi quá! Bé đã biết năm loại trái cây Việt Nam rồi!"))
    return Video("06-trai-cay-viet-nam" + ("-short" if short else ""), segs, *((1080, 1920) if short else (1920, 1080)), theme="sunset",
                 header="Trái Cây Việt Nam • Fruits", music=dict(seed=61, bpm=102, key=3, prog="sweet"), needs=[f["sprite"] for f in VNF])

VIDEOS = {"vnfruits": vnfruits, "colors": colors, "vehicles": vehicles, "animals": animals, "counting": counting, "shapes": shapes}

if __name__ == "__main__":
    name = sys.argv[1]; short = name.endswith("_short"); base = name.replace("_short", "")
    v = VIDEOS[base](short)
    st = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")] if "--stills" in sys.argv else None
    r = render(v, st)
    print(r)
