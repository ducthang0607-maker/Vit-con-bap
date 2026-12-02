# Notes for Claude sessions

- Owner speaks Vietnamese; reply in Vietnamese, plain language (not a programmer).
- Audience: children under 6. Keep everything gentle, bright, non-scary; no ads/commercial pushes to kids.
- Mascot: "Bắp", a yellow duckling (drawn in `engine/art.py` and as vector SVG in `remotion/src/Song.tsx`). Brand text "Vịt Con Bắp", font Baloo 2.
- Never commit media (`*.mp4/*.mp3/*.wav`) – send deliverables to the user as files instead.
- Machine-generated singing (engine/sing.py) is weak; preferred path for songs is Suno (user-generated, paid plan) → `engine/suno_asr.py` + `engine/suno_align.py` → Remotion.
- Do not train/clone voices from Suno outputs (Suno ToS forbids it).
- QA before delivering: look at extracted frames, check loudness (~-16 dB mean), and run Whisper (`engine/asr.py`) on vocals.
- In the cloud sandbox: Remotion render needs `--browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell` (path may differ).
