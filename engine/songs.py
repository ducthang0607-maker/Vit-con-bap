"""Music videos for Vịt Con Bắp. Usage: python3 songs.py <song_id> [--v] [--stills 1,2,3] [--audio]"""
import math, random, sys, zlib, subprocess, os
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
import art, bap, sing
from bap import (Seg, Video, render, SR, mixin, midi, tone, musicbox, sfx, tts_all, paste, clamp, ease_out_back, ease_io,
                 BLUE, INK, OUT)
from sing import CHORDS, PROG, rhythm, compose_line, clean

# ---------------------------------------------------------------- extra sprites / theme
bap.MISC.update({
    "tooth": (art.draw_tooth, 500, 480, 6, (80, 50, 30)), "toothbrush": (art.draw_toothbrush, 500, 130, 5, (30, 60, 120)),
    "soap": (art.draw_soap, 400, 260, 6, (150, 60, 90)), "drop": (art.draw_drop, 120, 170, 4, (30, 80, 160)),
    "germ": (art.draw_germ, 300, 300, 6, (50, 90, 30)), "rainbow": (art.draw_rainbow, 900, 520, 0, None),
    "moon": (art.draw_moon, 400, 400, 6, (150, 110, 30)), "tree": (art.draw_tree, 500, 620, 6, (50, 70, 30)),
    "sun": (art.draw_sun, 400, 400, 6, (200, 120, 0)), "house": (art.draw_house, 500, 460, 6, (90, 50, 40)),
})
art.BG_THEMES["night"] = ((20, 28, 80), (70, 60, 140), (45, 85, 95), (35, 70, 85), False)
art.BG_THEMES["sky"] = ((120, 200, 255), (210, 240, 255), (150, 215, 110), (125, 200, 95), True)

def L(text, duck="dance", props=(), fx=()):
    return dict(text=text, duck=duck, props=list(props), fx=list(fx))

# ================================================================ the 10 songs
S = {}
C1 = [L("Quạc quạc quạc, quạc quạc quạc", "jump", fx=["notes"]),
      L("Bắp chào các bạn nhỏ xinh", "wave", fx=["hearts"]),
      L("Cùng học, cùng hát, cùng chơi", "dance", ["animal:cat@talk", "animal:frog@talk", "animal:pig@talk"]),
      L("Ngày nào cũng thật là vui", "spin", fx=["notes", "confetti"])]
S["vit-con-bap"] = dict(title="Vịt Con Bắp", sub="Bap the Duckling Song", theme="meadow", bpm=112, key=60, style="pop", drums=True,
    cover=["animal:cat", "animal:dog", "animal:pig", "animal:frog"], parts=[("intro", 2), ("verse", [
        L("Vịt con Bắp, vịt con Bắp", "wave", fx=["notes"]),
        L("Lông vàng óng như bắp non", "dance", ["shape:star@float", "shape:heart@float"], ["sparkle"]),
        L("Lạch bạch lạch bạch đi chơi", "walk", ["flower@float", "flower@float", "flower@float"]),
        L("Gặp ai cũng hát vang trời", "dance", ["animal:cat@talk", "animal:dog@talk", "animal:pig@talk"], ["notes"])]),
        ("chorus", C1), ("inst", 1), ("verse", [
        L("Một, hai, ba, Bắp đếm sao", "dance", ["shape:star@count"] * 3),
        L("Đỏ, vàng, xanh, tím, màu nào?", "dance", ["fruit:apple@count", "fruit:banana@count", "fruit:watermelon@count", "fruit:grapes@count"]),
        L("Con mèo kêu meo meo meo", "surprised", ["animal:cat@big@talk"]),
        L("Bắp kêu quạc quạc, bé theo!", "jump", fx=["notes"])]),
        ("chorus", C1), ("chorus", C1), ("verse", [L("^Bye ^bye!", "wave", fx=["hearts"])]), ("outro", 2)])

DD = [L("Dung dăng dung dẻ", "parade", fx=["notes"]), L("Dắt trẻ đi chơi", "parade", ["sun@rise"]),
      L("Đến ngõ nhà trời", "parade", ["rainbow@big"]), L("Lạy cậu lạy mợ", "parade_bow"),
      L("Cho cháu về quê", "parade", ["house@big"]), L("Cho dê đi học", "parade", ["animal:goat@talk", "backpack@bounce"]),
      L("Cho cóc ở nhà", "parade", ["animal:frog@talk", "house"]), L("Cho gà bới bếp", "parade", ["animal:chicken@peck"]),
      L("Ngồi xệp xuống đây", "parade_squat", fx=["confetti"])]
S["dung-dang-dung-de"] = dict(title="Dung Dăng Dung Dẻ", sub="Vietnamese Folk Rhyme", theme="sky", bpm=100, key=60, style="folk", drums=False,
    cover=["animal:goat", "animal:frog", "animal:chicken"], parts=[("intro", 2), ("verse", DD), ("inst", 1), ("verse", DD), ("outro", 2)])

C3 = [L("Xoạt xoạt xoạt, xoạt xoạt xoạt", "brush", fx=["bubbles"]),
      L("Răng trắng tinh, răng sạch bong", "dance", ["tooth@big@talk"], ["sparkle"]),
      L("Súc miệng nào, ọc ọc ọc", "dance", ["drop@count", "drop@count", "drop@count"]),
      L("Cười thật tươi, khoe răng xinh", "jump", ["tooth@talk"], ["hearts"])]
S["be-danh-rang"] = dict(title="Bé Đánh Răng", sub="Brush Your Teeth Song", theme="mint", bpm=108, key=60, style="pop", drums=True,
    cover=["tooth", "toothbrush"], parts=[("intro", 2), ("verse", [
        L("Ò ó o, trời sáng rồi", "wave", ["animal:chicken@talk", "sun@rise"]),
        L("Bé ơi dậy đánh răng thôi", "yawn", ["toothbrush@float"]),
        L("Bàn chải xinh, kem thơm thơm", "dance", ["toothbrush@bounce", "tooth@bounce"]),
        L("Chải lên chải xuống đều tay", "brush", ["tooth@talk"], ["bubbles"])]),
        ("chorus", C3), ("inst", 1), ("verse", [
        L("Tối đến trước khi đi ngủ", "dance", ["moon@rise"], ["stars"]),
        L("Bé lại đánh răng thật kỹ", "brush", fx=["bubbles"]),
        L("Răng khỏe mạnh, ăn thật ngon", "eat", ["fruit:apple@bounce", "fruit:banana@bounce", "fruit:orange@bounce"]),
        L("Bé cười vui, mẹ khen ngoan", "dance", ["shape:heart@bounce"] * 3, ["hearts"])]),
        ("chorus", C3), ("chorus", C3), ("verse", [L("^Brush, ^brush!", "brush", fx=["sparkle"])]), ("outro", 2)])

C4 = [L("Xoa xoa xoa, chà chà chà", "wash", fx=["bubbles"]),
      L("Vi trùng ơi, chạy đi thôi", "jump", ["germ@flee", "germ@flee", "germ@flee"]),
      L("Xả nước sạch, lau khô tay", "dance", ["drop@count"] * 3),
      L("Bé ăn ngon, bé khỏe ngay", "eat", ["fruit:apple@bounce", "fruit:orange@bounce"], ["hearts"])]
S["rua-tay"] = dict(title="Rửa Tay Sạch Sẽ", sub="Wash Your Hands", theme="sky", bpm=112, key=60, style="pop", drums=True,
    cover=["soap", "germ"], parts=[("intro", 2), ("verse", [
        L("Trước khi ăn, rửa tay nào", "wave", ["soap@talk"]),
        L("Mở vòi nước, nước chảy ào", "dance", ["drop@count"] * 4),
        L("Xoa xà phòng, bọt trắng tinh", "wash", ["soap@talk"], ["bubbles"]),
        L("Lòng bàn tay, mu bàn tay", "wash", fx=["bubbles"])]),
        ("chorus", C4), ("inst", 1), ("verse", [
        L("Đi chơi về, rửa tay nào", "surprised", ["germ@bounce", "germ@bounce"]),
        L("Vuốt ve mèo, rửa tay nào", "dance", ["animal:cat@talk", "soap@bounce"]),
        L("Đếm một hai ba bốn năm", "dance", ["shape:star@count"] * 5),
        L("Tay sạch rồi, bé vui cười", "jump", fx=["hearts", "sparkle"])]),
        ("chorus", C4), ("chorus", C4), ("verse", [L("^Wash, ^wash!", "wash", fx=["bubbles"])]), ("outro", 2)])

C5 = [L("La la la, la la la", "dance", ["animal:cat@talk", "animal:dog@talk", "animal:cow@talk", "animal:pig@talk"], ["notes"]),
      L("Nông trại ơi, vui quá đi", "jump", ["house@bounce", "tree@bounce"], ["notes"]),
      L("Bé hát theo, ai cũng vui", "dance", ["animal:chicken@talk", "animal:frog@talk", "animal:goat@talk"], ["hearts"]),
      L("La la la, la la la", "spin", fx=["notes", "confetti"])]
S["nong-trai-vui-ve"] = dict(title="Nông Trại Vui Vẻ", sub="Farm Animal Song", theme="meadow", bpm=116, key=60, style="pop", drums=True,
    cover=["animal:cow", "animal:pig", "animal:chicken", "animal:dog"], parts=[("intro", 2), ("verse", [
        L("Nông trại vui, nông trại vui", "dance", ["house@bounce", "tree@bounce"]),
        L("Có con mèo, meo meo meo", "dance", ["animal:cat@big@talk"]),
        L("Có con chó, gâu gâu gâu", "dance", ["animal:dog@big@talk"]),
        L("Có con bò, ụm bò bò", "dance", ["animal:cow@big@talk"])]),
        ("chorus", C5), ("inst", 1), ("verse", [
        L("Có con heo, ụt ịt ịt", "dance", ["animal:pig@big@talk"]),
        L("Có con gà, ò ó o", "dance", ["animal:chicken@big@peck"]),
        L("Có con dê, be be be", "dance", ["animal:goat@big@talk"]),
        L("Có con ếch, ộp ộp ộp", "jump", ["animal:frog@big@talk"])]),
        ("chorus", C5), ("chorus", C5), ("verse", [L("Quạc quạc!", "jump", fx=["confetti"])]), ("outro", 2)])

