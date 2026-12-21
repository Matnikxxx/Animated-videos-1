# Animated videos: three YouTube Shorts channels

All videos are 1080×1920, 30 fps, H.264/AAC. Each one is rendered from code with Three.js in headless Chromium.
Each video lives in `videos/<name>/` with `scene.js`, `index.html`, `script.json`, `timing.json`, `audio.py`, `captions.ass` and `PUBLISHING.md`.
Finished files go in `output/`.

## Pipeline
1. `python3 tools/narrate.py videos/X/script.json <scratch>/X` makes `voice.wav` and `words.json` with ElevenLabs.
   The key is read from the scratch `.eleven_key` file. Never commit it.
2. Copy `words.json` to `videos/X/timing.json`. Scenes cue off word times with `Wt(line, word)`.
3. Make the captions, then the music and sound effects (`audio.py timing.json outdir`). Everything is synthesised; there are no licensed assets.
4. Render with `node tools/render.mjs videos/X/index.html <frames> 30 <from> <to>`, using 4 parallel workers. The render is resumable.
5. Assemble with `bash tools/assemble.sh frames voice music sfx captions.ass <fontsdir> out.mp4`. The "No space left" message it prints is harmless.
6. Verify the result: ffprobe, a full decode, loudness of about −13 LUFS with true peak under 0, and a contact sheet.

## Channel 1: narrated "how it works" explainers
- Voice: Liam, speed 1.12.
- Style: semi-realistic 3D CGI.
- Captions: `tools/captions.py`, 1–3 words, white with yellow keywords.
- Also: labels, badges and a gauge.

## Channel 2: "What if" videos with no narration
- On-screen captions and numbers only, with sound effects and music.

## Channel 3: blocky "what if" story shorts (trigger: "create the next roblox video")
- **Format:**
  - Original blocky toy-figure characters and towns, built with `videos/blocky-stories/kit.js`.
  - Do not use Roblox logos, its name on screen, its assets or its sounds. "Roblox" is only the user's name for the genre.
- **Story:**
  - Every story is an "In this town, …" video. The narration's first words are "In this town," followed by the town's one strange rule (e.g. "In this town, every lie makes you shrink one inch.").
  - The rule drives the whole story. Show an "IN THIS TOWN..." badge over the opening shot. The recommended title starts "In This Town, …".
  - 70–140 s long and told in the first or third person.
  - Hook in the first 2 s. A twist about every 15–20 s.
  - Every video is one complete story that ends on a payoff. No series, no "part 2", no "follow for part two" and no cliffhanger endings. Do not continue an earlier story.
  - Examples of the genre: rich town vs poor town; footprints that glow to show who is lying; a town where everyone's name sets their price.
- **Voice (until the ElevenLabs free allowance resets on 20 Jan 2027):** Kokoro "am_puck" (set `"engine": "kokoro", "kokoro_voice": "am_puck", "kokoro_speed": 1.0` in script.json). The user chose it.
- **Voice (normally):** ElevenLabs "Liam" (`TX3LPaxmHKxFdv7VOQHJ`, free premade), speed 1.1. The user chose Liam for all future story videos; the first one, liar-town, stays with Matilda.
- **Captions:** `tools/captions_word.py`, one word at a time, yellow with a thick black outline, pop-in, centre-low (y≈1240).
- **Pacing:**
  - Cut every 2–4 s. Bright, saturated day scenes or moody blue/red night scenes.
  - Expressive faces (`setFace`: happy, smile, sad, shocked, angry, scared, smug, sleep) and poses (`pose`: walk, run, wave, point, cheer, shocked, sad, cry, think, sit, dance, scared).
- **Audio:** an upbeat or suspenseful music loop under the voice, a whoosh on every cut, plus pops, coins, dings and stings for twists.
- **Output:** `output/<slug>.mp4`, plus a thumbnail and `PUBLISHING.md` (titles, description, hashtags).
