"""Vịt Con Bắp – video engine: timeline, audio (TTS + synthesized music/sfx), scenes, parallel rendering."""
import asyncio, hashlib, math, multiprocessing as mp, os, random, subprocess
import numpy as np
from PIL import Image
import art
from art import text_sprite, rainbow_sprite, make_sprite, native

HERE = os.path.dirname(os.path.abspath(__file__))
AUD = os.path.join(HERE, "audio"); os.makedirs(AUD, exist_ok=True)
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
SR, FPS = 44100, 30
LANCZOS = Image.LANCZOS
BLUE, INK = (40, 110, 210), (60, 60, 80)

# ============================================================== audio: TTS
VOICES = {"vi": ("vi-VN-HoaiMyNeural", "-12%", "+6Hz"), "en": ("en-US-AnaNeural", "-8%", "+0Hz"),
          "vifast": ("vi-VN-HoaiMyNeural", "+0%", "+10Hz"), "vim": ("vi-VN-NamMinhNeural", "-12%", "+0Hz")}

def line_path(lang, text):
    h = hashlib.md5(f"{lang}|{text}|{VOICES[lang]}".encode()).hexdigest()[:12]
    return os.path.join(AUD, f"{lang}_{h}.mp3")

async def _tts_all(items):
    import certifi
    if os.path.exists("/root/.ccr/ca-bundle.crt"): certifi.where = lambda: "/root/.ccr/ca-bundle.crt"  # cloud proxy only
    import edge_tts
    sem = asyncio.Semaphore(3)
    async def one(lang, text):
        p = line_path(lang, text)
        if os.path.exists(p) and os.path.getsize(p) > 0: return
        v, rate, pitch = VOICES[lang]
        async with sem:
            for attempt in range(6):
                try:
                    await edge_tts.Communicate(text, v, rate=rate, pitch=pitch).save(p)
                    if os.path.getsize(p) > 0: return
                except Exception as e:
                    print("tts retry", repr(text), type(e).__name__)
                await asyncio.sleep(1.5 * (attempt + 1))
            raise RuntimeError("TTS failed: " + text)
    await asyncio.gather(*(one(l, t) for l, t in items))

def tts_all(items): asyncio.run(_tts_all(sorted(set(items))))

_dec = {}
def load_audio(path, trim=True, norm=0.85):
    key = (path, trim, norm)
    if key in _dec: return _dec[key]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).copy()
    if trim:
        idx = np.where(np.abs(a) > 0.012)[0]
        if len(idx): a = a[max(0, idx[0] - 600): idx[-1] + 1500]
    if norm: a = a / (np.abs(a).max() + 1e-9) * norm
    _dec[key] = a; return a

def voice(lang, text): return load_audio(line_path(lang, text))

def stretch(a, factor):
    """time-stretch (pitch preserved) by factor>1 = faster, via ffmpeg atempo"""
    if abs(factor - 1) < 0.03: return a
    f = []; x = factor
    while x > 2.0: f.append("atempo=2.0"); x /= 2
    while x < 0.5: f.append("atempo=0.5"); x /= 0.5
    f.append(f"atempo={x:.4f}")
    out = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", ",".join(f),
                          "-f", "f32le", "-"], input=a.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(out, dtype=np.float32).copy()

# ============================================================== audio: synthesis
def midi(m): return 440.0 * 2 ** ((m - 69) / 12)
def tarr(d): return np.arange(int(d * SR)) / SR

def tone(f, dur, decay=6.0, vol=1.0, bright=0.3):
    t = tarr(dur)
    w = np.sin(2 * np.pi * f * t) * np.exp(-t * decay) + bright * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * decay * 3.5)
    return (w * np.minimum(1, t / 0.004) * vol).astype(np.float32)

def musicbox(f, dur, vol=1.0):
    t = tarr(dur)
    w = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 4) + 0.25 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 8))
    return (w * np.exp(-t * 2.8) * np.minimum(1, t / 0.003) * vol * 0.6).astype(np.float32)

def env_ar(n, a=0.01, r=0.05):
    e = np.ones(n, np.float32); na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr and nr < n: e[-nr:] *= np.linspace(1, 0, nr)
    return e

def noise(d, seed=1): return np.random.default_rng(seed).standard_normal(int(d * SR)).astype(np.float32)
def lowpass(x, n): return np.convolve(x, np.ones(n) / n, "same").astype(np.float32)

def osc(freq_arr, shape="sine"):
    ph = 2 * np.pi * np.cumsum(freq_arr) / SR
    if shape == "tri": return (2 / np.pi * np.arcsin(np.sin(ph))).astype(np.float32)
    if shape == "square": return np.tanh(3 * np.sin(ph)).astype(np.float32)
    return np.sin(ph).astype(np.float32)

def mixin(buf, sig, at, g=1.0):
    o = int(at * SR)
    if o >= len(buf) or o + len(sig) <= 0: return
    if o < 0: sig = sig[-o:]; o = 0
    n = min(len(sig), len(buf) - o); buf[o:o + n] += sig[:n] * g

