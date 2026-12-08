# The bold 9:16 cards of the studio-walkthrough thumbnail and channel art (thumbnail.py, channel_art.py).
import glob, os
# Thumbnail cards: louder than the in-video scenes (a thumbnail is seen at 200 px wide in a feed): one saturated
# ground per card, one hero object, big words, all in the card's top ~70 % (the frame cuts the cards' bottoms). Kinds without a design here fall back to cardlib.scene.
def reel_stills():
    return [os.path.abspath(f) for f in sorted(glob.glob("assets/media/reel-t*.jpg")) + glob.glob("assets/media/reel-final.jpg")][:6]
def card_thirty():
    tiles = "".join(f'<img src="file://{f}" style="left:{14 + (i % 3) * 134}px;top:{12 + (i // 3) * 176}px;transform:rotate({(-4, 3, -2, 4, -3, 2)[i]}deg)" />' for i, f in enumerate(reel_stills()))
    return f"""<div style="position:relative;width:420px;height:747px;overflow:hidden;background:linear-gradient(160deg,#ffb03a 0%,#ff4f6d 45%,#c03ad6 75%,#6a35ff 100%);font-family:Inter">
<style>.t30 img{{position:absolute;width:124px;height:166px;object-fit:cover;border-radius:14px;opacity:.55;box-shadow:0 8px 18px rgba(0,0,0,.35)}}</style>
<div class="t30" style="position:absolute;inset:0">{tiles}</div>
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) 15%,rgba(40,0,60,.6) 55%)"></div>
<div style="position:absolute;left:0;right:0;top:150px;text-align:center;color:#fff;font-weight:900;font-size:290px;letter-spacing:-.06em;line-height:1;text-shadow:0 10px 0 rgba(0,0,0,.18),0 20px 50px rgba(0,0,0,.45)">30</div>
<div style="position:absolute;left:0;right:0;top:444px;text-align:center;color:#fff;font-weight:900;font-size:43px;letter-spacing:-.03em;text-shadow:0 6px 20px rgba(0,0,0,.45)">days of content</div>
<div style="position:absolute;left:50%;top:512px;transform:translateX(-50%);padding:8px 18px;border-radius:999px;background:rgba(255,255,255,.95);color:#c0246a;font-weight:800;font-size:26px;white-space:nowrap">from 1 video</div></div>"""
def card_hourglass():
    note = lambda t, x, y, r: f'<div style="position:absolute;left:{x}px;top:{y}px;transform:rotate({r}deg);padding:10px 18px;background:#ffe14d;color:#1d1d1d;font-weight:800;font-size:34px;box-shadow:0 10px 18px rgba(0,0,0,.28)">{t}</div>'
    return f"""<div style="position:relative;width:420px;height:747px;overflow:hidden;font-family:Inter;
background:repeating-radial-gradient(circle at 50% 44%,rgba(255,255,255,0) 0 34px,rgba(170,110,30,.16) 34px 37px),radial-gradient(circle at 50% 44%,#fffaf0 0%,#ffe3a8 45%,#f3b752 80%,#e2952c 100%)">
<div style="position:absolute;left:0;right:0;top:70px;text-align:center;font-size:210px;line-height:1;filter:drop-shadow(0 0 40px rgba(255,170,40,.9)) drop-shadow(0 18px 24px rgba(0,0,0,.35))">⏳</div>
{note("ideas", 18, 70, -8)}{note("scripts", 262, 150, 7)}{note("filming", 24, 250, -5)}
<div style="position:absolute;left:0;right:0;top:330px;text-align:center;color:#3a2a14;font-weight:800;font-size:32px;letter-spacing:.02em">just to post</div>
<div style="position:absolute;left:0;right:0;top:372px;text-align:center;color:#e0201b;font-family:Newsreader;font-weight:800;font-size:104px;line-height:1;letter-spacing:-.02em;text-shadow:0 4px 0 rgba(120,0,0,.18)">One Video</div></div>"""
def card_clapper():
    return f"""<div style="position:relative;width:420px;height:747px;overflow:hidden;font-family:Inter;background:radial-gradient(70% 45% at 50% 52%,#3a3440 0%,#17151c 60%,#0b0a0f 100%)">
<div style="position:absolute;left:50%;top:-60px;width:520px;height:720px;transform:translateX(-50%);background:linear-gradient(180deg,rgba(255,244,214,.45),rgba(255,244,214,0) 85%);clip-path:polygon(42% 0,58% 0,100% 100%,0 100%);filter:blur(6px)"></div>
<div style="position:absolute;left:0;right:60px;top:36px;text-align:center;color:rgba(255,255,255,.8);font-family:Newsreader;font-style:italic;font-size:38px">most people think</div>
<div style="position:absolute;left:0;right:60px;top:84px;text-align:center;color:#fff;font-weight:900;font-size:52px;letter-spacing:-.03em;line-height:1.05">posting<br>every day</div>
<div style="position:absolute;left:0;right:60px;top:200px;text-align:center;font-size:170px;line-height:1;filter:drop-shadow(0 0 30px rgba(255,80,60,.55)) drop-shadow(0 20px 24px rgba(0,0,0,.6))">🎬</div>
<div style="position:absolute;left:0;right:60px;top:382px;text-align:center;color:rgba(255,255,255,.8);font-size:30px;font-weight:700">means filming</div>
<div style="position:absolute;left:47%;top:428px;transform:translateX(-50%) rotate(-3deg);padding:8px 16px;background:#e5231b;color:#fff;font-weight:900;font-size:41px;letter-spacing:-.02em;white-space:nowrap;box-shadow:0 12px 26px rgba(229,35,27,.5)">from scratch</div></div>"""
THUMB = {"thirty": card_thirty, "hourglass": card_hourglass, "clapper": card_clapper}
GLOW = {"thirty": "255,90,140", "hourglass": "255,190,80", "clapper": "255,70,60"}
