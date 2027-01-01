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

10. Subtitles: `python3 tools/srt.py videos/X/timing.json output/X.srt` for every video (add `42` for long-form). YouTube reads the file to learn what the video is about.
11. The user's own voice: `python3 tools/mic.py recording out.wav` cleans a phone recording so that it sounds like a studio microphone. Transcribe the result to make sure no words were lost. The repository is public: never commit the user's recordings or uploads.

## Every Short, on every channel (user's choice, from the lesson videos they sent)
The script decides the views, not the animation. Write it first and fix it until it passes the last check below.
- **Topic:** something the viewer has seen, used or lived, with a gap they need to close: an ordinary thing that caused something huge, someone laughed at who was right, a clever loophole, a hidden reason. Avoid famous stories everyone knows and ideas others have already posted. Friend's test: "Did you know that…" must get "Wait, what? How?".
- **Title:** opens the same gap ("The Ancient Jar That Warned an Empire"), never only a subject ("The Science Behind Slot Machines").
- **Order of the script:**
  1. The most surprising thing, said and shown in the first second. No intro. It raises questions and does not answer them.
  2. Who it is about and what is at stake, in one sentence.
  3. The problem: a doubt, a laugh, or a rule that makes it impossible.
  4. Progress, each step bigger than the last. Really show what the hook promised.
  5. A twist.
  6. The answer, only at the end. Giving it away early is the most common mistake.
  7. A last line that leads back into the first one, or a thing planted early that pays off, so that people watch again.
- **Feeling and identity:** one real-life emotion in each story, and one thing that is only ours (a recurring voice, opening, character or joke).
- **Length:** 35 to 60 s, except "In this town" stories (about 2 min). Cut every sentence that does not move the story on. Do not add a lesson after the story.
- **Works on mute:** the pictures alone tell the story.
- **Captions:** always burned in, 1–3 words at a time and clear of faces, plus the `.srt`. This includes football. Channel 2 keeps its on-screen text and numbers, and gets an `.srt` of them.
- **Last check:** "If this were not our video, would we still watch it?" Then find the dullest sentence and cut it.
- **Do not mass-produce.** YouTube removes money from channels whose videos look like everyone else's. Every video needs its own idea, world and shots.
- **After posting:** the three numbers to ask the user for are "stayed to watch" (about 70% is a good start; if low, fix the first second), average percentage viewed, and where the retention graph drops (cut that sentence). About one good Short a day is enough. Set the video language to English. Hashtags matter little.

