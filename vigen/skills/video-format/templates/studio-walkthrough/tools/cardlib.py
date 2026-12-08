# Card generators for this edit (studio-walkthrough template): each returns a viz-cards `html` fragment
# (<style> + markup + <script> using S, E, CARD and a `tl` on the video clock). Data goes in as JSON.
import json

BG = ("linear-gradient(180deg, #000208 0%, rgba(0,2,8,0) 32%), "
      "repeating-linear-gradient(90deg, rgba(255,214,180,0) 0 52px, rgba(255,214,180,0.11) 52px 54px), "
      "linear-gradient(180deg, #000208 0%, #01030a 40%, #0a0a0d 65%, #26190f 79%, #4c2714 88%, #7e3d18 100%)")
ACC = "#FCA458"
FONT = '@font-face { font-family: "Inter"; font-weight: 100 900; src: url("assets/fonts/Inter.ttf"); }\n@font-face { font-family: "Newsreader"; font-weight: 200 800; src: url("assets/fonts/Newsreader.ttf"); }'
GLASS = ("background: linear-gradient(135deg, rgba(14,14,18,0.94), rgba(46,46,52,0.86)); "
         "box-shadow: inset 0 0 0 2px rgba(255,255,255,0.15), 0 18px 40px rgba(0,0,0,0.45);")
J = lambda x: json.dumps(x, ensure_ascii=False)

# shared script helpers, injected in every card
HELP = """
  // every time is clamped to the card's start: a tween placed before it would shift the whole card's timeline
  const tlc = { fromTo: (a, b, c, t) => tl.fromTo(a, b, c, Math.max(S, t)), to: (a, b, t) => tl.to(a, b, Math.max(S, t)), set: (a, b, t) => tl.set(a, b, Math.max(S, t)) };
  const q = (s) => CARD + " " + s;
  const $ = (s) => document.querySelector(q(s));
  const blurIn = (s, at, d = 0.32, y = 12) => tlc.fromTo(q(s), { opacity: 0, y, filter: "blur(10px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: d, ease: "power2.out", immediateRender: false }, at);
  const popIn = (s, at) => tlc.fromTo(q(s), { opacity: 0, scale: 0.7, filter: "blur(8px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.4, ease: "back.out(1.5)", immediateRender: false }, at);
  const out = (s, at, d = 0.28) => tlc.fromTo(q(s), { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(10px)", duration: d, ease: "power2.in", immediateRender: false }, at);
  const words = (list) => list.map((w, i) => `<span class="w${w.hi ? " hi" : ""}" data-i="${i}" style="margin:0 0.13em">${w.text}</span>`).join("");
"""

def frag(css, markup, js):
    return f"<style>\n{FONT}\n{css}\n</style>\n{markup}\n<script>\n{HELP}\n{js}\n</script>\n"

def head_css(top=70, size=46, align="center", left=0, width=1920):
    return (f".hd {{ position: absolute; left: {left}px; width: {width}px; top: {top}px; text-align: {align}; font-family: Inter; "
            f"font-size: {size}px; font-weight: 500; color: #F4F1EC; letter-spacing: -0.015em; white-space: nowrap; }}\n"
            f".hd .w {{ display: inline-block; opacity: 0; }} .hd .w.hi {{ color: {ACC}; font-weight: 700; }}")

HEAD_JS = """
  if (HEAD && HEAD.length) { $("#hd").innerHTML = words(HEAD); HEAD.forEach((w, i) => blurIn(`#hd .w[data-i="${i}"]`, w.at, 0.28, 10)); }
"""

def chapter(label, ws):
    css = (f".root {{ position:absolute; inset:0; background:{BG}; font-family:Inter; }}\n"
           f".lb {{ position:absolute; left:0; width:1920px; top:452px; text-align:center; font-size:22px; font-weight:500; color:rgba(255,255,255,0.55); opacity:0; }}\n"
           f".tt {{ position:absolute; left:0; width:1920px; top:490px; text-align:center; font-size:72px; font-weight:500; color:#F4F1EC; letter-spacing:-0.02em; white-space:nowrap; }}\n"
           f".tt .w {{ display:inline-block; opacity:0; }} .tt .w.hi {{ color:{ACC}; font-weight:700; }}")
    js = f"""
  const WS = {J(ws)};
  $("#lb").textContent = {J(label)};
  $("#tt").innerHTML = words(WS);
  blurIn("#lb", S + 0.1, 0.3, 6);
  WS.forEach((w, i) => blurIn(`#tt .w[data-i="${{i}}"]`, w.at, 0.32, 14));
  out("#tt", E - 0.3); out("#lb", E - 0.3);"""
    return frag(css, '<div class="root"><div class="lb" id="lb"></div><div class="tt" id="tt"></div></div>', js)

def stage(head, items, gap=200, mid=590, head_top=70, arrow=False, bg=True):
    """items: {src, w, h, at, label?, mark?, dim?}"""
    css = (f".root {{ position:absolute; inset:0; {'background:' + BG + ';' if bg else ''} font-family:Inter; color:#F4F1EC; }}\n" + head_css(head_top) +
           "\n.it { position:absolute; opacity:0; border-radius:18px; overflow:hidden; background:#111; box-shadow:0 0 0 2px rgba(255,255,255,0.18), 0 30px 60px rgba(0,0,0,0.55); }"
           "\n.it img { width:100%; height:100%; object-fit:cover; display:block; }"
           "\n.cap { position:absolute; text-align:center; font-size:24px; font-weight:600; opacity:0; color:#F4F1EC; }"
           f"\n.ar {{ position:absolute; height:3px; background:linear-gradient(90deg, rgba(255,255,255,0.1), rgba(255,255,255,0.8)); transform-origin:0 50%; transform:scaleX(0); }}")
    js = f"""
  const HEAD = {J(head)}, IT = {J(items)}, GAP = {gap}, MID = {mid}, ARROW = {J(arrow)};
  {HEAD_JS}
  const root = $("#root");
  const rowW = IT.reduce((a, it) => a + it.w, 0) + GAP * (IT.length - 1);
  let x = (1920 - rowW) / 2;
  IT.forEach((it, i) => {{
    const y = MID - it.h / 2;
    root.insertAdjacentHTML("beforeend", `<div class="it" id="it${{i}}" style="left:${{x}}px;top:${{y}}px;width:${{it.w}}px;height:${{it.h}}px"><img src="${{it.src}}" alt="" /></div>`
      + (it.label ? `<div class="cap" id="c${{i}}" style="left:${{x - 40}}px;width:${{it.w + 80}}px;top:${{y + it.h + 22}}px">${{it.label}}</div>` : "")
      + (ARROW && i < IT.length - 1 ? `<div class="ar" id="ar${{i}}" style="left:${{x + it.w + 30}}px;width:${{GAP - 60}}px;top:${{MID}}px"></div>` : ""));
    tlc.fromTo(q(`#it${{i}}`), {{ opacity: 0, scale: 0.88, filter: "blur(14px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.42, ease: "expo.out", immediateRender: false }}, it.at);
    if (it.label) blurIn(`#c${{i}}`, it.at + 0.15, 0.3, 6);
    if (ARROW && i < IT.length - 1) tlc.fromTo(q(`#ar${{i}}`), {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.5, ease: "power2.out", immediateRender: false }}, IT[i + 1].at - 0.45);
    if (it.mark) {{ tlc.to(q(`#it${{i}}`), {{ scale: 1.06, duration: 0.35, ease: "power2.out" }}, it.mark);
      IT.forEach((o, k) => k !== i && tlc.to(q(`#it${{k}}`), {{ opacity: 0.35, duration: 0.35 }}, it.mark)); }}
    x += it.w + GAP;
  }});"""
    return frag(css, '<div class="root" id="root"><div class="hd" id="hd"></div></div>', js)

def tiles(origin, ts, cols=2, step=212):
    """over the presenter; ts: {icon (glyph or img), label?, at, strike?}"""
    css = (".tl { position:absolute; width:176px; height:176px; border-radius:30px; opacity:0; display:flex; align-items:center; justify-content:center; font-family:Inter; " + GLASS + " }"
           "\n.tl img { width:132px; height:132px; object-fit:contain; border-radius:26px; } .tl .g { color:#F4F1EC; font-size:58px; font-weight:700; letter-spacing:-0.02em; }"
           "\n.tl .lb { position:absolute; top:188px; left:-50px; right:-50px; text-align:center; color:#F4F1EC; font-size:22px; font-weight:600; text-shadow:0 2px 10px rgba(0,0,0,0.6); }"
           "\n.tl .x { position:absolute; left:22px; right:22px; top:86px; height:6px; border-radius:3px; background:#E5484D; transform:rotate(-45deg) scaleX(0); transform-origin:0 50%; }")
    js = f"""
  const O = {J(origin)}, T = {J(ts)}, COLS = {cols}, STEP = {step};
  $("#root").innerHTML = T.map((t, i) => {{
    const x = O.x + (i % COLS) * STEP, y = O.y + Math.floor(i / COLS) * STEP;
    const face = /\\.(svg|png|jpe?g|webp)$/i.test(t.icon) ? `<img src="${{t.icon}}" alt="" />` : `<span class="g">${{t.icon}}</span>`;
    return `<div class="tl" id="t${{i}}" data-layout-allow-overflow style="left:${{x}}px;top:${{y}}px">${{face}}${{t.label ? `<div class="lb">${{t.label}}</div>` : ""}}<i class="x" id="x${{i}}" data-layout-allow-occlusion></i></div>`;
  }}).join("");
  T.forEach((t, i) => {{ popIn(`#t${{i}}`, t.at); if (t.strike) tlc.fromTo(q(`#x${{i}}`), {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.22, ease: "power2.out", immediateRender: false }}, t.strike); }});
  out("#root", E - 0.25, 0.25);"""
    return frag(css, '<div id="root" style="position:absolute;inset:0"></div>', js)

