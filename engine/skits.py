"""Short funny skits: bé Na talks with Bắp and animal friends (vertical shorts).
Builds the voice/music/SFX track + a timeline JSON that remotion/src/Skit.tsx animates.
Usage: python3 skits.py [skit_id ...]   (default: all)"""
import json, os, subprocess, sys
import numpy as np
import bap
from bap import SR, mixin, sfx, tts_all, voice

HERE = os.path.dirname(os.path.abspath(__file__))
REM = os.path.join(HERE, "..", "remotion")

# character voices: two Vietnamese neural voices reshaped by pitch/rate
bap.VOICES.update({
    "na": ("vi-VN-HoaiMyNeural", "+5%", "+45Hz"),     # bé Na (little girl)
    "bap": ("vi-VN-NamMinhNeural", "+12%", "+60Hz"),  # Bắp the duckling
    "heo": ("vi-VN-NamMinhNeural", "-8%", "-12Hz"),   # Heo (pig)
    "ech": ("vi-VN-NamMinhNeural", "+5%", "+25Hz"),   # Ếch (frog)
    "meo": ("vi-VN-HoaiMyNeural", "+10%", "+80Hz"),   # Mèo (cat)
})

# ---------------------------------------------------------------- scripts
# line: (who, text, [actions]) ; pause: ("pause", seconds, [actions])
# action: (kind, target, offset)  offset: seconds from line start, or "end"
SKITS = {
    "do-be-con-gi": dict(
        title="Đố Bé Con Gì?", theme="meadow",
        cast={"na": [0.27, 0.82, 1.0], "bap": [0.74, 0.82, 0.95],
              "cat": [0.50, 0.50, 0.9, "hidden"], "frog": [0.50, 0.50, 0.9, "hidden"]},
        lines=[
            ("na", "Bắp ơi! Mình chơi đố vui nhé!", [("wave", "na", 0)]),
            ("bap", "Hay quá! Bé đoán nhé: con gì kêu meo meo?", [("jump", "bap", 0)]),
            ("pause", 2.4, [("think", "na", 0)]),
            ("na", "Con mèo!", [("appear", "cat", "end"), ("sfx", "pop", "end")]),
            ("meo", "Meo meo! Đúng rồi!", [("talk", "cat", 0), ("confetti", "", 0)]),
            ("bap", "Giỏi quá! Thế con gì kêu ộp ộp?", [("hide", "cat", 0), ("jump", "bap", 0)]),
            ("pause", 2.4, [("think", "na", 0)]),
            ("na", "Con ếch!", [("appear", "frog", "end"), ("sfx", "boing", "end")]),
            ("ech", "Ộp ộp! Chào các bạn!", [("talk", "frog", 0), ("jump", "frog", 0)]),
            ("bap", "Còn con gì kêu quạc quạc nào?", [("hide", "frog", 0)]),
            ("pause", 2.0, [("think", "na", 0)]),
            ("na", "Là Bắp đó!", [("point", "na", 0)]),
            ("bap", "Hi hi! Đúng rồi! Quạc quạc!", [("jump", "bap", 0), ("confetti", "", 0), ("sfx", "sparkle", 0)]),
            ("na", "Bé ở nhà đoán đúng hết chưa nè?", [("wave", "na", 0), ("wave", "bap", 0)]),
        ]),
    "heo-con-tham-an": dict(
        title="Heo Con Tham Ăn", theme="sunset",
        cast={"na": [0.26, 0.82, 1.0], "pig": [0.71, 0.78, 0.85], "bap": [0.87, 0.97, 0.55, "hidden"]},
        lines=[
            ("heo", "Ụt ịt! Đói bụng quá đi!", [("shake", "pig", 0)]),
            ("na", "Heo ơi, Na cho bạn quả táo nè!", [("give", "fruit:apple", 0)]),
            ("heo", "Măm măm! Ngon quá!", [("eat", "fruit:apple", 0), ("grow", "pig", 0.3), ("sfx", "chomp", 0.1)]),
            ("heo", "Ụt ịt! Còn nữa không?", [("jump", "pig", 0)]),
            ("na", "Quả chuối nè!", [("give", "fruit:banana", 0)]),
            ("heo", "Măm măm măm!", [("eat", "fruit:banana", 0), ("grow", "pig", 0.3), ("sfx", "chomp", 0.1)]),
            ("heo", "Còn nữa! Còn nữa!", [("jump", "pig", 0)]),
            ("na", "Chỉ còn quả dưa hấu to ơi là to thôi!", [("give", "fruit:watermelon", 0.4)]),
            ("heo", "Măm măm măm măm!", [("eat", "fruit:watermelon", 0), ("grow", "pig", 0.4), ("grow", "pig", 1.2), ("sfx", "chomp", 0.1)]),
            ("pause", 0.6, []),
            ("heo", "Ợ!", [("burp", "pig", 0), ("sfx", "boing", 0)]),
            ("na", "Ha ha ha!", [("laugh", "na", 0), ("appear", "bap", 0)]),
            ("bap", "Ăn từ từ thôi Heo ơi!", [("wave", "bap", 0)]),
            ("heo", "Hì hì, no quá đi mất!", [("shrink", "pig", 0.3), ("jump", "pig", 0.3)]),
            ("na", "Các bạn nhớ ăn từ từ, nhai thật kỹ nhé!", [("wave", "na", 0)]),
        ]),
    "ech-hat-xi": dict(
        title="Ếch Hắt Xì", theme="mint",
        cast={"na": [0.22, 0.82, 1.0], "frog": [0.52, 0.80, 0.72], "bap": [0.81, 0.82, 0.85]},
        lines=[
            ("ech", "Ha... ha...", [("inhale", "frog", 0)]),
            ("ech", "Hắt xì!", [("sneeze", "frog", 0), ("blow", "bap", 0.1), ("sfx", "whoosh", 0), ("leaves", "", 0)]),
            ("bap", "Ối! Bắp bay mất rồi!", [("sfx", "slide_up", 0)]),
            ("na", "Ếch ơi! Khi hắt xì phải che miệng lại nhé!", [("point", "na", 0)]),
            ("ech", "À, Ếch hiểu rồi! Cảm ơn Na!", [("jump", "frog", 0)]),
            ("ech", "Ha... ha...", [("inhale", "frog", 0), ("cover", "frog", 0.3)]),
            ("ech", "Hắt xì!", [("sneeze_small", "frog", 0)]),
            ("bap", "Giỏi quá! Không ai bị bay nữa!", [("jump", "bap", 0), ("confetti", "", 0), ("sfx", "sparkle", 0)]),
            ("na", "Các bạn nhớ che miệng khi hắt xì nhé! Bye bye!", [("wave", "na", 0), ("wave", "bap", 0), ("jump", "frog", 0)]),
        ]),
}
WHO2CHAR = {"na": "na", "bap": "bap", "heo": "pig", "ech": "frog", "meo": "cat"}