TREE = ["tree@at:0.62,0.55,1.5", "animal:cat@at:0.62,0.28,0.5@talk"]
C6 = [L("O e o e, o e o e", "jump", ["veh:firetruck@drive"]),
      L("Xe cứu hỏa tới rồi đây", "dance", ["veh:firetruck@at:0.25,0.62,1.0", "tree@at:0.75,0.52,1.4", "animal:cat@at:0.75,0.26,0.45@talk"]),
      L("Leo thang lên, đón mèo con", "dance", ["veh:firetruck@at:0.25,0.62,1.0", "tree@at:0.75,0.52,1.4", "animal:cat@at:0.5,0.40,0.45@talk"]),
      L("Mèo an toàn, vui quá đi!", "jump", ["animal:cat@big@talk"], ["hearts", "confetti"])]
S["xe-cuu-hoa"] = dict(title="Xe Cứu Hỏa", sub="Fire Truck Song", theme="mint", bpm=120, key=62, style="pop", drums=True,
    cover=["veh:firetruck", "animal:cat"], parts=[("intro", 2), ("verse", [
        L("Xe cứu hỏa màu đỏ tươi", "dance", ["veh:firetruck@drive"]),
        L("Thang thật dài, đèn sáng ngời", "dance", ["veh:firetruck@big"]),
        L("Mèo con kẹt trên cây cao", "surprised", TREE),
        L("Meo meo meo, cứu tớ nào!", "surprised", TREE)]),
        ("chorus", C6), ("inst", 1), ("verse", [
        L("Xe cảnh sát í o í o", "dance", ["veh:police@drive"]),
        L("Xe buýt kêu bíp bíp bíp", "dance", ["veh:bus@drive"]),
        L("Tàu hỏa chạy tu tu tu", "dance", ["veh:train@drive"]),
        L("Bé thích xe nào nhất nào?", "wave", ["veh:firetruck@bounce", "veh:police@bounce", "veh:bus@bounce"])]),
        ("chorus", C6), ("chorus", C6), ("verse", [L("^Bye ^bye!", "wave", ["veh:firetruck@bounce"])]), ("outro", 2)])

C7 = [L("Đỏ như táo, cam như cam", "dance", ["fruit:apple@count", "fruit:orange@count"], ["rainbowbg"]),
      L("Vàng như chuối, lá xanh xanh", "dance", ["fruit:banana@count", "fruit:watermelon@count"], ["rainbowbg"]),
      L("Xanh da trời, chàm và tím", "dance", ["drop@count", "fruit:grapes@count"], ["rainbowbg"]),
      L("Cầu vồng ơi, đẹp quá chừng!", "spin", ["rainbow@big"], ["hearts"])]
S["cau-vong-oi"] = dict(title="Cầu Vồng Ơi", sub="Rainbow Colors Song", theme="sky", bpm=100, key=60, style="sweet", drums=False,
    cover=["rainbow", "sun"], parts=[("intro", 2), ("verse", [
        L("Mưa rơi rồi, tí ta tí tách", "surprised", ["cloud@float", "cloud@float"], ["rain"]),
        L("Nắng lên rồi, cầu vồng ơi", "wave", ["sun@rise"]),
        L("Cầu vồng cong, bảy sắc màu", "dance", ["rainbow@big"], ["sparkle"]),
        L("Bé cùng đếm, màu gì nào?", "dance", ["rainbow@big"])]),
        ("chorus", C7), ("inst", 1), ("verse", [
        L("Cầu vồng ơi, ở trên cao", "wave", ["rainbow@big"]),
        L("Bắp muốn bay lên chơi nào", "jump", ["cloud@float", "cloud@float"]),
        L("Mây trắng bồng, gió hiu hiu", "dance", ["cloud@float", "cloud@float"]),
        L("Cùng cầu vồng, ta hát theo", "dance", ["rainbow@big"], ["notes"])]),
        ("chorus", C7), ("chorus", C7), ("verse", [L("^Rain ^bow!", "wave", ["rainbow@big"], ["confetti"])]), ("outro", 2)])

C8 = [L("Một ông sao, hai ông sao", "dance", ["shape:star@count"] * 2, ["stars"]),
      L("Ba ông sao, bốn ông sao", "dance", ["shape:star@count"] * 4, ["stars"]),
      L("Năm ông sao, sáu ông sao", "dance", ["shape:star@count"] * 6, ["stars"]),
      L("Bao nhiêu sao? Nhiều quá chừng!", "surprised", ["shape:star@float"] * 6, ["stars", "sparkle"])]
S["dem-sao"] = dict(title="Đếm Sao", sub="Counting Stars", theme="night", sleepy=True, bpm=92, key=58, style="sweet", drums=False,
    cover=["moon", "shape:star"], parts=[("intro", 2), ("verse", [
        L("Trời tối rồi, sao lấp lánh", "wave", ["moon@rise"], ["stars"]),
        L("Bắp và bé cùng đếm sao", "dance", ["moon@float"], ["stars"])]),
        ("chorus", C8), ("inst", 1), ("verse", [
        L("Ông trăng tròn mỉm cười xinh", "dance", ["moon@big"], ["stars"]),
        L("Sao lấp lánh như mắt mình", "surprised", ["shape:star@float"] * 3, ["stars", "sparkle"]),
        L("Đếm sao xong, ta ngủ thôi", "yawn", ["moon@float"], ["stars"]),
        L("Chúc bé ngoan ngủ ngon nhé", "sleep", ["moon@float"], ["stars", "zzz"])]),
        ("chorus", C8), ("verse", [L("^Good ^night!", "sleep", ["moon@float"], ["stars", "zzz"])]), ("outro", 2)])

C9 = [L("Măm măm măm, măm măm măm", "eat", ["fruit:apple@bounce", "fruit:banana@bounce", "fruit:orange@bounce", "fruit:grapes@bounce"]),
      L("Ăn trái cây, bé khỏe re", "jump", fx=["hearts"]),
      L("Ngày nào cũng ăn thật ngoan", "dance", ["fruit:watermelon@bounce", "fruit:apple@bounce"]),
      L("Bé lớn nhanh, cao thật cao", "grow", fx=["sparkle"])]
S["an-trai-cay"] = dict(title="Ăn Trái Cây", sub="Yummy Fruits Song", theme="lilac", bpm=112, key=60, style="pop", drums=True,
    cover=["fruit:apple", "fruit:banana", "fruit:grapes"], parts=[("intro", 2), ("verse", [
        L("Quả táo đỏ, ăn giòn giòn", "eat", ["fruit:apple@big@talk"]),
        L("Quả chuối vàng, ngọt ngon ngon", "eat", ["fruit:banana@big@talk"]),
        L("Quả cam tròn, mọng nước ghê", "eat", ["fruit:orange@big@talk"]),
        L("Chùm nho tím, bé mê mê", "eat", ["fruit:grapes@big@talk"])]),
        ("chorus", C9), ("inst", 1), ("verse", [
        L("Dưa hấu xanh, mát lạnh ghê", "eat", ["fruit:watermelon@big@talk"]),
        L("Rửa sạch trước, ăn sau nhé", "wash", ["drop@count"] * 3, ["bubbles"]),
        L("Ăn từ từ, nhai thật kỹ", "eat", ["fruit:apple@bounce"]),
        L("Bé khỏe mạnh, mẹ vui ghê", "dance", ["shape:heart@bounce"] * 3, ["hearts"])]),
        ("chorus", C9), ("chorus", C9), ("verse", [L("^Yum ^yum!", "eat", ["fruit:apple@bounce", "fruit:banana@bounce"])]), ("outro", 2)])

C10 = [L("À ơi à, à ơi à", "sleep", ["moon@float"], ["stars", "zzz"]),
       L("Vịt con Bắp cũng ngủ rồi", "sleep", ["moon@float"], ["stars", "zzz"]),
       L("Ngủ ngon nhé, bé yêu ơi", "sleep", ["shape:heart@float"], ["stars", "zzz"]),
       L("Mai thức dậy, nắng tươi cười", "sleep", ["sun@float"], ["stars", "zzz"])]
S["ngu-ngon-nhe"] = dict(title="Ngủ Ngon Nhé", sub="Lullaby for Little Ones", theme="night", sleepy=True, bpm=72, key=57, style="lull", drums=False,
    cover=["moon", "shape:star"], parts=[("intro", 2), ("verse", [
        L("Ông trăng lên, trời tối rồi", "wave", ["moon@rise"], ["stars"]),
        L("Gió hiu hiu, lá ru hời", "dance", ["tree@float"], ["stars"]),
        L("Bé nhắm mắt, ngủ ngoan nào", "yawn", ["moon@float"], ["stars"]),
        L("Mơ thật đẹp, ngàn vì sao", "dance", ["shape:star@count"] * 3, ["stars"])]),
        ("chorus", C10), ("inst", 1), ("chorus", C10), ("verse", [L("^Good ^night!", "sleep", ["moon@float"], ["stars", "zzz"])]), ("outro", 2)])

ORDER = ["vit-con-bap", "dung-dang-dung-de", "be-danh-rang", "rua-tay", "nong-trai-vui-ve", "xe-cuu-hoa", "cau-vong-oi", "dem-sao",
         "an-trai-cay", "ngu-ngon-nhe"]

# ================================================================ audio
def tokens(text):
    out = []
    for w in text.split():
        en = w.startswith("^"); c = clean(w.lstrip("^"))
        if c: out.append(("en" if en else "vi", c, w.lstrip("^")))
    return out

def norm_chord(key, name):
    return [key + x for x in CHORDS[name]]

