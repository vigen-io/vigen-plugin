#!/usr/bin/env node
// TTS stays in ~10 s parts (parts/raw/part-NN.mp3: the voice's own pace), but each lipsync job gets a longer
// stretch so the pose flows inside it: whole script sections (--- blocks) joined up to MAX seconds, parts
// stitched with a GAP pause (the voice's own sentence pause), LEAD/TAIL silence at each end.
// Writes takes/part-GG.mp3 + takes/script.txt (one --- block per take, so `parts.mjs run --max 100000` makes
// one job per take from that audio) + takes/groups.json (which parts, where each starts inside its take).
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
// the split, copied from vigen/scripts/parts.mjs (planParts) so the part numbers match
/** A written script as it is spoken: drop markdown, headings, [notes]. */
function speakable(text) {
  return text.replace(/\r/g, "").split("\n").filter((l) => !/^\s*#/.test(l)).join("\n")
    .replace(/\[[^\]]*\]/g, "").replace(/[*_`>]/g, "").replace(/[ \t]+/g, " ").replace(/\n{3,}/g, "\n\n").trim();
}

function planParts(raw, maxChars) {
  const blocks = raw.split(/\n\s*(?:-{3,}|={3,})\s*\n/).map(speakable).filter(Boolean);
  const total = blocks.join(" ").length;
  const reason = blocks.length > 1 ? `script has ${blocks.length} explicit sections (---)`
    : total <= maxChars ? `${total} chars ≈ ${0} s fits one part (limit ${maxChars})`
    : `${total} chars ≈ ${0} s > ${maxChars}; packed by sentence`;
  const parts = [];
  for (const block of blocks) {
    if (block.length <= maxChars) { parts.push(block); continue; }
    const paras = block.split(/\n\s*\n/);
    let cur = "";
    for (let pi = 0; pi < paras.length; pi++) {
      const sentences = paras[pi].replace(/\n/g, " ").match(/[^.!?…]+[.!?…]+["”’)]*|[^.!?…]+$/g) || [paras[pi]];
      for (const s of sentences.map((x) => x.trim()).filter(Boolean)) {
        if (cur && (cur + " " + s).length > maxChars) (parts.push(cur.trim()), (cur = ""));
        cur += (cur ? " " : "") + s;
      }
      if (cur.length >= 0.4 * maxChars && pi < paras.length - 1) (parts.push(cur.trim()), (cur = ""));
      else if (cur) cur += "\n\n";
    }
    if (cur.trim()) {
      // a sliver at a block's end (one short sentence, ~1–2 s) rides with the part before it when they fit
      const prev = parts.length ? parts[parts.length - 1] : null, tail = cur.trim();
      if (prev && tail.length < 0.35 * maxChars && prev.length + tail.length + 1 <= 1.3 * maxChars && block.includes(prev)) parts[parts.length - 1] = `${prev} ${tail}`;
      else parts.push(tail);
    }
  }
  return { reason, parts: parts.map((text, i) => ({ index: i + 1, text, chars: text.length, estSeconds: 0 })) };
}


// node group-takes.mjs [maxSeconds=60] [outDir=takes] [fromBlock=0]: only blocks whose voice is all there; while
// TTS is still running the last group is held back (it may still grow) and `nextBlock` says where to resume
const MAX = Number(process.argv[2] || 60), OUT = process.argv[3] || "takes", FROM = Number(process.argv[4] || 0);
const GAP = 0.3, LEAD = 0.4, TAIL = 0.4, PART_MAX = 220;
const dir = process.cwd(); // run from the project folder
const raw = fs.readFileSync(path.join(dir, "script.txt"), "utf8");
const blocks = raw.split(/\n\s*(?:-{3,}|={3,})\s*\n/).filter((b) => b.trim());
const dur = (f) => Number(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).toString());

// parts per block, numbered as parts.mjs numbered them
let n = 0;
const rawOf = (i) => path.join(dir, "parts", "raw", `part-${String(i).padStart(2, "0")}.mp3`);
const allB = blocks.map((text, bi) => ({ bi, text: text.trim(), parts: planParts(text, PART_MAX).parts.map(() => ++n) }));
const all = JSON.parse(fs.readFileSync(path.join(dir, "parts", "parts.json"), "utf8")).parts.length;
if (n !== all) throw new Error(`blocks give ${n} parts, parts.json has ${all}`);
const B = [];
for (const b of allB.slice(FROM)) {
  if (!b.parts.every((i) => fs.existsSync(rawOf(i)))) break;
  const secs = b.parts.map((i) => dur(rawOf(i)));
  B.push({ ...b, secs, len: secs.reduce((a, x) => a + x, 0) + GAP * (b.parts.length - 1) });
}
const complete = FROM + B.length === allB.length;

// greedy: whole blocks while the take stays within MAX
const groups = [];
for (const b of B) {
  const g = groups.at(-1);
  if (g && g.len + GAP + b.len <= MAX) (g.blocks.push(b), (g.len += GAP + b.len));
  else groups.push({ blocks: [b], len: b.len });
}

if (!complete && groups.length) groups.pop();
const nextBlock = groups.length ? groups.at(-1).blocks.at(-1).bi + 1 : FROM;
const out = path.join(dir, OUT);
fs.mkdirSync(out, { recursive: true });
const meta = [];
for (const [gi, g] of groups.entries()) {
  const id = String(gi + 1).padStart(2, "0");
  const parts = g.blocks.flatMap((b) => b.parts.map((p, k) => ({ p, s: b.secs[k] })));
  // ffmpeg: lead silence, then each part followed by a GAP (TAIL after the last)
  const ins = parts.flatMap(({ p }) => ["-i", path.join(dir, "parts", "raw", `part-${String(p).padStart(2, "0")}.mp3`)]);
  const chain = parts.map((_, k) => `[${k}:a]aresample=48000,aformat=channel_layouts=mono,apad=pad_dur=${k === parts.length - 1 ? TAIL : GAP}[a${k}]`).join(";");
  const filt = `anullsrc=r=48000:cl=mono,atrim=0:${LEAD}[lead];${chain};[lead]${parts.map((_, k) => `[a${k}]`).join("")}concat=n=${parts.length + 1}:v=0:a=1[o]`;
  execFileSync("ffmpeg", ["-v", "error", "-y", ...ins, "-filter_complex", filt, "-map", "[o]", "-c:a", "libmp3lame", "-b:a", "256k", path.join(out, `part-${id}.mp3`)]);
  let t = LEAD;
  meta.push({ take: gi + 1, blocks: g.blocks.map((b) => b.bi), seconds: +dur(path.join(out, `part-${id}.mp3`)).toFixed(3),
    parts: parts.map(({ p, s }) => { const r = { part: p, at: +t.toFixed(3) }; t += s + GAP; return r; }) });
}
fs.writeFileSync(path.join(out, "script.txt"), groups.map((g) => g.blocks.map((b) => b.text).join("\n\n")).join("\n\n---\n\n") + "\n");
fs.writeFileSync(path.join(out, "groups.json"), JSON.stringify(meta, null, 1) + "\n");
console.log(JSON.stringify({ complete, nextBlock, takes: meta.length, seconds: meta.map((m) => m.seconds), total: +meta.reduce((a, m) => a + m.seconds, 0).toFixed(1) }));