def glass_list(rows, total=None):
    css = ("#root { position:absolute; inset:0; font-family:Inter; color:#F4F1EC; border-radius:28px; overflow:hidden; " + GLASS + " }"
           "\n.r { position:absolute; left:70px; right:70px; height:70px; display:flex; align-items:center; gap:26px; font-size:44px; opacity:0; }"
           "\n.r .ic { width:44px; text-align:center; color:rgba(255,255,255,0.6); font-size:34px; } .r .ic img { width:38px; height:38px; object-fit:contain; display:inline-block; vertical-align:middle; } .r .lb { flex:1; } .r .v { font-variant-numeric:tabular-nums; }"
           "\n.ln { position:absolute; left:70px; right:70px; height:2px; background:rgba(255,255,255,0.12); opacity:0; }"
           f"\n.tt {{ position:absolute; left:70px; right:70px; height:80px; display:flex; align-items:center; font-size:40px; opacity:0; }} .tt .lb {{ flex:1; }} .tt .v {{ font-weight:700; color:{ACC}; font-size:56px; display:grid; justify-items:end; }}")
    js = f"""
  const R = {J(rows)}, TOT = {J(total)}, P = 92, T0 = 70;
  const root = $("#root");
  root.insertAdjacentHTML("beforeend", R.map((r, i) => `<div class="r" id="r${{i}}" style="top:${{T0 + i * P}}px"><span class="ic">${{/\\.(svg|png|jpe?g|webp)$/i.test(r.icon || "") ? `<img src="${{r.icon}}" alt="" />` : (r.icon || "")}}</span><span class="lb">${{r.label}}</span><span class="v">${{r.value || ""}}</span></div>`).join(""));
  R.forEach((r, i) => {{ blurIn(`#r${{i}}`, r.at, 0.3, 12); if (i) tlc.to(q(`#r${{i - 1}}`), {{ opacity: 0.55, duration: 0.25 }}, r.at); }});
  if (TOT) {{
    const y = T0 + R.length * P + 30, t0 = TOT.values[0][1];
    root.insertAdjacentHTML("beforeend", `<div class="ln" id="ln" style="top:${{y}}px"></div><div class="tt" id="tt" style="top:${{y + 18}}px"><span class="lb">${{TOT.label}}</span><span class="v">${{TOT.values.map(([t], k) => `<span id="tv${{k}}" style="grid-area:1/1;opacity:0">${{t}}</span>`).join("")}}</span></div>`);
    tlc.to(q(`#r${{R.length - 1}}`), {{ opacity: 0.55, duration: 0.25 }}, t0);
    tlc.fromTo(q("#ln"), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2, immediateRender: false }}, t0 - 0.1);
    blurIn("#tt", t0, 0.3, 12);
    TOT.values.forEach(([, at], k) => {{ tlc.set(q(`#tv${{k}}`), {{ opacity: 1 }}, at); if (k < TOT.values.length - 1) tlc.set(q(`#tv${{k}}`), {{ opacity: 0 }}, TOT.values[k + 1][1]); }});
  }}"""
    return frag(css, '<div id="root"></div>', js)

def process(head, nodes, y=560, amp=150, head_top=70):
    """a wave line drawn left to right; nodes alternate above/below it, each labelled glass chip on its word.
       nodes: {label, at, icon?}"""
    n = len(nodes)
    css = (f".root {{ position:absolute; inset:0; background:{BG}; font-family:Inter; color:#F4F1EC; }}\n" + head_css(head_top) +
           "\n.chip { position:absolute; width:150px; height:150px; margin-left:-75px; border-radius:26px; opacity:0; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; " + GLASS + " }"
           "\n.chip .ic { font-size:40px; } .chip .ic img { width:46px; height:46px; object-fit:contain; display:block; } .chip .lb { font-size:19px; font-weight:600; text-align:center; padding:0 10px; }"
           f"\n.dot {{ position:absolute; width:14px; height:14px; margin:-7px 0 0 -7px; border-radius:50%; background:{ACC}; box-shadow:0 0 16px {ACC}; opacity:0; }}"
           "\nsvg { position:absolute; left:0; top:0; }")
    js = f"""
  const HEAD = {J(head)}, N = {J(nodes)}, Y = {y}, A = {amp};
  {HEAD_JS}
  const x0 = 160, x1 = 1760, step = (x1 - x0) / (N.length);
  // a smooth wave through alternating crests and troughs, one per node
  const pts = N.map((n, i) => [x0 + step * (i + 0.5), Y + (i % 2 ? A : -A) * 0.55]);
  let d = `M ${{x0}} ${{Y}}`; let px = x0, py = Y;
  pts.forEach(([x, yy]) => {{ d += ` C ${{px + step * 0.35}} ${{py}}, ${{x - step * 0.35}} ${{yy}}, ${{x}} ${{yy}}`; px = x; py = yy; }});
  d += ` C ${{px + step * 0.35}} ${{py}}, ${{x1 - step * 0.2}} ${{Y}}, ${{x1}} ${{Y}}`;
  $("#root").insertAdjacentHTML("beforeend", `<svg width="1920" height="1080"><path id="wv" d="${{d}}" fill="none" stroke="rgba(255,255,255,0.85)" stroke-width="3" stroke-linecap="round"/></svg>`
    + pts.map(([x, yy], i) => `<div class="dot" id="d${{i}}" style="left:${{x}}px;top:${{yy}}px"></div><div class="chip" id="n${{i}}" style="left:${{x}}px;top:${{i % 2 ? yy + 40 : yy - 190}}px"><span class="ic">${{/\\.(svg|png|jpe?g|webp)$/i.test(N[i].icon || "") ? `<img src="${{N[i].icon}}" alt="" />` : (N[i].icon || "")}}</span><span class="lb">${{N[i].label}}</span></div>`).join(""));
  const path = $("#wv"), L = path.getTotalLength();
  path.style.strokeDasharray = L;
  // the line reaches each node as it is said
  tlc.set(q("#wv"), {{ strokeDashoffset: L }}, S);
  let prevAt = S + 0.2, prevLen = 0;
  N.forEach((n, i) => {{
    const len = L * (i + 0.5) / N.length;
    tlc.fromTo(q("#wv"), {{ strokeDashoffset: L - prevLen }}, {{ strokeDashoffset: L - len, duration: Math.max(0.2, n.at - prevAt), ease: "power1.inOut", immediateRender: false }}, prevAt);
    popIn(`#n${{i}}`, n.at); tlc.fromTo(q(`#d${{i}}`), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2, immediateRender: false }}, n.at);
    prevAt = n.at; prevLen = len;
  }});
  tlc.fromTo(q("#wv"), {{ strokeDashoffset: L - prevLen }}, {{ strokeDashoffset: 0, duration: Math.max(0.3, E - 0.4 - prevAt), ease: "power1.out", immediateRender: false }}, prevAt + 0.01);"""
    return frag(css, '<div class="root" id="root"><div class="hd" id="hd"></div></div>', js)

def pricing(cards, cursor=None, dim=None, head=None, single=False):
    """cards: [{name, tag, price, from?, btn, feats[]}]; cursor: {at, card}; dim: {at, card}"""
    css = (f".root {{ position:absolute; inset:0; background:{BG}; font-family:Inter; }}\n" + head_css(40) +
           "\n.pc { position:absolute; top:150px; width:600px; height:720px; border-radius:26px; background:#F8F6F2; opacity:0; padding:56px 44px; box-sizing:border-box; "
           "box-shadow:0 0 0 6px rgba(255,255,255,0.12), 0 30px 70px rgba(0,0,0,0.5); color:#1f1e1c; }"
           "\n.pc h3 { font-family:Newsreader, serif; font-size:64px; font-weight:500; margin:0; letter-spacing:-0.02em; }"
           "\n.pc .tg { color:#7a766f; font-size:22px; margin-top:8px; } .pc .pr { margin-top:46px; display:flex; align-items:baseline; gap:12px; color:#7a766f; font-size:22px; }"
           "\n.pc .pr b { font-family:Newsreader, serif; font-size:72px; color:#1f1e1c; font-weight:500; }"
           "\n.pc .bt { margin-top:40px; height:60px; border-radius:12px; background:#151413; color:#fff; display:flex; align-items:center; justify-content:center; font-size:22px; font-weight:600; }"
           "\n.pc ul { margin:34px 0 0; padding:0; list-style:none; font-size:22px; line-height:2; } .pc li::before { content:'✓  '; }"
           "\n.dimmer { position:absolute; inset:0; border-radius:26px; background:rgba(40,38,36,0.28); opacity:0; }"
           "\n.cur { position:absolute; width:34px; height:34px; opacity:0; } .cur svg { width:34px; height:34px; }")
    js = f"""
  const C = {J(cards)}, CUR = {J(cursor)}, DIM = {J(dim)}, HEAD = {J(head or [])};
  {HEAD_JS}
  const n = C.length, xs = n === 1 ? [660] : [240, 1080];
  $("#root").insertAdjacentHTML("beforeend", C.map((c, i) => `<div class="pc" id="pc${{i}}" style="left:${{xs[i]}}px"><h3>${{c.name}}</h3><div class="tg">${{c.tag}}</div>
    <div class="pr">${{c.from ? "From" : ""}}<b>${{c.price}}</b>/ month</div><div class="bt">${{c.btn}}</div><ul>${{c.feats.map((f) => `<li>${{f}}</li>`).join("")}}</ul><div class="dimmer" id="dm${{i}}"></div></div>`).join("")
    + `<div class="cur" id="cur"><svg viewBox="0 0 24 24"><path d="M4 2 L4 19 L8.5 14.8 L11.4 21 L14 19.8 L11.2 13.8 L17 13.6 Z" fill="#111" stroke="#fff" stroke-width="1.4"/></svg></div>`);
  C.forEach((c, i) => tlc.fromTo(q(`#pc${{i}}`), {{ opacity: 0, y: 40, filter: "blur(12px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.45, ease: "expo.out", immediateRender: false }}, S + 0.1 + i * 0.18));
  if (CUR) {{
    const bx = xs[CUR.card] + 300, by = 150 + 56 + 300;
    tlc.fromTo(q("#cur"), {{ opacity: 0, x: bx + 260, y: by + 260 }}, {{ opacity: 1, x: bx + 60, y: by + 10, duration: 0.7, ease: "power2.out", immediateRender: false }}, CUR.at - 0.7);
    tlc.fromTo(q(`#pc${{CUR.card}} .bt`), {{ scale: 1 }}, {{ scale: 0.96, duration: 0.1, yoyo: true, repeat: 1, immediateRender: false }}, CUR.at);
  }}
  if (DIM) tlc.fromTo(q(`#dm${{DIM.card}}`), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4, immediateRender: false }}, DIM.at);"""
    return frag(css, '<div class="root" id="root"><div class="hd" id="hd"></div></div>', js)