def reverb(x, wet=0.16, length=1.3, seed=3):
    n = int(length * SR); t = np.arange(n) / SR
    ir = np.random.default_rng(seed).standard_normal(n) * np.exp(-t / 0.32); ir[0] = 0; ir /= np.abs(ir).sum() / 3
    N = 1 << int(np.ceil(np.log2(len(x) + n)))
    y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[: len(x)]
    return (x + wet * y / (np.abs(y).max() + 1e-9) * np.abs(x).max()).astype(np.float32)

_ks = {}
def pluck(m, dur=0.9, vol=1.0, bright=0.5):
    """Karplus-Strong plucked string (ukulele-ish)"""
    key = (m, round(dur, 2))
    if key not in _ks:
        f = midi(m); N = max(2, int(round(SR / f))); total = int(dur * SR)
        rng = np.random.default_rng(m); buf = rng.uniform(-1, 1, N).astype(np.float32)
        buf = np.convolve(buf, [0.5, 0.5], "same").astype(np.float32)
        out = np.empty(total + N, np.float32); out[:N] = buf; i = N
        while i < total:
            prev = out[i - N:i]; nxt = 0.5 * (prev + np.roll(prev, 1)) * 0.996
            k = min(N, total - i); out[i:i + k] = nxt[:k]; i += k
        y = out[:total] * np.exp(-np.arange(total) / SR * 2.5)
        _ks[key] = (y / (np.abs(y).max() + 1e-9)).astype(np.float32)
    return _ks[key] * vol

def shaker(vol=1.0):
    x = bap.noise(0.07, 11); x = x - bap.lowpass(x, 3)
    return (x * np.exp(-np.arange(len(x)) / SR * 60) * 0.12 * vol).astype(np.float32)

def crash():
    x = bap.noise(1.6, 21); x = x - bap.lowpass(x, 2)
    return (x * np.exp(-np.arange(len(x)) / SR * 2.5) * 0.18).astype(np.float32)

def detune(y, cents):
    f = 2 ** (cents / 1200); idx = np.arange(0, len(y) - 1, f)
    return np.interp(idx, np.arange(len(y)), y).astype(np.float32)

VOICE_MODES = {
    # name: (lang, key shift for whole song, vocal octave shift, formant alpha, keep)
    "female": ("vi", 0, 0, 1.0, 0.7),
    "cartoon": ("vi", 5, 0, 1.17, 0.6),
    "male": ("vim", 0, -12, 1.0, 0.7),
}
DEFAULT_VOICE = "female"
SING_V2 = True

def build_song(song, voice=None):
    voice = voice or song.get("voice") or DEFAULT_VOICE
    key, bpm, style = song["key"], song["bpm"], song["style"]
    if voice in ("cartoon", "choir"): key += 5
    e = 60 / bpm / 2; bar = 8 * e; beat = 2 * e
    rnd = random.Random(zlib.crc32(song["title"].encode()))
    allt = [(l_, c) for kind, p in song["parts"] if isinstance(p, list) for ln in p for (l_, c, _) in tokens(ln["text"])]
    if voice in ("male", "duet"): allt += [("vim", c) for l_, c in allt if l_ == "vi"]
    tts_all(allt)
    progs = {"verse": PROG["folk" if style == "folk" else "lull" if style == "lull" else "verse"],
             "chorus": PROG["folk" if style == "folk" else "lull" if style == "lull" else "chorus"]}
    t = 0.4; lines = []; bars = []; melody = {}; notes_played = []; prev = None; vocals = []
    for kind, p in song["parts"]:
        if not isinstance(p, list):
            for b in range(p): bars.append((t, progs["verse"][b % 4], kind)); t += bar
            continue
        bi = 0; prog = progs["chorus" if kind == "chorus" else "verse"]
        for ln in p:
            tk = tokens(ln["text"]); r = rhythm(len(tk)); nb = max(1, math.ceil(sum(r) / 8))
            chords = [prog[(bi + j) % 4] for j in range(nb)]
            if ln["text"] not in melody:
                syl = [("^" + c) if l_ == "en" else c for l_, c, _ in tk]
                melody[ln["text"]] = compose_line([s if not s.startswith("^") else "en:" + s for s in syl], key, key - 5, key + 7,
                                                  None, rnd, prev, end_on=CHORDS[chords[-1]])
            mel = melody[ln["text"]]; toks = []; ts = t; li = len(lines)
            for (lang, c, disp), n, d in zip(tk, mel, r):
                dur = d * e * 0.92
                vocals.append((ts, lang, c, n, dur, prev, kind, li, d)); notes_played.append((ts, n, d * e)); toks.append((ts, d * e)); prev = n; ts += d * e
            lines.append(dict(t0=t, t1=t + nb * bar, toks=toks, section=kind, **ln))
            for j in range(nb): bars.append((t + j * bar, chords[j], kind))
            t += nb * bar; bi += nb
    total = t + 1.2; n = int(total * SR) + SR
    vo = np.zeros(n, np.float32)
    sung_notes = []
    def voc(mode, lang, c, note, dur, pv, gain=1.0, at=0.0):
        vl, _, octv, alpha, keep = VOICE_MODES[mode]
        if lang == "en": vl, keep = "en", 0.35
        pvn = None if pv is None else pv + octv
        if SING_V2:
            y = sing.sing2(vl, c, note + octv, dur * 1.06, pvn, alpha=alpha, keep=0.08 if lang != "en" else 0.15)
            mixin(vo, y, at, gain)
            if mode != "cartoon" or voice != "choir":   # double-track for a produced, sung sound
                mixin(vo, detune(y, 7), at + 0.021, gain * 0.33)
        else:
            y = sing.sing(vl, c, note + octv, dur, pvn, alpha=alpha, keep=keep)
            mixin(vo, y, at, gain)
        sung_notes.append((at, at + dur, note + octv)); return y
    for ts, lang, c, note, dur, pv, kind, li, d in vocals:
        if voice in ("female", "cartoon", "male"):
            voc(voice, lang, c, note, dur, pv, 1.0, ts)
        elif voice == "duet":   # verse lines alternate her/him, chorus together (him an octave below)
            if kind == "chorus":
                voc("female", lang, c, note, dur, pv, 0.85, ts); voc("male", lang, c, note, dur, pv, 0.7, ts)
            else:
                voc("female" if li % 2 == 0 else "male", lang, c, note, dur, pv, 1.0, ts)
        elif voice == "choir":  # kids' choir: cartoon lead + detuned/delayed doubles, octave sparkle on chorus
            y = voc("cartoon", lang, c, note, dur, pv, 0.8, ts)
            mixin(vo, detune(y, 14), ts + 0.018, 0.5); mixin(vo, detune(y, -12), ts + 0.031, 0.45)
            if kind == "chorus": mixin(vo, detune(y, 7), ts + 0.012, 0.35)
    vo = reverb(vo / (np.abs(vo).max() + 1e-9) * 0.8, wet=0.22 if voice == "choir" else 0.16)
    acc = np.zeros(n, np.float32)
    first_chorus = next((melody[l["text"]] for l in lines if l["section"] == "chorus"), None) or next(iter(melody.values()))
    for tb, ch, kind in bars:
        ct = norm_chord(key, ch); root = 36 + (ct[0] % 12)
        tones = sorted(60 + ((x - 60) % 12) for x in ct)
        if style == "lull":
            mixin(acc, tone(midi(root), 3.0, 1.0, 0.5, 0.02), tb)
            for i in range(8):
                nn = tones[[0, 1, 2, 1, 0, 1, 2, 1][i]] + (12 if i in (2, 6) else 0)
                mixin(acc, musicbox(midi(nn), 1.2, 0.35), tb + i * e)
        elif song.get("arr", "v2") == "v2" and style in ("pop", "sweet"):
            # bass groove (eighths): root . root 5th | root . 5th oct
            for pos, iv, ln_ in [(0, 0, 1.5), (3, 0, 0.5), (4, 7, 0.9), (6, 12, 0.4), (7, 7, 0.4)]:
                mixin(acc, tone(midi(root + iv), ln_ + 0.3, 4.5, 0.55, 0.08), tb + pos * e)
            # ukulele strum D-DU-UDU
            strum = sorted(tones + [tones[0] + 12])
            for pos, down, g in [(0, True, 0.5), (2, True, 0.42), (3, False, 0.3), (5, False, 0.32), (6, True, 0.42), (7, False, 0.3)]:
                order = strum if down else strum[::-1]
                for j, m in enumerate(order): mixin(acc, pluck(m, 0.7, g * 0.5), tb + pos * e + j * 0.011)
            if song["drums"]:
                for pos in (0, 3, 4): mixin(acc, sfx("kick"), tb + pos * e, 0.6)
                for pos in (2, 6): mixin(acc, sfx("snare"), tb + pos * e, 0.45)
                for pos in range(8): mixin(acc, sfx("hat"), tb + pos * e, 0.55 if pos % 2 else 0.3)
                if kind == "chorus":
                    for pos in (2, 6): mixin(acc, sfx("clap"), tb + pos * e, 0.55)
            for pos in range(16): mixin(acc, shaker(1.0 if pos % 4 == 2 else 0.55), tb + pos * e / 2)
        else:
            mixin(acc, tone(midi(root), 1.0, 3.0, 0.6, 0.05), tb)
            mixin(acc, tone(midi(root + 7), 0.9, 3.0, 0.45, 0.05), tb + 2 * beat)
            for bi_ in (1, 3):
                for j, m in enumerate(tones): mixin(acc, tone(midi(m), 0.4, 8, 0.16, 0.35), tb + bi_ * beat + j * 0.012)
            if style in ("sweet", "folk"):
                for bi_ in range(4): mixin(acc, musicbox(midi(tones[(bi_ + 1) % 3] + 12), 0.8, 0.10), tb + bi_ * beat + e)
            if song["drums"]:
                for bi_ in range(4):
                    mixin(acc, sfx("kick" if bi_ % 2 == 0 else "snare"), tb + bi_ * beat, 0.55 if bi_ % 2 == 0 else 0.4)
                    mixin(acc, sfx("hat"), tb + bi_ * beat + e, 0.7); mixin(acc, sfx("hat"), tb + bi_ * beat, 0.35)
                if kind == "chorus":
                    for bi_ in (1, 3): mixin(acc, sfx("clap"), tb + bi_ * beat, 0.5)
            elif style == "folk":
                for bi_ in range(4): mixin(acc, sfx("hat"), tb + bi_ * beat, 0.8)
        if kind in ("intro", "inst", "outro"):
            for i, nn in enumerate(first_chorus[:8]): mixin(acc, musicbox(midi(nn + 12), 0.9, 0.45), tb + i * e)
    v2 = song.get("arr", "v2") == "v2" and style in ("pop", "sweet")
    for ts, nn, d in notes_played: mixin(acc, musicbox(midi(nn + 12), min(1.2, d + 0.3), (0.10 if v2 else 0.18) if style != "lull" else 0.25), ts)
    if v2:
        prevk = None
        for tb, ch, kind in bars:
            if kind != prevk and kind in ("verse", "chorus") and song["drums"]: mixin(acc, crash(), tb, 0.8)
            prevk = kind
        pent = [key + 12 + x for x in (0, 2, 4, 7, 9, 12, 14, 16)]
        rr = random.Random(5)
        for ln in lines:
            last_ts, last_d = ln["toks"][-1]
            if last_d >= 3.5 * e:
                st = rr.randint(0, 4)
                for i, k in enumerate([st, st + 1, st + 2] if rr.random() < 0.5 else [st + 2, st + 1, st + 3]):
                    mixin(acc, musicbox(midi(pent[min(k, 7)] + 12), 0.7, 0.32), last_ts + last_d * 0.45 + i * e * 0.5)
    fade = int(1.5 * SR); acc[-fade:] *= np.linspace(1, 0, fade)
    acc = acc / (np.abs(acc).max() + 1e-9) * (0.34 if style != "lull" else 0.42)
    return dict(vo=vo, acc=acc, lines=lines, bars=bars, total=total, beat=beat, e=e, notes=sung_notes)

