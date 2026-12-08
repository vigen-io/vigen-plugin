# The koi's own 9:16 short from a stretch of its takes (what the video shows as "the result", and the clips in
# rows, grids and pop-ups):
#   python3 make_reel.py --start <s> --end <s> [--keys word,word] [--out assets/media/reel]     (from the project)
# Times on the video clock (work/global.json, the takes end to end). Writes <out>-raw.mp4 (plain 9:16 crop around
# the face), <out>-final.mp4 (punch-ins on sentence starts and on every seam inside, bold two-word captions with
# keywords in the template's accent), stills <out>-raw.jpg, <out>-final.jpg, <out>-t1..5.jpg.
import argparse, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from takes import takes

ap = argparse.ArgumentParser(); ap.add_argument("--start", type=float, required=True); ap.add_argument("--end", type=float, required=True)
ap.add_argument("--keys", default=""); ap.add_argument("--inserts", default="")  # "start:end:image;…" (video clock): full-screen animations cut in
ap.add_argument("--out", default="assets/media/reel"); ap.add_argument("--accent", default="#FCA458")
A = ap.parse_args()
G = json.load(open("work/global.json")); W = G["words"]; SEAMS = G["seams"]; T = takes()
starts = [0.0] + SEAMS
S0, S1 = A.start, A.end; dur = S1 - S0
lay = json.load(open("talking.json")).get("layout", {}) if os.path.exists("talking.json") else {}
cx = lay.get("headCenterX", 0.5); cw = round(1080 * 1080 / 1920 / 2) * 2   # a 9:16 window of the 16:9 frame
x0 = max(0, min(1920 - cw, round(cx * 1920 - cw / 2)))
CROP = f"crop={cw}:1080:{x0}:0,scale=1080:1920:flags=lanczos,setsar=1"
os.makedirs(os.path.dirname(A.out) or ".", exist_ok=True); os.makedirs("work/reel", exist_ok=True)

# 1. the stretch, take by take, joined: raw
ins, chains = [], []
for k, (d, i) in enumerate(T):
    t0 = starts[k]; t1 = starts[k + 1] if k + 1 < len(starts) else G["duration"]
    a, b = max(S0, t0), min(S1, t1)
    if b - a < 0.02: continue
    ins += ["-ss", f"{a - t0:.3f}", "-t", f"{b - a:.3f}", "-i", f"{d}/part-{i:02d}.mp4"]
    chains.append(f"[{len(chains)}:v]{CROP},fps=30[s{len(chains)}]")
graph = ";".join(chains) + ";" + "".join(f"[s{k}]" for k in range(len(chains))) + f"concat=n={len(chains)}:v=1:a=0[v]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", graph, "-map", "[v]", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-g", "30", f"{A.out}-raw.mp4"], check=True)

# 2. punch-ins: alternate wide / close on sentence starts, and always on a seam (it hides the pose reset)
words = [w for w in W if S0 - 0.05 <= w["start"] < S1]
cuts = sorted(set([round(w["start"] - S0, 2) for k, w in enumerate(words) if k and re.search(r"[.!?]$", words[k - 1]["text"])]
                  + [round(sm - S0, 2) for sm in SEAMS if S0 < sm < S1]))