def desktop_folder(name, at_folder, at_name, at_end):
    css = (".root { position:absolute; inset:0; background:radial-gradient(120% 90% at 70% 110%, #6a5cff 0%, #3530a8 35%, #13154a 70%, #0a0b24 100%); font-family:Inter; }"
           "\n.win { position:absolute; left:160px; top:90px; width:1600px; height:900px; border-radius:18px; overflow:hidden; box-shadow:0 30px 80px rgba(0,0,0,0.5); }"
           "\n.fd { position:absolute; left:870px; top:400px; width:180px; opacity:0; text-align:center; }"
           "\n.fd svg { width:150px; height:120px; } .fd .nm { margin-top:8px; display:inline-block; min-width:110px; padding:4px 10px; border-radius:6px; background:#2f6bdc; color:#fff; font-size:22px; font-weight:600; }"
           "\n.cur { position:absolute; width:34px; height:34px; opacity:0; } .cur svg { width:34px; height:34px; }"
           "\n.menu { position:absolute; left:780px; top:330px; width:240px; padding:8px; border-radius:10px; background:rgba(40,40,46,0.96); color:#eee; font-size:18px; opacity:0; box-shadow:0 12px 30px rgba(0,0,0,0.5); }"
           "\n.menu div { height:34px; display:flex; align-items:center; padding:0 12px; border-radius:6px; } .menu .on { background:#2f6bdc; }")
    js = f"""
  const NAME = {J(name)}, AF = {at_folder}, AN = {at_name};
  $("#root").insertAdjacentHTML("beforeend", `<div class="menu" id="mn"><div class="on">New Folder</div><div>Get Info</div><div>Change Wallpaper…</div><div>Use Stacks</div></div>
    <div class="fd" id="fd"><svg viewBox="0 0 64 52"><path d="M2 8a4 4 0 0 1 4-4h18l6 6h28a4 4 0 0 1 4 4v32a4 4 0 0 1-4 4H6a4 4 0 0 1-4-4z" fill="#5aa9f5"/><path d="M2 16h60v30a4 4 0 0 1-4 4H6a4 4 0 0 1-4-4z" fill="#7cc0ff"/></svg>
    <div><span class="nm" id="nm"></span></div></div>
    <div class="cur" id="cur"><svg viewBox="0 0 24 24"><path d="M4 2 L4 19 L8.5 14.8 L11.4 21 L14 19.8 L11.2 13.8 L17 13.6 Z" fill="#111" stroke="#fff" stroke-width="1.4"/></svg></div>`);
  tlc.fromTo(q("#cur"), {{ opacity: 0, x: 1300, y: 700 }}, {{ opacity: 1, x: 800, y: 340, duration: 0.6, ease: "power2.out", immediateRender: false }}, AF - 0.9);
  tlc.fromTo(q("#mn"), {{ opacity: 0, scale: 0.96 }}, {{ opacity: 1, scale: 1, duration: 0.15, immediateRender: false }}, AF - 0.3);
  tlc.set(q("#mn"), {{ opacity: 0 }}, AF);
  popIn("#fd", AF);
  // the name is typed, a character at a time (each its own span: seek-safe)
  $("#nm").innerHTML = NAME.split("").map((ch, i) => `<span id="ch${{i}}" style="opacity:0">${{ch === " " ? "&nbsp;" : ch}}</span>`).join("");
  NAME.split("").forEach((ch, i) => tlc.set(q(`#ch${{i}}`), {{ opacity: 1 }}, AN + i * 0.06));"""
    return frag(css, '<div class="root" id="root"></div>', js)

def asset_flow(head, assets, at_claude, result_src, at_result):
    css = (f".root {{ position:absolute; inset:0; background:{BG}; font-family:Inter; color:#F4F1EC; }}\n" + head_css(70) +
           "\n.a { position:absolute; width:150px; height:118px; border-radius:20px; opacity:0; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:8px; " + GLASS + " }"
           "\n.a .ic { font-size:34px; } .a .lb { font-size:17px; font-weight:600; }"
           "\n.cl { position:absolute; left:860px; top:470px; width:140px; height:140px; border-radius:32px; background:#D97757; opacity:0; display:flex; align-items:center; justify-content:center; box-shadow:0 0 60px rgba(217,119,87,0.55); }"
           "\n.ar { position:absolute; left:1030px; top:539px; width:330px; height:3px; background:linear-gradient(90deg, rgba(255,255,255,0.1), rgba(255,255,255,0.85)); transform-origin:0 50%; transform:scaleX(0); }"
           "\n.rs { position:absolute; left:1400px; top:300px; width:270px; height:480px; border-radius:18px; overflow:hidden; opacity:0; box-shadow:0 0 0 2px rgba(255,255,255,0.18), 0 30px 60px rgba(0,0,0,0.55); }"
           "\n.rs img { width:100%; height:100%; object-fit:cover; }")
    js = f"""
  const HEAD = {J(head)}, AS = {J(assets)}, AC = {at_claude}, AR = {at_result};
  {HEAD_JS}
  $("#root").insertAdjacentHTML("beforeend", AS.map((a, i) => `<div class="a" id="a${{i}}" style="left:${{170 + (i % 3) * 180}}px;top:${{360 + Math.floor(i / 3) * 150}}px"><span class="ic">${{a.icon}}</span><span class="lb">${{a.label}}</span></div>`).join("")
    + `<div class="cl" id="cl"><svg width="80" height="80" viewBox="0 0 40 40"><g stroke="#fff" stroke-width="3.4" stroke-linecap="round"><line x1="20" y1="4" x2="20" y2="36"/><line x1="4" y1="20" x2="36" y2="20"/><line x1="8.7" y1="8.7" x2="31.3" y2="31.3"/><line x1="31.3" y1="8.7" x2="8.7" y2="31.3"/></g></svg></div>
    <div class="ar" id="ar"></div><div class="rs" id="rs"><img src={J(result_src)} alt="" /></div>`);
  AS.forEach((a, i) => popIn(`#a${{i}}`, a.at));
  popIn("#cl", AC);
  // the assets fly into Claude
  AS.forEach((a, i) => tlc.to(q(`#a${{i}}`), {{ x: 930 - (170 + (i % 3) * 180) - 75, y: 540 - (360 + Math.floor(i / 3) * 150) - 59, scale: 0.3, opacity: 0, duration: 0.5, ease: "power2.in" }}, AC + 0.4 + i * 0.05));
  tlc.fromTo(q("#ar"), {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.5, ease: "power2.out", immediateRender: false }}, AR - 0.5);
  tlc.fromTo(q("#rs"), {{ opacity: 0, scale: 0.88, filter: "blur(14px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.45, ease: "expo.out", immediateRender: false }}, AR);"""
    return frag(css, '<div class="root" id="root"><div class="hd" id="hd"></div></div>', js)

def description(title, lines, link_at, cursor_at, channel="Your Channel"):
    """a dark video-description box (no platform marks): title, channel row, text with a highlighted link"""
    css = (".root { position:absolute; inset:0; background:#0f0f10; font-family:Inter; color:#f1f1f1; }"
           "\n.box { position:absolute; left:220px; top:200px; width:1480px; }"
           "\n.ti { font-size:44px; font-weight:700; letter-spacing:-0.01em; } .ch { margin-top:22px; display:flex; align-items:center; gap:16px; font-size:24px; }"
           "\n.ch .av { width:54px; height:54px; border-radius:50%; background:linear-gradient(135deg,#5d6b7a,#2c333b); } .ch .sb { margin-left:18px; padding:10px 20px; border-radius:22px; background:#f1f1f1; color:#0f0f0f; font-weight:600; font-size:20px; }"
           "\n.ds { margin-top:30px; padding:30px 34px; border-radius:18px; background:#272727; font-size:28px; line-height:1.6; }"
           "\n.lk { color:#3ea6ff; border-radius:6px; padding:0 6px; } .hl { box-shadow:0 0 0 3px #3ea6ff; background:rgba(62,166,255,0.15); }"
           "\n.cur { position:absolute; width:34px; height:34px; opacity:0; } .cur svg { width:34px; height:34px; }")
    js = f"""
  const T = {J(title)}, L = {J(lines)}, LA = {link_at}, CA = {cursor_at};
  const CH = {J(channel)};
  $("#root").innerHTML = `<div class="box" id="bx"><div class="ti">${{T}}</div><div class="ch"><span class="av"></span><b>${{CH}}</b><span class="sb">Subscribe</span></div>
    <div class="ds">${{L.map((l) => l === "LINK" ? `<div>👉 <span class="lk" id="lk">[your link here]</span></div>` : `<div>${{l}}</div>`).join("")}}</div></div>
    <div class="cur" id="cur"><svg viewBox="0 0 24 24"><path d="M4 2 L4 19 L8.5 14.8 L11.4 21 L14 19.8 L11.2 13.8 L17 13.6 Z" fill="#fff" stroke="#111" stroke-width="1.4"/></svg></div>`;
  tlc.fromTo(q("#bx"), {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "expo.out", immediateRender: false }}, S + 0.05);
  tlc.fromTo(q("#cur"), {{ opacity: 0, x: 1500, y: 900 }}, {{ opacity: 1, x: 560, y: 600, duration: 0.8, ease: "power2.out", immediateRender: false }}, CA);
  tlc.fromTo(q("#lk"), {{ boxShadow: "0 0 0 0px #3ea6ff", backgroundColor: "rgba(62,166,255,0)" }}, {{ boxShadow: "0 0 0 3px #3ea6ff", backgroundColor: "rgba(62,166,255,0.15)", duration: 0.3, immediateRender: false }}, LA);"""
    return frag(css, '<div class="root" id="root"></div>', js)