# ================================================================ v3 arrangement: genres, dynamics, hooks, harmony, SFX
GENRE = {  # id: (genre, bpm, lead voice)
    "vit-con-bap": ("pop", 116, "female"), "dung-dang-dung-de": ("march", 108, "duet"), "be-danh-rang": ("disco", 118, "female"),
    "rua-tay": ("reggae", 100, "female"), "nong-trai-vui-ve": ("country", 128, "duet"), "xe-cuu-hoa": ("rock", 126, "male"),
    "cau-vong-oi": ("sweet", 100, "female"), "dem-sao": ("sweet", 88, "female"), "an-trai-cay": ("latin", 104, "duet"),
    "ngu-ngon-nhe": ("lull", 72, "female")}
for _k in S: S[_k]["id"] = _k
UPBEAT = {"pop", "march", "disco", "reggae", "country", "rock", "latin"}

RT = {1: [[8]], 2: [[4, 4], [2, 6]], 3: [[2, 2, 4], [1, 1, 6]], 4: [[2, 2, 2, 2], [1, 1, 2, 4], [3, 1, 2, 2]],
      5: [[1, 1, 2, 2, 2], [2, 1, 1, 2, 2], [1, 1, 1, 1, 4]],
      6: [[2, 2, 2, 2, 4, 4], [1, 1, 2, 2, 2, 8], [2, 1, 1, 2, 2, 8], [1, 2, 1, 2, 2, 8]],
      7: [[2, 2, 2, 2, 2, 2, 4], [1, 1, 2, 1, 1, 2, 8], [2, 1, 1, 2, 1, 1, 8]],
      8: [[2, 2, 1, 1, 2, 2, 2, 4], [1, 1, 1, 1, 2, 2, 4, 4], [1, 1, 2, 1, 1, 2, 4, 4]], 9: [[1, 1, 2, 1, 1, 2, 2, 2, 4]]}
def pick_rhythm(n, kind, li):
    opts = RT.get(n) or [rhythm(n)]
    if kind == "chorus": return opts[min(len(opts) - 1, 2 if li % 2 == 0 else 1)]
    return opts[min(len(opts) - 1, li % 2)]

MAJ = [0, 2, 4, 5, 7, 9, 11]
def third_above(n, key):
    pc = (n - key) % 12; deg = min(range(7), key=lambda i: abs(MAJ[i] - pc))
    t = MAJ[(deg + 2) % 7] + (12 if deg + 2 >= 7 else 0)
    return n - pc + t

# ---------------- extra instruments / sfx
def saw(m, dur, vol=1.0, decay=3.0):
    t = np.arange(int(dur * SR)) / SR; f = midi(m); y = np.zeros(len(t), np.float32)
    for k in range(1, 14):
        if k * f > 9000: break
        y += np.sin(2 * np.pi * k * f * t * (1 + 0.0015 * (k % 3))) / k
    y = np.tanh(1.8 * y) * np.exp(-t * decay) * bap.env_ar(len(t), 0.004, 0.03)
    return (y * vol * 0.5).astype(np.float32)
def power(m, dur, vol=1.0): return saw(m, dur, vol, 5) + saw(m + 7, dur, vol * 0.8, 5) + saw(m + 12, dur, vol * 0.5, 5)
def brass(m, dur, vol=1.0):
    t = np.arange(int(dur * SR)) / SR; f = midi(m)
    y = sum(np.sin(2 * np.pi * k * f * t) * (0.8 ** k) for k in range(1, 8)) * bap.env_ar(len(t), 0.02, 0.06) * np.exp(-t * 1.5)
    return (y * vol * 0.35).astype(np.float32)
def whistle(m, dur, vol=1.0):
    t = np.arange(int(dur * SR)) / SR; f = midi(m) * 2 ** (0.25 / 12 * np.sin(2 * np.pi * 5.5 * t) * np.clip(t / 0.25, 0, 1))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.08 * bap.lowpass(bap.noise(dur, int(m)), 4)
    return (y * bap.env_ar(len(t), 0.03, 0.08) * vol * 0.45).astype(np.float32)
def marimba(m, dur=0.5, vol=1.0): return tone(midi(m), dur, 7, vol, 0.55)
def openhat(vol=1.0):
    x = bap.noise(0.28, 31); x = x - bap.lowpass(x, 2)
    return (x * np.exp(-np.arange(len(x)) / SR * 14) * 0.16 * vol).astype(np.float32)
def pad(ms, dur, vol=1.0):
    t = np.arange(int(dur * SR)) / SR; y = np.zeros(len(t), np.float32)
    for m in ms:
        for dt in (-0.07, 0.07): y += np.sin(2 * np.pi * midi(m) * (1 + dt / 100) * t)
    return (y * bap.env_ar(len(t), 0.6, 0.8) * vol * 0.06).astype(np.float32)

_sx = {}
def sx(name):
    if name in _sx: return _sx[name]
    t = lambda d: np.arange(int(d * SR)) / SR
    if name == "quack":
        x = t(0.17); f = 560 * (360 / 560) ** (x / 0.17); ph = 2 * np.pi * np.cumsum(f) / SR; y = np.zeros(len(x))
        for k in range(1, 12): y += np.sin(k * ph) / k * (np.exp(-((k * 470 - 1300) / 700) ** 2) + 0.25)
        out = np.tanh(2 * y) * bap.env_ar(len(x), 0.01, 0.05) * 0.5
    elif name == "swish":
        x = t(0.26); n_ = bap.noise(0.26, 41); n_ = n_ - bap.lowpass(n_, 3); out = n_ * np.sin(np.pi * x / 0.26) ** 2 * 0.35
    elif name == "chomp":
        x = t(0.18); out = np.sin(2 * np.pi * 120 * x) * np.exp(-x * 30) * 0.7 + bap.noise(0.18, 3) * np.exp(-x * 60) * 0.2
    elif name == "sticks":
        x = t(0.05); n_ = bap.noise(0.05, 8); out = (n_ - bap.lowpass(n_, 2)) * np.exp(-x * 90) * 0.6 + np.sin(2 * np.pi * 2500 * x) * np.exp(-x * 80) * 0.3
    else:
        out = sfx(name)
    _sx[name] = np.asarray(out, np.float32); return _sx[name]
TRIG = {"quạc": ("quack", 0.30), "xoạt": ("swish", 0.5), "ọc": ("bubble", 0.5), "măm": ("chomp", 0.5), "chà": ("swish", 0.4),
        "xoa": ("swish", 0.35), "bíp": ("pop", 0.3), "tách": ("bubble", 0.35), "ộp": ("boing", 0.18)}
LINE_SFX = {"O e o e, o e o e": ("siren", 0.35), "Xe cảnh sát í o í o": ("police", 0.3), "Tàu hỏa chạy tu tu tu": ("train", 0.35),
            "Mở vòi nước, nước chảy ào": ("whoosh", 0.4)}

