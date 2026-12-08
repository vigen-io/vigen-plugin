# A preview project for a run of takes (python3 preview.py <name> <first take> <last take>, 1-based over the 17):
# shifts the global timeline so the take run starts at 0, runs the same build there, keeps what falls inside,
# and preps the takes with talking-head (--no-matte). Then run viz / ui-demo compose / shots / captions in it.
import glob, json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from takes import takes
name, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
SRC = os.getcwd(); DST = os.path.join(os.path.dirname(SRC), name)   # run from the project folder
TAKES = takes()
G = json.load(open(os.path.join(SRC, "work/global.json")))
starts = [0.0] + G["seams"]; off = starts[a - 1]; end = starts[b] if b < len(starts) else G["duration"]
shutil.rmtree(DST, ignore_errors=True); os.makedirs(os.path.join(DST, "work"))
for f in glob.glob(os.path.join(SRC, "*.py")): shutil.copy(f, DST)
shutil.copytree(os.path.join(SRC, "ui"), os.path.join(DST, "ui"), ignore=shutil.ignore_patterns("*.json"))
shutil.copytree(os.path.join(SRC, "assets"), os.path.join(DST, "assets"))
sh = lambda t: round(t - off, 3)
json.dump({"words": [{**w, "start": sh(w["start"]), "end": sh(w["end"])} for w in G["words"]], "seams": [sh(s) for s in G["seams"]], "duration": sh(G["duration"])},
          open(os.path.join(DST, "work/global.json"), "w"))
subprocess.run([sys.executable, "build.py"], cwd=DST, check=True)
D = end - off
s = json.load(open(os.path.join(DST, "shots.json")))
s["panels"] = [p for p in s["panels"] if p["end"] > 0.05 and p["start"] < D - 0.05]
for p in s["panels"]: p["start"] = max(0, p["start"]); p["end"] = min(D, p["end"])
s["camera"] = [{"t": 0, "to": "wide"}] + [c for c in s["camera"] if 0 < c["t"] < D]
json.dump(s, open(os.path.join(DST, "shots.json"), "w"), indent=1)
ids = {p["id"] for p in s["panels"]}
c = json.load(open(os.path.join(DST, "cards.json"))); c["cards"] = [x for x in c["cards"] if x["id"] in ids]; json.dump(c, open(os.path.join(DST, "cards.json"), "w"), indent=1)
cp = json.load(open(os.path.join(DST, "captions.json"))); cp["groups"] = [g for g in cp["groups"] if 0 <= g["start"] < D]; json.dump(cp, open(os.path.join(DST, "captions.json"), "w"), indent=1)
for p in s["panels"]:
    if p["comp"].startswith("ui-"):
        j = json.load(open(os.path.join(DST, "ui", p["comp"][3:] + ".json"))); j["start"], j["end"] = p["start"], p["end"]
        json.dump(j, open(os.path.join(DST, "ui", p["comp"][3:] + ".json"), "w"), indent=1)
for f in os.listdir(os.path.join(DST, "ui")):
    if f.endswith(".json") and not any(p["comp"] == "ui-" + f[:-5] for p in s["panels"]): os.remove(os.path.join(DST, "ui", f))
script = "\n\n---\n\n".join(open(os.path.join(SRC, d, "script.txt")).read().split("\n\n---\n\n")[i - 1].strip() for d, i in TAKES[a - 1:b])
open(os.path.join(DST, "script.txt"), "w").write(script + "\n")
json.dump({"format": "formats/studio-walkthrough/format.json"}, open(os.path.join(DST, "meta.json"), "w"))
shutil.copy(os.path.join(SRC, "sound.json"), DST)
vids = sum((["--video", f"videos/{os.path.basename(SRC)}/{d}/part-{i:02d}.mp4"] for d, i in TAKES[a - 1:b]), [])
subprocess.run(["node", ".claude/skills/talking-head/scripts/prep.mjs", f"videos/{name}", *vids, "--script", f"videos/{name}/script.txt", "--lang", "en", "--no-matte"],
               cwd=os.path.dirname(os.path.dirname(SRC)), check=True)
print(f"{name}: takes {a}-{b}, {off:.2f}-{end:.2f}s ({D:.1f}s), {len(s['panels'])} panels, {len(c['cards'])} cards, {len(cp['groups'])} captions")