def band(items, y=760, h=270, gap=34):
    """lower band over the presenter: a row of 9:16 thumbs (images) under the chin on a dark gradient"""
    css = (".sh { position:absolute; left:0; right:0; bottom:0; height:520px; background:linear-gradient(180deg, transparent, rgba(0,0,0,0.75)); opacity:0; }"
           "\n.th { position:absolute; border-radius:14px; overflow:hidden; opacity:0; box-shadow:0 0 0 2px rgba(255,255,255,0.18), 0 20px 40px rgba(0,0,0,0.5); }"
           "\n.th img { width:100%; height:100%; object-fit:cover; }")
    js = f"""
  const IT = {J(items)}, Y = {y}, HH = {h}, G = {gap};
  const w = Math.round(HH * 9 / 16), rowW = IT.length * w + (IT.length - 1) * G;
  $("#root").insertAdjacentHTML("beforeend", IT.map((it, i) => {{ const big = i === Math.floor(IT.length / 2) ? 1.15 : 1;
    return `<div class="th" id="th${{i}}" data-layout-allow-overflow style="left:${{(1920 - rowW) / 2 + i * (w + G) - (big - 1) * w / 2}}px;top:${{Y - (big - 1) * HH}}px;width:${{w * big}}px;height:${{HH * big}}px"><img src="${{it.src}}" alt="" /></div>`; }}).join(""));
  tlc.fromTo(q("#sh"), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, immediateRender: false }}, S);
  IT.forEach((it, i) => tlc.fromTo(q(`#th${{i}}`), {{ opacity: 0, y: 80, filter: "blur(10px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.45, ease: "expo.out", immediateRender: false }}, it.at));
  out("#root", E - 0.3);"""
    return frag(css, '<div id="root" style="position:absolute;inset:0"><div class="sh" id="sh"></div></div>', js)

LIGHT = "radial-gradient(70% 60% at 50% 40%, #f1efeb 0%, #e4e1dc 70%, #d9d6d0 100%)"

def light_page(head, sub=None, items=None, tiles=None, phone=None, head_top=90, tile_y=470, tile_w=250, tile_h=330, gap=40, items_x=180, items_y=330):
    """a light guide page: head words (hi = yellow marker), sub line (at), items [{text, at, hi?}] in a left column,
       tiles [{src|html, label, at, mark?}] in a centred row, phone {src, at} on the right"""
    css = (f".root {{ position:absolute; inset:0; background:{LIGHT}; font-family:Inter; color:#1c1c1e; }}"
           f"\n.hd {{ position:absolute; left:0; width:1920px; top:{head_top}px; text-align:center; font-size:64px; font-weight:700; letter-spacing:-0.03em; white-space:nowrap; }}"
           "\n.hd .w { display:inline-block; opacity:0; margin:0 0.1em; padding:0 0.12em; } .hd .w.hi { background:linear-gradient(transparent 55%, #F5E14B 55%); }"
           f"\n.sb {{ position:absolute; left:0; width:1920px; top:{head_top + 92}px; text-align:center; font-size:28px; color:#6b6965; opacity:0; }}"
           f"\n.li {{ position:absolute; left:{items_x}px; font-size:34px; font-weight:500; opacity:0; }} .li b {{ font-weight:800; }} .li .mk {{ background:linear-gradient(transparent 58%, #F5E14B 58%); padding:0 4px; }}"
           "\n.tw { position:absolute; opacity:0; } .tl { border-radius:18px; overflow:hidden; background:#fff; box-shadow:0 14px 36px rgba(0,0,0,0.14); position:relative; }"
           "\n.tl img { width:100%; height:100%; object-fit:cover; display:block; } .tw .lb { margin-top:16px; text-align:center; font-size:24px; font-weight:600; color:#3a3936; }"
           "\n.tw.mk .tl { box-shadow:0 0 0 5px #4a7dff, 0 14px 36px rgba(0,0,0,0.18); }"
           "\n.ph { position:absolute; right:200px; top:250px; width:400px; height:711px; border-radius:30px; overflow:hidden; opacity:0; box-shadow:0 0 0 8px #1c1c1e, 0 30px 60px rgba(0,0,0,0.25); }"
           "\n.ph img { width:100%; height:100%; object-fit:cover; }")
    js = f"""
  const HEAD = {J(head)}, SUB = {J(sub)}, LI = {J(items or [])}, TI = {J(tiles or [])}, PH = {J(phone)};
  const root = $("#root");
  $("#hd").innerHTML = words(HEAD); HEAD.forEach((w, i) => blurIn(`#hd .w[data-i="${{i}}"]`, w.at, 0.28, 10));
  if (SUB) {{ $("#sb").textContent = SUB.text; blurIn("#sb", SUB.at, 0.3, 8); }}
  root.insertAdjacentHTML("beforeend", LI.map((l, i) => `<div class="li" id="li${{i}}" style="top:${{{items_y} + i * 62}}px">${{l.text.replace(/\\*([^*]+)\\*/g, '<span class="mk">$1</span>')}}</div>`).join(""));
  LI.forEach((l, i) => blurIn(`#li${{i}}`, l.at, 0.3, 10));
  const rowW = TI.length * {tile_w} + (TI.length - 1) * {gap}; let x = (1920 - rowW) / 2;
  root.insertAdjacentHTML("beforeend", TI.map((t, i) => {{ const h = t.h || {tile_h}, s = `<div class="tw" id="tw${{i}}" style="left:${{x}}px;top:${{{tile_y}}}px;width:{tile_w}px"><div class="tl" style="height:${{h}}px">${{t.src ? `<img src="${{t.src}}" alt="" />` : t.html}}</div>${{t.label ? `<div class="lb">${{t.label}}</div>` : ""}}</div>`; x += {tile_w} + {gap}; return s; }}).join(""));
  TI.forEach((t, i) => {{ tlc.fromTo(q(`#tw${{i}}`), {{ opacity: 0, y: 30, filter: "blur(10px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.4, ease: "expo.out", immediateRender: false }}, t.at);
    if (t.mark) {{ tlc.fromTo(q(`#tw${{i}} .tl`), {{ boxShadow: "0 0 0 0px #4a7dff, 0 14px 36px rgba(0,0,0,0.14)" }}, {{ boxShadow: "0 0 0 5px #4a7dff, 0 14px 36px rgba(0,0,0,0.18)", duration: 0.25, immediateRender: false }}, t.mark); tlc.to(q(`#tw${{i}}`), {{ scale: 1.05, duration: 0.3 }}, t.mark); }} }});
  if (PH) {{ root.insertAdjacentHTML("beforeend", `<div class="ph" id="ph"><img src="${{PH.src}}" alt="" /></div>`); tlc.fromTo(q("#ph"), {{ opacity: 0, y: 40, filter: "blur(12px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.45, ease: "expo.out", immediateRender: false }}, PH.at); }}"""
    return frag(css, '<div class="root" id="root"><div class="hd" id="hd"></div><div class="sb" id="sb"></div></div>', js)

