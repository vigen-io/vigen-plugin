# The takes of a project, in order: every takes-*/ folder (sorted), every part-NN.mp3 in it (a take = one lipsync
# job of ~60 s, made from ~10 s TTS parts by group-takes.mjs). Run the tools from the project folder.
import glob, os, re
def takes():
    out = []
    for d in sorted(x for x in glob.glob("takes-*") if os.path.isdir(x)):
        for f in sorted(glob.glob(f"{d}/part-*.mp3")):
            m = re.search(r"part-(\d+)\.mp3$", f)
            if m: out.append((d, int(m.group(1))))
    return out
