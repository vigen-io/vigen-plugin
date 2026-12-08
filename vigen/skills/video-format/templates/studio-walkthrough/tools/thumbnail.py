# The studio-walkthrough thumbnail (1280×720): a deep blue ground, a two-line headline top left (a serif line with
# a red brush underline, then the tool's logo tile + a heavy sans line), three of the video's own animations as
# tilted 9:16 cards fanned under it (the middle one in front), and the presenter large on the right, cut out of
# their own take, looking into the lens.
#
#   python3 thumbnail.py --cut work/thumb/karan-cut.png --line1 "Viral Reels" --line2 "With Claude Code" \
#       --logo assets/media/logos/claude.svg --cards thirty,hourglass,clapper [--out renders/thumbnail]
#
# --fg instead of --cut: a full-canvas RGBA presenter layer (e.g. a Gemini/image-gen thumbnail of the koi in a
# thinking pose, matted with `hyperframes remove-background`): its pose and light, the template's own crisp text and cards.
# --cut: an RGBA PNG of the presenter from the take (pick a frame with the mouth closed and the eyes on the lens,
# then `npx hyperframes remove-background <frame.png> -o <cut.png>`). --cards: cardlib.scene kinds (or a project
# scenes.py). Writes <out>.jpg (1280×720, for YouTube, < 2 MB) and <out>@2x.png.
import argparse, glob, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.getcwd())
import cardlib as C
try:
    import scenes as P; scene = P.scene
except ImportError: scene = C.scene

ap = argparse.ArgumentParser()
ap.add_argument("--cut", default=""); ap.add_argument("--fg", default="", help="a full-canvas RGBA presenter layer (a generated pose, matted), placed as is"); ap.add_argument("--line1", required=True); ap.add_argument("--line2", required=True)
ap.add_argument("--logo", default=""); ap.add_argument("--logo-bg", default="#D97757")
ap.add_argument("--cards", default="thirty,hourglass,clapper"); ap.add_argument("--out", default="renders/thumbnail")
ap.add_argument("--face-x", type=float, default=1000, help="where the head centre lands (px of 1280)")
ap.add_argument("--scale", type=float, default=0.86, help="presenter scale against the 1920×1080 take")
ap.add_argument("--top", type=float, default=4, help="where the take's top edge lands (px)")
A = ap.parse_args()

CHROME = (sorted(glob.glob(os.path.expanduser("~/.cache/puppeteer/chrome-headless-shell/*/*/chrome-headless-shell"))) or [os.environ.get("CHROME_PATH", "")])[-1]
fonts = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
lay = json.load(open("talking.json")).get("layout", {}) if os.path.exists("talking.json") else {}
cx = lay.get("headCenterX", 0.5) * 1920 * A.scale
left = A.face_x - cx; top = A.top

# the logo, white on its brand-colour tile (the svg's own fill swapped)
logo = ""
if A.logo:
    svg = open(A.logo).read()
    svg = re.sub(r'fill="#[0-9A-Fa-f]{3,6}"', 'fill="#FFFFFF"', svg, count=1).replace("<title>", "<title hidden>")
    logo = f'<div class="lt">{svg}</div>'