_sfx = {}
def sfx(name):
    if name in _sfx: return _sfx[name]
    t = tarr
    if name == "pop":
        x = t(0.14); out = osc(350 + 1400 * x / 0.14) * np.exp(-x * 25) * 0.5
    elif name == "ding":
        out = tone(midi(88), 1.2, 3.0, 0.45, 0.5) + tone(midi(95), 1.2, 4.0, 0.2, 0.2)
    elif name == "whoosh":
        x = t(0.45); out = lowpass(noise(0.45), 30) * np.sin(np.pi * x / 0.45) ** 2 * 0.5
    elif name == "sparkle":
        out = np.zeros(int(1.3 * SR), np.float32)
        for i, m in enumerate([84, 88, 91, 96]): mixin(out, tone(midi(m), 0.9, 5, 0.35, 0.4), i * 0.08)
    elif name == "boing":
        x = t(0.5); f = 180 + 260 * np.exp(-x * 6) * (1 + 0.35 * np.sin(2 * np.pi * 14 * x))
        out = osc(f) * np.exp(-x * 5) * 0.6
    elif name == "bubble":
        x = t(0.12); out = osc(500 + 2200 * (x / 0.12) ** 2) * np.exp(-x * 30) * 0.45
    elif name == "slide_up":
        x = t(0.5); out = osc(300 + 900 * (x / 0.5), "tri") * env_ar(len(x), 0.02, 0.1) * 0.35
    elif name == "slide_down":
        x = t(0.6); out = osc(1100 - 850 * (x / 0.6), "tri") * env_ar(len(x), 0.02, 0.15) * 0.35
    elif name == "thud":
        x = t(0.35); out = osc(110 * np.exp(-x * 4)) * np.exp(-x * 12) * 0.9 + lowpass(noise(0.35, 4), 20) * np.exp(-x * 25) * 0.4
    elif name == "clap":
        out = np.zeros(int(0.3 * SR), np.float32)
        for d in (0, 0.012, 0.024):
            x = t(0.2); mixin(out, (noise(0.2, int(d * 1000)) - lowpass(noise(0.2, int(d * 1000)), 6)) * np.exp(-x * 30) * 0.5, d)
    elif name == "siren":          # fire truck hi-lo "o e o e"
        segs = []
        for i in range(4):
            x = t(0.42); f = np.full(len(x), 960.0 if i % 2 == 0 else 720.0) * (1 + 0.01 * np.sin(2 * np.pi * 6 * x))
            segs.append(osc(f, "tri") * env_ar(len(x), 0.02, 0.03))
        out = np.concatenate(segs) * 0.35
    elif name == "police":         # rising/falling wail
        x = t(2.0); f = 900 + 450 * np.sin(2 * np.pi * 1.5 * x - np.pi / 2)
        out = osc(f, "tri") * env_ar(len(x), 0.05, 0.2) * 0.33
    elif name == "horn":           # bíp bíp
        out = np.zeros(int(0.9 * SR), np.float32)
        for st in (0.0, 0.35):
            x = t(0.24); s = (osc(np.full(len(x), 415.0), "square") + osc(np.full(len(x), 523.0), "square")) * env_ar(len(x), 0.01, 0.04) * 0.2
            mixin(out, s, st)
    elif name == "engine":         # rumble rừm rừm
        x = t(1.8); f = 55 + 25 * np.sin(2 * np.pi * 2.2 * x) ** 2 + 20 * (x / 1.8)
        out = (osc(f, "square") * 0.5 + lowpass(noise(1.8, 9), 40) * 2.0) * env_ar(len(x), 0.1, 0.3) * 0.45
    elif name == "train":          # whistle + chug
        x = t(1.1); w = (osc(np.full(len(x), 587.0)) + osc(np.full(len(x), 740.0)) + 0.5 * osc(np.full(len(x), 880.0)))
        w = w * env_ar(len(x), 0.05, 0.25) * 0.22 + lowpass(noise(1.1, 3), 4) * env_ar(len(x), 0.05, 0.25) * 0.05
        out = np.zeros(int(2.6 * SR), np.float32); mixin(out, w, 0)
        for i in range(6):
            y = t(0.16); mixin(out, lowpass(noise(0.16, 10 + i), 6) * np.exp(-y * 20) * 0.6, 1.2 + i * 0.22)
    elif name == "giggle":
        out = np.zeros(int(0.9 * SR), np.float32)
        for i in range(4):
            x = t(0.13); mixin(out, osc(np.full(len(x), 700 + 90 * (i % 2))) * np.sin(np.pi * x / 0.13) * 0.25, i * 0.16)
    elif name == "kick":
        x = t(0.3); out = osc(50 + 110 * np.exp(-x * 30)) * np.exp(-x * 9) * 0.9
    elif name == "snare":
        x = t(0.22); n = noise(0.22, 5); out = (n - lowpass(n, 3)) * np.exp(-x * 18) * 0.35 + osc(np.full(len(x), 190.0)) * np.exp(-x * 25) * 0.3
    elif name == "hat":
        x = t(0.06); n = noise(0.06, 6); out = (n - lowpass(n, 2)) * np.exp(-x * 70) * 0.18
    else:
        raise KeyError(name)
    _sfx[name] = out.astype(np.float32); return _sfx[name]

PROGS = {"pop": ([[60, 64, 67], [59, 62, 67], [57, 60, 64], [57, 60, 65]], [48, 43, 45, 41]),
         "sweet": ([[60, 64, 67], [57, 60, 65], [55, 59, 62], [60, 64, 67]], [48, 41, 43, 48]),
         "bounce": ([[57, 60, 65], [55, 59, 62], [60, 64, 67], [57, 60, 64]], [41, 43, 48, 45])}

