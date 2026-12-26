# Animated videos: four YouTube channels

Channels 1–3 are Shorts at 1080×1920. Channel 4 is long-form at 1920×1080, plus Shorts at 1080×1920. All are 30 fps, H.264/AAC. Each one is rendered from code with Three.js in headless Chromium.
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
7. Check sharpness: `python3 tools/sharp.py output/X.mp4 sheet.jpg`. Look at every flagged scene and re-render it if it is blurry.
   The user found the sea-trade and gravity videos blurry. The cause was a depth-of-field pass that softened faces as well as backgrounds. Those two scored a median of 7.7 and 5.9; the sharp rocket video scores 33. **This is a must for every channel 3 video:** aim for a median of 20 or more, keep faces and subjects fully sharp in every shot, and blur only far backgrounds, lightly, or not at all.
8. Check for black flash frames: `python3 tools/glitch.py output/X.mp4`. Look at what it lists: fades also show up. The cause is one broken (NaN) pixel that the glow pass spreads; the fix is the `nan` pass in `videos/inside-smartphone/scene.js`.
9. Check names before recording, and check the recorded takes with `tools/check_names.py` before `align_takes.py`. The spoken spellings that work are in `tools/names.json`. For a new name, test spellings with `tools/pronounce.py`, which records them and ranks them by the sounds a phoneme recogniser hears. The user noticed wrong names in the Premier League video, so do this for every video with names.

## Visual quality bar (all channels, every new video)
The user finds the old videos dull. Every new video must look like a short movie, not a few props on a flat ground.
Reference frames from the user's examples are in `docs/style-refs/` (ex1: channel 1, ex2–ex5: channel 3).
- **Rich, open-world settings.** Every shot has a lot going on: streets, water (rivers, pools, sea), modern and varied houses, shops with signs, palms and trees, cars, string lights, street furniture, distant skyline or mountains. No empty grass plane or bare floor.
- **Background life.** Other people walk, talk, ride or work in the background of most shots.
- **Unique characters.** Each character has their own outfit (hats, hoodies, jackets, turbans, vests, logos, accessories) and hairstyle. No palette-swapped clones.
- **Lighting.** Vibrant, saturated colour. Golden hour, sunsets, or night scenes with lit windows, lamps, glow and bloom. Use atmospheric fog for depth. Keep subjects and faces sharp (see pipeline step 7).
- **Fresh build per video.** Do not copy an earlier video's sets and models and only change the words. Shared helpers are fine, but every video gets new locations, new models and new camera work.
- **Channel 1:** semi-realistic. Put the mechanism inside a real environment (street, houses, water, sky) like ex1. Cutaways are welcome.
- **Channel 2:** realistic-looking places and people, different for every video.
- **Channel 3:** blocky characters with more detail and realism (shading, textured clothes, accessories) and lively towns like ex2–ex5.

