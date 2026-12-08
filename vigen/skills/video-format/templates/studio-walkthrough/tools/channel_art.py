# YouTube channel art in the studio-walkthrough look: a banner (2560×1440; the middle 1546×423 is all a phone
# shows, the 2560×423 band all a desktop shows, the rest only TVs) and an avatar (800×800, shown as a circle).
#
#   python3 channel_art.py --fg work/thumb/g1-cut.png --name "Karan Goel" --tagline "Create more with AI" \
#       --sub "Editing · Shorts · Content workflows" [--logo <svg>] [--out renders/channel]
#
# Channel art speaks for the CHANNEL, not one video: the name, the channel's promise, the host, and motifs of the
# niche (here an editing timeline, a phone with live captions, a play tile, a waveform), never one video's cards
# or a single tool's logo unless the channel is about that tool (the user, 2026-12-04).
#
# --fg: the presenter as a full-canvas RGBA 2560×1440 cutout (the thumbnail's generated, lit pose, matted), with
# --face x,y,h: where the face sits in it (centre x, head top y, head-top-to-chin height, px). Writes
# <out>/banner.jpg, <out>/banner-safe-areas.jpg (the device crops drawn on it) and <out>/avatar.png.
import argparse, glob, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from thumbcards import THUMB, GLOW

ap = argparse.ArgumentParser()
ap.add_argument("--fg", required=True); ap.add_argument("--face", default="2070,80,640")
ap.add_argument("--name", required=True); ap.add_argument("--tagline", required=True); ap.add_argument("--sub", default="")
ap.add_argument("--accent-word", default="AI", help="the tagline word drawn in the accent")
ap.add_argument("--logo", default=""); ap.add_argument("--logo-bg", default="#D97757"); ap.add_argument("--accent", default="#FCA458")
ap.add_argument("--out", default="renders/channel")
A = ap.parse_args()
FX, FY, FH = map(float, A.face.split(","))
CHROME = (sorted(glob.glob(os.path.expanduser("~/.cache/puppeteer/chrome-headless-shell/*/*/chrome-headless-shell"))) or [os.environ.get("CHROME_PATH", "")])[-1]
fonts = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
FG = "file://" + os.path.abspath(A.fg)
os.makedirs(A.out, exist_ok=True); os.makedirs("work/channel", exist_ok=True)

def logo_tile(px):
    if not A.logo: return ""
    svg = re.sub(r'fill="#[0-9A-Fa-f]{3,6}"', 'fill="#FFFFFF"', open(A.logo).read(), count=1)
    return f'<div class="lt" style="width:{px}px;height:{px}px;border-radius:{px * 0.22:.0f}px">{svg}</div>'

