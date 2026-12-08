# Whisper drifts up to ~0.4 s either way (two passes over the same audio disagreed by 0.5 s here). Snap each take's
# words onto its real speech runs: silences (silencedetect) split the take's audio into runs; the words are assigned
# to runs in order by DP (a run should end on punctuation, its edges near whisper's), then each run's word times are
# stretched linearly onto the run's real start and end. Writes takes-*/part-NN.snapped.json and work/global.json
# (the takes end to end on their VIDEO lengths, as the joined plate has them).
import json, re, subprocess

def silences(f, db=-40, d=0.12):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", f"silencedetect=n={db}dB:d={d}", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]; en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return list(zip(st, en + [None] * (len(st) - len(en))))

def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)

def snap(words, mp3):
    D = dur(mp3)
    sil = [(a, b if b is not None else D) for a, b in silences(mp3)]
    runs, t = [], 0.0
    for a, b in sil:
        if a - t > 0.08: runs.append((t, a))
        t = b
    if D - t > 0.08: runs.append((t, D))
    W, R = len(words), len(runs)
    punct = [bool(re.search(r"[.,!?;:]$", w["text"])) for w in words]
    INF = 1e18
    # cost[i][r]: best for words[:i] filling runs[:r] exactly; a run takes words[j:i]
    cost = [[INF] * (R + 1) for _ in range(W + 1)]; back = [[None] * (R + 1) for _ in range(W + 1)]
    cost[0][0] = 0
    for r in range(1, R + 1):
        rs, re_ = runs[r - 1]
        for i in range(1, W + 1):
            best, arg = INF, None
            for j in range(max(0, i - 60), i):
                if cost[j][r - 1] >= INF: continue
                c = cost[j][r - 1] + abs(words[j]["start"] - rs) + abs(words[i - 1]["end"] - re_)
                if i < W and not punct[i - 1]: c += 0.6          # runs end where the voice pauses: after punctuation
                n = i - j; rate = n / max(0.05, re_ - rs)
                if rate > 6.5: c += (rate - 6.5)                  # ~2.5–4 words/s; no run crams far more
                if c < best: best, arg = c, j
            cost[i][r], back[i][r] = best, arg
    if cost[W][R] >= INF: return words, runs, False
    groups, i, r = [], W, R
    while r > 0:
        j = back[i][r]; groups.append((j, i, runs[r - 1])); i, r = j, r - 1
    out = [dict(w) for w in words]
    for j, i, (rs, re_) in reversed(groups):
        a, b = words[j]["start"], words[i - 1]["end"]
        k = (re_ - rs) / max(0.05, b - a)
        for m in range(j, i):
            out[m]["start"] = round(rs + (words[m]["start"] - a) * k, 3)
            out[m]["end"] = round(rs + (words[m]["end"] - a) * k, 3)
    return out, runs, True

if __name__ == "__main__":
    import sys
    import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from takes import takes
    TAKES = takes()
    only = sys.argv[1:] and [tuple([sys.argv[1], int(sys.argv[2])])]
    off, allw, seams = 0.0, [], []
    for k, (d, i) in enumerate(only or TAKES):
        mp3 = f"{d}/part-{i:02d}.mp3"
        w = json.load(open(f"{d}/part-{i:02d}.transcript.json"))
        s, runs, ok = snap(w, mp3)
        moved = [abs(a["start"] - b["start"]) for a, b in zip(w, s)]
        print(f"{d} {i:2}: {len(runs)} runs, {'snapped' if ok else 'NO FIT (kept)'}; moved median {sorted(moved)[len(moved)//2]:.2f}s max {max(moved):.2f}s")
        json.dump(s, open(f"{d}/part-{i:02d}.snapped.json", "w"))
        if only: break
        for x in s: allw.append({**x, "start": round(x["start"] + off, 3), "end": round(x["end"] + off, 3), "take": k + 1})
        import os
        off += dur(f"{d}/part-{i:02d}.mp4") if os.path.exists(f"{d}/part-{i:02d}.mp4") else dur(mp3)
        if k < len(TAKES) - 1: seams.append(round(off, 3))
    if not only:
        json.dump({"words": allw, "seams": seams, "duration": round(off, 3)}, open("work/global.json", "w"))
        print("global:", round(off, 2), "s; seams", seams)