cuts = [c for c in cuts if 0.3 < c < dur - 0.5]
segs, prev, close = [], 0.0, False
for c in cuts + [dur]: segs.append((prev, c, close)); prev = c; close = not close
parts = [f"[0:v]trim=start={a:.3f}:end={b:.3f},setpts=PTS-STARTPTS,{'scale=1274:2266:flags=lanczos,crop=1080:1920:97:180,setsar=1' if z else 'setsar=1'}[s{k}]" for k, (a, b, z) in enumerate(segs)]
VF = ";".join(parts) + ";" + "".join(f"[s{k}]" for k in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0,eq=contrast=1.06:saturation=1.08[cut]"

# 2b. inserts: the short's full-screen animations (an image per line, a slow push-in, quick fades); captions pause
INS = []
for spec in [x for x in A.inserts.split(";") if x.strip()]:
    a, b, img = spec.split(":", 2); a, b = float(a) - S0, float(b) - S0
    if b - a > 0.3: INS.append((max(0, a), min(dur, b), img))
ins_args, ins_graph = [], ""
for k, (a, b, img) in enumerate(INS, 1):
    n = int(round((b - a) * 30))
    ins_args += ["-loop", "1", "-t", f"{b - a:.3f}", "-i", img]
    ins_graph += (f";[{k}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,zoompan=z='1+0.05*on/{max(1, n)}':d=1:s=1080x1920:fps=30,"
                  f"format=rgba,fade=in:st=0:d=0.15:alpha=1,fade=out:st={max(0, b - a - 0.15):.3f}:d=0.15:alpha=1,setpts=PTS+{a:.3f}/TB[i{k}]")
over = "[cut]"
for k in range(1, len(INS) + 1):
    ins_graph += f";{over}[i{k}]overlay=eof_action=pass:enable='between(t,{INS[k - 1][0]:.3f},{INS[k - 1][1]:.3f})'[o{k}]"; over = f"[o{k}]"

# 3. captions: pairs of words that never cross a sentence or clause break, keywords in the accent
norm = lambda t: t.lower().strip(".,:;!?\"'")
KEY = {k.strip().lower() for k in A.keys.split(",") if k.strip()}
r, g, b = int(A.accent[1:3], 16), int(A.accent[3:5], 16), int(A.accent[5:7], 16); ACC = f"&H{b:02X}{g:02X}{r:02X}&"
chunks, cur = [], []
for w in words:
    cur.append(w)
    if len(cur) == 2 or re.search(r"[.,!?;:]$", w["text"]): chunks.append(cur); cur = []
if cur: chunks.append(cur)
ts = lambda x: f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
ev = []
for k, grp in enumerate(chunks):
    if any(a0 - 0.05 <= grp[0]["start"] - S0 < b0 for a0, b0, _ in INS): continue   # the animation shows the line
    a = grp[0]["start"] - S0 - 0.08; b2 = (chunks[k + 1][0]["start"] - S0 - 0.06) if k + 1 < len(chunks) else grp[-1]["end"] - S0 + 0.3
    txt = " ".join((f"{{\\c{ACC}}}" + norm(w["text"]).upper() + "{\\c&HFFFFFF&}") if norm(w["text"]) in KEY else norm(w["text"]).upper() for w in grp)
    ev.append(f"Dialogue: 0,{ts(max(0, a))},{ts(b2)},Cap,,0,0,0,,{{\\fad(60,40)}}{txt}")
open("work/reel/caps.ass", "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,0,6,2,60,60,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")
fonts = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{A.out}-raw.mp4", *ins_args, "-filter_complex", f"{VF}{ins_graph};{over}ass=work/reel/caps.ass:fontsdir={fonts}[v]", "-map", "[v]",
                "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-g", "30", f"{A.out}-final.mp4"], check=True)

# 4. stills (thumbnails under the live clips, and for pages that can't hold video)
def still(src, t, out): subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1", "-q:v", "3", out], check=True)
still(f"{A.out}-raw.mp4", min(2.0, dur / 2), f"{A.out}-raw.jpg")
still(f"{A.out}-final.mp4", dur * 0.2, f"{A.out}-final.jpg")
for k, x in enumerate([0.12, 0.3, 0.5, 0.68, 0.86]): still(f"{A.out}-final.mp4", dur * x, f"{A.out}-t{k + 1}.jpg")
print(f"reel {dur:.2f}s from {S0:.2f}: {len(chains)} take piece(s), {len(cuts)} punch cuts, {len(INS)} animation(s), {len(ev)} caption chunks")
