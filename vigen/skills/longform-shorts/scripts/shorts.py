# Shorts (1080×1920) extracted from a finished long-form talking-head edit (a video-format project).
#
#   python3 <skill>/scripts/shorts.py check  shorts.json                       # spans, weak lipsync tails, scene coverage
#   python3 <skill>/scripts/shorts.py scenes [--force]                         # the scene track (once per long edit)
#   python3 <skill>/scripts/shorts.py build  shorts.json --render renders/<final>.mp4 [--only <id>]
#
# Run from the project (videos/<slug>/). Needs work/global.json (snapped words; else transcript.json), talking.json,
# shots.json, ui/*.json, compositions/cards/*, assets/talking.mp4 (the lipsynced plate) and the final render (sound).
#
# The picture of a short is ONE lipsynced video element (the presenter's take, the short's spans joined) that moves
# between two states with a transform + clip (never hidden and swapped for another copy): full frame (a 9:16 window
# on the face, punch-ins on sentence starts) while they talk, and the bottom 770 px while the long edit shows a scene.
# The scenes come from the SCENE TRACK: a 1080×1150 HyperFrames project replaying every full / side scene of the long
# edit on its own clock (cards scaled on their content, ui-demo screens re-composed at 1080×920 so their camera frames
# the right item; no presenter, no picture-in-picture), rendered once and cut per short.
import argparse, glob, json, math, os, re, shutil, subprocess, sys

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.dirname(SKILL)
HF = ["npx", "--yes", "hyperframes@0.9.4"]
W_, H_ = 1080, 1920
BAND, SCN = 230, 920                 # the platform's top bar (blank band), the scene area under it
LOW_Y = BAND + SCN                   # 1150: the presenter's box in a split runs from here to the bottom
ap = argparse.ArgumentParser()
ap.add_argument("cmd", choices=["check", "scenes", "build"]); ap.add_argument("spec", nargs="?")
ap.add_argument("--render", default=""); ap.add_argument("--only", default=""); ap.add_argument("--force", action="store_true")
ap.add_argument("--out", default="renders/shorts")
A = ap.parse_args()

run = lambda *a, **k: subprocess.run(list(a), check=True, **k)
ff = lambda *a: run("ffmpeg", "-v", "error", "-y", *a)
G = json.load(open("work/global.json")) if os.path.exists("work/global.json") else None
WORDS = G["words"] if G else json.load(open("transcript.json"))
SEAMS = G["seams"] if G else json.load(open("talking.json")).get("seams", [])
DUR = G["duration"] if G else json.load(open("talking.json"))["duration"]
INFO = json.load(open("talking.json")); LAY = INFO.get("layout", {})
SHOTS = json.load(open("shots.json"))["panels"]
META = json.load(open("meta.json")) if os.path.exists("meta.json") else {}
FMT = json.load(open(os.path.join("..", "..", META["format"]))) if META.get("format") else {}
BRAND = FMT.get("brand", {}); ACCENT = BRAND.get("accent", "#FCA458")
BG = BRAND.get("bg") or "linear-gradient(180deg,#05070f,#0b0d16)"
FONTS = os.path.join(SKILL, "fonts")   # Archivo Black (OFL): a heavy grotesque in Coolvetica's spirit, free to ship
CAPFONT = "Archivo Black"
CX, FY = LAY.get("headCenterX", 0.5) * 1920, LAY.get("faceY", 0.25) * 1080
SCENE = lambda p: p.get("layout") in ("full", "side") and str(p.get("comp", ""))

# ── words and spans ─────────────────────────────────────────────────────────────────────────────────────────────
def snap(a, b):
    """a span from the first word at a to the last word before b: 0.12 s before, ~0.3 s after, never into a neighbour"""
    ws = [w for w in WORDS if a - 0.05 <= w["start"] < b]
    i0, i1 = WORDS.index(ws[0]), WORDS.index(ws[-1])
    s = max(WORDS[i0 - 1]["end"] + 0.03 if i0 else 0, ws[0]["start"] - 0.12)
    e = min(WORDS[i1 + 1]["start"] - 0.06 if i1 + 1 < len(WORDS) else DUR, ws[-1]["end"] + 0.3)
    return s, e, ws

