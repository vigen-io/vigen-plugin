# Per take: the script's own words on whisper's times -> part-NN.transcript.json; phrases -> part-NN.phrases.txt
import json, re, difflib, glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from takes import takes
norm = lambda t: re.sub(r"[^a-z0-9']", "", t.lower())
for d in sorted({d for d, _ in takes()}):
    blocks = [b.strip() for b in re.split(r"\n\s*-{3,}\s*\n", open(f"{d}/script.txt").read()) if b.strip()]
    for i, block in enumerate(blocks, 1):
        W = json.load(open(f"{d}/part-{i:02d}.words.json"))
        S = block.split()
        sm = difflib.SequenceMatcher(a=[norm(x) for x in S], b=[norm(w["text"]) for w in W], autojunk=False)
        t = [None] * len(S)
        for a, b, n in sm.get_matching_blocks():
            for k in range(n): t[a + k] = (W[b + k]["start"], W[b + k]["end"])
        # unmatched script words: spread between their matched neighbours
        k = 0
        while k < len(S):
            if t[k] is None:
                j = k
                while j < len(S) and t[j] is None: j += 1
                lo = t[k - 1][1] if k else 0.4
                hi = t[j][0] if j < len(S) else lo + 0.3 * (j - k)
                step = (hi - lo) / (j - k)
                for m in range(k, j): t[m] = (round(lo + step * (m - k), 2), round(lo + step * (m - k + 1), 2))
                k = j
            else: k += 1
        words = [{"text": s, "start": a, "end": max(b, a + 0.05)} for s, (a, b) in zip(S, t)]
        for x, y in zip(words, words[1:]):  # in order, not overlapping
            if y["start"] < x["start"]: y["start"] = x["start"]
            if x["end"] > y["start"]: x["end"] = y["start"]
        json.dump(words, open(f"{d}/part-{i:02d}.transcript.json", "w"))
        # phrases: break at punctuation or a pause
        out, cur = [], []
        for w, nx in zip(words, words[1:] + [None]):
            cur.append(w)
            if re.search(r"[.,!?:;]$", w["text"]) or nx is None or nx["start"] - w["end"] > 0.25:
                out.append(f'{cur[0]["start"]:6.2f}-{cur[-1]["end"]:6.2f}  {" ".join(x["text"] for x in cur)}'); cur = []
        open(f"{d}/part-{i:02d}.phrases.txt", "w").write("\n".join(out) + "\n")
        miss = sum(1 for a in sm.get_opcodes() if a[0] != "equal")
        print(d, i, len(S), "words", round(words[-1]["end"], 2), "s", "diff-ops", miss)