def accomp_bar(acc, tb, ch, kind, genre, key, e, fill=False, first=False, drums=True):
    ct = [key + x for x in CHORDS[ch]]; root = 36 + (ct[0] % 12)
    tones = sorted(60 + ((x - 60) % 12) for x in ct); full = kind in ("chorus", "inst")
    if first and kind in ("verse", "chorus") and genre != "lull": mixin(acc, crash(), tb, 0.8)
    if genre == "lull":
        mixin(acc, tone(midi(root), 3.0, 1.0, 0.5, 0.02), tb); mixin(acc, pad(tones, 8 * e + 0.6, 1.0), tb)
        for i in range(8): mixin(acc, musicbox(midi(tones[[0, 1, 2, 1, 0, 1, 2, 1][i]] + (12 if i in (2, 6) else 0)), 1.2, 0.33), tb + i * e)
        return
    if genre == "sweet":
        mixin(acc, tone(midi(root), 2.0, 1.5, 0.55, 0.05), tb); mixin(acc, tone(midi(root + 7), 1.5, 2, 0.4, 0.05), tb + 4 * e)
        arp = [tones[0], tones[1], tones[2], tones[0] + 12, tones[2], tones[1], tones[2], tones[0] + 12]
        for i, m in enumerate(arp): mixin(acc, pluck(m, 0.9, 0.28), tb + i * e)
        if full: mixin(acc, pad(tones, 8 * e + 0.5, 1.2), tb)
        if drums:
            for pos in (0, 4): mixin(acc, sfx("kick"), tb + pos * e, 0.35)
            for pos in (2, 6): mixin(acc, sx("sticks"), tb + pos * e, 0.5)
            for pos in range(16): mixin(acc, shaker(0.8 if pos % 2 else 0.45), tb + pos * e / 2)
        return
    if genre == "pop":
        for pos, iv, ln_ in [(0, 0, 1.5), (3, 0, 0.5), (4, 7, 0.9), (6, 12, 0.4), (7, 7, 0.4)]:
            mixin(acc, tone(midi(root + iv), ln_ + 0.3, 4.5, 0.55, 0.08), tb + pos * e)
        strum = sorted(tones + [tones[0] + 12])
        pat = [(0, 1, .5), (2, 1, .42), (3, 0, .3), (5, 0, .32), (6, 1, .42), (7, 0, .3)] if full else [(0, 1, .45), (3, 0, .3), (4, 1, .38), (6, 0, .3)]
        for pos, down, g in pat:
            for j, m in enumerate(strum if down else strum[::-1]): mixin(acc, pluck(m, 0.7, g * 0.5), tb + pos * e + j * 0.011)
        if drums:
            for pos in ((0, 3, 4) if full else (0, 4)): mixin(acc, sfx("kick"), tb + pos * e, 0.6)
            for pos in (2, 6): mixin(acc, sfx("snare") if full else sx("sticks"), tb + pos * e, 0.45)
            for pos in range(8): mixin(acc, sfx("hat"), tb + pos * e, (0.55 if pos % 2 else 0.3) * (1 if full else 0.6))
            if full:
                for pos in (2, 6): mixin(acc, sfx("clap"), tb + pos * e, 0.5)
        for pos in range(16): mixin(acc, shaker(1.0 if pos % 4 == 2 else 0.5), tb + pos * e / 2)
    elif genre == "march":
        mixin(acc, brass(root + 12, 2 * e, 0.9), tb); mixin(acc, brass(root + 19, 2 * e, 0.8), tb + 4 * e)
        for pos in (2, 6):
            for m in tones: mixin(acc, brass(m, 1.2 * e, 0.35), tb + pos * e)
        if drums:
            for pos in (0, 4): mixin(acc, sfx("kick"), tb + pos * e, 0.55)
            for pos in ((2, 3, 6, 6.5, 7) if full else (2, 6)): mixin(acc, sfx("snare"), tb + pos * e, 0.32)
            if full:
                for pos in range(8): mixin(acc, sfx("hat"), tb + pos * e, 0.35)
    elif genre == "disco":
        for pos in range(8): mixin(acc, tone(midi(root + (12 if pos % 2 else 0)), 0.35, 6, 0.55, 0.1), tb + pos * e)
        for pos in ((1.5, 3, 5.5, 7) if full else (3, 7)):
            for m in tones: mixin(acc, saw(m, 0.18, 0.18, 12), tb + pos * e)
        if drums:
            for pos in (0, 2, 4, 6): mixin(acc, sfx("kick"), tb + pos * e, 0.6)
            for pos in (2, 6): mixin(acc, sfx("clap") if full else sfx("snare"), tb + pos * e, 0.5)
            for pos in (1, 3, 5, 7): mixin(acc, openhat(1.0 if full else 0.6), tb + pos * e)
    elif genre == "reggae":
        mixin(acc, tone(midi(root), 1.0, 2.5, 0.6, 0.05), tb); mixin(acc, tone(midi(root + 7), 0.4, 5, 0.45, 0.05), tb + 3 * e)
        mixin(acc, tone(midi(root + 12), 0.3, 6, 0.4, 0.05), tb + 4.5 * e); mixin(acc, tone(midi(root), 0.6, 3, 0.5, 0.05), tb + 6 * e)
        for pos in (1, 3, 5, 7):
            for j, m in enumerate(tones): mixin(acc, pluck(m + 12, 0.15, 0.28), tb + pos * e + j * 0.006)
        if full:
            for pos in (1, 5): mixin(acc, marimba(tones[2] + 12, 0.4, 0.15), tb + pos * e)
        if drums:
            mixin(acc, sfx("kick"), tb + 4 * e, 0.6); mixin(acc, sx("sticks"), tb + 4 * e, 0.7)
            for pos in range(8): mixin(acc, sfx("hat"), tb + pos * e, 0.4 if pos % 2 else 0.25)
    elif genre == "country":
        mixin(acc, tone(midi(root), 0.9, 4, 0.6, 0.06), tb); mixin(acc, tone(midi(root + 7), 0.9, 4, 0.5, 0.06), tb + 4 * e)
        for pos in (2, 6):
            for j, m in enumerate(tones): mixin(acc, pluck(m, 0.25, 0.35), tb + pos * e + j * 0.008)
        roll = [tones[0] + 12, tones[1] + 12, tones[2] + 12, tones[0] + 24]
        for i in range(16 if full else 8):
            mixin(acc, pluck(roll[(i * (3 if full else 2)) % 4], 0.35, 0.2), tb + i * e * (0.5 if full else 1))
        if drums:
            for pos in (0, 4): mixin(acc, sfx("kick"), tb + pos * e, 0.5)
            for pos in (2, 6): mixin(acc, sfx("snare"), tb + pos * e, 0.35)
            for pos in range(16): mixin(acc, shaker(0.9 if pos % 2 else 0.5), tb + pos * e / 2)
            if full:
                for pos in (2, 6): mixin(acc, sfx("clap"), tb + pos * e, 0.45)
    elif genre == "rock":
        for pos in range(8):
            mixin(acc, power(root + 12, (0.22 if pos else 0.4) if full else 0.15, 0.35 if pos == 0 else 0.22), tb + pos * e)
            mixin(acc, tone(midi(root), 0.3, 6, 0.55, 0.15), tb + pos * e)
        if drums:
            for pos in (0, 3, 4): mixin(acc, sfx("kick"), tb + pos * e, 0.7)
            for pos in (2, 6): mixin(acc, sfx("snare"), tb + pos * e, 0.6)
            for pos in range(8): mixin(acc, openhat(0.5) if full and pos % 2 else sfx("hat"), tb + pos * e, 0.5)
    elif genre == "latin":
        for pos, iv in [(0, 0), (1.5, 0), (4, 7), (5.5, 7)]: mixin(acc, tone(midi(root + iv), 0.45, 5, 0.6, 0.08), tb + pos * e)
        arp = [tones[0], tones[2], tones[1], tones[2], tones[0] + 12, tones[2], tones[1], tones[2]]
        for i, m in enumerate(arp): mixin(acc, marimba(m + 12, 0.45, 0.32 if i % 2 == 0 else 0.22), tb + i * e)
        if drums:
            for pos in (0, 2, 4, 6): mixin(acc, sfx("kick"), tb + pos * e, 0.55)
            for pos in (1.5, 3, 5.5, 7): mixin(acc, sfx("snare"), tb + pos * e, 0.38)
            for pos in range(16): mixin(acc, shaker(0.9 if pos % 2 else 0.4), tb + pos * e / 2)
    if fill and drums:
        for i in range(8): mixin(acc, sfx("snare"), tb + 4 * e + i * e / 2, 0.18 + 0.05 * i)