# ---------------------------------------------------------------- VieNeu-TTS voices (Apache-2.0, commercial use allowed)
# who: (preset voice, pitch/formant factor)  >1 = higher, younger, more cartoony
VIENEU = {"na": ("Trúc Ly", 1.18), "bap": ("Hải Đăng", 1.32), "heo": ("Thiện Minh", 0.94),
          "ech": ("Quốc Tuấn", 1.15), "meo": ("Ngọc Trân", 1.28)}
ENGINE = os.environ.get("SKIT_VOICE", "vieneu")   # "vieneu" or "edge"
_vn = None
def vline(who, text):
    """synthesize one line -> float32 mono at SR (cached on disk)"""
    if ENGINE != "vieneu": return voice(who, text)
    import hashlib
    preset, f = VIENEU[who]
    key = hashlib.md5(f"vn3|{preset}|{f}|{text}".encode()).hexdigest()[:14]
    p = os.path.join(bap.AUD, f"vn_{key}.wav")
    if not os.path.exists(p):
        global _vn
        if _vn is None:
            from vieneu import Vieneu
            _vn = Vieneu()
        import soundfile as sf
        raw = p + ".raw.wav"; sf.write(raw, _vn.infer(text, voice=preset), 48000)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"asetrate={int(48000 * f)},aresample=48000,atempo={1 / f:.4f}", p], check=True)
        os.remove(raw)
    return bap.load_audio(p)