## Channel 1: narrated "how it works" explainers
- Voice (user's choice, permanent, from the rocket video on): Kokoro "am_puck", the same voice as channel 3 (`"engine": "kokoro", "kokoro_voice": "am_puck", "kokoro_speed": 1.0` in script.json). Every channel now uses this voice.
- Style: semi-realistic 3D CGI. Every shot is 3D: no still pictures or AI pictures, also not as backgrounds (the user disliked them in the heart video).
- Captions: `tools/captions.py`, 1–3 words, white with yellow keywords.
- Also: labels, badges and a gauge.

## Channel 2: "What if" videos with no narration
- On-screen captions and numbers only, with sound effects and music.
- **Everything is full 3D and moving, in every shot.** Never use still pictures, AI pictures or depth-map plates (the user called them stale). One living, vibrant 3D city with people, traffic, shops and water, and the camera moves through it while the disaster happens. Every new video gets its own city. `videos/_shared/world.js` and `props.js` build a living, breakable city; `planet.js` has a 3D Earth and Moon; `whatif_audio.py` makes the sound.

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
- **Voice (user's choice, permanent):** Kokoro "am_puck" (set `"engine": "kokoro", "kokoro_voice": "am_puck", "kokoro_speed": 1.0` in script.json). Apache 2.0, offline, no limits. Do not go back to ElevenLabs.
- **Captions:** `tools/captions_word.py`, one word at a time, yellow with a thick black outline, pop-in, centre-low (y≈1240).
- **Pacing:**
  - Cut every 2–4 s. Bright, saturated day scenes or moody blue/red night scenes.
  - Expressive faces (`setFace`: happy, smile, sad, shocked, angry, scared, smug, sleep) and poses (`pose`: walk, run, wave, point, cheer, shocked, sad, cry, think, sit, dance, scared).
- **Audio:** an upbeat or suspenseful music loop under the voice, a whoosh on every cut, plus pops, coins, dings and stings for twists.
- **Output:** `output/<slug>.mp4`, plus a thumbnail and `PUBLISHING.md` (titles, description, hashtags).

## Channel 4: football news and analysis (long-form, 16:9, 1920×1080)
- **Name and look (user's own design, replaces "9 Football"):** "LTF" in black with an orange (#ff5200) T, thin grey and orange pitch lines on off-white (#f6f5ef). Source: `videos/_shared/ltf-brand.html`; files: `output/ltf_banner.png`, `output/ltf_profile.png`. Use this branding only for the channel page. Never put a channel name, logo or look on Shorts, thumbnails or inside videos.
- **Format:** about 10 minutes, built to hold viewers to the end: a hook, an early promise paid off later, a new twist or chart every 20–40 s, a fair counter-argument and a closing question.
- **Facts:** research every claim in several current sources and list them in `PUBLISHING.md`. Transcripts from the user are for ideas only: do not copy them, and check their claims.
- **Shorts (user's choice, from the Arsenal corners video on, replaces the anime style):** 3D illustration, like `videos/psg-kickoff` and `videos/arsenal-corners`: a living stadium, generic 3D players, tactical views from above mixed with close-ups, and big headlines.
  - The shared base is `videos/_shared/pitch3d.js` (lettering, tags, labels, weather, cut engine) on top of `videos/premier-league-crisis/stadium.js`. Give each Short its own worlds, colours, props, camera work and music.
  - Set `S.at` to the replay's time in every replay shot, or the players and the ball drift apart.
  - **Hook:** the most surprising true claim is said in the first sentence, with a picture that shows it.
  - **Pace:** a cut every 1–3 s on the word being said. End on a question.
  - Keep faces, the ball and the point of the shot clear of the headlines. Keep the small "3D ILLUSTRATION" label.
  - Voice: Kokoro "am_puck", recorded with `tools/speak.py` so that names keep their exact sounds.
- **Shorts that compare players:** only this season's stats, checked in current sources. Write our own script and choose mostly our own stats, not the set from an example video.
- **Long-form pictures (user's choice, from the Raphinha season video on):** a mix of anime drawings, animated graphics and only the sharpest real photos, like `videos/raphinha-season` (`ink.js` has the desk, calendar, phone, cards, shirts, tilted tactics board, full-frame scenes and the manga page). Never use a blurry photo.
- **Drawings of people (all football videos):** high-quality anime that looks like the real person, made with `tools/anime.py` from a sharp free-licence photo. Check likeness and skin tone against the photo. The model tends to draw Black and mixed-race players too light: always describe skin, hair, nose, lips and eye colour in the prompt, not just "same skin tone", and redraw if it is wrong. Do not use `tools/ink.py`: the user found those drawings horrible. Never copy or trace pictures from Pinterest or other artists. No crests, sponsors or maker's logos, including redrawn or anime versions of a crest.
- **Long-form engine:** `videos/_shared/film.js` and `film_audio.py` run the drawn films (see `videos/bayern-case`, `como-postcards`, `mourinho-chess`). Give each film its own theme, colours, props and music. Encode at about CRF 25.5 so the file stays under GitHub's 100 MB limit.
- **Long-form story:** stick to the subject. No childhood or background chapters.
- **Thumbnails (long-form, user's choice):** real photos, never anime. One huge sharp cut-out face, two to four big words or a shocking number, and one wild idea that tells the story (crime tape and an explosion, a price tag among flying gold coins, a tidal wave over a stadium, a burning crown, eyes filling the frame above flames). Realistic, dramatic backgrounds with no people in them. Crop out crests and logos. Nothing generic. Make two different options per video. Examples: `thumb*.html` in `videos/bayern-case`, `como-postcards`, `mourinho-chess`.
- **Voice (user's choice, permanent, all football videos):** Kokoro "am_puck" for long-form and Shorts. Record with `tools/speak.py` (exact name sounds from `tools/names.json`), then run `tools/check_names.py` and `tools/align_takes.py`. Do not use the documentary voice again. Keep one even, natural tone. Never add sighs, chuckles, huffing or puffing. Pauses are fine.
- **Pace (long-form):** calm. The user found 177 words a minute too fast. Aim for about 150 (`kokoro_speed` .88, about half a second between sentences), hold most pictures 4–7 s, and use slow camera moves and soft transitions.
- **Pictures:**
  - Use free-licence photos (Wikimedia Commons). Put the credits and licence links in the description only: no credits or photo watermarks on screen. Use sharp photos (about 1,000 px or more for a cut-out). CC BY-SA photos need the licence link and a note that they were changed.
  - Show managers in manager clothes and players as players, with real photos. Never edit clothes onto anyone.
  - No match footage, including fan phone clips, and no broadcast sound or club crests as graphics. Do not fill the gap with stock clips of random matches: the user does not want them. Use plain shirt icons and our own 3D goals, labelled as illustrations.
  - Do not edit real people beyond cropping, cutting out, grading and turning a photo into a drawing. Drawings may use plain kit colours without crests or sponsors. Credit the source photo and say it was redrawn.
- **Captions:** none burned in, on long-form or Shorts. Supply an `.srt` in `output/`.
- **Rendering:** `node tools/render.mjs <page> <frames> 30 <from> <to> 1920 1080`.

## Planned: documentary videos (not started; wait for the user to ask)
- Topics the user named: most dangerous prisons (start here), most dangerous gangs, Hollywood's dark side.
- Tone (user's choice): serious and dark. Not stickman comedy.
- Proposed look: about 80% our own drawn, moody animation with simple characters and one strong colour; about 20% real photos, maps and documents.
- Real pictures and video only from public-domain or free-licence sources, each one checked. No news clips, film scenes or other documentaries' footage.
- State only what courts, police or major outlets have confirmed. Say "accused" where nobody was convicted. No graphic images, no glorifying.
