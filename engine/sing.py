"""Singing synthesis: Vietnamese per-syllable TTS -> WORLD vocoder re-pitched/re-timed onto melody notes.
Melodies are composed from the Vietnamese tones of each syllable (how Vietnamese children's songs are set)."""
import re, unicodedata, random, math
import numpy as np
import pyworld as pw
from bap import SR, voice, midi, mixin, tone, musicbox, sfx, env_ar

FP = 5.0  # frame period ms

# ------------------------------------------------------------------ Vietnamese tone detection
TONE_MARKS = {"́": "sac", "̀": "huyen", "̉": "hoi", "̃": "nga", "̣": "nang"}
def tone_of(syl):
    for ch in unicodedata.normalize("NFD", syl.lower()):
        if ch in TONE_MARKS: return TONE_MARKS[ch]
    return "ngang"

def clean(tok): return re.sub(r"[^\wÀ-ỹ'-]", "", tok, flags=re.UNICODE)

# ------------------------------------------------------------------ singing one syllable
_cache = {}
def analyse(x):
    x64 = x.astype(np.float64)
    f0, t = pw.harvest(x64, SR, f0_floor=90, f0_ceil=700, frame_period=FP)
    sp = pw.cheaptrick(x64, f0, t, SR); ap = pw.d4c(x64, f0, t, SR)
    return f0, sp, ap

def warp_formants(sp, alpha):
    if abs(alpha - 1) < 1e-3: return sp
    n = sp.shape[1]; src = np.arange(n) / alpha
    return np.stack([np.interp(src, np.arange(n), row) for row in sp])

