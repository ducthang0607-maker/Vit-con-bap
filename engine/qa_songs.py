"""QA: transcribe each rendered song and compare with the lyrics (word overlap with / without tone marks)."""
import sys, os, re, difflib, unicodedata, json
import asr, songs

def words(s):
    return [w for w in re.findall(r"[\wÀ-ỹ]+", s.lower().replace("^", ""), flags=re.UNICODE)]
def strip(w):
    return "".join(c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c) != "Mn").replace("đ", "d")

def lyrics(sid):
    out = []
    for kind, p in songs.S[sid]["parts"]:
        if isinstance(p, list):
            for ln in p: out += words(ln["text"])
    return out

def score(ref, hyp):
    a = difflib.SequenceMatcher(None, ref, hyp).ratio()
    b = difflib.SequenceMatcher(None, [strip(w) for w in ref], [strip(w) for w in hyp]).ratio()
    return round(a, 2), round(b, 2)

if __name__ == "__main__":
    res = {}
    for sid in sys.argv[1:]:
        f = os.path.join(songs.OUT, f"song-{songs.ORDER.index(sid) + 1:02d}-{sid}.mp4")
        hyp = words(asr.transcribe(f))
        ref = lyrics(sid)
        res[sid] = dict(exact=score(ref, hyp)[0], no_tone=score(ref, hyp)[1], heard=" ".join(hyp)[:400])
        print(sid, res[sid]["exact"], res[sid]["no_tone"], flush=True)
    json.dump(res, open(os.path.join(songs.OUT, "qa_songs.json"), "a"), ensure_ascii=False, indent=1)