def build_song(song, voice=None):
    sid = song.get("id"); genre, bpm, lead = GENRE.get(sid, ("pop", song["bpm"], "female"))
    voice = voice or lead
    key, style = song["key"], song["style"]
    if voice in ("cartoon", "choir"): key += 5
    e = 60 / bpm / 2; bar = 8 * e; beat = 2 * e
    rnd = random.Random(zlib.crc32(song["title"].encode()))
    allt = [(l_, c) for kind, p in song["parts"] if isinstance(p, list) for ln in p for (l_, c, _) in tokens(ln["text"])]
    if voice in ("male", "duet"): allt += [("vim", c) for l_, c in allt if l_ == "vi"]
    extra = [("vi", w) for w in ("Một", "hai", "ba", "bốn")] + [("en", "Hey"), ("en", "Yeah")]
    tts_all(allt + extra)
    if genre == "lull": progs = {"verse": PROG["lull"], "chorus": PROG["lull"]}
    elif genre == "march": progs = {"verse": PROG["folk"], "chorus": ["IV", "I", "V", "I"]}
    else: progs = {"verse": PROG["verse"], "chorus": ["IV", "V", "I", "vi"]}
    chorus_idx = [i for i, (k, p) in enumerate(song["parts"]) if k == "chorus"]
    last_chorus = chorus_idx[-1] if len(chorus_idx) >= 2 and genre not in ("lull",) else None
    t = 0.3; lines = []; bars = []; melody = {}; notes_played = []; prev = None; vocals = []; acc_events = []
    if genre in UPBEAT:   # count-in bar: "Một, hai, ba, bốn!"
        for i, w in enumerate(("Một", "hai", "ba", "bốn")):
            acc_events.append((t + i * beat, ("voice", "vi", w), 0.55)); acc_events.append((t + i * beat, ("sx", "sticks"), 0.8))
        t += bar
    parts = song["parts"]
    for pi, (kind, p) in enumerate(parts):
        koff = 2 if pi == last_chorus else 0
        nxt_kind = parts[pi + 1][0] if pi + 1 < len(parts) else None
        if not isinstance(p, list):
            for b in range(p):
                bars.append((t, progs["verse"][b % 4], kind, koff, b == p - 1 and nxt_kind == "chorus", b == 0)); t += bar
            continue
        bi = 0; prog = progs["chorus" if kind == "chorus" else "verse"]
        lo, hi = (key - 2, key + 9) if kind == "chorus" else (key - 5, key + 5)
        for li, ln in enumerate(p):
            tk = tokens(ln["text"]); r = pick_rhythm(len(tk), kind, li); nb = max(1, math.ceil(sum(r) / 8))
            chords = [prog[(bi + j) % 4] for j in range(nb)]
            mk = (ln["text"], kind)
            if mk not in melody:
                syl = [("en:^" + c) if l_ == "en" else c for l_, c, _ in tk]
                melody[mk] = compose_line(syl, key, lo, hi, None, rnd, prev, end_on=CHORDS[chords[-1]])
            mel = [m + koff for m in melody[mk]]; toks = []; ts = t; li_g = len(lines)
            for (lang, c, disp), nn, d in zip(tk, mel, r):
                vocals.append((ts, lang, c, nn, d * e * 0.95, prev, kind, li_g, d, key + koff)); notes_played.append((ts, nn, d * e))
                toks.append((ts, d * e)); prev = nn
                trig = TRIG.get(c.lower())
                if trig: acc_events.append((ts + 0.02, ("sx", trig[0]), trig[1]))
                ts += d * e
            if ln["text"] in LINE_SFX: acc_events.append((t, ("sx", LINE_SFX[ln["text"]][0]), LINE_SFX[ln["text"]][1]))
            lines.append(dict(t0=t, t1=t + nb * bar, toks=toks, section=kind, **ln))
            for j in range(nb):
                last_bar_of_section = (li == len(p) - 1 and j == nb - 1)
                bars.append((t + j * bar, chords[j], kind, koff, last_bar_of_section and nxt_kind == "chorus", li == 0 and j == 0))
                if kind == "chorus" and genre in UPBEAT and (bi + j) % 2 == 1: acc_events.append((t + j * bar + 6 * e, ("voice", "en", "Hey"), 0.45))
            t += nb * bar; bi += nb
    if genre in UPBEAT: acc_events.append((t - bar * 0.5, ("voice", "en", "Yeah"), 0.5))
    total = t + 1.4; n = int(total * SR) + SR
    vo = np.zeros(n, np.float32); sung_notes = []
    def voc(mode, lang, c, note, dur, pv, gain, at, dbl=True):
        vl, _, octv, alpha, _k = VOICE_MODES[mode]
        if lang == "en": vl = "en"
        y = sing.sing2(vl, c, note + octv, dur * 1.06, None if pv is None else pv + octv, alpha=alpha, keep=0.08 if lang != "en" else 0.15)
        mixin(vo, y, at, gain)
        if dbl: mixin(vo, detune(y, 7), at + 0.021, gain * 0.3)
        sung_notes.append((at, at + dur, note + octv)); return y
    for ts, lang, c, note, dur, pv, kind, li, d, kk in vocals:
        ch_ = kind == "chorus"
        if voice == "duet":
            if ch_:
                voc("female", lang, c, note, dur, pv, 0.85, ts); voc("male", lang, c, note, dur, pv, 0.55, ts, False)
            else:
                voc("female" if li % 2 == 0 else "male", lang, c, note, dur, pv, 1.0, ts)
        else:
            voc(voice, lang, c, note, dur, pv, 1.0, ts)
        if ch_ and genre != "lull":   # harmony a third above in the chorus
            voc("female" if voice != "male" else "male", lang, c, third_above(note, kk), dur, None, 0.33, ts + 0.008, False)
    vo = reverb(vo / (np.abs(vo).max() + 1e-9) * 0.8, wet=0.2)
    acc = np.zeros(n, np.float32)
    hook = next((melody[(l["text"], "chorus")] for l in lines if l["section"] == "chorus"), None) or next(iter(melody.values()))
    for tb, ch, kind, koff, fill, first in bars:
        accomp_bar(acc, tb, ch, kind, genre, key + koff, e, fill, first, song.get("drums", True) or genre in UPBEAT)
        if kind in ("intro", "inst", "outro"):
            hk = hook[:8]
            for i, nn in enumerate(hk):
                if genre == "lull": mixin(acc, musicbox(midi(nn + 12), 1.0, 0.45), tb + i * e)
                else: mixin(acc, whistle(nn + 12, e * 0.95, 0.55), tb + i * e)
    for ts, nn, d in notes_played: mixin(acc, musicbox(midi(nn + 12), min(1.2, d + 0.3), 0.08 if genre != "lull" else 0.22), ts)
    rr = random.Random(5); pent = [key + 12 + x for x in (0, 2, 4, 7, 9, 12, 14, 16)]
    for ln in lines:   # little glockenspiel answers after long held notes
        lt, ld = ln["toks"][-1]
        if ld >= 3.5 * e and genre != "lull":
            st = rr.randint(0, 4)
            for i, k in enumerate([st, st + 1, st + 2] if rr.random() < 0.5 else [st + 2, st + 1, st + 3]):
                mixin(acc, musicbox(midi(pent[min(k, 7)] + 12), 0.7, 0.3), lt + ld * 0.5 + i * e * 0.5)
    for at, (typ, *args), g in acc_events:
        if typ == "sx": mixin(acc, sx(args[0]), at, g)
        else: mixin(acc, bap.voice(args[0], args[1]), at, g)
    fade = int(1.5 * SR); acc[-fade:] *= np.linspace(1, 0, fade)
    acc = acc / (np.abs(acc).max() + 1e-9) * (0.42 if genre != "lull" else 0.42)
    return dict(vo=vo, acc=acc, lines=lines, bars=bars, total=total, beat=beat, e=e, notes=sung_notes)