def sing(lang, text, note, dur, prev_note=None, alpha=1.07, vib=0.25, keep=0.5, tail=0.0):
    key = (lang, text, note, round(dur, 3), prev_note, alpha, vib, keep) + ((tail,) if tail else ())
    if key in _cache: return _cache[key]
    import hashlib, os
    hk = hashlib.md5(repr(key).encode()).hexdigest()[:16]
    cdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio", "sung"); os.makedirs(cdir, exist_ok=True)
    cp = os.path.join(cdir, hk + ".npy")
    if os.path.exists(cp):
        y = np.load(cp); _cache[key] = y; return y
    x = voice(lang, text)
    akey = (lang, text)
    if akey not in _cache: _cache[akey] = analyse(x)
    f0, sp, ap = _cache[akey]
    n = len(f0); voiced = f0 > 0
    if re.search(r"(p|t|c|ch)$", text.lower()):   # checked syllables are sung short in Vietnamese
        dur = min(dur, n * FP / 1000 * 1.1)
    out_n = max(8, int(dur * 1000 / FP))
    if not voiced.any():
        idx = np.linspace(0, n - 1, out_n).astype(int); f0n = np.zeros(out_n)
    else:
        v0 = int(np.argmax(voiced)); v1 = n - int(np.argmax(voiced[::-1]))
        pre = list(range(max(0, v0 - 16), v0)); post = list(range(v1, min(n, v1 + 8)))
        core = v1 - v0; a = min(8, core // 3); b = max(min(8, core // 3), int(core * tail)) if tail else min(8, core // 3)
        mid_n = max(2, out_n - len(pre) - len(post) - a - b)
        mid = np.linspace(v0 + a, v1 - b - 1, mid_n)
        idx = np.concatenate([pre, np.arange(v0, v0 + a), mid, np.arange(v1 - b, v1), post]).round().astype(int)
        idx = np.clip(idx, 0, n - 1)
        hz = midi(note); m = len(idx); tt = np.arange(m) * FP / 1000
        f0n = np.full(m, hz)
        if prev_note is not None:  # portamento from previous note
            g = np.clip(tt / 0.045, 0, 1); f0n = midi(prev_note) * (hz / midi(prev_note)) ** g
        ramp = np.clip((tt - 0.22) / 0.2, 0, 1)
        f0n = f0n * 2 ** (vib / 12 * ramp * np.sin(2 * np.pi * 5.5 * tt))
        if keep > 0:  # keep part of the spoken tone contour so words stay intelligible
            med = np.median(f0[voiced]); ratio = np.where(voiced[idx], f0[idx], med) / med
            ratio = np.clip(ratio, 0.6, 1.6); f0n = f0n * ratio ** keep
        f0n = np.where(voiced[idx], f0n, 0.0)
    sp2 = warp_formants(sp[idx], alpha); ap2 = ap[idx]
    y = pw.synthesize(np.ascontiguousarray(f0n), np.ascontiguousarray(sp2), np.ascontiguousarray(ap2), SR, FP).astype(np.float32)
    y *= env_ar(len(y), 0.006, 0.03)
    y = y / (np.abs(y).max() + 1e-9) * 0.8
    _cache[key] = y; np.save(cp, y)
    return y

# ------------------------------------------------------------------ melody from tones
SCALE = [0, 2, 4, 7, 9]  # major pentatonic degrees
def pent_notes(key, lo, hi):
    return [n for n in range(lo - 12, hi + 13) if (n - key) % 12 in SCALE and lo <= n <= hi]

TONE_LEVEL = {"ngang": 0.55, "huyen": 0.25, "sac": 0.85, "hoi": 0.35, "nga": 0.9, "nang": 0.1}

def compose_line(sylls, key, lo, hi, chord_tones, rnd, prev=None, end_on=None):
    """map each syllable to a pentatonic note: tone sets the level, smoothed by previous note"""
    notes = pent_notes(key, lo, hi); out = []
    for i, s in enumerate(sylls):
        if s.startswith("en:"): lvl = 0.6
        else: lvl = TONE_LEVEL[tone_of(s)]
        target = lo + (hi - lo) * lvl
        cands = sorted(notes, key=lambda n: abs(n - target))[:3]
        if prev is not None:
            cands.sort(key=lambda n: abs(n - target) * 0.7 + abs(n - prev) * 0.5 + rnd.random() * 0.8)
        n = cands[0]
        if prev is not None and abs(n - prev) > 7: n = min(notes, key=lambda m: abs(m - (prev + np.sign(n - prev) * 5)))
        out.append(n); prev = n
    if end_on is not None and out:
        last = out[-1]; ct = [c for c in notes if (c - key) % 12 in [x % 12 for x in end_on]]
        if ct: out[-1] = min(ct, key=lambda c: abs(c - last))
    return out

RHYTHM = {1: [8], 2: [4, 4], 3: [2, 2, 4], 4: [2, 2, 2, 2], 5: [1, 1, 2, 2, 2],
          6: [2, 2, 2, 2, 4, 4], 7: [2, 2, 2, 2, 2, 2, 4], 8: [2, 2, 1, 1, 2, 2, 2, 4], 9: [1, 1, 2, 1, 1, 2, 2, 2, 4]}
def rhythm(n):
    r = RHYTHM.get(n)
    if r is None: r = [1] * (n - 1) + [16 - (n - 1)] if n < 16 else [1] * n
    return r   # in eighth notes; sums to 8 (1 bar) or 16 (2 bars)

CHORDS = {"I": [0, 4, 7], "V": [7, 11, 14], "vi": [9, 12, 16], "IV": [5, 9, 12], "ii": [2, 5, 9]}
PROG = {"verse": ["I", "V", "vi", "IV"], "chorus": ["IV", "V", "I", "I"], "folk": ["I", "IV", "V", "I"], "lull": ["I", "IV", "I", "V"]}


# ------------------------------------------------------------------ v2: real singing (on-pitch, sustained, legato, vibrato)
def sing2(lang, text, note, dur, prev_note=None, alpha=1.0, vib=0.45, keep=0.08, breath=0.45):
    import hashlib, os
    key = ("v2", lang, text, note, round(dur, 3), prev_note, alpha, vib, keep, breath)
    if key in _cache: return _cache[key]
    hk = hashlib.md5(repr(key).encode()).hexdigest()[:16]
    cdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio", "sung2"); os.makedirs(cdir, exist_ok=True)
    cp = os.path.join(cdir, hk + ".npy")
    if os.path.exists(cp):
        y = np.load(cp); _cache[key] = y; return y
    x = voice(lang, text); akey = (lang, text)
    if akey not in _cache: _cache[akey] = analyse(x)
    f0, sp, ap = _cache[akey]
    n = len(f0); voiced = f0 > 0
    if re.search(r"(p|t|c|ch)$", text.lower()):          # checked syllables stay short
        dur = min(dur, n * FP / 1000 * 1.25)
    out_n = max(8, int(dur * 1000 / FP))
    if not voiced.any():
        idx = np.linspace(0, n - 1, out_n).astype(int); f0n = np.zeros(out_n); sp2 = sp[idx]; ap2 = ap[idx]
    else:
        v0 = int(np.argmax(voiced)); v1 = n - int(np.argmax(voiced[::-1]))
        pre = list(range(max(0, v0 - 14), v0)); post = list(range(v1, min(n, v1 + 4)))
        core = v1 - v0
        # nucleus = most energetic voiced region -> this is the vowel we sustain
        en = np.log(sp[v0:v1].sum(axis=1) + 1e-12)
        a = min(max(3, core // 5), 10); b = min(max(3, core // 4), 12)
        mid_n = max(2, out_n - len(pre) - len(post) - a - b)
        mid = np.linspace(v0 + a, v1 - b - 1, mid_n)
        idx = np.concatenate([pre, np.arange(v0, v0 + a), mid, np.arange(v1 - b, v1), post]).round().astype(int)
        idx = np.clip(idx, 0, n - 1)
        sp2 = sp[idx].copy(); ap2 = ap[idx].copy()
        # sustain: flatten the natural speech decay of loudness inside the vowel
        e = sp2.sum(axis=1); vmask = voiced[idx]
        target = np.percentile(e[vmask], 75) if vmask.any() else e.mean()
        lo = len(pre) + a; hi = len(idx) - len(post) - b
        if hi > lo:
            g = np.clip(target / (e[lo:hi] + 1e-12), 0.5, 4.0)
            g = np.convolve(g, np.ones(9) / 9, "same")
            sp2[lo:hi] *= g[:, None]
        # cleaner, less breathy tone in voiced frames
        ap2[vmask] = ap2[vmask] * breath
        hz = midi(note); m = len(idx); tt = np.arange(m) * FP / 1000
        start = midi(prev_note) if prev_note is not None else hz * 2 ** (-0.8 / 12)   # legato slide or small scoop
        g = np.clip(tt / 0.07, 0, 1); g = g * g * (3 - 2 * g)
        f0n = start * (hz / start) ** g
        ramp = np.clip((tt - 0.16) / 0.18, 0, 1)
        f0n = f0n * 2 ** (vib / 12 * ramp * np.sin(2 * np.pi * 5.6 * tt))
        if keep > 0:
            med = np.median(f0[voiced]); ratio = np.clip(np.where(voiced[idx], f0[idx], med) / med, 0.7, 1.4)
            f0n = f0n * ratio ** keep
        f0n = np.where(vmask, f0n, 0.0)
    sp2 = warp_formants(sp2, alpha)
    y = pw.synthesize(np.ascontiguousarray(f0n), np.ascontiguousarray(sp2), np.ascontiguousarray(ap2), SR, FP).astype(np.float32)
    y *= env_ar(len(y), 0.008, 0.045)
    y = y / (np.abs(y).max() + 1e-9) * 0.8
    _cache[key] = y; np.save(cp, y)
    return y

def on_pitch_ratio(y, notes_times):
    """share of voiced frames within ±50 cents of the intended note (singing-ness metric)"""
    f0, t = pw.harvest(y.astype(np.float64), SR, f0_floor=70, f0_ceil=900, frame_period=10)
    ok = tot = 0
    for ts, te, nn in notes_times:
        sel = (t >= ts + 0.06) & (t < te - 0.03) & (f0 > 0)
        if sel.any():
            c = 1200 * np.log2(f0[sel] / midi(nn)); c = (c + 600) % 1200 - 600
            ok += (np.abs(c) < 50).sum(); tot += sel.sum()
    return ok / max(1, tot)
