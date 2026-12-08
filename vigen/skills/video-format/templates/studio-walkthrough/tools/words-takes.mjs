#!/usr/bin/env node
// Whisper word timings for every take audio: takes-*/part-NN.mp3 -> part-NN.words.json ({ text, start, end }).
import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import { execFileSync } from "node:child_process";
const dir = process.cwd(); // run from the project folder
for (const d of fs.readdirSync(dir).filter((x) => /^takes-/.test(x)).sort()) for (const f of fs.readdirSync(path.join(dir, d)).filter((x) => /^part-\d+\.mp3$/.test(x)).sort()) {
  const out = path.join(dir, d, f.replace(".mp3", ".words.json"));
  if (fs.existsSync(out)) continue;
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "tx-"));
  const so = execFileSync("npx", ["--yes", "hyperframes@0.9.4", "transcribe", path.join(dir, d, f), "-d", tmp, "--json", "--language", "en", "--model", "medium"], { stdio: ["ignore", "pipe", "ignore"] }).toString();
  let words = null;
  try { const j = JSON.parse(so.trim().split("\n").filter((l) => l.startsWith("{")).pop()); if (Array.isArray(j.words)) words = j.words;
    else for (const k of ["transcriptPath", "outputPath", "path"]) if (j[k] && fs.existsSync(j[k])) { const t = JSON.parse(fs.readFileSync(j[k], "utf8")); words = Array.isArray(t) ? t : t.words; } } catch {}
  for (const c of [path.join(tmp, "transcript.json"), path.join(tmp, "assets", "transcript.json")]) if (!words && fs.existsSync(c)) { const t = JSON.parse(fs.readFileSync(c, "utf8")); words = Array.isArray(t) ? t : t.words; }
  words = (words || []).map((w) => ({ text: String(w.text ?? w.word ?? "").trim(), start: +(+w.start).toFixed(2), end: +(+w.end).toFixed(2) })).filter((w) => w.text);
  fs.writeFileSync(out, JSON.stringify(words) + "\n");
  console.log(`${d}/${f}: ${words.length} words`);
}
