---
name: longform-shorts
description: Cut YouTube Shorts / Reels / TikToks (1080×1920) out of a finished long-form talking-head edit made with the video-format skill, each short a complete idea on its own. Picks self-contained passages from the transcript, keeps one lipsynced presenter element that moves between full frame and a split under the scenes, replays the long edit's cards and ui-demo screens re-framed for vertical, carries the long mix as the sound, adds a hook title and captions, and checks the lipsync at take ends. Use when the user asks for shorts, reels, clips or vertical cut-downs from a long video.
---

# Shorts from a long-form video

`<skill>` = this skill's base directory. Works on a finished **video-format** project (`videos/<slug>/`: the
lipsynced plate `assets/talking.mp4`, `work/global.json` or `transcript.json`, `talking.json`, `shots.json`,
`ui/*.json`, `compositions/cards/`, and the final render). Python 3, ffmpeg, `npx hyperframes@0.9.4`. No new
lipsync or TTS: shorts are cut from the takes already made.

## 1. Pick the passages (you, from the transcript)

Print the transcript as timed sentences and choose 6–10 shorts of 20–60 s. **Every short is one complete idea on
its own** (the user, 2026-12-04): a hook, the point, its payoff. A viewer who sees only that short understands it.
- Start on a sentence that opens the idea, not on "Second, …", "And", "So", "For these" or anything that points
  back. A short may start on "This is when…" only when its hook title names what "this" is.
- Never "as I said", "in this video", a chapter, "link in the description", or a CTA that belongs to the long video.
- Cut only at sentence ends. Two passages of the same idea may join (a jump cut); keep them in story order when
  the second depends on the first.
- Skip passages that only make sense next to the long video's other parts (a plan walkthrough that refers to lines
  shown earlier, the intro, the outro).

Write `shorts.json` in the project:
```json
[{ "id": "s1-notes", "title": ["GIVE CLAUDE", "BETTER NOTES"], "ranges": [[507.0, 532.0]],
   "keys": ["specific", "vague", "screenshot", "skill"] }]
```
`ranges` are video-clock times of a sentence's first word and last word (they're snapped to the words); `title`
is the hook in two lines (the second in the accent); `keys` are the words captions draw in the accent.

### When the long video doesn't say it well enough: a new take

If a topic the user wants is only scattered across the long video (or a passage ends on a weak lipsync tail),
write a **new script** for the short (the user may ask: "you can freestyle a new script"): ~40 s, a hook, the
point, its payoff, clean dialogue in the presenter's own voice and terms, no fillers. Voice and lipsync it with
the **vigen** skill like any take (TTS in ~10 s parts joined into one take with 0.4 s lead-in and ~1.2 s of
trailing silence, the koi's prompt, a phrase-by-phrase gesture plan, `--upscale --output-dimensions` of the
plate, a fresh seed; say the cost first), transcribe it, and map the script's words onto whisper's times as
`words.json`. Then the short points at the take and places stretches of the scene track on its clock:
```json
{ "id": "s1-skills", "title": ["CLAUDE SKILLS", "ARE THE SECRET"], "take": "shorts-takes/s1-skills/take.mp4",
  "words": "shorts-takes/s1-skills/words.json", "keys": ["skill", "save"],
  "scenes": [{ "from": 8.2, "to": 14.7, "long": 199.0 }] }
```
`from`/`to` are the take's seconds where a scene shows, `long` where that scene starts on the long video's clock
(pick the long edit's scene that shows what the line says). Its sound is the take's voice at −16 LUFS with the
music bed ~14 dB under it and a soft whoosh on every scene move.

## 2. Check

```bash
python3 <skill>/scripts/shorts.py check shorts.json
```
It lists each short's length, first and last word, how much of it is split, and the **weak lipsync tails**:
Vigen's mouth often winds down on a take's last words (measured: lips move ~half as much in the last 0.5 s).
The long edit hides most of them under cards and cuts; a short that shows the presenter full frame there looks
out of sync. For every `!` line, trim that sentence from the span (or choose another end) and check again.

## 3. Build

```bash
python3 <skill>/scripts/shorts.py build shorts.json --render renders/<final>.mp4 [--only <id>]
```
- **The scene track** (once per long edit, rebuilt when shots.json changes): `work/shorts/scenes/`, a
  1080×1150 HyperFrames project replaying every `full` / `side` scene of the long edit on its own clock: cards
  scaled on their content (the whole card fitted when a koi frame in it would be cut), ui-demo screens
  **re-composed at 1080×920** so their camera frames each step's target for the vertical shape (never a crop
  of the 16:9 demo: the focus lands off screen), the koi frames and effect layers over the cards; no presenter, no
  picture-in-picture. The top 230 px stay clear (the platform's top bar).
- **Each short**: a 1080×1920 HyperFrames composition with **one lipsynced video element** (the presenter's
  take, the short's spans joined) animated with a transform + clip between full frame (a 9:16 window on the face,
  punch-ins on sentence starts) and the bottom 770 px while the scene track shows above. Never two copies of the
  presenter, never a hide-and-show swap.
- **Moves are one push** (the user, 2026-12-04: "parallel animations"): presenter and scene move on the same
  curve and duration, the scene sliding down from the top with its bottom edge riding on the presenter's top edge
  (transform only: no clip-path, no separate fade). Every tween is a `fromTo` with both ends written out (the
  renderer seeks out of order). No bouncing: a full-frame stretch under 1.5 s between two scenes stays split.
- **Sound**: the long render's own mix for the same spans (voice, music, effects stay in sync with the scenes).
- **Words: under the chin, never on the face** (the user, 2026-12-04, and the presenter's own rule in the long video):
  the hook title (3 s) and two-word captions sit just under the chin of the presenter's transform in that very
  piece (wide, punched-in, or the bottom box), sliding up with a blur and a fade, no punctuation, keys in the
  accent, in a heavy grotesque made for shorts (`fonts/` Archivo Black, OFL; Coolvetica, the reference's own font, is
  paid: swap it in only from a copy the user owns). Never a boxed title over the eyes, never a plain UI font.

Output: `renders/shorts/<id>.mp4`.

## 4. Look before showing

Contact-sheet every short (4 frames each) and watch at least one in full: the presenter should glide between
states, the demos should frame what is being said, nothing should show twice. Then give the user a table: id,
hook, length, what the viewer gets from it.
