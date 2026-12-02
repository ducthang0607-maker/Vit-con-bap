import json, re, sys, difflib, unicodedata, subprocess, numpy as np
MP3, WJ, OUTJ, WAV = sys.argv[1:5]
def norm(w):
    w = "".join(c for c in unicodedata.normalize("NFD", w.lower()) if unicodedata.category(c) != "Mn").replace("đ", "d")
    return re.sub(r"[^a-z0-9]", "", w)
C = ["Quạc quạc quạc! Vỗ tay nào!", "Quạc quạc quạc! Nhảy lên cao!", "Vịt con Bắp vui quá đi", "Bé ơi hát theo: quạc quạc quạc!"]
CS = [dict(duck="jump", fx=["notes"]), dict(duck="jump", fx=["confetti"]), dict(duck="spin", fx=["hearts"]),
      dict(duck="dance", props=["animal:cat@talk", "animal:dog@talk", "animal:pig@talk", "animal:frog@talk"], fx=["notes"])]
L = [("intro", "Quạc quạc! Một, hai, ba, đi!", dict(duck="wave", fx=["notes"])),
     ("verse", "Vịt con Bắp lông vàng óng", dict(duck="dance", fx=["sparkle"])),
     ("verse", "Lạch bà lạch bạch ra sân chơi", dict(duck="walk", props=["flower@float"] * 3)),
     ("verse", "Gặp bạn mèo kêu meo meo", dict(duck="surprised", props=["animal:cat@big@talk"])),
     ("verse", 'Bắp vẫy cánh: "Chào bạn ơi!"', dict(duck="wave", props=["animal:cat@big@talk"]))]
L += [("chorus", c, s) for c, s in zip(C, CS)]
L += [("verse", "Bắp gặp bạn chó gâu gâu", dict(duck="dance", props=["animal:dog@big@talk"])),
      ("verse", "Bạn heo ụt ịt chạy theo sau", dict(duck="walk", props=["animal:dog@talk", "animal:pig@talk"])),
      ("verse", "Cả bọn mình cùng nắm tay", dict(duck="dance", props=["animal:cat", "animal:dog", "animal:pig"], fx=["hearts"])),
      ("verse", "Xoay một vòng, ôi vui làm sao!", dict(duck="spin", props=["animal:cat", "animal:dog", "animal:pig"], fx=["confetti"]))]
L += [("chorus", c, s) for c, s in zip(C, CS)]
L += [("bridge", "Con gì kêu quạc quạc? Vịt con Bắp!", dict(duck="surprised", fx=["sparkle"])),
      ("bridge", "Con gì vàng như bắp? Vịt con Bắp!", dict(duck="jump", props=["shape:star@count"] * 3))]
L += [("chorus", c, s) for c, s in zip(C, CS)]
L += [("outro", "Quạc quạc quạc! Bye bye!", dict(duck="wave", fx=["hearts", "confetti"]))]
ref = [(li, wi, w) for li, (_, txt, _) in enumerate(L) for wi, w in enumerate(txt.split())]
asrw = json.load(open(WJ))
a = [norm(r[2]) for r in ref]; b = [norm(x["w"]) for x in asrw]
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
t = [None] * len(ref)
for blk in sm.get_matching_blocks():
    for k in range(blk.size): t[blk.a + k] = (asrw[blk.b + k]["s"], asrw[blk.b + k]["e"])
for tag, i1, i2, j1, j2 in sm.get_opcodes():   # map replaced spans proportionally
    if tag == "replace":
        for k in range(i2 - i1):
            jj = j1 + int(k * (j2 - j1) / (i2 - i1)); t[i1 + k] = (asrw[jj]["s"], asrw[jj]["e"])
matched = sum(x is not None for x in t)
# interpolate remaining
idx = [i for i, x in enumerate(t) if x]
for i in range(len(t)):
    if t[i] is None:
        p = max([j for j in idx if j < i], default=None); n = min([j for j in idx if j > i], default=None)
        if p is not None and n is not None:
            s = t[p][1] + (t[n][0] - t[p][1]) * (i - p) / (n - p); t[i] = (s, s + 0.25)
        elif p is not None: t[i] = (t[p][1] + 0.1 * (i - p), t[p][1] + 0.1 * (i - p) + 0.25)
        else: t[i] = (0.5, 0.75)
for i in range(1, len(t)):   # keep monotonic
    if t[i][0] < t[i - 1][0]: t[i] = (t[i - 1][1], t[i - 1][1] + 0.2)
lines = []
for li, (sec, txt, sc) in enumerate(L):
    ws = [t[k] for k, r in enumerate(ref) if r[0] == li]
    toks = [(round(s, 2), round(max(0.12, e - s), 2)) for s, e in ws]
    lines.append(dict(t0=round(ws[0][0] - 0.05, 2), t1=round(ws[-1][1] + 0.25, 2), text=txt, toks=toks, section="chorus" if sec == "chorus" else "verse",
                      props=sc.get("props", []), duck=sc.get("duck", "dance"), fx=sc.get("fx", [])))
# audio: decode, tempo, mouth
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", MP3, "-ar", "44100", "-ac", "2", WAV], check=True)
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", MP3, "-f", "f32le", "-ac", "1", "-ar", "22050", "-"], capture_output=True).stdout, np.float32)
sr = 22050; hop = 256; fr = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, 1024)[::hop] * np.hanning(1024), axis=1))
flux = np.maximum(0, np.diff(np.log1p(fr), axis=0)).sum(1); flux -= flux.mean()
ac = np.correlate(flux, flux, "full")[len(flux) - 1:]
lag = lambda bpm: 60 / bpm * sr / hop
cands = np.arange(80, 160, 0.5); score = [ac[int(round(lag(b)))] + 0.5 * ac[int(round(2 * lag(b)))] for b in cands]
bpm = float(cands[int(np.argmax(score))])
total = len(x) / sr; fps = 30
band = np.abs(fr[:, 14:140]).sum(1); band /= np.percentile(band, 95)
mouth = []
for i in range(int(total * fps)):
    tt = i / fps; act = any(s - 0.03 <= tt <= s + d for ln in lines for s, d in ln["toks"])
    v = band[min(len(band) - 1, int(tt * sr / hop))]
    mouth.append(round(float(min(1, v * 1.1)) if act else 0.0, 2))
json.dump(dict(beat=60 / bpm, total=round(total, 2), lines=lines, mouth=mouth, title="Vịt Con Bắp", sub="Bap the Duckling Song"), open(OUTJ, "w"), ensure_ascii=False)
print(f"matched {matched}/{len(ref)} words, bpm {bpm}, total {total:.1f}s")
for ln in lines: print(f"{ln['t0']:6.2f}-{ln['t1']:6.2f} {ln['text']}")