from thumbcards import THUMB, GLOW
kinds = [k.strip() for k in A.cards.split(",") if k.strip()][:3]
# left, middle (front, biggest), right (half behind the presenter): x, y, width, rotation
place = [(26, 318, 270, -9, 2, 18), (270, 262, 320, 0, 4, 0), (548, 312, 270, 8, 1, -18)]   # x, y, width, tilt, z, 3D turn
cards = ""
for (x, y, w, rot, z, ry), kind in zip(place, kinds):
    s = w / 420; g = GLOW.get(kind, "160,190,255")
    body = THUMB[kind]() if kind in THUMB else scene(kind)
    cards += (f'<div class="cd" style="left:{x}px;top:{y}px;width:{w}px;height:{round(w * 747 / 420)}px;z-index:{z};'
              f'transform:perspective(1400px) rotateY({ry}deg) rotate({rot}deg);box-shadow:0 0 0 4px rgba(255,255,255,0.92),0 0 46px rgba({g},0.75),0 30px 60px rgba(0,0,0,0.6)">'
              f'<div class="sc" style="transform:scale({s:.4f})">{body}</div><i class="gl"></i></div>')

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Inter; font-weight: 100 900; src: url("file://{fonts}/Inter.ttf"); }}
@font-face {{ font-family: Newsreader; font-weight: 200 800; src: url("file://{fonts}/Newsreader.ttf"); }}
html, body {{ margin: 0; width: 1280px; height: 720px; overflow: hidden; }}
.bg {{ position: absolute; inset: 0; background:
    radial-gradient(70% 80% at 30% 40%, #1d3a78 0%, #10224d 45%, #07112b 80%, #040a1c 100%); }}
.bg::after {{ content: ""; position: absolute; inset: 0; background: radial-gradient(40% 55% at 78% 45%, rgba(110,150,255,0.22), rgba(0,0,0,0) 70%); }}
.cd {{ position: absolute; border-radius: 22px; overflow: hidden; background: #fff; transform-origin: 50% 60%;
       box-shadow: 0 0 0 3px rgba(255,255,255,0.85), 0 0 34px rgba(160,190,255,0.35), 0 26px 50px rgba(0,0,0,0.55); }}
.sc {{ position: absolute; left: 0; top: 0; width: 420px; height: 747px; transform-origin: 0 0; }}
.sc > div {{ width: 420px; height: 747px; }}
.gl {{ position: absolute; inset: 0; background: linear-gradient(125deg, rgba(255,255,255,0.32) 0%, rgba(255,255,255,0) 38%); pointer-events: none; }}
.me {{ position: absolute; left: {left:.0f}px; top: {top}px; width: {1920 * A.scale:.0f}px; z-index: 5;
       filter: drop-shadow(0 0 22px rgba(120,160,255,0.35)) drop-shadow(-14px 10px 30px rgba(0,0,0,0.55)); }}
.fg {{ position: absolute; left: 0; top: 0; width: 1280px; height: 720px; z-index: 5; filter: drop-shadow(-14px 10px 30px rgba(0,0,0,0.5)); }}
.h1 {{ position: absolute; left: 70px; top: 6px; z-index: 8; font-family: Newsreader; font-weight: 800; font-size: 122px; letter-spacing: -0.02em;
       color: #fff; line-height: 1; text-shadow: 0 4px 0 rgba(0,0,0,0.25), 0 10px 30px rgba(0,0,0,0.45); white-space: nowrap; }}
.ul {{ position: absolute; left: 66px; top: 128px; height: 13px; border-radius: 7px; background: #E5484D; z-index: 7;
       transform: rotate(-1.2deg); box-shadow: 0 4px 12px rgba(0,0,0,0.35); }}
.h2 {{ position: absolute; left: 22px; top: 152px; z-index: 8; display: flex; align-items: center; gap: 18px; white-space: nowrap; }}
.lt {{ width: 92px; height: 92px; border-radius: 20px; background: {A.logo_bg}; display: flex; align-items: center; justify-content: center;
       box-shadow: 0 8px 22px rgba(0,0,0,0.45); }}
.lt svg {{ width: 64px; height: 64px; }}
.h2 b {{ font-family: Inter; font-weight: 800; font-size: 92px; letter-spacing: -0.03em; color: #fff;
        text-shadow: 0 0 2px rgba(0,0,0,0.6), 0 6px 22px rgba(0,0,0,0.5); }}
</style></head><body>
<div class="bg"></div>
{cards}
{f'<img class="fg" src="file://{os.path.abspath(A.fg)}" alt="" />' if A.fg else f'<img class="me" src="file://{os.path.abspath(A.cut)}" alt="" />'}
<div class="h1" id="h1">{A.line1}</div><div class="ul" id="ul"></div>
<div class="h2">{logo}<b>{A.line2}</b></div>
<script>
  // the underline runs the headline's width
  const r = document.getElementById("h1").getBoundingClientRect();
  document.getElementById("ul").style.width = (r.width + 6) + "px";
</script>
</body></html>"""
os.makedirs(os.path.dirname(A.out) or ".", exist_ok=True); os.makedirs("work/thumb", exist_ok=True)
f = os.path.abspath("work/thumb/thumbnail.html"); open(f, "w").write(html)
png = os.path.abspath(f"{A.out}@2x.png")
subprocess.run([CHROME, "--headless", "--hide-scrollbars", "--window-size=1280,720", "--force-device-scale-factor=2", f"--screenshot={png}",
                "--allow-file-access-from-files", "--virtual-time-budget=3000", f"file://{f}"], capture_output=True, check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", png, "-vf", "scale=1280:720:flags=lanczos", "-q:v", "2", f"{A.out}.jpg"], check=True)
print(f"{A.out}.jpg ({os.path.getsize(A.out + '.jpg') // 1024} KB), {A.out}@2x.png")