# ================================================================ karaoke text
@lru_cache(256)
def karaoke(text, size):
    f = art.font(size); sw = max(4, size // 12); asc, desc = f.getmetrics()
    pad = 14; top = int(size * 0.4); w = int(f.getlength(text)) + 2 * sw + 2 * pad; h = top + asc + desc + 2 * sw
    by = top + asc; x0 = pad + sw
    base = Image.new("RGBA", (w, h), (0, 0, 0, 0)); hl = base.copy()
    ImageDraw.Draw(base).text((x0, by), text, font=f, fill=(255, 255, 255), anchor="ls", stroke_width=sw, stroke_fill=(95, 70, 140))
    ImageDraw.Draw(hl).text((x0, by), text, font=f, fill=(255, 205, 40), anchor="ls", stroke_width=sw, stroke_fill=(220, 70, 50))
    bounds = []; cur = 0
    for wd in text.split():
        i = text.find(wd, cur); cur = i + len(wd)
        core = clean(wd); j = i + wd.find(core[0]) if core else i
        bounds.append((x0 + f.getlength(text[:j]), x0 + f.getlength(text[:j + len(core)])))
    return base, hl, bounds

# ================================================================ scene
def parse_prop(spec):
    parts = spec.split("@"); d = dict(name=parts[0], mods=set(), at=None)
    for m in parts[1:]:
        if m.startswith("at:"): d["at"] = tuple(float(v) for v in m[3:].split(","))
        else: d["mods"].add(m)
    return d

def prepare(lines):
    """resolve carry-over start times for props/fx between consecutive lines"""
    prev = None
    for i, ln in enumerate(lines):
        ln["next_t0"] = lines[i + 1]["t0"] if i + 1 < len(lines) else ln["t1"] + 0.5
        ln["pp"] = [parse_prop(p) for p in ln["props"]]
        new_rank = 0; cnt_new = sum(1 for k, p in enumerate(ln["pp"]) if not (prev and k < len(prev["pp"]) and prev["pp"][k]["name"] == p["name"] and prev["t1"] >= ln["t0"] - 0.01))
        for k, p in enumerate(ln["pp"]):
            carried = prev and k < len(prev["pp"]) and prev["pp"][k]["name"] == p["name"] and prev["t1"] >= ln["t0"] - 0.01 and prev["pp"][k]["at"] == p["at"]
            if carried: p["start"] = prev["pp"][k]["start"]; p["appear"] = prev["pp"][k]["appear"]
            else:
                p["start"] = ln["t0"]
                p["appear"] = ln["t0"] + (new_rank * (ln["t1"] - ln["t0"]) * 0.75 / max(1, cnt_new) if "count" in p["mods"] else 0); new_rank += 1
        ln["fxs"] = {f: (prev["fxs"][f] if prev and f in prev["fxs"] and prev["t1"] >= ln["t0"] - 0.01 else ln["t0"]) for f in ln["fx"]}
        if ln["duck"] in ("sleep",) and "zzz" not in ln["fxs"]: ln["fxs"]["zzz"] = ln["t0"]
        ln["pstart"] = prev["pstart"] if prev and prev["duck"].startswith("parade") and ln["duck"].startswith("parade") and prev["t1"] >= ln["t0"] - 0.01 else ln["t0"]
        prev = ln
    for i, ln in enumerate(lines):
        nxt = lines[i + 1] if i + 1 < len(lines) else None
        for k, p in enumerate(ln["pp"]):
            keep = nxt and k < len(nxt["pp"]) and nxt["pp"][k]["name"] == p["name"] and nxt["pp"][k]["at"] == p["at"] and ln["t1"] >= nxt["t0"] - 0.01
            p["end"] = None if keep else ln["t1"]

def prop_img(R, name):
    if name == "duck": return R.sp("duck:open:0")
    return R.sp(name)

def draw_props(R, fr, ln, t, gt, talking, bp, area):
    W, H, u = R.W, R.H, R.u; x0, x1, ay = area; pp = ln["pp"]; n = len(pp)
    free = [p for p in pp if not p["at"]]; nf = len(free)
    for k, p in enumerate(pp):
        name, mods = p["name"], p["mods"]
        if t < p["appear"]: continue
        end = p["end"]; vis = ease_out_back((t - p["appear"]) / 0.4)
        if end is not None: vis *= ease_io((end + 0.05 - t) / 0.3)
        if vis <= 0.01: continue
        img = prop_img(R, name); base = max(img.size) / art.RES
        veh = name.startswith("veh:")
        if p["at"]:
            ax, ay_, af = p["at"]; cx = x0 + (x1 - x0) * ax; cy = ay + (ay_ - 0.5) * (x1 - x0) * (0.9 if not R.portrait else 1.1); size = 300 * u * af
        else:
            i = next(j for j, q in enumerate(free) if q is p); cx = x0 + (x1 - x0) * (i + 0.5) / nf; cy = ay
            size = min(300 * u if "big" not in mods else 470 * u, (x1 - x0) / nf * (0.88 if not veh else 0.95))
            if veh: size *= 1.25
        sc = size / base
        jy = -abs(math.sin(math.pi * (bp + k * 0.25))) * 22 * u
        ang = math.sin(gt * 2 + k) * 4; sx = sy = 1.0
        if "float" in mods: jy = math.sin(gt * 1.6 + k) * 14 * u; ang = math.sin(gt + k) * 3
        if "talk" in mods and talking: sy = 1 + 0.07 * math.sin(gt * 38); sx = 2 - sy; jy *= 1.6
        if "peck" in mods: ang = -25 * abs(math.sin(math.pi * bp))
        if "rise" in mods: jy = (1 - ease_io((t - p["start"]) / 1.6)) * 260 * u + math.sin(gt * 1.5) * 8 * u
        if "flee" in mods:
            prog = clamp((t - ln["t0"]) / max(0.1, ln["t1"] - ln["t0"]))
            cx += ease_io((prog - 0.35) / 0.65) * (W * 1.1 - x0); ang = math.sin(gt * 18) * 14; jy = -abs(math.sin(gt * 9)) * 30 * u
        if veh:
            dist = 0
            if "drive" in mods:
                prog = clamp((t - p["start"]) / max(0.1, (ln["t1"] - p["start"])))
                cx = W + size * 0.7 - prog * (W + size * 1.4); dist = -cx
            R.draw_vehicle(fr, name[4:], cx, cy + jy * 0.3, sc * vis, dist, flash=True, gt=gt)
            continue
        if name == "toothbrush" and ln["duck"] != "brush": cx += math.sin(gt * 12) * 25 * u
        paste(fr, img, cx, cy + jy, sc * vis, angle=ang, sx=sx, sy=sy)
        if "count" in mods and t - p["appear"] < 0.8: R.burst(fr, cx, cy, t - p["appear"], k * 7 + int(p["appear"] * 10), 0.5, 8)

def draw_fx(R, fr, ln, t, gt, dpos):
    W, H, u = R.W, R.H, R.u; dx, dy = dpos
    for f, st in ln["fxs"].items():
        ts = t - st
        if f == "notes":
            for i in range(6):
                ph = (gt * 0.45 + i / 6) % 1
                paste(fr, R.sp("note"), dx + (i - 2.5) * 70 * u + math.sin(ph * 6 + i) * 30 * u, dy - 120 * u - ph * 380 * u, 0.55 * u,
                      alpha=clamp(1.3 - ph * 1.3) * clamp(ts * 2), angle=math.sin(ph * 5 + i) * 15)
        elif f == "hearts":
            for i in range(7):
                ph = (gt * 0.3 + i / 7) % 1
                paste(fr, R.sp("shape:heart"), W * (0.1 + 0.8 * ((i * 0.37) % 1)) + math.sin(ph * 5 + i) * 40 * u, H * (1.0 - ph * 0.9),
                      0.14 * u, alpha=clamp(1.2 - ph) * clamp(ts * 2))
        elif f == "bubbles":
            for i in range(12):
                ph = (gt * 0.22 + i / 12) % 1
                paste(fr, R.sp("bubble"), W * ((i * 0.618) % 1) + math.sin(ph * 7 + i) * 50 * u, H * (1.05 - ph * 1.1),
                      (0.35 + (i % 3) * 0.15) * u, alpha=clamp(ts * 2) * clamp((1 - ph) * 4))
        elif f == "rain":
            for i in range(36):
                ph = (gt * 0.9 + i * 0.137) % 1
                paste(fr, R.sp("drop"), W * ((i * 0.381) % 1), -40 * u + ph * H * 0.9, 0.22 * u, alpha=0.85 * clamp(ts * 3))
        elif f == "stars":
            rnd = random.Random(9)
            for i in range(22):
                x, y = rnd.uniform(0.03, 0.97) * W, rnd.uniform(0.04, 0.55) * H
                a = 0.5 + 0.5 * math.sin(gt * rnd.uniform(1.5, 3.5) + i)
                paste(fr, R.sp("star"), x, y, rnd.uniform(0.18, 0.4) * u, alpha=a * clamp(ts * 2))
        elif f == "zzz":
            for i in range(3):
                ph = (gt * 0.4 + i / 3) % 1
                R.txt(fr, "Z", 70 + 30 * i, (180, 190, 255), dx + 120 * u + ph * 120 * u, dy - 180 * u - ph * 200 * u, clamp(1.2 - ph))
        elif f == "sparkle":
            R.burst(fr, dx + 300 * u, dy - 150 * u, ts % 1.4, int(st * 10), 0.6, 10)
        elif f == "confetti":
            for j in range(3): R.burst(fr, W * (0.3 + 0.2 * j), H * 0.3, (ts - j * 0.2) % 1.6, int(st * 10) + j, 1.0)
        elif f == "rainbowbg":
            paste(fr, R.sp("rainbow"), W * 0.5, H * (0.30 if not R.portrait else 0.17), (W * 0.75 / 900) * ease_out_back(ts / 0.8) * (0.9 if R.portrait else 1), alpha=0.55)

def draw_song_duck(R, fr, act, x, y, sc, t, ln, gt, talking, bp, beat):
    u = R.u; bounce = abs(math.sin(math.pi * bp)); land = 1 - bounce
    kw = dict(eyes=None, angle=0, sx=1.0, sy=1.0, wing=None, flip=False, wave=False)
    tl = t - ln["t0"] if ln else 0; dur = (ln["t1"] - ln["t0"]) if ln else 1
    if act == "dance":
        y -= bounce * 30 * u * sc; kw.update(sx=1 + 0.05 * land, sy=1 - 0.05 * land, angle=math.sin(math.pi * (t / beat) / 2) * 7, wing=15 + 40 * bounce)
    elif act == "jump":
        y -= bounce * 85 * u * sc; kw.update(sx=1 + 0.08 * land, sy=1 - 0.08 * land, wing=30 + 50 * bounce, eyes="happy" if bounce > 0.6 else None)
    elif act == "wave": y -= bounce * 15 * u; kw.update(wave=True)
    elif act == "walk":
        x += math.sin(tl * 1.4) * 140 * u; kw.update(flip=math.cos(tl * 1.4) < 0, angle=math.sin(gt * 9) * 5); y -= abs(math.sin(gt * 9)) * 12 * u
    elif act == "spin":
        y -= bounce * 25 * u; kw.update(angle=(math.sin(clamp(tl / 1.2) * math.pi) * 360) if tl < 1.2 else math.sin(gt * 3) * 6, wing=40)
    elif act == "surprised": kw.update(eyes="wide", wing=55); y -= bounce * 12 * u
    elif act == "sleep": kw.update(eyes="happy", angle=8 + math.sin(gt * 0.8) * 3, sy=1 + 0.025 * math.sin(gt * 2), wing=5); talking = False
    elif act == "yawn":
        kw.update(eyes="squeeze", wing=60 + 10 * math.sin(gt * 2), sy=1.04); talking = True if tl % 2 < 1.2 else talking
    elif act == "eat":
        kw.update(eyes="happy" if bounce > 0.5 else None); talking = bounce > 0.4; y -= bounce * 18 * u
    elif act == "brush":
        kw.update(eyes="happy", wing=10)
    elif act == "wash":
        kw.update(wing=25 + 25 * math.sin(gt * 26), eyes="happy" if bounce > 0.5 else None); y -= bounce * 10 * u
    elif act == "grow":
        g = 1 + 0.35 * ease_io(tl / dur); sc *= g; y -= (g - 1) * 120 * u; kw.update(wave=True, eyes="happy")
    R.draw_duck(fr, x, y, sc, gt, talking, **kw)
    if act == "brush":
        paste(fr, R.sp("toothbrush"), x + 85 * u * sc + math.sin(gt * 16) * 22 * u * sc, y - 55 * u * sc, 0.22 * u * sc, angle=12)
        if int(gt * 8) % 2: R.burst(fr, x + 30 * u * sc, y - 40 * u * sc, (gt * 2) % 0.7, int(gt * 2), 0.25, 5, "bubble")
    if act == "wash":
        for i in range(4):
            ph = (gt * 0.8 + i / 4) % 1
            paste(fr, R.sp("bubble"), x + (i - 1.5) * 60 * u * sc, y + 20 * u * sc - ph * 200 * u, 0.25 * u * sc, alpha=clamp(1 - ph))

PARADE = ["animal:cat", "animal:pig", "animal:dog"]
def draw_parade(R, fr, ln, t, gt, talking, bp, ytop):
    W, H, u = R.W, R.H, R.u; act = ln["duck"]; tl = t - ln["pstart"]
    sp = (150 if not R.portrait else 105) * u; gap = 1.6 if not R.portrait else 1.45
    lead_x = W * (0.66 if not R.portrait else 0.80) + math.sin(tl * 0.55) * W * (0.10 if not R.portrait else 0.05)
    bounce = abs(math.sin(math.pi * bp))
    squat = act == "parade_squat" and (t - ln["t0"]) > (ln["t1"] - ln["t0"]) * 0.5
    bow = act == "parade_bow"
    y = ytop
    for i, nm in enumerate(PARADE):
        x = lead_x - (i + 1) * sp * gap
        yy = y - bounce * 22 * u + (50 * u if squat else 0)
        paste(fr, R.sp(nm), x, yy, (0.34 if not R.portrait else 0.27) * u * (0.8 if squat else 1), angle=(-18 * bounce if bow else math.sin(gt * 9 + i) * 6), sy=0.8 if squat else 1)
    R.draw_duck(fr, lead_x, y - bounce * 22 * u + (60 * u if squat else 0), 0.62 if not R.portrait else 0.5, gt, talking, sx=1.05 if squat else 1,
                sy=0.75 if squat else 1, angle=-18 * bounce if bow else math.sin(gt * 9) * 5, wing=20 + 30 * bounce)

def scene_song(R, fr, s, t, gt, talking):
    d = s.data; W, H, u = R.W, R.H, R.u; lines = d["lines"]; beat = d["beat"]; song = d["song"]
    bp = (t / beat) % 1
    if R.portrait:
        duck_pos = (W * 0.5, H * 0.50); dsc = 1.05; area = (W * 0.06, W * 0.94, H * 0.24); ky, ky2, kmax, ksz = H * 0.70, H * 0.775, W * 0.94, 66
    else:
        duck_pos = (W * 0.20, H * 0.54); dsc = 1.1; area = (W * 0.40, W * 0.95, H * 0.42); ky, ky2, kmax, ksz = H * 0.835, H * 0.93, W * 0.88, 80
    first, last = lines[0], lines[-1]
    cur = None
    for i, ln in enumerate(lines):
        if ln["t0"] - 0.12 <= t < (lines[i + 1]["t0"] - 0.12 if i + 1 < len(lines) else ln["t1"] + 0.4):
            cur = ln; nxt = lines[i + 1] if i + 1 < len(lines) else None
            if t > ln["t1"] + 0.3: cur = None
            break
    # title / end cards
    if t < first["t0"] - 0.15:
        p = ease_out_back(t / 0.6); o = ease_io((first["t0"] - 0.15 - t) / 0.4)
        tx, ty = (W * 0.5, H * 0.66) if R.portrait else (W * 0.64, H * 0.33)
        mw = W * (0.92 if R.portrait else 0.62)
        paste(fr, R.spot((255, 255, 255)), duck_pos[0], duck_pos[1], 1.4 * u * p)
        R.draw_duck(fr, duck_pos[0], duck_pos[1], dsc * 1.2 * p, gt, False, wave=True)
        R.rainbow(fr, song["title"], 150, tx, ty, ease_out_back((t - 0.3) / 0.6) * o, mw)
        R.txt(fr, "♪ " + song["sub"] + " ♪" if False else song["sub"], 72, BLUE, tx, ty + 135 * u, ease_out_back((t - 0.7) / 0.6) * o, mw)
        for i, nm in enumerate(song["cover"]):
            n = len(song["cover"]); q = ease_out_back((t - 1.0 - i * 0.15) / 0.5) * o
            x = tx + (i - (n - 1) / 2) * 200 * u; y = ty + (320 if not R.portrait else 300) * u + math.sin(gt * 3 + i) * 10 * u
            img = prop_img(R, nm); paste(fr, img, x, y, 170 * u / (max(img.size) / art.RES) * q * (1.3 if nm.startswith("veh") else 1))
        for j in range(2): R.burst(fr, tx + (j - 0.5) * 400 * u, ty, (t - 0.5 - j * 0.4) % 2.4, 40 + j)
        return
    if t > last["t1"] + 0.3:
        te = t - last["t1"] - 0.3
        tx, ty = (W * 0.5, H * 0.66) if R.portrait else (W * 0.64, H * 0.36)
        sleepy = song.get("sleepy")
        R.draw_duck(fr, duck_pos[0], duck_pos[1], dsc * 1.15, gt, False, wave=not sleepy, eyes="happy",
                    angle=8 + math.sin(gt * 0.8) * 3 if sleepy else 0)
        R.rainbow(fr, "Ngủ ngon nhé!" if sleepy else "Bé hát hay quá!", 140, tx, ty, ease_out_back(te / 0.6), W * (0.92 if R.portrait else 0.62))
        R.txt(fr, "Good night!" if sleepy else "Great singing!", 80, BLUE, tx, ty + 130 * u, ease_out_back((te - 0.3) / 0.6))
        if sleepy: draw_fx(R, fr, dict(fxs={"stars": 0, "zzz": 0}), t, gt, duck_pos)
        else:
            for j in range(3): R.burst(fr, tx + (j - 1) * 300 * u, ty, (te - j * 0.35) % 2.2, 90 + j)
        return
    if cur is None:   # instrumental break: dance + notes
        R.draw_duck(fr, duck_pos[0], duck_pos[1] - abs(math.sin(math.pi * bp)) * 30 * u, dsc, gt, False, wing=20 + 40 * abs(math.sin(math.pi * bp)),
                    angle=math.sin(math.pi * t / beat / 2) * 8)
        fake = dict(fxs={"notes": t - 1}); draw_fx(R, fr, fake, t, gt, duck_pos)
        return
    draw_fx(R, fr, dict(fxs={k: v for k, v in cur["fxs"].items() if k in ("stars", "rainbowbg", "rain")}), t, gt, duck_pos)
    if cur["duck"].startswith("parade"):
        draw_props(R, fr, cur, t, gt, talking, bp, (area[0] if R.portrait else W * 0.08, area[1], area[2] if R.portrait else H * 0.36))
        draw_parade(R, fr, cur, t, gt, talking, bp, H * (0.50 if R.portrait else 0.66))
    else:
        draw_props(R, fr, cur, t, gt, talking, bp, area)
        draw_song_duck(R, fr, cur["duck"], duck_pos[0], duck_pos[1], dsc, t, cur, gt, talking, bp, beat)
    draw_fx(R, fr, dict(fxs={k: v for k, v in cur["fxs"].items() if k not in ("stars", "rainbowbg", "rain")}), t, gt, duck_pos)
    # karaoke
    plate = d.setdefault("_plate", None)
    if plate is None:
        ph = int((ksz * 1.9 + ksz * 1.2) * u); pw_ = int(W * 0.96)
        plate = Image.new("RGBA", (pw_, ph), (0, 0, 0, 0))
        ImageDraw.Draw(plate).rounded_rectangle([0, 0, pw_ - 1, ph - 1], radius=int(30 * u), fill=(255, 255, 255, 120))
        d["_plate"] = plate
    fr.alpha_composite(plate, (int(W / 2 - plate.width / 2), int(ky - ksz * 0.95 * u)))
    disp = cur["text"].replace("^", "")
    base, hl, bounds = karaoke(disp, int(ksz * u))
    xh = 0
    for (ts, dd), (bx0, bx1) in zip(cur["toks"], bounds):
        if t >= ts: xh = bx0 + (bx1 - bx0) * clamp((t - ts) / max(0.15, dd * 0.8))
    img = base.copy()
    if xh > 0: img.alpha_composite(hl.crop((0, 0, int(xh), hl.height)), (0, 0))
    sc = min(1.0, kmax / img.width); ap = ease_out_back((t - cur["t0"] + 0.12) / 0.3)
    paste(fr, img, W / 2, ky, sc * ap)
    # bouncing ball over current syllable
    for (ts, dd), (bx0, bx1) in zip(cur["toks"], bounds):
        if ts <= t < ts + dd:
            fx_ = W / 2 - img.width * sc / 2 + (bx0 + bx1) / 2 * sc
            hop = abs(math.sin(math.pi * clamp((t - ts) / dd))) * 40 * u
            paste(fr, R.sp("star"), fx_, ky - img.height * sc / 2 - 10 * u - hop, 0.42 * u)
    if nxt and nxt["t0"] - cur["t1"] < 0.5:
        nb, _, _ = karaoke(nxt["text"].replace("^", ""), int(ksz * 0.62 * u))
        paste(fr, nb, W / 2, ky2, min(1.0, kmax / nb.width), alpha=0.7)

# ================================================================ build video
class SongSeg(Seg):
    def layout(self):
        self.st = {}; self.clips = []; self.dur = self.data["total"]

def song_video(sid, vertical=False):
    song = S[sid]; built = build_song(song); prepare(built["lines"])
    seg = SongSeg("song", [], song=song, lines=built["lines"], beat=built["beat"], total=built["total"], noheader=True)
    def audio(segs, total, n):
        vo = np.zeros(n, np.float32); acc = np.zeros(n, np.float32)
        vo[: len(built["vo"])] = built["vo"][:n]; acc[: len(built["acc"])] = built["acc"][:n]
        return vo, acc, np.zeros(n, np.float32), 0.0
    needs = set()
    for ln in built["lines"]:
        for p in ln["pp"]: needs.add(p["name"])
    needs |= set(song["cover"]) | {"note", "bubble", "shape:heart", "toothbrush", "drop", "rainbow", "wheel"}
    needs |= set(PARADE)
    name = f"song-{ORDER.index(sid) + 1:02d}-{sid}" + ("-doc" if vertical else "")
    W, H = (1080, 1920) if vertical else (1920, 1080)
    return Video(name, [seg], W, H, theme=song["theme"], header=None, extra={"song": scene_song}, audio_override=audio,
                 needs=sorted(n for n in needs if n != "duck")), built

def demo(voice, sid="vit-con-bap", tag=""):
    song = dict(S[sid]); p = song["parts"]
    song["parts"] = [("intro", 1), ("verse", p[1][1][:2]), ("chorus", p[2][1])]
    b = build_song(song, voice)
    mix = b["vo"] + b["acc"]; mix = mix / np.abs(mix).max() * 0.92
    out = os.path.join(OUT, "demo"); os.makedirs(out, exist_ok=True)
    path = os.path.join(out, f"demo-{voice}{tag}.mp3")
    if voice in ("female", "male", "cartoon"): print(voice, tag, "on-pitch:", round(sing.on_pitch_ratio(b["vo"], b["notes"]), 2))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "160k", path],
                   input=mix.astype(np.float32).tobytes(), check=True)
    return path

if __name__ == "__main__":
    if sys.argv[1] == "--demo":
        for vc in sys.argv[2:]: print(demo(vc))
        sys.exit()
    for a_ in list(sys.argv):
        if a_.startswith("--voice="): DEFAULT_VOICE = a_.split("=", 1)[1]
    sid = sys.argv[1]; vertical = "--v" in sys.argv
    v, built = song_video(sid, vertical)
    if "--audio" in sys.argv:
        mix = built["vo"] + built["acc"]; mix = mix / np.abs(mix).max() * 0.92
        p = os.path.join(OUT, f"_audio_{sid}.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", p], input=mix.astype(np.float32).tobytes(), check=True)
        vp = os.path.join(OUT, f"_vocal_{sid}.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", vp], input=built["vo"].astype(np.float32).tobytes(), check=True)
        print("total", round(built["total"], 1), "lines", len(built["lines"])); print(p)
        sys.exit()
    st = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")] if "--stills" in sys.argv else None
    print(render(v, st, workers=int(os.environ.get("WORKERS", 4))))