def glass_demo(head_steps, sweep_at=None, number=None, reacts=None):
    """dark: a glass card centre stage. head_steps: [{text, at}] the caption line above swaps on each.
       number: {to, from_at, to_at} counts up big in the card; reacts: {red, press, crack} times"""
    css = (".root { position:absolute; inset:0; background:radial-gradient(80% 70% at 50% 45%, #15161b 0%, #050609 75%); font-family:Inter; color:#F4F1EC; }"
           "\n.hs { position:absolute; left:0; width:1920px; top:150px; text-align:center; font-size:40px; font-weight:500; opacity:0; }"
           "\n.cd { position:absolute; left:610px; top:290px; width:700px; height:470px; border-radius:40px; overflow:hidden; opacity:0;"
           " background:linear-gradient(135deg, #050507 0%, #1b1c21 55%, #3a3b42 100%); box-shadow:inset 0 0 0 2px rgba(255,255,255,0.14), 0 40px 90px rgba(0,0,0,0.6); }"
           "\n.sw { position:absolute; left:606px; top:286px; width:708px; height:478px; border-radius:42px; padding:3px; opacity:0;"
           " background:conic-gradient(from var(--a, 0deg), transparent 0 78%, rgba(255,236,220,0.95) 88%, transparent 97%);"
           " -webkit-mask:linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0); -webkit-mask-composite:xor; mask-composite:exclude; }"
           "\n.nm { position:absolute; left:0; right:0; top:120px; text-align:center; font-size:200px; font-weight:800; letter-spacing:-0.04em; opacity:0; display:grid; justify-items:center; }"
           "\n.nm span { grid-area:1/1; opacity:0; } .red { position:absolute; inset:0; background:radial-gradient(80% 80% at 50% 50%, #c8282f, #5a0b10); opacity:0; }"
           "\n.ck { position:absolute; inset:0; opacity:0; }")
    js = f"""
  const HS = {J(head_steps)}, SW = {J(sweep_at)}, NB = {J(number)}, RX = {J(reacts)};
  const root = $("#root");
  root.insertAdjacentHTML("beforeend", HS.map((h, i) => `<div class="hs" id="hs${{i}}">${{h.text.replace(/\\*([^*]+)\\*/g, '<b style="color:{ACC}">$1</b>')}}</div>`).join("")
    + `<div class="cd" id="cd"><div class="red" id="red"></div><div class="nm" id="nm"></div>
       <svg class="ck" id="ck" viewBox="0 0 700 470"><path d="M350 40 L330 160 L380 210 L300 300 L360 360 L320 470 M380 210 L520 260 L600 230 M300 300 L160 330" stroke="rgba(255,255,255,0.85)" stroke-width="5" fill="none"/></svg></div><div class="sw" id="sw"></div>`);
  tlc.fromTo(q("#cd"), {{ opacity: 0, scale: 0.9, filter: "blur(16px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.5, ease: "expo.out", immediateRender: false }}, S + 0.15);
  HS.forEach((h, i) => {{ blurIn(`#hs${{i}}`, h.at, 0.3, 10); if (i < HS.length - 1) tlc.to(q(`#hs${{i}}`), {{ opacity: 0, filter: "blur(8px)", duration: 0.2 }}, HS[i + 1].at - 0.2); }});
  if (SW) {{ tlc.fromTo(q("#sw"), {{ opacity: 1, "--a": "0deg" }}, {{ "--a": "720deg", duration: 1.8, ease: "power1.inOut", immediateRender: false }}, SW); tlc.set(q("#sw"), {{ opacity: 0 }}, SW + 1.85); }}
  if (NB) {{
    const steps = 14; let html = "";
    for (let k = 0; k <= steps; k++) html += `<span id="n${{k}}">${{Math.round(NB.to * Math.pow(k / steps, 0.6))}}</span>`;
    $("#nm").innerHTML = html; tlc.set(q("#nm"), {{ opacity: 1 }}, NB.from_at);
    for (let k = 0; k <= steps; k++) {{ const t0 = NB.from_at + (NB.to_at - NB.from_at) * k / steps; tlc.set(q(`#n${{k}}`), {{ opacity: 1 }}, t0); if (k) tlc.set(q(`#n${{k - 1}}`), {{ opacity: 0 }}, t0); }}
  }}
  if (RX) {{
    if (RX.red) {{ tlc.fromTo(q("#red"), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.25, immediateRender: false }}, RX.red); tlc.to(q("#red"), {{ opacity: 0, duration: 0.3 }}, RX.press - 0.05); }}
    if (RX.press) tlc.fromTo(q("#cd"), {{ scale: 1 }}, {{ scale: 0.92, duration: 0.14, yoyo: true, repeat: 1, ease: "power2.inOut", immediateRender: false }}, RX.press);
    if (RX.crack) {{ tlc.fromTo(q("#ck"), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.08, immediateRender: false }}, RX.crack); tlc.fromTo(q("#cd"), {{ x: 0 }}, {{ x: 10, duration: 0.05, yoyo: true, repeat: 3, immediateRender: false }}, RX.crack); }}
  }}"""
    return frag(css, '<div class="root" id="root"></div>', js)

def folder_collect(icons, at_folder, name, sub=None):
    """brand bg: small glass icons appear, then fly into a folder that lands centre; name under it"""
    css = (f".root {{ position:absolute; inset:0; background:{BG}; font-family:Inter; color:#F4F1EC; }}"
           "\n.ic { position:absolute; width:140px; height:140px; border-radius:26px; opacity:0; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:8px; " + GLASS + " }"
           "\n.ic .g { font-size:40px; } .ic .lb { font-size:17px; font-weight:600; text-align:center; padding:0 8px; }"
           "\n.fd { position:absolute; left:820px; top:470px; width:280px; text-align:center; opacity:0; } .fd svg { width:240px; height:190px; }"
           "\n.fd .nm { margin-top:12px; font-size:30px; font-weight:600; } .fd .sb { font-size:20px; color:rgba(255,255,255,0.55); }")
    js = f"""
  const I = {J(icons)}, AF = {at_folder};
  const xs = I.map((_, i) => 960 - (I.length * 170 - 30) / 2 + i * 170);
  $("#root").innerHTML = I.map((c, i) => `<div class="ic" id="i${{i}}" style="left:${{xs[i]}}px;top:240px"><span class="g">${{c.icon}}</span><span class="lb">${{c.label}}</span></div>`).join("")
    + `<div class="fd" id="fd"><svg viewBox="0 0 64 52"><path d="M2 8a4 4 0 0 1 4-4h18l6 6h28a4 4 0 0 1 4 4v32a4 4 0 0 1-4 4H6a4 4 0 0 1-4-4z" fill="#3f7fd8"/><path d="M2 16h60v30a4 4 0 0 1-4 4H6a4 4 0 0 1-4-4z" fill="#5aa0f0"/></svg><div class="nm">{name}</div><div class="sb">{sub or ""}</div></div>`;
  I.forEach((c, i) => popIn(`#i${{i}}`, c.at));
  popIn("#fd", AF);
  I.forEach((c, i) => tlc.to(q(`#i${{i}}`), {{ x: 960 - xs[i] - 70, y: 560 - 240 - 70, scale: 0.25, opacity: 0, duration: 0.5, ease: "power2.in" }}, AF + 0.3 + i * 0.07));"""
    return frag(css, '<div class="root" id="root"></div>', js)

def grid(head, items, cols=5, w=200, h=356, gap=28, top=300, dark=True):
    """a grid of 9:16 thumbs filling in (a folder of reference videos)"""
    css = (f".root {{ position:absolute; inset:0; background:{'#121214' if dark else LIGHT}; font-family:Inter; color:{'#F4F1EC' if dark else '#1c1c1e'}; }}\n" + head_css(130) +
           "\n.g { position:absolute; border-radius:12px; overflow:hidden; opacity:0; box-shadow:0 0 0 2px rgba(255,255,255,0.12); } .g img { width:100%; height:100%; object-fit:cover; }")
    js = f"""
  const HEAD = {J(head)}, IT = {J(items)}, COLS = {cols}, Wd = {w}, Ht = {h}, GP = {gap}, TOP = {top};
  {HEAD_JS}
  const rowW = COLS * Wd + (COLS - 1) * GP;
  $("#root").insertAdjacentHTML("beforeend", IT.map((it, i) => `<div class="g" id="g${{i}}" style="left:${{(1920 - rowW) / 2 + (i % COLS) * (Wd + GP)}}px;top:${{TOP + Math.floor(i / COLS) * (Ht + GP)}}px;width:${{Wd}}px;height:${{Ht}}px"><img src="${{it.src}}" alt="" /></div>`).join(""));
  IT.forEach((it, i) => tlc.fromTo(q(`#g${{i}}`), {{ opacity: 0, scale: 0.85 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(1.4)", immediateRender: false }}, it.at));"""
    return frag(css, '<div class="root" id="root"><div class="hd" id="hd"></div></div>', js)

def buttons(labels, lit, at_in, at_lit):
    """brand bg: three glass buttons in a row; one lights up (orange rim) on its word"""
    css = (f".root {{ position:absolute; inset:0; background:{BG}; font-family:Inter; color:#F4F1EC; }}"
           "\n.b { position:absolute; top:430px; width:420px; height:190px; border-radius:30px; opacity:0; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:16px; " + GLASS + " }"
           f"\n.b .g {{ font-size:46px; }} .b .lb {{ font-size:30px; font-weight:600; }} .b .rim {{ position:absolute; inset:0; border-radius:30px; box-shadow:inset 0 0 0 3px {ACC}, 0 0 40px rgba(252,164,88,0.45); opacity:0; }}")
    js = f"""
  const L = {J(labels)}, LIT = {lit}, AI = {at_in}, AL = {at_lit};
  $("#root").innerHTML = L.map((l, i) => `<div class="b" id="b${{i}}" style="left:${{960 - 690 + i * 480 - 0}}px"><span class="g">${{l.icon}}</span><span class="lb">${{l.label}}</span><i class="rim" id="rm${{i}}"></i></div>`).join("");
  L.forEach((l, i) => popIn(`#b${{i}}`, AI + i * 0.12));
  tlc.fromTo(q(`#rm${{LIT}}`), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.25, immediateRender: false }}, AL);
  tlc.to(q(`#b${{LIT}}`), {{ scale: 1.06, duration: 0.3 }}, AL);
  L.forEach((l, i) => i !== LIT && tlc.to(q(`#b${{i}}`), {{ opacity: 0.4, duration: 0.3 }}, AL));"""
    return frag(css, '<div class="root" id="root"></div>', js)