def make_music(total, seed=11, bpm=100, key=0, prog="pop", drums=False, lead=0.22):
    beat = 60 / bpm; bar = beat * 4; chords, roots = PROGS[prog]
    scale = [72, 74, 76, 79, 81, 84]; loop_len = bar * 8
    loop = np.zeros(int(loop_len * SR) + SR * 2, np.float32); rnd = random.Random(seed); idx = 2
    for b in range(8):
        c = b % 4; t0 = b * bar
        mixin(loop, tone(midi(roots[c] + key), 1.6, 2.2, 0.55, 0.05), t0)
        mixin(loop, tone(midi(roots[c] + key), 1.2, 2.5, 0.35, 0.05), t0 + 2 * beat)
        for bi in range(4):
            for j, m in enumerate(chords[c]): mixin(loop, tone(midi(m + key), 0.5, 7, 0.12 if bi % 2 else 0.16, 0.3), t0 + bi * beat + j * 0.02)
            if drums:
                mixin(loop, sfx("kick" if bi % 2 == 0 else "snare"), t0 + bi * beat, 0.5)
                mixin(loop, sfx("hat"), t0 + bi * beat + beat / 2, 0.6)
        for e in range(8):
            if rnd.random() < (0.75 if e % 2 == 0 else 0.35):
                idx = max(0, min(len(scale) - 1, idx + rnd.choice([-2, -1, -1, 0, 1, 1, 2]))); note = scale[idx]
                if e == 0: note = min(scale, key=lambda s: min(abs(s - (ch + 12)) for ch in chords[c]))
                mixin(loop, tone(midi(note + key), 0.6, 5, lead, 0.45), t0 + e * beat / 2)
    loop = loop[: int(loop_len * SR)]
    m = np.tile(loop, int(math.ceil(total / loop_len)) + 1)[: int(total * SR)]
    fade = int(1.5 * SR); m[-fade:] *= np.linspace(1, 0, fade)
    return m / (np.abs(m).max() + 1e-9)

# ============================================================== timeline
class Seg:
    """events: (key, lang|'sfx'|None, text|sfxname, pad_after[, gain])"""
    def __init__(self, kind, events, lead=0.35, **data):
        self.kind, self.events, self.lead, self.data = kind, events, lead, data
    def layout(self):
        t = self.lead; self.st = {}; self.clips = []
        for ev in self.events:
            key, lang, text, pad = ev[:4]; g = ev[4] if len(ev) > 4 else 1.0
            if lang == "sfx":
                a = sfx(text); d = len(a) / SR; self.clips.append(("fx", t, a, g))
            elif text:
                a = voice(lang, text); d = len(a) / SR; self.clips.append(("voice", t, a, g))
            else:
                d = 0
            self.st[key] = (t, t + d); t += d + pad
        self.dur = t
    def since(self, key, t): return t - self.st[key][0]
    def start(self, key): return self.st[key][0]
    def has(self, key): return key in self.st

def tts_items(segs):
    return [(e[1], e[2]) for s in segs for e in s.events if e[1] in VOICES and e[2]]

# ============================================================== easing / paste
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out_back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3

_scaled = {}
def scaled(img, sx, sy, alpha=1.0):
    nat = img.info.get("native")
    qx, qy = (round(sx / (art.RES if nat else 1), 3), round(sy / (art.RES if nat else 1), 3))
    key = (id(img), qx, qy, round(alpha, 2))
    r = _scaled.get(key)
    if r is not None: return r
    w, h = max(1, int(img.width * qx)), max(1, int(img.height * qy))
    out = img.resize((w, h), LANCZOS) if (w, h) != img.size else img
    if alpha < 1:
        out = out.copy(); a = np.array(out.split()[3]).astype(np.float32) * alpha; out.putalpha(Image.fromarray(a.astype(np.uint8)))
    if len(_scaled) > 1500: _scaled.clear()
    _scaled[key] = out; return out

def paste(frame, img, cx, cy, scale=1.0, alpha=1.0, angle=0.0, sx=1.0, sy=1.0, flip=False):
    if scale <= 0.01 or alpha <= 0.01: return
    s = scaled(img, scale * sx, scale * sy, alpha)
    if flip: s = s.transpose(Image.FLIP_LEFT_RIGHT)
    if abs(angle) > 0.2: s = s.rotate(angle, resample=Image.BICUBIC, expand=True)
    frame.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))

def fit(img, maxw, base=1.0):
    return min(base, maxw / max(1, img.width))

# ============================================================== renderer
FRUIT_DRAW = {"apple": art.draw_apple, "banana": art.draw_banana, "orange": art.draw_orange,
              "watermelon": art.draw_watermelon, "grapes": art.draw_grapes,
              "mango": art.draw_mango, "dragonfruit": art.draw_dragonfruit, "coconut": art.draw_coconut,
              "starfruit": art.draw_starfruit, "rambutan": art.draw_rambutan}
ANIMAL_DRAW = {"cat": art.draw_cat, "dog": art.draw_dog, "cow": art.draw_cow, "chicken": art.draw_chicken,
               "pig": art.draw_pig, "goat": art.draw_goat, "frog": art.draw_frog}
SHAPES = {"circle": (235, 60, 60), "square": (50, 130, 235), "triangle": (60, 175, 80), "rect": (255, 140, 30),
          "star": (250, 200, 20), "heart": (240, 90, 150)}
MISC = {"star": (art.draw_star, 100, 104, 4, (200, 120, 0)), "cloud": (art.draw_cloud, 290, 170, 0, None),
        "bush": (art.draw_bush, 500, 320, 6, (40, 100, 40)), "box": (art.draw_box, 500, 420, 6, (110, 70, 30)),
        "bubble": (art.draw_bubble, 200, 200, 0, None), "flower": (art.draw_flower, 200, 320, 5, (80, 50, 30)),
        "note": (art.draw_note, 120, 170, 4, (255, 255, 255)), "feather": (art.draw_feather, 80, 170, 3, (200, 140, 30)),
        "backpack": (art.draw_backpack, 200, 230, 5, (30, 60, 120)), "wheel": (art.wheel_fn, 100, 100, 4, (40, 40, 45))}

