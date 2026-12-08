# Format: studio-walkthrough (a long-form 16:9 "how I do it" tutorial)

A YouTube tutorial told by a presenter at a desk in a dim, warm studio, cut against the thing they are
explaining: app walkthroughs, screen recordings, the finished result as 9:16 clips, and calm motion graphics on
a near-black brand background with an orange glow rising from the bottom through thin vertical light lines.
The presenter is on screen about a third of the time; everything else is "show me". Words on screen are
sparse and quiet: a two-line subtitle written on word by word under the chin on the punchlines only, one
keyword in orange, chapter titles ("Chapter 2 · Training **Claude**"), and short headers on the graphics.

Proof (pending the user's approval): `videos/claude-editor-walkthrough/renders/v7.mp4`, a 13-minute walkthrough.

Measured from one reference (`ref-1/`, kept local, not shipped: English, 1920×1080 @ 29.97, 12:57, 3 350 words ≈ 259 words/min,
fast and jump-cut; 59 hard cuts = 4.6/min, median shot 8.7 s, longest 99.6 s (a screen recording); no
flashes). Most changes are *not* hard cuts but rises and blur reveals: a frame-by-frame layout count gives
≈ 8.5 changes/min with a median segment of 4.5 s (presenter segments median 4.5 s, max 22.5 s).

## 0. The koi

A 16:9 desk koi (the presenter sitting at a desk, filmed landscape): its own `frame.jpg` is the presenter, no generated look. The
koi sits centred, head top ≈ 0.10–0.14 of the height, the face ≈ 0.30–0.45 down, the hands in frame on the
desk; that matches the reference's wide framing. Lipsync 16:9 with `--direct --upscale --output-dimensions
1920x1080` (vigen skill / the koi's README). Keep the koi's own voice untouched (no EQ, gain only).

The reference's studio is warm (orange slatted wall, plant, LED bar); a koi in a neutral room is fine: the
brand background, the orange accent and the dark glass carry the look. Don't recolour the koi's take.

## 1. Structure

| part | time (ref) | what happens |
|---|---|---|
| **Hook** | 0 → 0:30 | the promise to camera ("I let Claude turn this raw video into…"), cut away within 1–2 s to the proof: a **stage** with the raw 9:16 clip turning into the finished one; back to the presenter with a **corner widget** naming the tools it replaces (struck out); a **lower band** of result clips under the chin |
| **Roadmap** | 0:30 → 0:50 | a **process curve** on the brand background ("The **entire process**": setting up → training → cutting → animating → sound), a header for each step on its word; the offer ("the link is in the description") over a mock of the description box |
| **Chapters** | every 1.5–2.5 min | a **chapter card** (`cards/chapter.html`), then the walkthrough: presenter ↔ app windows / screen recordings / graphics, each step shown as it is said |
| **Mid pitch** | once or twice | while something long runs ("while we wait…"): a **side** card listing what the pack contains, then "the link is in the description down below" as a subtitle |
| **Result** | near the end | the finished short played as a 9:16 clip centred on the brand background, 30–60 s, with its own audio under the voice |
| **Recap + cost** | last 1.5 min | a **side** glass list adding up the time per step to a total in orange; a price card on the brand background ("And the **cost?**"); the process curve again |
| **Close** | last 15 s | the lesson as a subtitle ("AI doesn't have the taste, **but you do**"), the description mock, a last line to camera. No end card, no subscribe animation |

## 2. Layouts (shares of the running time, measured)

| layout | share | shots `layout` | what fills it |
|---|---|---|---|
| **Presenter** | 33 % | none (or `over` / `behind` for overlays) | the koi alone, wide or punched in; overlays below |
| — corner widget | ≈ 8 % of presenter time | `over` + `cards/tiles.html` | glass tiles right of the head: app icons, a file, a stopwatch / countdown ring, a "14 min" chip |
| — lower band | ≈ 5 % | `over` | a row of small 9:16 thumbnails under the chin, or a white prompt bar being typed into (ui-demo) |
| **Side** | 2 % (short, 2–5 s) | `side` + `cards/glass-list.html` | presenter slid left, the right half dark, a dark glass card: a list adding up, the pack's contents |
| **Full, brand** | 15 % | `full` + `cards/chapter.html`, `cards/stage.html`, a viz-card on the brand bg | chapter titles, process curves, 9:16 clips, price cards, a stopwatch, folders, explainer cards (dark glass) |
| **Full, light UI** | 18 % | `full` + **ui-demo** (the app window as a card on the brand bg, ≈ 78 % of the width, shadow) | the app being used: a new chat, typing the prompt, the reply streaming, a pricing page, a guide document scrolled section by section |
| **Full, dark screen** | 32 % | `full` + a screen recording, or **ui-demo** zoomed in | a dark app page zoomed into the part that matters (the box being typed in), a file browser, an editor timeline; a 9:16 clip popping up centred over the dimmed page |

Rules for the beat plan:
- **Every "do this" line shows the doing**: the window, the click, the typed words (ui-demo, the live app's
  real UI; never invented screens). The camera inside a walkthrough zooms to the part being talked about
  and back out, it doesn't cut.
- **Every "this is what it looks like" line shows the thing**: the 9:16 result, the file, the card.
- **Presenter segments carry the why** (opinions, warnings, tips, transitions between chapters): 3–12 s, longer
  only on a story. Never more than ≈ 20 s without an overlay or a cut away.
- Long single screens are fine when something is happening in them (typing, scrolling): the reference holds a
  zoomed planning page for 99 s with typing and pop-up clips.
- Names of tools/apps on presenter lines → corner tiles (`tiles.html`), the logo from viz-cards `logo.mjs`.
- A list of numbers or parts → `side` + `glass-list.html`, or a stage with a dark glass card.

## 3. Transitions

- **Presenter → full**: `in: "rise"`: the scene pushes up from the bottom, blurred, while the presenter is pushed
  up and blurred under it (0.45 s, expo.out). This is the reference's main move.
- **Full → presenter**: `out: "reveal"`: cut back onto a heavily blurred presenter that sharpens in 0.4 s.
- **Full → full** (screen to screen, step to step): `out: "blur"` / `in: "blur"` (a blur dissolve, 0.3 s), or a
  plain `cut` between two windows of the same app.
- **Overlays** (corner tiles, lower band, side card): pop / blur in on the word, quick blur out. The `side`
  layout eases the presenter left and darkens the right half (0.5 s) before the card lands (`in: "pop"`).
- No whips, no white flashes, no light leaks.

## 4. Camera

- Two framings: `wide` (1) and `punch` (1.25), hard cuts between them on sentence starts; `tight` (1.45) once
  or twice for a "trust me" line. A cut back from a full scene may land on either framing.
- No drift or shake on the presenter. All movement lives in the screens (zoom to the field being typed into,
  scroll a document).

## 5. Words on screen

- **Subtitles on punchlines only** (≈ 30 % of presenter time, never on full scenes): the sentence the viewer
  must keep ("then don't worry, it's actually **way simpler** than you think", "you never have to fix **the
  same thing again**", "the **link** is in the description down below"). Two lines max, ≤ 6 words a line,
  centred under the chin at y ≈ 0.785 (first line), Inter 400 ≈ 46 px white, the keyword(s) Inter 700 orange
  `#FCA458`; every word blurs in as it is said (captions `entrance: "write"` with `hi`), a soft dark band
  behind (`shade`), the group fades out. No punctuation trimming needed: the script's own words.
- **Chapter cards**: "Chapter N" small grey above, the title ≈ 72 px with one accent word.
- **Headers on graphics**: one short line, ≈ 46 px, one accent word ("And the **cost?**", "The videos teach it
  the **logic**"); on light guide pages the keyword gets a yellow marker highlight instead.
- Nothing at the very top or bottom edge (16:9: keep 5 % margins). No titles over the presenter.

captions.json for this format is written by hand (not `subtitles.mjs`): one group per punchline, lines with
`text` and `hi`:

```json
{ "start": 12.9, "end": 15.6, "lines": [
  { "text": "then don't worry,", "at": 12.95 },
  { "text": "it's actually way simpler than you think", "at": 13.6, "hi": "way simpler" } ] }
```

## 6. Sound

- A real music bed under the whole video (the reference has a soft, tonal one), **14 dB under the voice**
  (measured ≈ 15 dB in the reference; the user's level wins), `sound.bgm.below` 14.
- Whooshes on every rise and reveal (sound skill `cues: "auto"` from the shots), soft UI clicks / pops when
  tiles and cards land and on clicks in walkthroughs, keyboard ticks under typing. Subtle; nothing on captions.
- The 9:16 result clip plays with its own sound for its stretch, the bed ducked under it.

## 7. Cards (`cards/`, viz-cards `html`, 1920×1080 from format.json)

Copy into the project's `cards/`, set the lists at the top and retime them to transcript.json. In `cards.json`
an overlay card (`tiles`, `glass-list`) needs `"bg": "transparent"` (viz-cards paints its theme colour behind an
`html` card otherwise, over the presenter), and the side card its own `"size": { "w": 920, "h": 700 }`.

| card | use | place with |
|---|---|---|
| `chapter.html` | chapter titles | `full`, in `rise`, out `reveal` (or `blur` into the next screen) |
| `stage.html` | the result / before-after / a few items on the brand background, with a header | `full`; playing clips as extra `over` panels on top |
| `tiles.html` | corner widget: glass tiles right of the head (tools, files, a timer) | `over` (transparent card), ORIGIN to the right of the koi's head |
| `glass-list.html` | the side card: rows adding up to a total | `side`, in `pop` |

`tools/cardlib.py` has every generator the first video used (chapter, stage, tiles, side glass list, process
curve, pricing, light guide page, glass card demo, folder, grid, prompt bar, chat, file list, document, sound
families, editor timeline, XML card, menu path, options page, pop-up, side clip), each writing a viz-cards `html`
fragment; prefer them to the four starter files above. `ui/` has two framed ui-demo screens (the Claude app's
Code tab, a dark planning page) to copy into a project.

## 8. Rules learned on the first video (claude-editor-walkthrough, 2026-12-03) — apply to every video

**The koi always moves.**
- Never a still of the koi anywhere (phones, 9:16 tiles, rows, grids, pop-ups): a frozen mouth reads as broken.
- A single koi frame while it talks is the **live take** (the plate at the same moment, cropped on the face), so
  the mouth says what is heard; it stops before a seam (the pose resets there).
- In a scene of several koi frames (a row of reels, a grid of references, a pick-one page) **one frame is the live
  take, ringed in the accent**; the others are muted clips of the koi's own reel at different offsets.
- Frames meant to be other videos (the finished result, "my reels") stay reel clips. Pages that can't hold video
  (ui-demo screens) use non-face thumbnails: the line's own animation (`tools/render_scenes.py`).
- **Full scenes without the koi** (a document, a price card, a list, a diagram, **every demo UI / app
  walkthrough**; ≥ 3.5 s, not chapter cards) keep the
  presenter on screen: a **picture-in-picture of the live take** shrinks from the full frame into the bottom-left
  square (`shots.pip`, zoomed on the face) and grows back to hand over. Set `pip: true` on the panel (or
  `tools/koi_frames.py` `mark_pips`); the shots skill builds it.
- **A live frame does what its line talks about**, synced to the words (`tools/frame_fx.py`, through
  `add_koi_frames(fx=…, words=…, layout=…)`): an effects layer the frame's size over the take. Default: the
  template's two-word captions (white, sliding up with a blur and a fade on the word, under the chin, keywords in
  the accent, none while a card shows the same words), so every live frame reads as a finished short. Per line:
  a dark glass card popping in on "pop up" (`glass`, it can `moves` and `pulse` on the word it lands on), a
  viewfinder with a blinking REC on a raw take (`rec`), an animation taking the frame over on "off camera"
  (`takeover`). Decide it per frame, like gestures: what would the line look like if it were happening.
- The cutout matte is not needed (`--no-matte`): nothing sits behind the presenter.

**Real things, not stand-ins.**
- A tool or brand named on screen shows its **real logo** (viz-cards `logo.mjs` / Simple Icons; else Wikimedia
  Commons; else the product's own site icon), never a letter glyph or a look-alike symbol (✳ for Claude): tiles,
  process nodes and lists alike (cardlib `tiles`, `process`, `glass_list` take an image path as `icon`).
- A real web page the script talks about (pricing, a sign-up page) is a **ui-demo screen rebuilt from the live
  page** (`ui-demo.mjs ref <url> [--size 1280x1500]`, then `match` until PASS), with its real plans, prices and
  labels as of the edit, never an invented card. Frame/ring a part shorter than the window (`head-*`), not a whole
  tall card.
- The koi's reel (rows, grids, pop-ups, "the result") is a **real short**: the koi's lines with the short's own
  full-screen animations cut in at their lines (`make_reel.py --inserts`), not a captioned talking head.
- Rows of "shorts" and grids of references show **real shorts by other creators**, mixed with the koi's reel
  (the ringed frame stays the live koi): YouTube's Creative Commons filter (`sp=EgIwAQ%253D%253D`), each video's
  `license` checked with yt-dlp (CC BY only), vertical, the creator's own footage (no reuploads, watermarks of
  other accounts, game footage or song covers); muted 720×1280 clips in `assets/media/shorts/` with
  `CREDITS.md` for the description. Never cut from the reference video itself.

**Transitions.**
- Full → full handovers hold the outgoing scene under the incoming one until it has covered it (the shots skill
  does it). Two fades crossing at zero let the bright plate flash through: 10 flashes in v1, 0 after.
- No single shot past ~100 s: split a long screen at a seam with a 1–2 s presenter beat.
- A card is never empty for seconds: its first item lands on the first words said over it.

**Demo UIs have life** (ui-demo): every app window sits framed (1600×920 or 1520×980 screens with a
transparent margin) on the brand background, tilts in on its first appearance, lifts or labels the component
each line is about (in the narration's words), and the app answers with lines specific to the request
(a "✳ Working…" line, then the result), not a reused checklist. The camera frames the whole row or field being
talked about, so the text stays readable, and pushes in only on what is being typed. Footage from someone else's
video (the reference) is never used: it is another creator's face, name and work.

**Voice and lipsync** (vigen):
- TTS in ~10 s parts (English `--max 220`: the voice's pace), then **lipsync whole script sections joined up to
  ~60 s** (`tools/group-takes.mjs`): the pose resets at every job's first frame, so short jobs mean a jump every
  few seconds. One pose (the frame alone pinned), the gestures as timed custom instructions planned per phrase.
- Whisper drifts up to ~1 s between passes: **snap** every word to its take's real speech runs
  (`tools/snap.py`) and use that as transcript.json; captions, cards and steps all key off it.

## 9. Pipeline and tools (`tools/`, run from the project folder)

| step | command |
|---|---|
| words per take | `node ../../formats/studio-walkthrough/tools/words-takes.mjs`, then `python3 …/transcripts.py` |
| ~60 s lipsync takes from ~10 s TTS parts | `node …/group-takes.mjs 60 takes-a` (then vigen `parts.mjs run --max 100000 --out takes-a …`) |
| snapped global timeline | `python3 …/snap.py` → `work/global.json` (overwrite prep's transcript.json with its words) |
| the koi's reel | `python3 …/make_reel.py --start <s> --end <s> --keys word,word` |
| scene thumbnails | `python3 …/render_scenes.py kind kind …` |
| live-frame effects | `frame_fx.py` (called by `koi_frames.add_koi_frames`) |
| cards + koi frames + PiP marks | a project `build.py` using `cardlib.py` and `koi_frames.py` (example: videos/claude-editor-walkthrough) |
| preview a run of takes | `python3 …/preview.py _prev-x <first take> <last take>` |

## 9b. Thumbnail (1280×720, `tools/thumbnail.py`)
Deep blue ground; top left a two-line headline: a serif line (Newsreader 800, ~120 px, white) with a red brush
underline, then the tool's **real logo** on its brand tile + a heavy sans line (Inter 800, ~90 px). Three of the
video's own ideas as tilted 9:16 cards fanned under it, **louder than in the video** (a thumbnail is seen
~200 px wide in a feed: one saturated ground per card, one big hero object, big words, all in the card's top
70 %, a coloured glow and a slight 3D turn; `thumbnail.py` THUMB designs, else cardlib.scene) (left −9°, middle in front and biggest, right +8° half
behind the presenter). The presenter large on the right (head near the top edge, cut at the chest), in a
**thinking pose** (hand on the chin, eyes on the lens) under a soft key light and a blue rim: a frame of the take
looks flat and cheap here (the user, 2026-12-04). Make it with **image-gen** (`--model pro --size 2K --aspect
16:9`, ~46 credits; say the cost first): image 1 the reference thumbnail (style only, "do not use the person"),
image 2 the template draft (`thumbnail.py` with `--cut` from the take: layout, words, cards), image 3 a head crop
of the koi (identity). Generated text comes out garbled, so keep only its presenter: matte it
(`hyperframes remove-background`) and pass it as `--fg`; the template draws the headline and cards crisp.
```bash
python3 …/thumbnail.py --cut work/thumb/<frame>-cut.png | --fg work/thumb/<gen>-cut.png --line1 "Viral Reels" --line2 "With Claude Code" \
    --logo assets/media/logos/claude.svg --cards thirty,hourglass,clapper --out renders/thumbnail
```

**Channel art** (`tools/channel_art.py`) speaks for the **channel**, not one video (the user, 2026-12-04): its
name, its promise (ask what the channel is about), the host, and motifs of the niche; never one video's cards or
a single tool's logo unless the channel is about that tool. The same look for the YouTube banner (2560×1440: name, tagline and face
inside the 1546×423 box every device shows, the cards in the 2560×423 desktop band) and the avatar (800×800, the
lit face filling the circle, an accent ring), both from the thumbnail's generated presenter (`--fg`).

## 9c. Shorts from the video (the **longform-shorts** skill, no new lipsync)
Each short makes **one complete point on its own** (the user, 2026-12-04). Pick passages from the transcript
(sentence ends only), write `shorts.json`, run `shorts.py check` (weak lipsync tails at take ends) and
`shorts.py build`. One lipsynced presenter element moves between full frame and the bottom of a split; the
long edit's scenes are replayed for vertical (ui-demo screens re-composed so their camera frames the right item);
the sound is the long mix. Details in `.claude/skills/longform-shorts/SKILL.md`.

## 10. Module notes

- talking-head: `prep.mjs … --no-matte`. Every graphic here sits in front of the presenter (`full`, `side`,
  `over`), so the matte (≈ 6 fps, over an hour for a 13-minute plate) isn't needed.

- shots: `side` (presenter slid to `side.faceAt` 0.27, shade on the right, card in `side.rect`) and `over`
  (transparent full-frame layer above the presenter) layouts; `rise` in, `reveal` / `blur` out.
- captions: `entrance: "write"` (word by word from transcript.json, `hi` phrases in the accent), `shade`,
  `exit: "fade"`, the template's own `fonts` (Inter, `fonts/Inter.ttf`, OFL).
- ui-demo for every app window; real screen recordings from the user beat any mock.