def mouth(t0, t1):
    """mean frame-to-frame change of the lips (talking.json face box): how much the mouth moves"""
    w = round(LAY.get("headWidth", 0.16) * 1920 * 0.55); h = round(w * 0.47)
    x = round(CX - w / 2); y = round(FY + LAY.get("headWidth", 0.16) * 1920 * 0.33)
    err = subprocess.run(["ffmpeg", "-v", "info", "-ss", f"{t0:.2f}", "-t", f"{max(0.2, t1 - t0):.2f}", "-i", "assets/talking.mp4", "-vf",
                          f"crop={w}:{h}:{x}:{y},format=gray,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    v = [float(x) for x in re.findall(r"YAVG=([\d.]+)", err)]
    return sum(v) / max(1, len(v))

def weak_tails():
    """each take's last half second of speech where the lipsync mouth winds down early (Vigen often closes the mouth
    on a take's last words): [(start, end, words)]"""
    out, starts = [], [0] + SEAMS
    for k, t0 in enumerate(starts):
        t1 = starts[k + 1] if k + 1 < len(starts) else DUR
        ws = [w for w in WORDS if t0 <= w["start"] < t1]
        if len(ws) < 4: continue
        e = ws[-1]["end"]; m = ws[len(ws) // 2]["start"]
        tail, before, mid = mouth(e - 0.5, e), mouth(e - 1.1, e - 0.5), mouth(m, m + 2)
        if tail < 0.6 * max(before, mid):
            last = [w for w in ws if w["start"] >= e - 1.4]
            out.append((last[0]["start"], e, " ".join(w["text"] for w in last)))
    return out

def scene_at(t): return next((p for p in SHOTS if p["start"] <= t < p["end"] and SCENE(p)), None)

def pieces(spans):
    """(src0, src1, mode, close) on the source clock, in order: split while the long edit shows a scene, full frame
    otherwise; `close` alternates on sentence starts in full frame (the punch-in) and at every join"""
    out = []
    for n, (s, e, ws) in enumerate(spans):
        starts = [w["start"] - 0.05 for k, w in enumerate(ws) if k and re.search(r"[.!?]$", ws[k - 1]["text"])]
        edges = sorted({s, e, *[x for p in SHOTS if SCENE(p) for x in (p["start"], p["end"]) if s < x < e], *[x for x in starts if s < x < e]})
        close = n % 2 == 1
        for k in range(len(edges) - 1):
            a, b = edges[k], edges[k + 1]
            if b - a < 0.05: continue
            if k and a in starts: close = not close
            out.append([a, b, "split" if scene_at((a + b) / 2) else "full", close])
    return steady(out)

def steady(ps):
    """no bouncing: a split shorter than 1.2 s goes full frame, and a full-frame stretch under 1.5 s between two
    splits stays split (the presenter never shoots up and back down within a second)"""
    for p in ps:
        if p[2] == "split" and p[1] - p[0] < 1.2: p[2] = "full"
    k = 0
    while k < len(ps):
        if ps[k][2] == "full":
            j = k
            while j + 1 < len(ps) and ps[j + 1][2] == "full": j += 1
            if 0 < k and j + 1 < len(ps) and ps[k - 1][2] == "split" and ps[j + 1][2] == "split" and ps[j][1] - ps[k][0] < 1.5:
                for q in ps[k:j + 1]: q[2] = "split"
            k = j + 1
        else: k += 1
    return ps

# ── the scene track ─────────────────────────────────────────────────────────────────────────────────────────────
def build_scenes():
    d = "work/shorts/scenes"
    if os.path.exists(f"{d}/scenes.mp4") and not A.force and os.path.getmtime(f"{d}/scenes.mp4") > os.path.getmtime("shots.json"):
        return f"{d}/scenes.mp4"
    os.makedirs(f"{d}/compositions", exist_ok=True)
    for link, target in (("assets", "../../../assets"), ("compositions/cards", "../../../../compositions/cards")):
        if not os.path.islink(f"{d}/{link}"): os.symlink(target, f"{d}/{link}")
    body, tr, sets = [], 1, []      # sets: every group and frame box shows only during its own stay
    def stay(el, a, b): sets.append(f'tl.set("#{el}", {{ opacity: 1 }}, {a}); tl.set("#{el}", {{ opacity: 0 }}, {b});')
    for p in SHOTS:
        if not SCENE(p): continue
        s, dur = p["start"], round(p["end"] - p["start"], 3)
        comp = p["comp"]
        if comp.startswith("ui-"):
            # the demo re-composed at the scene area's size: its camera frames each step's target for this shape
            demo = f"ui/{comp[3:]}.json"
            run("node", os.path.join(SKILLS, "ui-demo", "scripts", "ui-demo.mjs"), "compose", os.path.abspath(demo), "--size", f"{W_}x{SCN}",
                "--safe", str(SCN), "--out", os.path.abspath(f"{d}/compositions/{comp}.html"), cwd=os.path.join("..", ".."), stdout=subprocess.DEVNULL)
            body.append(f'<div id="{comp}" data-composition-id="{comp}" data-composition-src="compositions/{comp}.html" data-start="{s}" data-duration="{dur}" '
                        f'data-track-index="{tr}" data-width="{W_}" data-height="{SCN}" style="position:absolute;left:0;top:{BAND}px;width:{W_}px;height:{SCN}px"></div>')
        else:
            # a card (1920×1080), with the koi frames and effect layers the long edit put over it
            cid = re.sub(r"^cards/", "", comp)
            r = p.get("rect") or ({"x": 922, "y": 184, "w": 922, "h": 691} if p.get("layout") == "side" else {"x": 0, "y": 0, "w": 1920, "h": 1080})
            overs = [o for o in SHOTS if o.get("layout") == "over" and o["id"].startswith(p["id"] + "-v") and o.get("rect")]
            # scale on the content: the card's own box fills the area's height (cropping its sides), unless a koi
            # frame would fall outside: then the whole card fits the width
            sc = SCN / r["h"]; cx = r["x"] + r["w"] / 2
            if any((o["rect"]["x"] - cx) * sc < -W_ / 2 or (o["rect"]["x"] + o["rect"]["w"] - cx) * sc > W_ / 2 for o in overs):
                sc = W_ / r["w"]
            left, top = W_ / 2 - cx * sc, BAND + SCN / 2 - (r["y"] + r["h"] / 2) * sc
            inner = [f'<div style="position:absolute;left:{r["x"]}px;top:{r["y"]}px;width:{r["w"]}px;height:{r["h"]}px;overflow:hidden;border-radius:{(r.get("r") or 0)}px">'
                     f'<div id="sc-{cid}" data-composition-id="card-{cid}" data-composition-src="compositions/cards/{cid}.html" data-start="{s}" data-duration="{dur}" '
                     f'data-track-index="{tr}" data-width="{r["w"] if p.get("layout") == "side" else 1920}" data-height="{r["h"] if p.get("layout") == "side" else 1080}"></div></div>']
            for o in overs:
                q = o["rect"]; tr += 1; oid = "o-" + re.sub(r"[^\w-]", "", o["id"]); stay(oid, o["start"], o["end"])
                box = f'opacity:0;position:absolute;left:{q["x"]}px;top:{q["y"]}px;width:{q["w"]}px;height:{q["h"]}px;border-radius:{q.get("r", 0)}px;overflow:hidden;' + \
                      (f'box-shadow:0 0 0 {o.get("ringWidth", 5)}px {o["ring"]};' if o.get("ring") else "")
                if o.get("src"):
                    inner.append(f'<div id="{oid}" style="{box}"><video id="{oid}-m" class="clip" src="{o["src"]}" data-start="{o["start"]}" data-duration="{round(o["end"] - o["start"], 3)}" '
                                 f'data-media-start="{o.get("mediaStart", 0)}" data-track-index="{tr}" muted playsinline '
                                 f'style="width:100%;height:100%;object-fit:cover;object-position:{o.get("focus", "50% 40%")}"></video></div>')
                elif str(o.get("comp", "")).startswith("cards/"):
                    oc = o["comp"][6:]
                    inner.append(f'<div id="{oid}" style="{box}"><div data-composition-id="card-{oc}" data-composition-src="compositions/cards/{oc}.html" data-start="{o["start"]}" '
                                 f'data-duration="{round(o["end"] - o["start"], 3)}" data-track-index="{tr}" data-width="{q["w"]}" data-height="{q["h"]}"></div></div>')
            gid = "g-" + re.sub(r"[^\w-]", "", p["id"]); stay(gid, s, p["end"])
            body.append(f'<div id="{gid}" style="opacity:0;position:absolute;left:0;top:0;width:{W_}px;height:{BAND + SCN}px;overflow:hidden">'
                        f'<div style="position:absolute;left:{left:.1f}px;top:{top:.1f}px;width:1920px;height:1080px;transform:scale({sc:.4f});transform-origin:0 0">{"".join(inner)}</div></div>')
        tr += 1
    html = f"""<!doctype html>
<html><head><meta charset="UTF-8" /><meta name="viewport" content="width={W_}, height={BAND + SCN}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>* {{ margin: 0; padding: 0; box-sizing: border-box; }} html, body {{ width: {W_}px; height: {BAND + SCN}px; overflow: hidden; background: #05070f; }}</style></head>
<body><div id="root" data-composition-id="scenes" data-start="0" data-duration="{DUR}" data-width="{W_}" data-height="{BAND + SCN}" style="position:absolute;inset:0;background:{BG}">
{chr(10).join(body)}
</div><script>const tl = gsap.timeline({{ paused: true }});
{chr(10).join(sets)}
window.__timelines = window.__timelines || {{}}; window.__timelines["scenes"] = tl;</script></body></html>"""
    open(f"{d}/index.html", "w").write(html)
    run(*HF, "render", d, "-o", os.path.abspath(f"{d}/scenes.mp4"), "--fps", "30", "--workers", "auto", "--skill", "hyperframes")
    return f"{d}/scenes.mp4"

# ── one short ───────────────────────────────────────────────────────────────────────────────────────────────────
def state(mode, close):
    """the presenter's transform (origin 0 0) and clip (in the video's own px) for a mode"""
    X0, Y0, X1, Y1 = (0, 0, W_, H_) if mode == "full" else (0, LOW_Y, W_, H_)
    z = 1.18 if (close and mode == "full") else 1.0
    if mode == "full": Y0 = 0
    s = max((X1 - X0) / 1920, (Y1 - Y0) / 1080) * z
    tx = min(X0, max(X1 - 1920 * s, (X0 + X1) / 2 - CX * s))
    ty = Y0 if z == 1 else min(Y0, max(Y1 - 1080 * s, Y0 + (Y1 - Y0) * 0.30 - FY * s))
    # transform only, no clip: the scene area sits ABOVE the presenter with an opaque ground, so in a split the
    # presenter's top edge is simply hidden under it, and a move is one transform (scale and slide can't part ways;
    # a clip-path tweened in the video's own px next to a changing scale did, mid-move)
    return {"x": round(tx, 2), "y": round(ty, 2), "scale": round(s, 5)}

def picture(sid, d, ps, total):
    """the short's picture: one presenter element and the scene track, moved on the short's clock -> <d>/pic.mp4"""
    # the moves, on the short's clock
    # every move is a fromTo with both ends written out: the renderer seeks frames out of order in parallel workers,
    # and a to() would take its start from whatever state a worker happened to be in (scale and clip then part ways)
    js, t, prev = [], 0.0, None
    for a, b, mode, close in ps:
        st = state(mode, close)
        # the scene slides in from the top with its bottom edge ON the presenter's top edge: one push, same
        # duration, same ease (a fade on its own curve darkened the face before the presenter had moved)
        UP = -(BAND + SCN)
        if prev is None:
            js.append(f'tl.set("#pv", {json.dumps(st)}, 0);')
            js.append(f'tl.set("#sc", {{ y: {0 if mode == "split" else UP} }}, 0);')
        elif prev[0] != mode:
            t0 = max(0, t - 0.2)
            js.append(f'tl.fromTo("#pv", {json.dumps(prev[2])}, {{ ...{json.dumps(st)}, duration: 0.5, ease: "power2.inOut", immediateRender: false }}, {t0:.3f});')
            y0, y1 = (UP, 0) if mode == "split" else (0, UP)
            js.append(f'tl.fromTo("#sc", {{ y: {y0} }}, {{ y: {y1}, duration: 0.5, ease: "power2.inOut", immediateRender: false }}, {t0:.3f});')
        elif prev[1] != close and mode == "full":
            js.append(f'tl.set("#pv", {json.dumps(st)}, {t:.3f});')          # the punch-in: a cut, same element
        prev = (mode, close, st); t += b - a
    html = f"""<!doctype html>
<html><head><meta charset="UTF-8" /><meta name="viewport" content="width={W_}, height={H_}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>* {{ margin: 0; padding: 0; box-sizing: border-box; }} html, body {{ width: {W_}px; height: {H_}px; overflow: hidden; background: #000; }}
#pv {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; transform-origin: 0 0; z-index: 1; }}
#sc {{ position: absolute; left: 0; top: 0; width: {W_}px; height: {BAND + SCN}px; z-index: 2; }}</style></head>
<body><div id="root" data-composition-id="short" data-start="0" data-duration="{total:.3f}" data-width="{W_}" data-height="{H_}" style="position:absolute;inset:0;background:{BG}">
<video id="sc" class="clip" src="assets/scenes.mp4" data-start="0" data-duration="{total:.3f}" data-track-index="1" muted playsinline></video>
<video id="pv" class="clip" src="assets/presenter.mp4" data-start="0" data-duration="{total:.3f}" data-track-index="2" muted playsinline></video>
</div><script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines = window.__timelines || {{}}; window.__timelines["short"] = tl;
</script></body></html>"""
    open(f"{d}/index.html", "w").write(html)
    run(*HF, "render", d, "-o", os.path.abspath(f"{d}/pic.mp4"), "--fps", "30", "--workers", "auto", "--skill", "hyperframes", stdout=subprocess.DEVNULL)

def build_short(sp, scenes_mp4):
    sid = sp["id"]; d = f"work/shorts/{sid}"; os.makedirs(f"{d}/assets", exist_ok=True)
    spans = [snap(a, b) for a, b in sp["ranges"]]
    ps = pieces(spans)
    # the presenter's take and the scene track, the short's spans joined (one file each)
    for name, src, vf in (("presenter", "assets/talking.mp4", "fps=30"), ("scenes", scenes_mp4, "fps=30")):
        parts = []
        for k, (s, e, _) in enumerate(spans):
            f = f"{d}/{name}-{k}.mp4"; ff("-ss", f"{s:.3f}", "-t", f"{e - s:.3f}", "-i", src, "-an", "-vf", vf, "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", f); parts.append(f)
        open(f"{d}/{name}.txt", "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in parts))
        ff("-f", "concat", "-safe", "0", "-i", f"{d}/{name}.txt", "-c", "copy", f"{d}/assets/{name}.mp4")
    total = sum(e - s for s, e, _ in spans)
    picture(sid, d, ps, total)
    # sound: the long mix for the same spans, 15 ms fades at the joins
    auds = []
    for k, (s, e, _) in enumerate(spans):
        f = f"{d}/a{k}.wav"; ff("-ss", f"{s:.3f}", "-t", f"{e - s:.3f}", "-i", A.render, "-vn", "-af", f"afade=t=in:d=0.015,afade=t=out:st={e - s - 0.015:.3f}:d=0.015", "-ar", "48000", f); auds.append(f)
    ff(*sum([["-i", f] for f in auds], []), "-filter_complex", "".join(f"[{i}:a]" for i in range(len(auds))) + f"concat=n={len(auds)}:v=0:a=1[a]", "-map", "[a]", f"{d}/aud.wav")
    # words: the boxed hook title (3 s), then two-word captions placed by the layout, keys in the accent
    write_ass(sp, spans, ps, f"{d}/words.ass")
    os.makedirs(A.out, exist_ok=True)
    ff("-i", f"{d}/pic.mp4", "-i", f"{d}/aud.wav", "-vf", f"ass={d}/words.ass:fontsdir={FONTS}", "-map", "0:v", "-map", "1:a",
       "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", f"{A.out}/{sid}.mp4")
    print(f"{A.out}/{sid}.mp4  {total:.1f}s  {sum(1 for p in ps if p[2] == 'split')}/{len(ps)} pieces split")

def build_take_short(sp, scenes_mp4):
    """a short on a NEW take (a script written for the short, lipsynced on its own): the take is the presenter,
    `scenes` place stretches of the scene track on its clock, and the sound is the take's voice + the music bed"""
    sid = sp["id"]; d = f"work/shorts/{sid}"; os.makedirs(f"{d}/assets", exist_ok=True)
    ws = json.load(open(sp["words"]))
    s0, e0 = max(0, ws[0]["start"] - 0.12), ws[-1]["end"] + 0.35
    total = e0 - s0
    win = sorted([(max(s0, x["from"]), min(e0, x["to"]), x["long"]) for x in sp.get("scenes", [])])
    for k in range(len(win) - 1):                     # a gap under 1.5 s: the earlier scene runs on to the next
        if win[k + 1][0] - win[k][1] < 1.5: win[k] = (win[k][0], win[k + 1][0], win[k][2])
    starts = [w["start"] - 0.05 for k, w in enumerate(ws) if k and re.search(r"[.!?]$", ws[k - 1]["text"])]
    edges = sorted({s0, e0, *[x for a, b, _ in win for x in (a, b)], *[x for x in starts if s0 < x < e0]})
    ps, close = [], False
    for k in range(len(edges) - 1):
        a, b = edges[k], edges[k + 1]
        if b - a < 0.05: continue
        if k and a in starts: close = not close
        ps.append([a, b, "split" if any(x <= (a + b) / 2 < y for x, y, _ in win) else "full", close])
    ps = steady(ps)
    # the presenter: the take; the scene track: its stretches at their times, the brand ground between
    ff("-ss", f"{s0:.3f}", "-t", f"{total:.3f}", "-i", sp["take"], "-an", "-vf", "fps=30", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", f"{d}/assets/presenter.mp4")
    segs, t = [], s0
    for k, (a, b, lt) in enumerate(win + [(e0, e0, None)]):
        if a - t > 0.02:
            f = f"{d}/gap{k}.mp4"; ff("-f", "lavfi", "-i", f"color=c=0x05070f:s={W_}x{BAND + SCN}:r=30:d={a - t:.3f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", f); segs.append(f)
        if lt is not None and b - a > 0.02:
            f = f"{d}/sc{k}.mp4"; ff("-ss", f"{lt:.3f}", "-t", f"{b - a:.3f}", "-i", scenes_mp4, "-an", "-vf", "fps=30", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", f); segs.append(f)
        t = max(t, b)
    open(f"{d}/scenes.txt", "w").write("".join(f"file '{os.path.basename(x)}'\n" for x in segs))
    ff("-f", "concat", "-safe", "0", "-i", f"{d}/scenes.txt", "-c", "copy", f"{d}/assets/scenes.mp4")
    picture(sid, d, ps, total)
    # sound: the take's voice at -16 LUFS, the bed ~14 dB under it, a soft whoosh on every scene move
    bed = sp.get("music") or next(iter(glob.glob("assets/music/*.wav") + glob.glob("assets/music/*.m4a")), None)
    whoosh = sorted(glob.glob("assets/sfx/pool/slide/*.mp3"))
    ins, fl, k = ["-ss", f"{s0:.3f}", "-t", f"{total:.3f}", "-i", sp["take"]], ["[0:a]loudnorm=I=-16:TP=-1.5,aresample=48000[v]"], 1
    mix = ["[v]"]
    if bed:
        ins += ["-stream_loop", "-1", "-t", f"{total:.3f}", "-i", bed]
        fl.append(f"[{k}:a]loudnorm=I=-30,afade=t=in:d=0.4,afade=t=out:st={total - 1.2:.3f}:d=1.2,aresample=48000[m]"); mix.append("[m]"); k += 1
    moves = [a - s0 for i, (a, b, m, _) in enumerate(ps) if i and m != ps[i - 1][2]]
    for j, tm in enumerate(moves[:12]):
        if not whoosh: break
        ins += ["-i", whoosh[j % len(whoosh)]]
        fl.append(f"[{k}:a]volume=0.16,adelay={max(0, int((tm - 0.15) * 1000))}:all=1,aresample=48000[w{j}]"); mix.append(f"[w{j}]"); k += 1
    fl.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first[a]")
    ff(*ins, "-filter_complex", ";".join(fl), "-map", "[a]", "-t", f"{total:.3f}", f"{d}/aud.wav")
    write_ass(sp, [(s0, e0, ws)], ps, f"{d}/words.ass")
    os.makedirs(A.out, exist_ok=True)
    ff("-i", f"{d}/pic.mp4", "-i", f"{d}/aud.wav", "-vf", f"ass={d}/words.ass:fontsdir={FONTS}", "-map", "0:v", "-map", "1:a",
       "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", f"{A.out}/{sid}.mp4")
    print(f"{A.out}/{sid}.mp4  {total:.1f}s  {sum(1 for p in ps if p[2] == 'split')}/{len(ps)} pieces split (new take)")

def write_ass(sp, spans, ps, path):
    """the words, always UNDER THE CHIN and never on the face: the hook title (3 s) and two-word captions, each placed
    from the presenter's own transform in that piece (wide, punched-in, or the bottom box of a split), sliding up
    with a blur and a fade, no punctuation, keys in the accent"""
    words, t = [], 0.0
    for s, e, ws in spans:
        words += [{**w, "start": w["start"] - s + t, "end": w["end"] - s + t} for w in ws]; t += e - s
    bounds, acc = [], 0.0
    for a, b, m, c in ps: bounds.append((acc, acc + b - a, m, c)); acc += b - a
    def chin(x):
        m, c = next(((m, c) for a, b, m, c in bounds if a <= x < b), ("full", False))
        st = state(m, c)
        return st["y"] + LAY.get("neckY", 0.42) * 1080 * st["scale"]
    r, g, b_ = int(ACCENT[1:3], 16), int(ACCENT[3:5], 16), int(ACCENT[5:7], 16); ACC = f"&H{b_:02X}{g:02X}{r:02X}&"
    clean = lambda x: re.sub(r"[^\w'’$%-]", "", x)
    norm = lambda x: clean(x).lower(); keys = {k.lower() for k in sp.get("keys", [])}
    ts = lambda x: f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
    IN = lambda y: f"\\move(540,{y + 34:.0f},540,{y:.0f},0,180)\\blur7\\t(0,180,\\blur0)\\fad(170,60)"
    t1, t2 = sp["title"][0], (sp["title"][1] if len(sp["title"]) > 1 else "")
    ty = min(1560, chin(0.5) + 46)
    ev = [f"Dialogue: 2,{ts(0)},{ts(3.2)},Title,,0,0,0,,{{\\an8{IN(ty)}}}{t1}\\N{{\\c{ACC}}}{t2}"]
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 2 or re.search(r"[.,!?;:]$", w["text"]): chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    for k, c in enumerate(chunks):
        a = max(3.25 if c[0]["start"] < 3.2 else 0, c[0]["start"] - 0.12)
        b = (chunks[k + 1][0]["start"] - 0.12) if k + 1 < len(chunks) else c[-1]["end"] + 0.3
        if b - a < 0.1: continue
        y = min(1600, chin(c[0]["start"]) + 78)
        txt = " ".join((f"{{\\c{ACC}}}{clean(w['text'])}{{\\c&HFFFFFF&}}" if norm(w["text"]) in keys else clean(w["text"])) for w in c)
        ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\an5{IN(y)}}}{txt}")
    open(path, "w").write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W_}
PlayResY: {H_}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{CAPFONT},86,&H00FFFFFF,&H00FFFFFF,&H00141414,&H90000000,0,0,0,0,100,100,0,0,1,3.5,4,5,40,40,0,1
Style: Title,{CAPFONT},82,&H00FFFFFF,&H00FFFFFF,&H00141414,&H90000000,0,0,0,0,100,100,0,0,1,4,5,8,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")

# ── commands ────────────────────────────────────────────────────────────────────────────────────────────────────
if A.cmd == "scenes":
    print(build_scenes())
elif A.cmd == "check":
    SH = json.load(open(A.spec)); weak = weak_tails()
    print("weak lipsync tails (a take's last words, mouth winding down early):")
    for a, b, txt in weak: print(f"  {a:7.2f}-{b:7.2f}  {txt}")
    for sp in SH:
        spans = [snap(a, b) for a, b in sp["ranges"]]; ps = pieces(spans)
        tot = sum(e - s for s, e, _ in spans)
        bad = [(a, b, txt) for a, b, txt in weak for s, e, _ in spans if s < b and a < e and any(x0 < b and a < x1 and m == "full" for x0, x1, m, _ in ps)]
        first = spans[0][2][0]["text"]; last = spans[-1][2][-1]["text"]
        print(f"{sp['id']:14} {tot:5.1f}s  starts '{first}…' ends '…{last}'  {sum(1 for p in ps if p[2] == 'split')}/{len(ps)} split"
              + ("".join(f"\n   ! full-frame on a weak tail {a:.2f}-{b:.2f}: '{t}' (trim it or cover it)" for a, b, t in bad)))
else:
    SH = json.load(open(A.spec)); sc = build_scenes()
    if not A.render: sys.exit("build needs --render <the long edit's final render> (its mix is the shorts' sound)")
    for sp in SH:
        if not A.only or sp["id"] == A.only: (build_take_short if sp.get("take") else build_short)(sp, sc)