class Renderer:
    def __init__(self, W, H, theme="meadow", header=None, brand=True):
        _scaled.clear()
        self.W, self.H = W, H; self.portrait = H > W; self.u = min(W, H) / 1080.0
        self.bg = art.make_background(W, H, theme); self.theme = theme
        self._sp = {}; self._spots = {}
        self.header = text_sprite(header, int(52 * self.u), (70, 90, 160)) if header else None
        self.brand = text_sprite("Vịt Con Bắp", int(40 * self.u), (240, 150, 0)) if brand else None
        self.extra = {}

    # sprites ----------------------------------------------------------
    def sp(self, name):
        if name in self._sp: return self._sp[name]
        cat, _, nm = name.partition(":")
        if cat == "fruit": s = make_sprite(500, 500, FRUIT_DRAW[nm])
        elif cat == "animal": s = make_sprite(500, 500, ANIMAL_DRAW[nm])
        elif cat == "shape": s = make_sprite(500, 500, art.shape_fn(nm, SHAPES[nm]))
        elif cat == "veh": s = make_sprite(600, 400, art.VEHICLE_DRAW[nm])
        elif cat == "duck":
            v, w = art.build_duck(); self._sp["duck:wing"] = w
            for k2, s2 in v.items(): self._sp[f"duck:{k2[0]}:{int(k2[1])}"] = s2
            return self._sp[name]
        else:
            fn, w, h, ol, oc = MISC[name]; s = make_sprite(w, h, fn, outline=ol, ocolor=oc or (0, 0, 0))
        self._sp[name] = s; return s
    def prebuild(self, names):
        self.sp("duck:open:0")
        for n in ["star", "cloud"] + list(names): self.sp(n)
    def spot(self, color):
        if color not in self._spots: self._spots[color] = art.make_spot(color)
        return self._spots[color]

    # characters ---------------------------------------------------------
    def draw_duck(self, fr, cx, cy, sc, gt, talking, wave=False, eyes=None, angle=0, sx=1.0, sy=1.0, wing=None, flip=False):
        blink = (gt % 3.7) < 0.13
        em = eyes or ("happy" if blink else "open")
        if eyes is None and blink: em = "happy"
        mouth = talking and (int(gt * 9) % 3 != 2)
        bob = math.sin(gt * 2 * math.pi * 0.7) * 8 * sc * self.u
        s = sc * self.u
        img = self.sp(f"duck:{em}:{int(mouth)}")
        paste(fr, img, cx, cy + bob, s, angle=angle, sx=sx, sy=sy, flip=flip)
        if wing is None: wing = (25 + 38 * math.sin(gt * 9)) if wave else 8 + 5 * math.sin(gt * 2)
        ox, oy = (300 - 200) * s * sx, (320 - 240) * s * sy
        if flip: ox = -ox
        if angle:
            a = math.radians(-angle); ox, oy = ox * math.cos(a) - oy * math.sin(a), ox * math.sin(a) + oy * math.cos(a)
        paste(fr, self.sp("duck:wing"), cx + ox, cy + bob + oy, s, angle=(-wing if flip else wing) + angle, flip=flip)

    def draw_vehicle(self, fr, vid, cx, cy, s, dist, flash=False, gt=0):
        body = self.sp(f"veh:{vid}"); paste(fr, body, cx, cy, s)
        wh = self.sp("wheel")
        for x, y, r in art.VEHICLE_WHEELS[vid]:
            ang = -math.degrees(dist / (r * s * 1.0 + 1e-6))
            paste(fr, wh, cx + (x - 300) * s, cy + (y - 200) * s, s * r / 50, angle=ang % 360)
        if flash:
            lights = {"firetruck": [((470, 85), (255, 60, 60))], "police": [((265, 97), (255, 60, 60)), ((335, 97), (60, 120, 255))]}
            for i, ((lx, ly), c) in enumerate(lights.get(vid, [])):
                on = (int(gt * 6) + i) % 2 == 0
                if on: paste(fr, self.spot(c), cx + (lx - 300) * s, cy + (ly - 200) * s, 0.22 * s)
        if vid == "train":
            for i in range(4):
                ph = (gt * 0.7 + i / 4) % 1
                paste(fr, self.sp("cloud"), cx + (450 - 300 - ph * 160) * s, cy + (80 - 200 - ph * 260) * s,
                      (0.25 + ph * 0.45) * s, alpha=clamp(1.2 - ph * 1.2) * 0.9)

    def burst(self, fr, cx, cy, ts, seed, scale=1.0, n=14, sprite="star"):
        if ts < 0 or ts > 1.4: return
        rnd = random.Random(seed); img = self.sp(sprite)
        for i in range(n):
            a = rnd.uniform(0, 2 * math.pi); v = rnd.uniform(380, 700) * self.u * scale
            x = cx + math.cos(a) * v * ts; y = cy + math.sin(a) * v * ts + 500 * self.u * ts * ts
            paste(fr, img, x, y, rnd.uniform(0.35, 0.7) * self.u * scale, alpha=clamp(1.4 - ts), angle=rnd.uniform(-1, 1) * 300 * ts)

    def txt(self, fr, s, size, color, x, y, p=1.0, maxw=None, stroke=(255, 255, 255), sw=None, angle=0):
        if p <= 0.01: return
        img = text_sprite(s, int(size * self.u), color, stroke, sw)
        sc = fit(img, maxw) if maxw else 1.0
        paste(fr, img, x, y, sc * p, angle=angle)
    def rainbow(self, fr, s, size, x, y, p=1.0, maxw=None):
        if p <= 0.01: return
        img = rainbow_sprite(s, int(size * self.u)); sc = fit(img, maxw) if maxw else 1.0
        paste(fr, img, x, y, sc * p)

    # base frame -------------------------------------------------------
    def frame(self, gt, seg, t, talking):
        fr = self.bg.copy(); W, H, u = self.W, self.H, self.u
        if self.theme != "stage":
            for i, (y, spd, sc) in enumerate([(0.10, 18, 0.9), (0.22, 11, 0.6), (0.06, 7, 0.45)]):
                x = (i * W * 0.37 + gt * spd * u) % (W + 400 * u) - 200 * u
                paste(fr, self.sp("cloud"), x, H * y + (60 * u if self.portrait else 0), sc * u)
        fn = self.extra.get(seg.kind) or getattr(self, "scene_" + seg.kind)
        fn(fr, seg, t, gt, talking) if seg.kind not in self.extra else fn(self, fr, seg, t, gt, talking)
        if self.header and seg.kind not in ("title", "outro") and not seg.data.get("noheader"):
            paste(fr, self.header, W / 2, (H * 0.05 if self.portrait else 48 * u), 1)
        if self.brand:
            paste(fr, self.brand, W - self.brand.width / 2 - 24 * u, H - self.brand.height / 2 - 14 * u, 1, alpha=0.85)
        return fr

    # generic scenes ---------------------------------------------------
    def scene_title(self, fr, s, t, gt, talking):
        W, H, u = self.W, self.H, self.u; d = s.data
        p = ease_out_back(t / 0.5); out = ease_io((s.dur - t) / 0.35)
        if self.portrait: dx, dy, ds, tx, ty = W * 0.5, H * 0.40, 1.5, W * 0.5, H * 0.66
        else: dx, dy, ds, tx, ty = W * 0.22, H * 0.55, 1.4, W * 0.66, H * 0.30
        paste(fr, self.spot((255, 255, 255)), dx, dy, 1.4 * u * p)
        self.draw_duck(fr, dx, dy, ds * p * out, gt, talking, wave=True)
        mw = W * (0.92 if self.portrait else 0.62)
        self.rainbow(fr, d["title"], 140, tx, ty, ease_out_back((t - 0.25) / 0.5) * out, mw)
        self.txt(fr, d.get("sub", ""), 76, BLUE, tx, ty + 135 * u, ease_out_back((t - 0.6) / 0.5) * out, mw)
        items = d.get("items", [])
        n = len(items)
        for i, nm in enumerate(items):
            q = ease_out_back((t - 0.05 - i * 0.12) / 0.4) * out
            if self.portrait: x = W * (0.5 + (i - (n - 1) / 2) * 0.9 / max(n, 1)); y = H * 0.84
            else: x = tx + (i - (n - 1) / 2) * min(175, 900 / max(n, 1)) * u; y = ty + 340 * u
            y += math.sin(gt * 3 + i) * 10 * u
            sc = 0.32 * (0.85 if nm.startswith("veh") else 1) * (min(1, 6 / n) if self.portrait else 1)
            paste(fr, self.sp(nm), x, y, sc * u * q, angle=math.sin(gt * 2 + i) * 5)
        if t < 1.2: self.burst(fr, dx, dy - 100 * u, t - 0.1, 77)

    def item_layout(self):
        W, H = self.W, self.H
        if self.portrait: return dict(fx=W * 0.5, fy=H * 0.36, fs=1.25, tx=W * 0.5, ty1=H * 0.63, ty2=H * 0.73, mw=W * 0.9)
        return dict(fx=W * 0.35, fy=H * 0.48, fs=1.12, tx=W * 0.71, ty1=H * 0.40, ty2=H * 0.58, mw=W * 0.52)

    def scene_item(self, fr, s, t, gt, talking):
        W, H, u = self.W, self.H, self.u; it = s.data["item"]; L = self.item_layout()
        fx, fy, fs = L["fx"], L["fy"], L["fs"] * it.get("scale", 1.0)
        out = clamp((s.dur - t) / 0.4); veh = it["sprite"].startswith("veh:")
        if veh and not self.portrait: fx, fs = W * 0.30, fs * 0.92
        if it.get("action") and not self.portrait: fx, fs = W * 0.28, fs * 0.9; L = dict(L, tx=W * 0.72, mw=W * 0.44)
        reveal_t = s.start("bvi") + (s.st["bvi"][1] - s.start("bvi")) * it.get("reveal", 0.55)
        colored = t >= reveal_t
        col = it.get("color", (255, 255, 255))
        pulse = 1 + 0.05 * math.sin(gt * 4) if colored else 1
        if veh:
            p = 1.0
            ent = ease_out(t / 1.1); ex = ease_io((t - (s.dur - 0.9)) / 0.9)
            x = fx + (1 - ent) * W * 0.75 - ex * W * 0.85
            dist = (1 - ent) * W * 0.75 * -1 + ex * W * 0.85 * -1
            dist = -(x - fx)  # wheels rotate according to displacement
            bounce = abs(math.sin(gt * 12)) * 5 * u if (ent < 1 or ex > 0) else abs(math.sin(gt * 6)) * 2 * u
            paste(fr, self.spot(col if colored else (255, 255, 255)), fx, fy, fs * 1.25 * u * pulse * clamp(ent * 1.2) * (1 - ex))
            flash = s.has("snd") and t >= s.start("snd")
            self.draw_vehicle(fr, it["sprite"][4:], x, fy - bounce, fs * u * 0.95, dist, flash, gt)
            fpos = (x, fy)
        else:
            p = ease_out_back(t / 0.5) * ease_io(out)
            paste(fr, self.spot(col if colored else (255, 255, 255)), fx, fy, fs * 1.25 * u * p * pulse)
            wob = math.sin(gt * 2.4) * 10 * u; jump = 0; ang = math.sin(gt * 1.7) * 4; sx = sy = 1.0; ox = 0
            for key in ("nvi", "bvi", "rvi", "snd"):
                if s.has(key):
                    ts = s.since(key, t)
                    if 0 <= ts < 0.5: jump = -math.sin(ts / 0.5 * math.pi) * 40 * u
            act = it.get("action")
            if act and t >= reveal_t - 0.3:
                ta = t - (reveal_t - 0.3)
                if act == "roll": ox = math.sin(ta * 2.2) * 90 * u; ang = -ox / (220 * u) * 57.3
                elif act == "jump": jump = -abs(math.sin(ta * 5)) * 90 * u; sy = 1 - 0.12 * max(0, math.cos(ta * 10)); sx = 2 - sy
                elif act == "spin": ang = ta * 180
                elif act == "beat": sx = sy = 1 + 0.12 * max(0, math.sin(ta * 9)) ** 4
                elif act == "twinkle": ang = math.sin(ta * 6) * 18; sx = sy = 1 + 0.06 * math.sin(ta * 12)
                elif act == "slide": ox = math.sin(ta * 3) * 80 * u
            if it.get("talks") and talking and colored:
                sy *= 1 + 0.06 * math.sin(gt * 40); sx *= 1 - 0.03 * math.sin(gt * 40)
            paste(fr, self.sp(it["sprite"]), fx + ox, fy + wob + jump, fs * u * p * it.get("sprite_scale", 1.0), angle=ang, sx=sx, sy=sy)
            fpos = (fx, fy)
        tx, ty1, ty2, mw = L["tx"], L["ty1"], L["ty2"], L["mw"]
        if t < s.start("nvi"):
            qs = s.since("q", t) - 0.2
            if qs > 0:
                self.txt(fr, "?", 320, (255, 120, 40), tx, (ty1 + ty2) / 2 + math.sin(gt * 5) * 18 * u,
                         ease_out_back(qs / 0.5) * ease_io(out), angle=math.sin(gt * 3) * 8)
        elif t < reveal_t:
            self.txt(fr, it["vi"], 130, INK, tx, ty1, ease_out_back(s.since("nvi", t) / 0.45) * ease_io(out), mw)
            self.txt(fr, it["en"], 100, BLUE, tx, ty2, ease_out_back(s.since("nen", t) / 0.45) * ease_io(out), mw)
        else:
            b = ease_out_back((t - reveal_t) / 0.5) * ease_io(out)
            beat = 1 + 0.06 * max(0, math.sin((t - reveal_t) * 7)) if t > s.start("rvi") else 1
            self.txt(fr, it["big_vi"], 190, it.get("tcolor", col), tx, ty1, b * beat, mw, sw=int(14 * u))
            self.txt(fr, it["big_en"], 105, it.get("tcolor", col), tx, ty2 + 20 * u, ease_out_back(s.since("ben", t) / 0.45) * ease_io(out), mw)
            self.burst(fr, fpos[0], fpos[1], t - reveal_t, hash(it["vi"]) % 1000)
        if it["sprite"].startswith("duck"): return
        if self.portrait: self.draw_duck(fr, W * 0.20, H * 0.88, 0.75, gt, talking)
        else: self.draw_duck(fr, W * 0.085, H * 0.80, 0.62, gt, talking)

    def scene_review(self, fr, s, t, gt, talking):
        W, H, u = self.W, self.H, self.u; items = s.data["items"]; qs = s.data["qs"]; byid = {i["id"]: i for i in items}
        cur = None
        for i in range(len(qs)):
            if t >= s.start(f"q{i}"): cur = i
        target = qs[cur][0] if cur is not None and t >= s.start(f"a{cur}") else None
        out = clamp((s.dur - t) / 0.4); n = len(items)
        for i, it in enumerate(items):
            x = W * (0.5 + (i - (n - 1) / 2) * (0.84 / n)); y = H * 0.50 + math.sin(gt * 2.5 + i) * 10 * u
            p = ease_out_back((t - i * 0.12) / 0.5) * ease_io(out)
            base = (0.48 if n <= 5 else 0.40) * (0.8 if it["sprite"].startswith("veh") else 1)
            sc, al = base, 1.0
            if target:
                if it["id"] == target:
                    ts = s.since(f"a{cur}", t); sc = base * (1 + 0.42 * ease_out_back(ts / 0.5)) + 0.02 * math.sin(gt * 6)
                    paste(fr, self.spot(it.get("color", (255, 220, 120))), x, y, 0.85 * u * p); self.burst(fr, x, y, ts, 50 + cur, 0.8)
                else: al = 0.45
            paste(fr, self.sp(it["sprite"]), x, y, sc * u * p, alpha=al)
        if cur is None:
            self.rainbow(fr, "Ôn Tập • Review", 130, W / 2, H * 0.20, ease_out_back(t / 0.5) * out)
        else:
            tid, q, a, qen = qs[cur]; tq = s.since(f"q{cur}", t)
            self.txt(fr, q, 100, INK, W / 2, H * 0.17, ease_out_back(tq / 0.45) * out, W * 0.9)
            self.txt(fr, qen, 70, BLUE, W / 2, H * 0.27, ease_out_back((tq - 0.3) / 0.45) * out, W * 0.9)
            if target:
                it = byid[target]
                self.txt(fr, it.get("rlabel", f"{it['vi']} • {it['en']}"), 105, it.get("tcolor", it.get("color", INK)), W / 2, H * 0.78,
                         ease_out_back(s.since(f"a{cur}", t) / 0.45) * out, W * 0.8, sw=int(10 * u))
        self.draw_duck(fr, W * 0.075, H * 0.82, 0.55, gt, talking)

    def scene_outro(self, fr, s, t, gt, talking):
        W, H, u = self.W, self.H, self.u; d = s.data
        p = ease_out_back(t / 0.6)
        dx, dy = (W * 0.5, H * 0.40) if self.portrait else (W * 0.22, H * 0.55)
        paste(fr, self.spot((255, 255, 255)), dx, dy, 1.4 * u * p)
        self.draw_duck(fr, dx, dy, 1.45 * p, gt, talking, wave=True, eyes="happy" if t > s.dur - 2.5 else None)
        tx = W * 0.5 if self.portrait else W * 0.64; ty = H * 0.66 if self.portrait else H * 0.34
        mw = W * (0.92 if self.portrait else 0.62)
        self.rainbow(fr, d.get("big", "Bé giỏi quá!"), 150, tx, ty, ease_out_back((t - 0.2) / 0.6), mw)
        if s.has("b"): self.txt(fr, d.get("sub", "Great job!"), 90, BLUE, tx, ty + 130 * u, ease_out_back(s.since("b", t) / 0.5), mw)
        if s.has("c"): self.txt(fr, d.get("bye", "Hẹn gặp lại! • See you!"), 80, (240, 120, 30), tx, ty + 290 * u, ease_out_back(s.since("c", t) / 0.5), mw)
        for j in range(3): self.burst(fr, tx + (j - 1) * 300 * u, ty, (t - 0.3 - j * 0.35) % 2.2, 90 + j)

    # counting ---------------------------------------------------------
    def scene_count(self, fr, s, t, gt, talking):
        W, H, u = self.W, self.H, self.u; d = s.data; n = d["n"]; nm = d["sprite"]
        out = ease_io((s.dur - t) / 0.4)
        if self.portrait: nx, ny, ax0, ax1, ay0, ay1 = W * 0.5, H * 0.20, W * 0.08, W * 0.92, H * 0.33, H * 0.72
        else: nx, ny, ax0, ax1, ay0, ay1 = W * 0.20, H * 0.45, W * 0.38, W * 0.95, H * 0.17, H * 0.80
        col = d["color"]
        np_ = ease_out_back(t / 0.5) * out
        paste(fr, self.spot(col), nx, ny, 0.9 * u * np_)
        beat = 1.0
        for i in range(n):
            if s.has(f"c{i}") and 0 <= s.since(f"c{i}", t) < 0.35: beat = 1 + 0.15 * math.sin(s.since(f"c{i}", t) / 0.35 * math.pi)
        self.txt(fr, str(n), 330, col, nx, ny, np_ * beat, sw=int(18 * u))
        if s.has("nen"): self.txt(fr, d["en_word"], 80, BLUE, nx, ny + (210 if not self.portrait else 190) * u, ease_out_back(s.since("nen", t) / 0.4) * out)
        cols = n if n <= 5 else (5 if not self.portrait else 4) if n > 5 else n
        if self.portrait: cols = min(n, 3 if n <= 9 else 4)
        rows = math.ceil(n / cols)
        cw = (ax1 - ax0) / cols; ch = (ay1 - ay0) / max(rows, 1)
        cell = min(cw, ch); sc = cell / (500 * u) * 0.85 * (0.8 if nm.startswith("veh") else 1)
        for i in range(n):
            r, c = divmod(i, cols); in_row = min(cols, n - r * cols)
            x = (ax0 + ax1) / 2 + (c - (in_row - 1) / 2) * cw
            y = (ay0 + ay1) / 2 + (r - (rows - 1) / 2) * ch
            k = f"c{i}"
            if not s.has(k) or t < s.start(k): continue
            ts = s.since(k, t); p = ease_out_back(ts / 0.4) * out
            hop = -math.sin(clamp(ts / 0.4) * math.pi) * 30 * u
            lit = 1 + (0.08 * math.sin((t - s.start("sum")) * 6) if s.has("sum") and t >= s.start("sum") else 0)
            if nm == "duck":
                self.draw_duck(fr, x, y + hop, sc * 1.2 * p * lit, gt + i, False)
            else:
                paste(fr, self.sp(nm), x, y + hop + math.sin(gt * 3 + i) * 6 * u, sc * u * p * lit, angle=math.sin(gt * 2 + i) * 5)
            if ts < 0.9:
                self.txt(fr, str(i + 1), 80, col, x, y - cell * 0.45 - ts * 40 * u, clamp(1 - ts / 0.9) * 1.0)
        if s.has("sum") and t >= s.start("sum"):
            ts = s.since("sum", t)
            self.txt(fr, d["sum_label"], 80, INK, (ax0 + ax1) / 2 if not self.portrait else W / 2, (ay1 + 75 * u) if not self.portrait else H * 0.80,
                     ease_out_back(ts / 0.45) * out, (ax1 - ax0) if not self.portrait else W * 0.9)
            self.burst(fr, (ax0 + ax1) / 2, (ay0 + ay1) / 2, ts, 300 + n)
        if self.portrait: self.draw_duck(fr, W * 0.15, H * 0.90, 0.6, gt, talking)
        else: self.draw_duck(fr, W * 0.075, H * 0.84, 0.5, gt, talking)

