import sys, subprocess, numpy as np, os
if os.path.exists("/root/.ccr/ca-bundle.crt"):  # cloud proxy only
    os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt"); os.environ.setdefault("REQUESTS_CA_BUNDLE", "/root/.ccr/ca-bundle.crt")
from faster_whisper import WhisperModel
_m = None
def model(size="small"):
    global _m
    if _m is None: _m = WhisperModel(size, device="cpu", compute_type="int8", download_root=os.path.join(os.path.dirname(__file__), "models"))
    return _m
def load16(path, ss=None, t=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + (["-t", str(t)] if t else []) + ["-i", path, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
def transcribe(path, lang="vi", ss=None, t=None, chunk=None):
    a = load16(path, ss, t)
    parts = [a] if not chunk else [a[i:i + chunk * 16000] for i in range(0, len(a), chunk * 16000)]
    out = []
    for p in parts:
        segs, _ = model().transcribe(p, language=lang, beam_size=5, vad_filter=False, condition_on_previous_text=False)
        out += [s.text.strip() for s in segs]
    return " ".join(out)
if __name__ == "__main__":
    print(transcribe(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "vi"))