def prompt_bar(text, at, cps=22, chip=None, over=False, y=470):
    """a Claude-style composer typing on the brand bg (or over the presenter: over=True, lower band)"""
    css = ((f".root {{ position:absolute; inset:0; background:{BG}; font-family:Inter; }}" if not over else
            ".root { position:absolute; inset:0; font-family:Inter; } .sh { position:absolute; left:0; right:0; bottom:0; height:460px; background:linear-gradient(180deg, transparent, rgba(0,0,0,0.7)); }")
           + f"\n.bar {{ position:absolute; left:460px; top:{y}px; width:1000px; min-height:150px; border-radius:22px; background:#FBFAF8; opacity:0; padding:24px 28px 18px; box-sizing:border-box; box-shadow:0 30px 70px rgba(0,0,0,0.45); color:#1f1e1c; }}"
           "\n.tx { font-size:30px; line-height:1.35; min-height:42px; } .tx span { opacity:0; } .cr { display:inline-block; width:2px; height:32px; background:#1f1e1c; vertical-align:-5px; }"
           "\n.rw { display:flex; align-items:center; gap:12px; margin-top:16px; color:#6f6b64; font-size:20px; } .rw .sp { flex:1; }"
           "\n.rw .p { width:38px; height:38px; border-radius:9px; border:1px solid #E3DFD8; display:flex; align-items:center; justify-content:center; }"
           "\n.rw .s { width:44px; height:44px; border-radius:11px; background:#D97757; color:#fff; display:flex; align-items:center; justify-content:center; font-size:22px; }"
           "\n.ch { display:inline-flex; align-items:center; gap:10px; padding:8px 12px; border-radius:10px; background:#EFECE7; font-size:18px; font-weight:600; margin-bottom:12px; opacity:0; }")
    js = f"""
  const T = {J(text)}, A = {at}, CPS = {cps}, CH = {J(chip)};
  $("#root").insertAdjacentHTML("beforeend", `<div class="bar" id="bar">${{CH ? `<div class="ch" id="ch">${{CH}}</div>` : ""}}<div class="tx" id="tx">${{T.split("").map((c, i) => `<span id="c${{i}}">${{c === " " ? " " : c}}</span>`).join("")}}<i class="cr"></i></div>
    <div class="rw"><span class="p">+</span><span>📁 AI Editor</span><span class="sp"></span><span>Opus 5.5 · High</span><span class="s">↑</span></div></div>`);
  tlc.fromTo(q("#bar"), {{ opacity: 0, y: 30, filter: "blur(10px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.4, ease: "expo.out", immediateRender: false }}, S + 0.05);
  if (CH) popIn("#ch", S + 0.3);
  T.split("").forEach((c, i) => tlc.set(q(`#c${{i}}`), {{ opacity: 1 }}, A + i / CPS));"""
    return frag(css, '<div class="root" id="root">' + ('<div class="sh"></div>' if over else '') + '</div>', js)

def clip_pop(inner, at, dim=0.72, w=420, h=747):
    """over a full screen: the page dims and a 9:16 result pops up centred. inner = an image path or an html scene"""
    css = (f".dm {{ position:absolute; inset:0; background:rgba(4,5,8,{dim}); opacity:0; }}"
           f"\n.ph {{ position:absolute; left:{960 - w // 2}px; top:{540 - h // 2}px; width:{w}px; height:{h}px; border-radius:22px; overflow:hidden; opacity:0; box-shadow:0 0 0 2px rgba(255,255,255,0.2), 0 40px 90px rgba(0,0,0,0.6); font-family:Inter; }}"
           "\n.ph > img { width:100%; height:100%; object-fit:cover; }")
    body = f'<img src="{inner}" alt="" />' if inner.endswith((".jpg", ".png", ".webp")) else inner
    js = f"""
  tlc.fromTo(q("#dm"), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, immediateRender: false }}, {at});
  tlc.fromTo(q("#ph"), {{ opacity: 0, scale: 0.85, filter: "blur(14px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.45, ease: "expo.out", immediateRender: false }}, {at} + 0.05);
  out("#ph", E - 0.28); out("#dm", E - 0.28);"""
    return frag(css, f'<div id="root" style="position:absolute;inset:0"><div class="dm" id="dm"></div><div class="ph" id="ph">{body}</div></div>', js)

def side_clip(src, at, x=1300, y=170, w=420, h=747):
    """over the presenter: a 9:16 clip card on the right, over a dark shade"""
    css = (".sh { position:absolute; inset:0; background:linear-gradient(90deg, transparent 45%, rgba(3,4,8,0.85) 62%); opacity:0; }"
           f"\n.ph {{ position:absolute; left:{x}px; top:{y}px; width:{w}px; height:{h}px; border-radius:22px; overflow:hidden; opacity:0; box-shadow:0 0 0 2px rgba(255,255,255,0.2), 0 30px 70px rgba(0,0,0,0.6); }}"
           "\n.ph img { width:100%; height:100%; object-fit:cover; }")
    js = f"""
  tlc.fromTo(q("#sh"), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.35, immediateRender: false }}, S);
  tlc.fromTo(q("#ph"), {{ opacity: 0, x: 60, filter: "blur(12px)" }}, {{ opacity: 1, x: 0, filter: "blur(0px)", duration: 0.45, ease: "expo.out", immediateRender: false }}, {at});
  out("#root", E - 0.28);"""
    return frag(css, f'<div id="root" style="position:absolute;inset:0"><div class="sh" id="sh"></div><div class="ph" id="ph"><img src="{src}" alt="" /></div></div>', js)

def options_page(rows, click):
    """dark: 'Pick your favorite', rows of 4 option thumbs (html scenes); a cursor clicks one: click {row, col, at}"""
    css = (".root { position:absolute; inset:0; background:#121214; font-family:Inter; color:#F4F1EC; }"
           f"\n.ti {{ position:absolute; left:180px; top:90px; font-size:46px; font-weight:700; }} .ti i {{ color:{ACC}; }}"
           "\n.rl { position:absolute; left:180px; width:330px; font-size:24px; font-weight:600; line-height:1.35; opacity:0; color:#cfccc6; }"
           "\n.op { position:absolute; width:230px; height:409px; border-radius:16px; overflow:hidden; opacity:0; box-shadow:0 0 0 2px rgba(255,255,255,0.1); }"
           "\n.op .sc { position:absolute; left:0; top:0; width:420px; height:747px; transform:scale(0.5476); transform-origin:0 0; }"
           f"\n.op .pk {{ position:absolute; left:12px; bottom:12px; padding:6px 12px; border-radius:8px; background:rgba(0,0,0,0.6); font-size:16px; }} .op .rim {{ position:absolute; inset:0; border-radius:16px; box-shadow:inset 0 0 0 4px {ACC}; opacity:0; }}"
           "\n.cur { position:absolute; width:34px; height:34px; opacity:0; } .cur svg { width:34px; height:34px; }")
    js = f"""
  const R = {J(rows)}, CL = {J(click)};
  $("#root").innerHTML = `<div class="ti">Pick your <i>favorite</i></div>` + R.map((r, i) => `<div class="rl" id="rl${{i}}" style="top:${{230 + i * 440}}px">${{r.line}}</div>`
    + r.opts.map((o, k) => `<div class="op" id="o${{i}}_${{k}}" style="left:${{560 + k * 260}}px;top:${{180 + i * 440}}px"><div class="sc" style="filter:${{["none", "invert(0.92) hue-rotate(180deg)", "saturate(1.6) hue-rotate(-18deg) contrast(1.05)", "grayscale(1) contrast(1.2)"][k % 4]}}">${{o}}</div><span class="pk">Option ${{k + 1}}</span><i class="rim" id="rm${{i}}_${{k}}"></i></div>`).join("")).join("")
    + `<div class="cur" id="cur"><svg viewBox="0 0 24 24"><path d="M4 2 L4 19 L8.5 14.8 L11.4 21 L14 19.8 L11.2 13.8 L17 13.6 Z" fill="#fff" stroke="#111" stroke-width="1.4"/></svg></div>`;
  R.forEach((r, i) => {{ blurIn(`#rl${{i}}`, r.at, 0.3, 8); r.opts.forEach((o, k) => tlc.fromTo(q(`#o${{i}}_${{k}}`), {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "expo.out", immediateRender: false }}, r.at + 0.1 + k * 0.1)); }});
  if (CL) {{ const x = 560 + CL.col * 260 + 150, y = 180 + CL.row * 440 + 220;
    tlc.fromTo(q("#cur"), {{ opacity: 0, x: x + 300, y: y + 250 }}, {{ opacity: 1, x, y, duration: 0.6, ease: "power2.out", immediateRender: false }}, CL.at - 0.6);
    tlc.fromTo(q(`#rm${{CL.row}}_${{CL.col}}`), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2, immediateRender: false }}, CL.at);
    tlc.fromTo(q(`#o${{CL.row}}_${{CL.col}}`), {{ scale: 1 }}, {{ scale: 0.95, duration: 0.1, yoyo: true, repeat: 1, immediateRender: false }}, CL.at); }}"""
    return frag(css, '<div class="root" id="root"></div>', js)