# ============================================================== video spec + render
class Video:
    def __init__(self, name, segs, W=1920, H=1080, theme="meadow", header=None, music=None, needs=(),
                 extra=None, sfx_hook=None, audio_override=None, music_gain=0.16, brand=True):
        self.name, self.segs, self.W, self.H, self.theme, self.header = name, segs, W, H, theme, header
        self.music = music or {}; self.needs = needs; self.extra = extra or {}; self.sfx_hook = sfx_hook
        self.audio_override = audio_override; self.music_gain = music_gain; self.brand = brand

def default_sfx(seg):
    ev = []
    if seg.kind == "item":
        ev += [(0.0, "whoosh", 0.5)]
        if not seg.data["item"]["sprite"].startswith("veh"): ev.append((0.05, "pop", 0.7))
        b0, b1 = seg.st["bvi"]; ev.append((b0 + (b1 - b0) * seg.data["item"].get("reveal", 0.55), "ding", 0.55))
    elif seg.kind == "review":
        ev += [(seg.start(f"a{i}"), "sparkle", 0.5) for i in range(len(seg.data["qs"]))]
    elif seg.kind in ("title", "outro"):
        ev.append((0.15, "sparkle", 0.45))
    elif seg.kind == "count":
        ev += [(seg.start(f"c{i}"), "pop", 0.6) for i in range(seg.data["n"])] + [(0.05, "boing", 0.4)]
        if seg.has("sum"): ev.append((seg.start("sum"), "sparkle", 0.45))
    return ev