## Every long-form video, on every channel
- YouTube tests a video on a small group first: a clear title and thumbnail win the click, then the time watched decides everything.
- The first 30 s must deliver what the title promised and open a bigger question. Raise a new question before each answer, up to the last minute.
- It must make sense to someone who has never seen the channel. End by pointing at one next video.
- Subtitles on screen for the whole video, plus the `.srt`.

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
- **3D quality (the user called the first smooth-finger version low quality):** use real scanned materials, models and light from Poly Haven (CC0), soft shadows and ambient occlusion, as in `videos/smooth-finger/real.js`. No plain single-colour walls, boxy houses or ball-shaped trees.
- **People and models must look better than in `videos/haunted-house` (user's feedback: "the models look a bit not nice").** What was wrong there: hair like a hard black helmet with a jagged edge, eyebrows as thin black lines, waxy skin, skin showing through the shirt, arms held stiffly away from the body, people burned white by lamps. From now on:
  - Hair: soft strands or layered hair cards with smooth, see-through edges and a natural hairline. Full, soft eyebrows. No hard cut-out (`alphaTest`) edges in a close-up.
  - Skin: fine pores, uneven shine, light glowing softly through ears and nose, wet eyes with a reflection. Clothes: real fabric texture, seams and folds, and no body showing through.
  - Natural poses with relaxed arms and weight on the feet. Every important object has rounded edges, small details and wear, with no plain shapes.
  - Render at a higher resolution than 1080×1920 and scale down, with soft shadows, light bounced from the surroundings, and no burned-out faces.
  - **Gate before the full render:** make a full-size test still of the main person's face, of the whole body and of each important object. Fix them until they look right next to a good 3D animated film, then build the scenes. If a close-up of a face still looks cheap, change the model or film that moment from behind, from further away or on the hands.
- Two render faults to look for: one over-bright pixel that the glow pass turns into a white ball (clamp the picture before the glow), and see-through sprites such as steam that the ambient-occlusion pass draws as dark blocks (set `isPoints = true` on them).
- Also: labels, badges and a gauge.
- **Two types.** The normal "how it works" explainer, and the **story educational** video, made when the user says "create a story educational vid for channel 1". Both follow the Shorts rules above.
- **Story educational type** (the user's examples are Zack D. Films Shorts; make our own look, do not copy theirs):
  - 35–60 s, spoken to "you". The first sentence is an everyday situation the viewer has lived ("If water gets stuck in your ear…").
  - One realistic 3D person lives the story from the first shot to the last. The narrator explains only what is happening to that person.
  - Go inside the body or the object while the action goes on, then come back out. The camera never stops, with a new view every 1–2 s.
  - Clean bright backgrounds, one clear subject in each shot, and thick arrows or one glowing colour on the part that matters.
  - The answer or payoff comes in the last sentence. Check the science in current sources.

## Channel 2: "What if" videos with no narration
- On-screen captions and numbers only, with sound effects and music.
- **Everything is full 3D and moving, in every shot.** Never use still pictures, AI pictures or depth-map plates (the user called them stale). One living, vibrant 3D city with people, traffic, shops and water, and the camera moves through it while the disaster happens. Every new video gets its own city. `videos/_shared/world.js` and `props.js` build a living, breakable city; `planet.js` has a 3D Earth and Moon; `whatif_audio.py` makes the sound.

## Channel 3: blocky "what if" story shorts (trigger: "create the next roblox video")
- **Format:**
  - Original blocky toy-figure characters and towns, built with `videos/blocky-stories/kit.js`.
  - Do not use Roblox logos, its name on screen, its assets or its sounds. "Roblox" is only the user's name for the genre.
- **Story (user's choice, replaces the old stories, which did not go viral):**
  - Every story is an "In this town, …" video built on one strange rule. Those are the first words, and the first shot already shows the rule working. One complete story: no series, no "part 2", no cliffhanger.
  - About 2 minutes: 370–435 words at about 188 words a minute. Half the sentences have 7 words or fewer, a quarter have 4 or fewer. The narrator is a kid telling it straight-faced, as "I".
  - **The plot must be strong (user's feedback on the weather-leash story: "the plot and script is not strong enough").** Model: `videos/door-town`.
    - Real danger from the first line, and one person the narrator could lose or has lost.
    - The twist comes from clues the viewer has already seen, and it turns the rule inside out ("They don't have hands. So who was knocking?").
    - Every scene causes the next one. Test each fact against the twist: if the narrator should have noticed earlier, give a reason why not.
    - Answer the big question only in the last fifth, then end on a joke that pays off an early detail. No poetic endings.
  - Work out the ending first: the thing everyone mocks turns out to be the one thing the town needs. Then plant everything it needs.
  - The order, as a share of the length: the rule (0%); "You see, …" with quick funny examples (2–6%); the one thing you must never do (3–17%); "But here's the weird part" (16–21%); the narrator has the worst version of it (12–27%); a keepsake or a parent's saying (17–40%); what it costs, and the mocking nickname (27–39%); "Then came …", the disaster (34–43%); the strong ones fail (45–62%); the rule seen in a new light (58–73%); the narrator acts (62–90%); a short calm ending with a 4–14 word joke that calls back to the start.
  - Give it a real feeling (a grandparent, being left out, losing a pet), a dark turn, and a small detail that people replay to find. Nobody is punished, and nobody says the moral.
  - Titles: 3–6 words, present tense, the rule as a fact or a warning, one emoji at the end ("Don't Lose Your Shadow 🌑"). Do not give away the twist.
  - Invent every world. Do not reuse worlds or names from the user's example channels.
- **Pictures:** a new shot on almost every sentence, about 80–100 shots in 2 minutes. Hard cuts and whip pans only. Slow push-in on nearly every shot, close-ups when something hits, wide shots when the town matters. Mouths move with the words, eyes blink and look at things, people really walk, and crowds react. At least 6 places, from bright day to dusk to night and back. Keep faces in the upper 45% of the frame.
- **Voice (user's choice, permanent):** Kokoro "am_puck" (set `"engine": "kokoro", "kokoro_voice": "am_puck", "kokoro_speed": 1.0` in script.json). Apache 2.0, offline, no limits. Do not go back to ElevenLabs.
- **Captions:** `tools/captions_word.py`, one word at a time, yellow with a thick black outline, pop-in, at about 71% of the height (y≈1360), plus the `.srt`.
- **Pacing:**
  - Average shot about 1.5 s. Bright, saturated day scenes or moody blue/red night scenes.
  - Expressive faces (`setFace`: happy, smile, sad, shocked, angry, scared, smug, sleep) and poses (`pose`: walk, run, wave, point, cheer, shocked, sad, cry, think, sit, dance, scared).
- **Audio:** a soft music bed without drums about 7 dB under the voice, sounds of the place (rain, fire, crowd), and pops, clicks, whooshes and risers that end on the cut. Sound stops with the last word; the picture stays for about 1 s.
- **Output:** `output/<slug>.mp4`, plus a thumbnail and `PUBLISHING.md` (titles, description, hashtags).

## Channel 4: football news and analysis (long-form, 16:9, 1920×1080)
- **Name and look (user's own design, replaces "9 Football"):** "LTF" in black with an orange (#ff5200) T, thin grey and orange pitch lines on off-white (#f6f5ef). Source: `videos/_shared/ltf-brand.html`; files: `output/ltf_banner.png`, `output/ltf_profile.png`. Use this branding only for the channel page. Never put a channel name, logo or look on Shorts, thumbnails or inside videos.
- **Long-form look (user's choice, replaces the drawn and 3D long-form films, which felt too childish):** a serious short documentary that looks edited by hand. The user's examples were films about Como, the Premier League and Donnarumma; do it our own way.
  - Real photos and real video fill nearly every shot. Mix full-frame shots, framed clips on a plain dark or light background, cut-out people, dark frames with one big number, league tables, short on-screen quotes and simple tactics boards. One accent colour and two typefaces for each film. No cartoon props, no anime, no toy-like 3D.
  - About 15 cuts a minute, slower for weighty lines. Vary the layout, size and movement so that no two shots in a row feel the same. Small uneven camera moves, light film grain, hard cuts on words, and silence before a big line.
  - **Never use the same picture twice in a video, or a picture from an earlier video.** Collect them all before editing and list them in the video's folder.
  - **How to build it:** write `film.py` on top of `videos/_shared/doc.py` (shots on the spoken word, photo and clip moves, cut-outs, quotes, name tags, captions), as in `videos/gabriel-madrid`. Look at `film.py board` first: check every face is in the frame, no stock clip shows the wrong sport, and no shot starts empty. Render four parts to four different files.
  - **Thumbnail code:** `videos/gabriel-madrid/thumbs.py`.
- **Long-form script:** about 10 minutes.
  1. A contradiction in the first 5 s ("How does the best goalkeeper in Europe lose his place?"), then the proof.
  2. "But here is the strangest part", the stakes, and three questions the film will answer. All inside 90 s.
  3. The evidence in order, each piece worse than the last. Then "but this is not the first time": the pattern behind it.
  4. The reversal: the real cause is not the one everybody names. Then the other side, fairly.
  5. No opinion in the user's voice (user's choice): no verdict, no "I think". Put both sides next to each other, come back to the opening line, and let the viewer decide with one question for the comments.
  **It must sound like a person talking, never like a robot (user's request, for every long-form and news script).** Write it as one friend telling another: contractions, sentences that run on and then a short one, little asides, dry humour, comparisons from normal life, and links between parts ("which brings us back to..."). No rows of three-word sentences, no "One. Two. Three." lists, no announced questions. Read it aloud before sending it. Example: `videos/united-survival/SCRIPT.md`.
  Real quotes carry the turns, with name, place and date. Dry jokes are welcome, childish ones are not.
- **News Shorts (second type of football Short):** 30–40 s, about 90–110 words, on something from the last day or two, in the user's voice. The strangest true fact first, then the context, the twist, and a question people want to argue about. Real pictures nearly all the way, a new one every 1–3 s, with short uppercase captions in a rounded box. No cartoon animation. Check every fact in two sources: "reported" is not "confirmed".
- **Facts:** research every claim in several current sources and list them in `PUBLISHING.md`. Transcripts from the user are for ideas only: do not copy them, and check their claims.
- **3D illustration Shorts (first type, from the Arsenal corners video on):** 3D illustration, like `videos/psg-kickoff` and `videos/arsenal-corners`: a living stadium, generic 3D players, tactical views from above mixed with close-ups, and big headlines.
  - The shared base is `videos/_shared/pitch3d.js` (lettering, tags, labels, weather, cut engine) on top of `videos/premier-league-crisis/stadium.js`. Give each Short its own worlds, colours, props, camera work and music.
  - Set `S.at` to the replay's time in every replay shot, or the players and the ball drift apart.
  - **Hook:** the most surprising true claim is said in the first sentence, with a picture that shows it.
  - **Pace:** a cut every 1–3 s on the word being said. End on a question.
  - Keep faces, the ball and the point of the shot clear of the headlines. Keep the small "3D ILLUSTRATION" label.
  - This type's voice: Kokoro "am_puck", recorded with `tools/speak.py` so that names keep their exact sounds.
- **Shorts that compare players:** only this season's stats, checked in current sources. Write our own script and choose mostly our own stats, not the set from an example video.
- **Drawings of people (only if the user asks for them again):** high-quality anime that looks like the real person, made with `tools/anime.py` from a sharp free-licence photo. Check likeness and skin tone against the photo. The model tends to draw Black and mixed-race players too light: always describe skin, hair, nose, lips and eye colour in the prompt, not just "same skin tone", and redraw if it is wrong. Do not use `tools/ink.py`: the user found those drawings horrible. Never copy or trace pictures from Pinterest or other artists. No crests, sponsors or maker's logos, including redrawn or anime versions of a crest.
- **Long-form files:** encode at about CRF 25.5 so the file stays under GitHub's 100 MB limit.
- **Long-form story:** stick to the subject. No childhood or background chapters.
- **Thumbnails (long-form, user's choice):** real photos, never anime. One huge sharp cut-out face, two to four big words or a shocking number, and one wild idea that tells the story (crime tape and an explosion, a price tag among flying gold coins, a tidal wave over a stadium, a burning crown, eyes filling the frame above flames). Realistic, dramatic backgrounds with no people in them. Crop out crests and logos. Nothing generic. Make two different options per video. Examples: `thumb*.html` in `videos/bayern-case`, `como-postcards`, `mourinho-chess`.
- **Voice (user's choice, replaces the AI voice):** the user reads long-form and news Shorts. Send the script first, in short spoken sentences with hard names spelled by sound, and wait for the recording. Clean it with `tools/mic.py`, cut mistakes and long gaps, and time the words. Write scripts for about 150–165 words a minute. Kokoro "am_puck" (`tools/speak.py`) stays only for 3D illustration Shorts.
- **Pictures:**
  - Use free-licence photos (Wikimedia Commons). Put the credits and licence links in the description only: no credits or photo watermarks on screen. Use sharp photos (about 1,000 px or more for a cut-out). CC BY-SA photos need the licence link and a note that they were changed.
  - Show managers in manager clothes and players as players, with real photos. Never edit clothes onto anyone.
  - **Real video:** free-licence video (Wikimedia Commons, Pexels, Pixabay, Mixkit), and clips the user has permission for. Do not pass off a stock clip of a random match as the real one.
  - **Real before stock (user's choice):** use as much real footage and as many real photos of the actual players, manager, club and stadium as the licences allow: training, arrivals, press rooms, tunnels, cars, fans, celebrations. Stock clips are the last resort, only for a shot that has no real picture. Search Wikimedia Commons for video of each person and club before the edit, then ask the user for the real clips that are missing, with a search term for each. Good sources for the user: YouTube with the "Creative Commons" filter (only if the uploader filmed it), and fans who give written permission. Training and arrival videos made by a club belong to the club, so the rule below applies to them too.
  - **Press conferences, interviews and TV shows** belong to the broadcaster or club. Use them only when the user supplies the clip and accepts the risk: a few seconds each, only the line we discuss, with our own comment straight after it. Fair use is a defence, not a promise, so a claim or strike is still possible.
  - **No match footage**, including fan phone clips, and no broadcast sound. Leagues claim it the hardest. Blurring, mirroring or cropping does not remove their rights, so never do that to hide where a clip comes from. No club crests as graphics. Show the moment with photos, maps, tables and tactics boards.
  - Do not edit real people beyond cropping, cutting out, grading and turning a photo into a drawing. Drawings may use plain kit colours without crests or sponsors. Credit the source photo and say it was redrawn.
- **Captions:** always on screen, on long-form and Shorts, plus the `.srt` in `output/`.
- **Rendering:** `node tools/render.mjs <page> <frames> 30 <from> <to> 1920 1080`.

## Planned: documentary videos (not started; wait for the user to ask)
- Topics the user named: most dangerous prisons (start here), most dangerous gangs, Hollywood's dark side.
- Tone (user's choice): serious and dark. Not stickman comedy.
- Proposed look: about 80% our own drawn, moody animation with simple characters and one strong colour; about 20% real photos, maps and documents.
- Real pictures and video only from public-domain or free-licence sources, each one checked. No news clips, film scenes or other documentaries' footage.
- State only what courts, police or major outlets have confirmed. Say "accused" where nobody was convicted. No graphic images, no glorifying.