# small 9:16 html scenes for the short's animations (shown as results in the plan and options pages)
def scene(kind, photo=None):
    base = "width:100%;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;font-family:Inter;text-align:center;"
    lightbg = "background:radial-gradient(60% 45% at 50% 42%,#ffffff 0%,#e4e1dc 75%,#d2cfc9 100%);color:#151515;"
    if kind == "clapper":
        return (f'<div style="{base}{lightbg}position:relative"><div style="position:absolute;inset:0;background:radial-gradient(45% 30% at 50% 55%,rgba(210,40,45,0.25),transparent)"></div>'
                '<div style="font-family:Newsreader,serif;font-style:italic;font-size:30px;color:#555">most people think</div><div style="font-size:44px;font-weight:900;letter-spacing:-0.03em">posting every day</div>'
                '<div style="font-size:150px;margin:10px 0">🎬</div><div style="font-size:26px;color:#555">is filming</div><div style="font-size:52px;font-weight:900;color:#fff;background:#d0202a;padding:2px 14px;letter-spacing:-0.02em">from scratch</div></div>')
    if kind == "hourglass":
        note = lambda t, x, y, r: f'<div style="position:absolute;left:{x}%;top:{y}%;transform:rotate({r}deg);background:#f7e27a;padding:10px 14px;font-size:22px;font-weight:700;box-shadow:0 6px 14px rgba(0,0,0,0.2)">{t}</div>'
        return (f'<div style="{base}{lightbg}position:relative">' + note("ideas", 8, 24, -6) + note("scripts", 64, 30, 5) + note("filming", 8, 47, 4) +
                '<div style="font-size:170px">⏳</div><div style="font-family:Newsreader,serif;font-size:58px;color:#d0202a;font-weight:700">One Video</div></div>')
    if kind == "thirty":
        return (f'<div style="{base}{lightbg}"><div style="font-size:24px;color:#666">▶ a month of content</div><div style="font-size:230px;font-weight:900;letter-spacing:-0.06em;line-height:1;'
                'background:linear-gradient(135deg,#222 0%,#555 40%,#222 70%);-webkit-background-clip:text;color:transparent">30</div><div style="font-size:42px;font-weight:900">days of content</div><div style="font-size:24px;color:#666;margin-top:6px">on Instagram</div></div>')
    if kind == "top5":
        row = lambda n: f'<div style="display:flex;align-items:center;gap:12px;width:80%;margin:6px 0"><b style="font-size:26px;width:24px">{n}</b><div style="width:90px;height:52px;border-radius:6px;background:#2a2a2a"></div><div style="flex:1;height:12px;border-radius:6px;background:#cfcac3"></div></div>'
        return (f'<div style="{base}background:#fbfaf8;color:#151515"><div style="font-size:40px;font-weight:900;border:4px solid #d0202a;border-radius:50%;padding:10px 30px;margin-bottom:20px">Your top 5</div>' + "".join(row(n) for n in range(1, 6)) + '</div>')
    if kind == "step3":
        return (f'<div style="{base}background:#fbfaf8;color:#151515"><div style="font-size:28px;color:#888">Step three</div><div style="font-size:58px;font-weight:900;letter-spacing:-0.03em;line-height:1.05">Cut each<br>moment</div>'
                '<div style="margin-top:20px;font-size:26px;color:#fff;background:#d0202a;padding:4px 14px;font-weight:800">its own reel</div></div>')
    if kind == "glass":
        bg = f'<img src="{photo}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover" />' if photo else ""
        return (f'<div style="{base}background:#0d0d10;color:#F4F1EC;position:relative;justify-content:flex-end;padding-bottom:70px;box-sizing:border-box">{bg}<div style="position:relative;width:84%;padding:26px;border-radius:24px;background:linear-gradient(135deg,rgba(5,5,7,0.92),rgba(42,43,49,0.86));box-shadow:inset 0 0 0 2px rgba(255,255,255,0.18);text-align:left">'
                '<div style="font-size:20px;color:#aaa">Moment 1</div><div style="font-size:30px;font-weight:700;margin-top:6px">You disagree with common advice</div></div></div>')
    if kind == "capture":
        return (f'<div style="{base}background:#151515;color:#fff"><div style="font-size:74px;font-weight:900;letter-spacing:-0.04em">CAPTURE</div><div style="font-size:24px;color:#aaa;margin-top:10px">DM me the word</div></div>')
    if kind == "reels":
        ph = lambda x, r, c: f'<div style="position:absolute;left:{x}%;top:22%;width:30%;height:52%;transform:rotate({r}deg);border-radius:14px;background:linear-gradient(160deg,{c});box-shadow:0 14px 30px rgba(0,0,0,0.35);display:flex;align-items:center;justify-content:center;color:#fff;font-size:34px">▶</div>'
        return (f'<div style="{base}background:radial-gradient(70% 60% at 50% 45%,#2a2b31,#0d0d10);color:#F4F1EC;position:relative">' + ph(8, -8, "#3a3f8f,#1b1d40") + ph(35, 0, "#8f3a3a,#401b1b") + ph(62, 8, "#3a8f6b,#1b402f") +
                '<div style="position:absolute;bottom:12%;font-size:34px;font-weight:800">my own Reels</div></div>')
    raise ValueError(kind)

def timer(start_at, end_at, to_min, x=1300, y=230):
    """over the presenter: a glass countdown ring counting 00:00 -> to_min:00 (seek-safe: stepped labels)"""
    css = ("#tm { position:absolute; left:%dpx; top:%dpx; width:300px; height:300px; border-radius:40px; opacity:0; font-family:Inter; color:#F4F1EC; %s }"
           "\n#tm svg { position:absolute; left:30px; top:30px; } .lb { position:absolute; inset:0; display:grid; place-items:center; font-size:64px; font-weight:300; font-variant-numeric:tabular-nums; }"
           "\n.lb span { grid-area:1/1; opacity:0; }") % (x, y, GLASS)
    js = f"""
  const A = {start_at}, B = {end_at}, M = {to_min}, N = 24;
  let h = ""; for (let k = 0; k <= N; k++) {{ const mm = Math.round(M * 60 * k / N); h += `<span id="l${{k}}">${{String(Math.floor(mm / 60)).padStart(2, "0")}}:${{String(mm % 60).padStart(2, "0")}}</span>`; }}
  $("#lbs").innerHTML = h;
  popIn("#tm", S + 0.05);
  for (let k = 0; k <= N; k++) {{ const t = A + (B - A) * k / N; tlc.set(q(`#l${{k}}`), {{ opacity: 1 }}, t); if (k) tlc.set(q(`#l${{k - 1}}`), {{ opacity: 0 }}, t); }}
  tlc.set(q("#l0"), {{ opacity: 1 }}, S);
  tlc.fromTo(q("#arc"), {{ strokeDashoffset: 691 }}, {{ strokeDashoffset: 0, duration: B - A, ease: "none", immediateRender: false }}, A);
  out("#tm", E - 0.25, 0.25);"""
    return frag(css, f'<div id="tm"><svg width="240" height="240"><circle cx="120" cy="120" r="110" fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="8"/><circle id="arc" cx="120" cy="120" r="110" fill="none" stroke="{ACC}" stroke-width="8" stroke-linecap="round" stroke-dasharray="691" transform="rotate(-90 120 120)"/></svg><div class="lb" id="lbs"></div></div>', js)

def chat_card(msgs):
    """brand bg: a Claude-style chat window, messages appearing: [{who: user|claude, text, at}]"""
    css = (f".root {{ position:absolute; inset:0; background:{BG}; font-family:Inter; }}"
           "\n.win { position:absolute; left:300px; top:90px; width:1320px; height:900px; border-radius:22px; background:#F5F3EF; box-shadow:0 30px 80px rgba(0,0,0,0.5); overflow:hidden;"
           " display:flex; flex-direction:column; gap:34px; padding:70px 90px; box-sizing:border-box; }"
           "\n.msg { max-width:760px; font-size:28px; line-height:1.45; opacity:0; color:#1f1e1c; }"
           "\n.msg.user { align-self:flex-end; padding:16px 24px; border-radius:20px; background:#E9E5DE; } .msg.claude { align-self:flex-start; }"
           "\n.msg.claude::before { content:'✳'; color:#D97757; margin-right:12px; }")
    js = f"""
  const MS = {J(msgs)};
  $("#win").innerHTML = MS.map((m, i) => `<div class="msg ${{m.who}}" id="m${{i}}">${{m.text}}</div>`).join("");
  tlc.fromTo(q("#win"), {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "expo.out", immediateRender: false }}, S + 0.05);
  MS.forEach((m, i) => blurIn(`#m${{i}}`, m.at, 0.3, 14));"""
    return frag(css, '<div class="root"><div class="win" id="win"></div></div>', js)

def file_list(title, rows, dark=True):
    """a dark file browser list: rows [{name, kind, at?, hl?}]; a row with hl lights blue on its time"""
    css = (".root { position:absolute; inset:0; background:#0e0e10; font-family:Inter; color:#e8e8ea; }"
           "\n.win { position:absolute; left:250px; top:90px; width:1420px; height:900px; border-radius:16px; background:#1e1e21; box-shadow:0 30px 80px rgba(0,0,0,0.5); overflow:hidden; }"
           "\n.tb { height:56px; display:flex; align-items:center; padding:0 22px; gap:10px; background:#252528; font-size:20px; font-weight:600; } .tb i { width:13px; height:13px; border-radius:50%; display:inline-block; }"
           "\n.sd { position:absolute; left:0; top:56px; bottom:0; width:260px; background:#1a1a1d; padding:20px; font-size:18px; color:#9a9aa0; line-height:2.2; }"
           "\n.r { position:absolute; left:290px; right:30px; height:46px; display:flex; align-items:center; gap:16px; font-size:22px; padding:0 14px; border-radius:8px; opacity:0; }"
           "\n.r .k { margin-left:auto; color:#8a8a90; font-size:18px; } .hl { position:absolute; inset:0; border-radius:8px; background:#2f6bdc; opacity:0; z-index:-1; }")
    js = f"""
  const T = {J(title)}, R = {J(rows)};
  $("#win").innerHTML = `<div class="tb"><i style="background:#ff5f57"></i><i style="background:#febc2e"></i><i style="background:#28c840"></i><span style="margin-left:14px">${{T}}</span></div>
    <div class="sd">Favorites<br>Desktop<br>Documents<br>Downloads<br>AI Editor</div>`
    + R.map((r, i) => `<div class="r" id="r${{i}}" style="top:${{80 + i * 50}}px"><i class="hl" id="h${{i}}"></i>${{r.icon || "📁"}} ${{r.name}}<span class="k">${{r.kind || ""}}</span></div>`).join("");
  tlc.fromTo(q("#win"), {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "expo.out", immediateRender: false }}, S + 0.05);
  R.forEach((r, i) => {{ tlc.fromTo(q(`#r${{i}}`), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2, immediateRender: false }}, r.at ?? S + 0.2 + i * 0.04);
    if (r.hl) {{ tlc.fromTo(q(`#h${{i}}`), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15, immediateRender: false }}, r.hl); tlc.to(q(`#h${{i}}`), {{ opacity: 0, duration: 0.2 }}, r.hl + 0.9); }} }});"""
    return frag(css, '<div class="root"><div class="win" id="win"></div></div>', js)