_CTX = {}
def _worker(a, b, path):
    R, segs, fenv, W, H = _CTX["R"], _CTX["segs"], _CTX["fenv"], _CTX["W"], _CTX["H"]
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-threads", "1", path],
                          stdin=subprocess.PIPE)
    for i in range(a, b):
        gt = i / FPS; s = seg_at(segs, gt); idx = int(gt * SR)
        talk = idx < len(fenv) and fenv[idx] > 0.03
        ff.stdin.write(R.frame(gt, s, gt - s.t0, talk).convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()

def seg_at(segs, gt):
    for s in segs:
        if gt < s.t0 + s.dur: return s
    return segs[-1]

def render(v, stills=None, workers=4):
    segs = v.segs
    tts_all(tts_items(segs))
    t0 = 0.0
    for s in segs: s.layout(); s.t0 = t0; t0 += s.dur
    total = t0; n = int(total * SR) + SR
    print(f"[{v.name}] duration {total:.1f}s", flush=True)
    if v.audio_override:
        vo, fx, music, mg = v.audio_override(segs, total, n)
    else:
        vo = np.zeros(n, np.float32); fx = np.zeros(n, np.float32)
        for s in segs:
            for kind, st, a, g in s.clips: mixin(vo if kind == "voice" else fx, a, s.t0 + st, g)
            for at, name, g in (v.sfx_hook or default_sfx)(s): mixin(fx, sfx(name), s.t0 + at, g)
        music = np.zeros(n, np.float32); m = make_music(total, **v.music); music[: len(m)] = m; mg = v.music_gain
    env = np.convolve(np.abs(vo), np.ones(int(0.25 * SR)) / (0.25 * SR), "same")
    mix = vo + fx + music * mg * (1 - 0.6 * np.clip(env / 0.04, 0, 1))
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.92
    wav = os.path.join(OUT, f"_{v.name}.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", wav], input=mix.astype(np.float32).tobytes(), check=True)
    fenv = np.convolve(np.abs(vo), np.ones(int(0.06 * SR)) / (0.06 * SR), "same")
    R = Renderer(v.W, v.H, v.theme, v.header, v.brand); R.extra = v.extra; R.prebuild(v.needs)
    if stills:
        paths = []
        for gt in stills:
            s = seg_at(segs, gt); idx = int(gt * SR)
            img = R.frame(gt, s, gt - s.t0, idx < len(fenv) and fenv[idx] > 0.03).convert("RGB")
            p = os.path.join(OUT, f"still_{v.name}_{gt:05.1f}.png"); img.save(p); paths.append(p)
        return paths
    _CTX.update(R=R, segs=segs, fenv=fenv, W=v.W, H=v.H)
    nf = int(total * FPS); bounds = [nf * i // workers for i in range(workers + 1)]
    ctx = mp.get_context("fork"); procs = []; parts = []
    for i in range(workers):
        p = os.path.join(OUT, f"_{v.name}_part{i}.mp4"); parts.append(p)
        pr = ctx.Process(target=_worker, args=(bounds[i], bounds[i + 1], p)); pr.start(); procs.append(pr)
    for pr in procs: pr.join()
    lst = os.path.join(OUT, f"_{v.name}_list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    outp = os.path.join(OUT, f"{v.name}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", "-movflags", "+faststart", outp], check=True)
    for p in parts: os.remove(p)
    os.remove(lst)
    print(f"[{v.name}] wrote {outp}", flush=True)
    return outp
