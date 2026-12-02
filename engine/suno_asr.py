import sys, json, asr
for p in sys.argv[1:]:
    segs, _ = asr.model().transcribe(asr.load16(p), language="vi", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
    words = []
    for s in segs:
        print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text.strip()}")
        words += [dict(w=w.word.strip(), s=round(w.start, 2), e=round(w.end, 2), p=round(w.probability, 2)) for w in s.words]
    json.dump(words, open(p.split("/")[-1][:8] + "_words.json", "w"), ensure_ascii=False)
    print("----")
