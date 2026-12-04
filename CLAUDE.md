# Notes for Claude sessions

## Owner & channel
- Owner speaks Vietnamese; reply in Vietnamese, plain language (not a programmer). Works mostly from a phone.
- Channel "Vịt Con Bắp" (YouTube + TikTok), audience: children under 6. Keep everything gentle, bright, non-scary; no commercial pushes to kids. Always "Made for kids" on YouTube.
- Mascot "Bắp" (yellow duckling) + "bé Na" (little girl, pink dress, pigtails). Friends: Mèo, Heo, Ếch, Chó, Bò, Gà, Dê. Font Baloo 2. Brand text "Vịt Con Bắp".

## What exists (all in this repo)
- `engine/videos.py` – 5 learning videos (colors, vehicles, animals, counting, shapes) + Shorts. Delivered.
- `engine/songs.py` – 10 songs with synthesized singing (weak; owner found it dull). Delivered but superseded by the Suno approach.
- Suno path (preferred for songs): owner makes the song on Suno (PAID plan needed to monetize; Suno ToS forbids training on outputs) → `engine/suno_asr.py` + `engine/suno_align.py` → `remotion/` render (`Song`, `SongV`). "Vịt Con Bắp" Suno version done.
- `engine/skits.py` + `remotion/src/Skit.tsx` – funny talking skits (vertical): đố bé con gì, heo con tham ăn, ếch hắt xì. Voices: VieNeu-TTS v3 Turbo (Apache-2.0, commercial OK); avoid presets named like real people. Disney-style motion, speaker camera, iris in/out.
- `docs/HUONG-DAN-DANG-VIDEO.md` – titles/descriptions/tags/calendar.

## Pending / next steps
1. YouTube analysis: owner created a YouTube Data API v3 key, stored as env var `YOUTUBE_API_KEY` (send as `?key=` or header `X-Goog-Api-Key` to www.googleapis.com). Analyze top kids channels (VN + international): top videos, durations, upload cadence, title/thumbnail patterns → report + concrete recommendations. Use only the official API and public thumbnails; do NOT download others' videos.
2. Next skit episode: "Bắp chúc Giáng sinh" (post before 25/12), then "Mèo lười đánh răng", "Chia sẻ bánh", "Bắp giận dỗi", "Bắp qua đường", "Bắp đón Tết" (Tết 2027 ≈ early Feb).
3. Asset library chosen for new props: Noto Emoji (Apache-2.0). Twemoji (CC BY 4.0) only with attribution.
4. Better voices option discussed: ElevenLabs Starter (commercial license, Vietnamese in v3/v4) – owner hasn't decided.

## Rules
- Never commit media (`*.mp4/*.mp3/*.wav`) – send deliverables to the user as files.
- Vet any new GitHub tool for license (commercial use) and safety before installing; avoid "mass-produced content" generators (YouTube demonetizes them).
- QA before delivering: look at extracted frames, check loudness, run Whisper (`engine/asr.py`).

## Sandbox tips
- Remotion render: `--browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell` (path may differ). `cd remotion && npm install` first.
- VieNeu ONNX error "External data path escapes model directory": replace symlinks in `~/.cache/huggingface/hub/models--*/snapshots` with real file copies.
- `pip install -r engine/requirements.txt`; ffmpeg required.

## Installed Claude tools (`.claude/`)
- Plugins (in `.claude/settings.json`, MIT, vetted 2026-12-03): Superpowers (obra/superpowers-marketplace – brainstorm/plan/TDD workflow) and Ponytail (DietrichGebert/ponytail – "lazy senior dev" minimal-code mode; webhook left empty so nothing leaves the machine). Ponytail is for code only — replies to the owner stay plain, friendly Vietnamese.
- Skill `find-skills` (vercel-labs/skills, MIT) in `.claude/skills/`. Any skill it suggests must be vetted (license + code) and approved by the owner before `npx skills add`.
- Rejected: Headroom (proxy that sees all traffic), OmniRoute (routes to third-party/free providers; doesn't fit cloud sessions).
- Also installed user-wide via the Default environment setup script: claude-code-setup (Anthropic official, recommends hooks/skills/MCP). Rejected: claude-mem (local DB is wiped in cloud sessions; memory + CLAUDE.md already cover it), task-observer (CC BY 4.0, only drafts skill edits; low value now).