def doc_page(title, bullets):
    """a dark text document: title, bullets [{b: bold lead, t: rest, at}] writing in"""
    css = ("\n.root { position:absolute; inset:0; background:#151517; font-family:Inter; color:#e8e6e1; }"
           "\n.pg { position:absolute; left:300px; top:110px; width:1320px; } .pg h1 { font-size:54px; font-weight:600; margin:0 0 10px; letter-spacing:-0.02em; } .pg h2 { font-size:30px; color:#9b9893; font-weight:500; margin:0 0 40px; }"
           "\n.bl { font-size:34px; line-height:1.45; margin:0 0 26px 30px; opacity:0; position:relative; } .bl::before { content:'•'; position:absolute; left:-30px; } .bl b { color:#fff; }")
    js = f"""
  const BL = {J(bullets)};
  $("#pg").insertAdjacentHTML("beforeend", BL.map((b, i) => `<div class="bl" id="b${{i}}"><b>${{b.b}}</b> ${{b.t || ""}}</div>`).join(""));
  tlc.fromTo(q("#pg"), {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "expo.out", immediateRender: false }}, S + 0.05);
  BL.forEach((b, i) => blurIn(`#b${{i}}`, b.at, 0.3, 10));"""
    return frag(css, f'<div class="root"><div class="pg" id="pg"><h1>{title}</h1><h2>1. The method</h2></div></div>', js)

def families(fams):
    """brand bg: three glass cards, each with a header and a little drawing of its sound: [{name, sub, kind: whoosh|ticks|riser, at}]"""
    css = (f".root {{ position:absolute; inset:0; background:{BG}; font-family:Inter; color:#F4F1EC; }}"
           "\n.f { position:absolute; top:300px; width:480px; opacity:0; text-align:center; } .f h3 { font-size:44px; margin:0 0 10px; font-weight:600; } .f p { font-size:22px; color:rgba(255,255,255,0.6); margin:0 0 26px; min-height:60px; }"
           "\n.f .cd { height:300px; border-radius:28px; " + GLASS + " position:relative; overflow:hidden; }")
    draw = {"whoosh": '<svg width="480" height="300"><path d="M60 250 C 200 245, 330 200, 420 60" stroke="url(#gw)" stroke-width="10" fill="none" stroke-linecap="round"/><defs><linearGradient id="gw"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#FCA458"/></linearGradient></defs></svg>',
            "ticks": '<svg width="480" height="300"><g stroke-width="10" stroke-linecap="round"><line x1="170" y1="110" x2="170" y2="190" stroke="#fff"/><line x1="240" y1="90" x2="240" y2="210" stroke="#FCA458"/><line x1="310" y1="110" x2="310" y2="190" stroke="#fff"/></g></svg>',
            "riser": '<svg width="480" height="300"><path d="' + " ".join(f"M{60 + i * 12} {150 - (i ** 1.6) * 0.9} L{60 + i * 12} {150 + (i ** 1.6) * 0.9}" for i in range(26)) + '" stroke="rgba(255,255,255,0.85)" stroke-width="5"/><rect x="380" y="40" width="14" height="220" rx="7" fill="#FCA458"/></svg>'}
    js = f"""
  const F = {J([{**f, "svg": draw[f["kind"]]} for f in fams])};
  $("#root").innerHTML = F.map((f, i) => `<div class="f" id="f${{i}}" style="left:${{180 + i * 540}}px"><h3>${{f.name}}</h3><p>${{f.sub}}</p><div class="cd">${{f.svg}}</div></div>`).join("");
  F.forEach((f, i) => tlc.fromTo(q(`#f${{i}}`), {{ opacity: 0, y: 40, filter: "blur(12px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.45, ease: "expo.out", immediateRender: false }}, f.at));"""
    return frag(css, '<div class="root" id="root"></div>', js)

def timeline_card(clips, video_src=None, title="Sequence 01"):
    """a generic dark editor: a player on top, tracks below; clips [{track, x0, x1, color, at, label?}] appear on their times"""
    css = (".root { position:absolute; inset:0; background:#101012; font-family:Inter; color:#ddd; }"
           "\n.pl { position:absolute; left:760px; top:50px; width:400px; height:500px; border-radius:10px; overflow:hidden; background:#000; } .pl img { width:100%; height:100%; object-fit:cover; }"
           "\n.tk { position:absolute; left:80px; right:80px; height:70px; border-top:1px solid #2a2a2e; } .tk span { position:absolute; left:10px; top:22px; font-size:16px; color:#777; }"
           "\n.cl { position:absolute; height:52px; border-radius:6px; opacity:0; font-size:14px; padding:6px 8px; box-sizing:border-box; color:#fff; overflow:hidden; white-space:nowrap; }"
           "\n.ph { position:absolute; top:590px; bottom:40px; width:2px; background:#4a90ff; }")
    js = f"""
  const CL = {J(clips)}, VS = {J(video_src)};
  const names = ["V1", "A1 voice", "A2 music", "A3 whooshes", "A4 textures", "A5 risers"];
  $("#root").innerHTML = (VS ? `<div class="pl"><img src="${{VS}}" alt="" /></div>` : "") + names.map((n, i) => `<div class="tk" style="top:${{600 + i * 72}}px"><span>${{n}}</span></div>`).join("")
    + CL.map((c, i) => `<div class="cl" id="c${{i}}" style="left:${{200 + c.x0 * 1560}}px;width:${{(c.x1 - c.x0) * 1560}}px;top:${{610 + c.track * 72}}px;background:${{c.color}}">${{c.label || ""}}</div>`).join("") + `<div class="ph" id="ph" style="left:200px"></div>`;
  CL.forEach((c, i) => tlc.fromTo(q(`#c${{i}}`), {{ opacity: 0, scaleX: 0.6 }}, {{ opacity: 1, scaleX: 1, duration: 0.25, ease: "power2.out", immediateRender: false }}, c.at ?? S + 0.1));
  tlc.fromTo(q("#ph"), {{ x: 0 }}, {{ x: 1500, duration: E - S, ease: "none", immediateRender: false }}, S);"""
    return frag(css, '<div class="root" id="root"></div>', js)

def xml_card(head, rows):
    """brand bg: a dark glass card 'What is an XML file?': rows [{k, v, at}] typed in"""
    css = (f".root {{ position:absolute; inset:0; background:{BG}; font-family:Inter; color:#F4F1EC; }}"
           "\n.cd { position:absolute; left:360px; top:150px; width:1200px; height:700px; border-radius:30px; padding:60px 70px; box-sizing:border-box; " + GLASS + " }"
           f"\n.cd h2 {{ font-size:60px; margin:0; font-weight:700; letter-spacing:-0.02em; }} .cd h2 i {{ color:{ACC}; font-style:normal; }}"
           f"\n.cd .sb {{ font-size:30px; color:#cfccc6; margin:14px 0 50px; opacity:0; }} .cd .sb b {{ color:{ACC}; }}"
           "\n.rw { display:flex; justify-content:space-between; font-size:30px; padding:16px 18px; border-radius:10px; opacity:0; } .rw .v { font-weight:700; } .rw .v.o { color:#FCA458; }")
    js = f"""
  const HX = {J(head)}, R = {J(rows)};
  $("#cd").innerHTML = `<h2>${{HX.title}}</h2><div class="sb" id="sb">${{HX.sub}}</div>` + R.map((r, i) => `<div class="rw" id="r${{i}}"><span>${{r.k}}</span><span class="v${{i === 0 ? " o" : ""}}">${{r.v}}</span></div>`).join("");
  tlc.fromTo(q("#cd"), {{ opacity: 0, y: 40, filter: "blur(12px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.45, ease: "expo.out", immediateRender: false }}, S + 0.05);
  blurIn("#sb", HX.sub_at, 0.3, 8);
  R.forEach((r, i) => blurIn(`#r${{i}}`, r.at, 0.3, 10));"""
    return frag(css, '<div class="root"><div class="cd" id="cd"></div></div>', js)

def menu_path(items):
    """a dark app menu: File ▸ Export ▸ Final Cut Pro XML, each level opening on its word: [{label, at}] (3 levels)"""
    css = (".root { position:absolute; inset:0; background:#101012; font-family:Inter; color:#e6e6e8; }"
           "\n.mb { position:absolute; left:0; right:0; top:0; height:54px; background:#1d1d20; display:flex; align-items:center; gap:34px; padding:0 40px; font-size:22px; }"
           "\n.mn { position:absolute; width:380px; padding:10px; border-radius:12px; background:#26262a; box-shadow:0 20px 50px rgba(0,0,0,0.6); opacity:0; font-size:22px; }"
           "\n.mn div { height:44px; display:flex; align-items:center; padding:0 14px; border-radius:8px; color:#bbb; } .mn div.on { background:#2f6bdc; color:#fff; }")
    js = f"""
  const I = {J(items)};
  $("#root").innerHTML = `<div class="mb"><b>Editor</b><span id="mf">File</span><span>Edit</span><span>Clip</span><span>Sequence</span><span>Window</span></div>
    <div class="mn" id="m0" style="left:120px;top:60px"><div>New</div><div>Open Project…</div><div>Save</div><div>Save As…</div><div class="on">Export</div><div>Project Settings</div></div>
    <div class="mn" id="m1" style="left:510px;top:280px"><div>Media…</div><div>Captions…</div><div>EDL…</div><div class="on">Final Cut Pro XML…</div><div>AAF…</div></div>`;
  tlc.fromTo(q("#mf"), {{ color: "#e6e6e8" }}, {{ color: "#4a90ff", duration: 0.15, immediateRender: false }}, I[0].at);
  tlc.fromTo(q("#m0"), {{ opacity: 0, y: -8 }}, {{ opacity: 1, y: 0, duration: 0.18, immediateRender: false }}, I[0].at + 0.1);
  tlc.fromTo(q("#m1"), {{ opacity: 0, x: -8 }}, {{ opacity: 1, x: 0, duration: 0.18, immediateRender: false }}, I[1].at);
  tlc.fromTo(q("#m1 .on"), {{ scale: 1 }}, {{ scale: 1.04, duration: 0.15, yoyo: true, repeat: 1, immediateRender: false }}, I[2].at);"""
    return frag(css, '<div class="root" id="root"></div>', js)