HEAD = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Inter; font-weight: 100 900; src: url("file://{fonts}/Inter.ttf"); }}
@font-face {{ font-family: Newsreader; font-weight: 200 800; src: url("file://{fonts}/Newsreader.ttf"); }}
html, body {{ margin: 0; overflow: hidden; }}
.ground {{ position: absolute; inset: 0; background:
  repeating-linear-gradient(90deg, rgba(255,214,180,0) 0 62px, rgba(255,214,180,0.07) 62px 64px),
  radial-gradient(55% 60% at 50% 115%, rgba(252,164,88,0.55) 0%, rgba(126,61,24,0.35) 40%, rgba(0,0,0,0) 75%),
  radial-gradient(70% 90% at 35% 40%, #1d3a78 0%, #10224d 45%, #07112b 80%, #040a1c 100%); }}
.lt {{ background: {A.logo_bg}; display: flex; align-items: center; justify-content: center; box-shadow: 0 8px 22px rgba(0,0,0,0.45); flex: none; }}
.lt svg {{ width: 70%; height: 70%; }}
.cd {{ position: absolute; border-radius: 22px; overflow: hidden; transform-origin: 50% 60%; }}
.sc {{ position: absolute; left: 0; top: 0; width: 420px; height: 747px; transform-origin: 0 0; }}
.gl {{ position: absolute; inset: 0; background: linear-gradient(125deg, rgba(255,255,255,0.3) 0%, rgba(255,255,255,0) 38%); }}
</style></head><body>"""

def card(kind, x, y, w, rot, ry, z=1):
    g = GLOW.get(kind, "160,190,255")
    return (f'<div class="cd" style="left:{x}px;top:{y}px;width:{w}px;height:{round(w * 747 / 420)}px;z-index:{z};'
            f'transform:perspective(1400px) rotateY({ry}deg) rotate({rot}deg);box-shadow:0 0 0 4px rgba(255,255,255,0.9),0 0 40px rgba({g},0.7),0 24px 50px rgba(0,0,0,0.6)">'
            f'<div class="sc" style="transform:scale({w / 420:.4f})">{THUMB[kind]()}</div><i class="gl"></i></div>')

GLASS = ("background:linear-gradient(135deg,rgba(22,28,52,0.92),rgba(44,52,86,0.82));"
         "box-shadow:inset 0 0 0 2px rgba(255,255,255,0.16),0 0 40px rgba(120,150,255,0.28),0 24px 50px rgba(0,0,0,0.55);")
def m_phone(x, y, w, rot, words=("CREATE", "MORE")):
    h = round(w * 16 / 9)
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{w * 0.12:.0f}px;overflow:hidden;transform:rotate({rot}deg);'
            f'background:linear-gradient(165deg,#2a3f8f 0%,#5b2c83 55%,#e0683a 100%);box-shadow:0 0 0 5px #0d0f1a,0 0 0 7px rgba(255,255,255,0.35),0 0 46px rgba(252,164,88,0.45),0 26px 50px rgba(0,0,0,0.6)">'
            f'<div style="position:absolute;left:0;right:0;top:{h * 0.2:.0f}px;margin:auto;width:{w * 0.46:.0f}px;height:{w * 0.46:.0f}px;border-radius:50%;background:rgba(255,255,255,0.18);box-shadow:inset 0 0 0 3px rgba(255,255,255,0.35)"></div>'
            f'<div style="position:absolute;left:0;right:0;top:{h * 0.58:.0f}px;text-align:center;font-family:Inter;font-weight:900;font-size:{w * 0.17:.0f}px;letter-spacing:-0.02em;line-height:1.05;color:#fff;text-shadow:0 4px 14px rgba(0,0,0,0.5)">'
            f'{words[0]}<br><span style="color:{A.accent}">{words[1]}</span></div>'
            f'<div style="position:absolute;left:8%;right:8%;bottom:{h * 0.05:.0f}px;height:5px;border-radius:3px;background:rgba(255,255,255,0.3)"><i style="display:block;width:62%;height:100%;border-radius:3px;background:#fff"></i></div></div>')
def m_timeline(x, y, w, rot):
    h = round(w * 0.56); tr = [("#5B8DEF", [(0.02, 0.3), (0.34, 0.62), (0.66, 0.97)]), (A.accent, [(0.1, 0.42), (0.5, 0.86)]), ("#9A7BE0", [(0.05, 0.22), (0.3, 0.55), (0.7, 0.92)])]
    rows = "".join(f'<i style="position:absolute;left:{6 + a * 88:.1f}%;width:{(b - a) * 88:.1f}%;top:{30 + k * 20}%;height:14%;border-radius:6px;background:{c}"></i>' for k, (c, cl) in enumerate(tr) for a, b in cl)
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:22px;transform:rotate({rot}deg);{GLASS}">'
            f'<div style="position:absolute;left:6%;top:9%;display:flex;gap:8px">' + "".join(f'<i style="width:12px;height:12px;border-radius:50%;background:{c}"></i>' for c in ("#ff5f57", "#febc2e", "#28c840")) + '</div>'
            f'{rows}<i style="position:absolute;left:47%;top:22%;bottom:8%;width:3px;background:#fff;box-shadow:0 0 10px #fff"></i></div>')
def m_play(x, y, w, rot):
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{w}px;border-radius:{w * 0.26:.0f}px;transform:rotate({rot}deg);{GLASS}display:flex;align-items:center;justify-content:center">'
            f'<i style="width:0;height:0;border-left:{w * 0.3:.0f}px solid {A.accent};border-top:{w * 0.19:.0f}px solid transparent;border-bottom:{w * 0.19:.0f}px solid transparent;margin-left:{w * 0.08:.0f}px;filter:drop-shadow(0 0 16px rgba(252,164,88,0.7))"></i></div>')
def m_wave(x, y, w, rot):
    hs = [0.3, 0.55, 0.8, 0.45, 0.95, 0.6, 0.35, 0.7, 0.9, 0.5, 0.25, 0.65, 0.85, 0.4, 0.3]
    bars = "".join(f'<i style="width:{w * 0.035:.0f}px;height:{v * 70:.0f}%;border-radius:4px;background:linear-gradient(180deg,#fff,{A.accent})"></i>' for v in hs)
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{w * 0.42:.0f}px;border-radius:22px;transform:rotate({rot}deg);{GLASS}'
            f'display:flex;align-items:center;justify-content:center;gap:{w * 0.022:.0f}px">{bars}</div>')

def shoot(html, name, w, h):
    f = os.path.abspath(f"work/channel/{name}.html"); open(f, "w").write(html)
    png = os.path.abspath(f"work/channel/{name}.png")
    subprocess.run([CHROME, "--headless", "--hide-scrollbars", f"--window-size={w},{h}", f"--screenshot={png}",
                    "--allow-file-access-from-files", "--virtual-time-budget=3000", f"file://{f}"], capture_output=True, check=True)
    return png

# ── banner ────────────────────────────────────────────────────────────────────────────────────────────────────
# the face in the phone-safe box's right end, head top just under the box's top, the rest running down (TVs)
SAFE = (507, 508, 1546, 423)
sc = 300 / FH; fx = 1800; top = SAFE[1] + 18
fg_left, fg_top = fx - FX * sc, top - FY * sc
tag = A.tagline.replace(A.accent_word, f'<span style="color:{A.accent}">{A.accent_word}</span>', 1) if A.accent_word else A.tagline
banner = HEAD + f"""
<div style="position:relative;width:2560px;height:1440px;overflow:hidden"><div class="ground"></div>
{m_timeline(40, 600, 300, -6)}{m_phone(300, 530, 190, 5)}
{m_play(2110, 560, 150, -8)}{m_wave(2090, 760, 230, 4)}{m_phone(2330, 540, 180, 7, ("SHORTS", "WITH AI"))}
<img src="{FG}" style="position:absolute;left:{fg_left:.0f}px;top:{fg_top:.0f}px;width:{2560 * sc:.0f}px;z-index:5;
  -webkit-mask-image:linear-gradient(180deg,#000 72%,transparent 96%);filter:drop-shadow(-16px 10px 34px rgba(0,0,0,0.55))" />
<div style="position:absolute;left:{SAFE[0] + 60}px;top:{SAFE[1] + 52}px;z-index:6;font-family:Newsreader;font-weight:800;font-size:150px;
  color:#fff;letter-spacing:-0.02em;line-height:1;text-shadow:0 10px 30px rgba(0,0,0,0.45);white-space:nowrap" id="nm">{A.name}</div>
<div id="ul" style="position:absolute;left:{SAFE[0] + 56}px;top:{SAFE[1] + 205}px;height:12px;border-radius:6px;background:#E5484D;transform:rotate(-1deg);z-index:6"></div>
<div style="position:absolute;left:{SAFE[0] + 60}px;top:{SAFE[1] + 238}px;z-index:6;font-family:Inter;font-weight:800;font-size:62px;color:#fff;
  letter-spacing:-0.03em;white-space:nowrap;text-shadow:0 6px 20px rgba(0,0,0,0.5)">{tag}</div>
<div style="position:absolute;left:{SAFE[0] + 60}px;top:{SAFE[1] + 330}px;z-index:6;display:flex;align-items:center;gap:18px">
  {logo_tile(58) if A.logo else ""}<span style="font-family:Inter;font-weight:600;font-size:38px;color:rgba(255,255,255,0.82);white-space:nowrap">{A.sub}</span></div>
</div>
<script>document.getElementById("ul").style.width = (document.getElementById("nm").getBoundingClientRect().width + 8) + "px";</script>
</body></html>"""
png = shoot(banner, "banner", 2560, 1440)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", png, "-q:v", "2", f"{A.out}/banner.jpg"], check=True)
# a check copy with the device crops drawn on (never upload this one)
x, y, w, h = SAFE
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", png, "-vf",
                f"drawbox=x=0:y=508:w=2560:h=423:color=0x00d0ff@0.9:t=4,drawbox=x={x}:y={y}:w={w}:h={h}:color=0xff3060@0.95:t=6,"
                "drawtext=text='desktop 2560x423':x=20:y=470:fontsize=34:fontcolor=0x00d0ff,"
                f"drawtext=text='all devices 1546x423':x={x + 10}:y={y + h + 14}:fontsize=34:fontcolor=0xff3060",
                "-q:v", "3", f"{A.out}/banner-safe-areas.jpg"], check=True)

# ── avatar ────────────────────────────────────────────────────────────────────────────────────────────────────
sa = 440 / FH; al, at = 400 - FX * sa, 150 - FY * sa
avatar = HEAD + f"""
<div style="position:relative;width:800px;height:800px;overflow:hidden"><div class="ground" style="background:
  radial-gradient(60% 55% at 50% 100%, rgba(252,164,88,0.75) 0%, rgba(126,61,24,0.35) 45%, rgba(0,0,0,0) 75%),
  radial-gradient(70% 70% at 50% 35%, #1f3f82 0%, #10224d 55%, #050c22 100%)"></div>
<img src="{FG}" style="position:absolute;left:{al:.0f}px;top:{at:.0f}px;width:{2560 * sa:.0f}px;filter:drop-shadow(0 0 26px rgba(120,160,255,0.35))" />
<div style="position:absolute;inset:14px;border-radius:50%;box-shadow:inset 0 0 0 6px {A.accent}"></div>
</div></body></html>"""
png = shoot(avatar, "avatar", 800, 800)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", png, f"{A.out}/avatar.png"], check=True)
print(f"{A.out}/banner.jpg, {A.out}/banner-safe-areas.jpg, {A.out}/avatar.png")