def burp():
    t = np.arange(int(0.6 * SR)) / SR
    f = 95 + 25 * np.sin(2 * np.pi * 9 * t)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) * 0.9
    y += bap.lowpass(bap.noise(0.6, 12), 6) * np.exp(-t * 6) * 0.6
    return y.astype(np.float32)

def build(sid):
    sk = SKITS[sid]
    items = [(w, txt) for w, txt, _ in sk["lines"] if w != "pause"]
    if ENGINE != "vieneu": tts_all(items)
    t = 0.9; events = []; acts = []; n = int(90 * SR)
    vo = np.zeros(n, np.float32); fx = np.zeros(n, np.float32); spk = []
    for w, txt, a in sk["lines"]:
        if w == "pause":
            d = txt
            events.append(dict(who="", text="?", t0=t, t1=t + d))
        else:
            y = vline(w, txt); d = len(y) / SR
            mixin(vo, y, t); events.append(dict(who=WHO2CHAR[w], text=txt.replace("[cười] ", ""), t0=round(t, 3), t1=round(t + d, 3)))
            spk.append((t, t + d, WHO2CHAR[w]))
        for kind, target, off in a:
            at = t + (d if off == "end" else off)
            if kind == "sfx": mixin(fx, sfx(target) if target != "chomp" else chomp(), at, 0.6)
            elif kind == "burp": mixin(fx, burp(), at, 0.8); acts.append(dict(kind=kind, target=target, t=round(at, 3)))
            else: acts.append(dict(kind=kind, target=target, t=round(at, 3)))
        t += d + (0.35 if w != "pause" else 0.1)
    total = t + 1.8; n2 = int(total * SR)
    vo, fx = vo[:n2], fx[:n2]
    music = bap.make_music(total, seed=77, bpm=104, key=2, prog="bounce")[:n2]
    env = np.convolve(np.abs(vo), np.ones(int(0.25 * SR)) / (0.25 * SR), "same")
    mix = vo + fx + music * 0.10 * (1 - 0.6 * np.clip(env / 0.04, 0, 1))
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.92
    os.makedirs(os.path.join(REM, "public"), exist_ok=True)
    wav = os.path.join(REM, "public", f"skit-{sid}.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", wav],
                   input=mix.astype(np.float32).tobytes(), check=True)
    fenv = np.convolve(np.abs(vo), np.ones(int(0.05 * SR)) / (0.05 * SR), "same"); fps = 30
    mouth = []
    for i in range(int(total * fps)):
        tt = i / fps; who = next((c for a0, a1, c in spk if a0 <= tt < a1), "")
        mouth.append([who, round(float(min(1, fenv[min(len(fenv) - 1, int(tt * SR))] / 0.1)), 2) if who else 0])
    data = dict(id=sid, title=sk["title"], theme=sk["theme"], cast=sk["cast"], events=events, acts=acts, total=round(total, 2), mouth=mouth)
    os.makedirs(os.path.join(REM, "src", "skits"), exist_ok=True)
    json.dump(data, open(os.path.join(REM, "src", "skits", f"{sid}.json"), "w"), ensure_ascii=False)
    print(sid, "total", round(total, 1), "s, lines", len(spk))

def chomp():
    t = np.arange(int(0.18 * SR)) / SR
    return (np.sin(2 * np.pi * 120 * t) * np.exp(-t * 30) * 0.7 + bap.noise(0.18, 3) * np.exp(-t * 60) * 0.2).astype(np.float32)

if __name__ == "__main__":
    for sid in (sys.argv[1:] or list(SKITS)): build(sid)
