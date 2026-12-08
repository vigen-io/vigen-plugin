# What a live koi frame shows on top of the lipsynced take, synced to the words: the frame is a finished short,
# and it does what the line is talking about (captions in the described style on a "captions" line, a glass card
# popping in on "pop up", a viewfinder on a raw take, an animation taking the frame over on "off camera").
#
#   fx_card(fx, words, w, h, start, end, layout)  -> a viz-cards html fragment (transparent, the frame's size)
#
# fx: list of effects (dicts), applied in order; times on the video clock:
#   {"kind": "captions", "keys": ["word", …], "hide": [[a, b], …]}   two-word captions (never across a sentence or
#        clause), white, no punctuation, sliding up with a blur and a fade on the first word (lead 0.12 s), right
#        under the chin; keys in the accent; none inside `hide` windows or while a card shows the same words
#   {"kind": "glass", "text": "…", "at": t, "until": t, "w": 0.78, "x": 0.5, "y": 0.74, "moves": [{"at": t, "x": fx, "y": fy}], "pulse": t}
#        a dark glass card (the template's on-screen animation) popping in on the chest, never on the face;
#        moves = where it travels (fractions of the frame), pulse = it lands (a press on the word)
#   {"kind": "rec"}                     camera viewfinder: corner marks, blinking REC (raw takes)
#   {"kind": "takeover", "src": img, "at": t}   a full-screen animation takes the frame (blur in), till the end
import json, re

ACC = "#FCA458"
FONT = '@font-face { font-family: "Inter"; font-weight: 100 900; src: url("assets/fonts/Inter.ttf"); }'
LEAD = 0.12


def chunks(words, start, end):
    ws = [w for w in words if start - 0.02 <= w["start"] < end - 0.15]
    out, cur = [], []
    for w in ws:
        cur.append(w)
        if len(cur) == 2 or re.search(r"[.,!?;:]$", w["text"]): out.append(cur); cur = []
    if cur: out.append(cur)
    return out


def norm(t): return re.sub(r"[^\w'’$%-]", "", t).strip("-").lower()


def fx_card(fx, words, w, h, start, end, layout):
    S, E = start, end
    css = [FONT, f".fx {{ position:absolute; inset:0; overflow:hidden; font-family:Inter; }}"]
    html, js = [], []
    glass = [f for f in fx if f["kind"] == "glass"]
    neck = layout.get("neckY", 0.42)
    fs = round(w * 0.088)                                # caption size from the frame's width
    for f in fx:
        k = f["kind"]
        if k == "captions":
            keys = {x.lower() for x in f.get("keys", [])}
            hide = [tuple(x) for x in f.get("hide", [])]
            top = round(h * (neck + 0.075))
            css.append(f".cp {{ position:absolute; left:4%; right:4%; top:{top}px; text-align:center; color:#fff; font-weight:800; font-size:{fs}px; "
                       f"line-height:1.05; letter-spacing:-0.01em; text-transform:uppercase; opacity:0; text-shadow:0 2px 10px rgba(0,0,0,0.55); white-space:nowrap; }}"
                       f" .cp span {{ display:inline-block; margin:0 0.13em; }} .cp .k {{ color:{ACC}; }}")
            cs = chunks(words, S, E)
            for i, c in enumerate(cs):
                a = max(S, c[0]["start"] - LEAD)
                b = min(E, (cs[i + 1][0]["start"] - LEAD) if i + 1 < len(cs) else c[-1]["end"] + 0.35)
                said = {norm(x["text"]) for x in c}
                if any(a0 <= c[0]["start"] < b0 for a0, b0 in hide): continue
                if any(g["at"] - 0.05 <= c[0]["start"] < g.get("until", E) and said & {norm(t) for t in g.get("text", "").split()} for g in glass): continue
                if b - a < 0.12: continue
                txt = "".join(f'<span class="{"k" if norm(x["text"]) in keys else "n"}">{norm(x["text"])}</span>' for x in c)   # spans with margins: the card wrapper collapses spaces
                html.append(f'<div class="cp" id="c{i}">{txt}</div>')
                js.append(f'tlc.fromTo(q("#c{i}"), {{ opacity: 0, y: {round(fs * 0.45)}, filter: "blur(6px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.16, ease: "power2.out", immediateRender: false }}, {a:.3f});'
                          f'tlc.set(q("#c{i}"), {{ opacity: 0 }}, {b:.3f});')
        elif k == "glass":
            i = len([x for x in html if 'class="gl"' in x])
            gw = round(w * f.get("w", 0.78)); gh = round(h * 0.15)
            x0 = f.get("x", 0.5); y0 = f.get("y", 0.74)
            css.append(f".gl {{ position:absolute; width:{gw}px; height:{gh}px; margin-left:-{gw // 2}px; margin-top:-{gh // 2}px; border-radius:{round(gh * 0.28)}px; opacity:0; overflow:hidden; "
                       "background:linear-gradient(135deg, rgba(10,10,14,0.92), rgba(52,52,60,0.78)); box-shadow: inset 0 0 0 1.5px rgba(255,255,255,0.18), 0 12px 30px rgba(0,0,0,0.5); "
                       f"display:flex; align-items:center; justify-content:center; color:#fff; font-weight:800; font-size:{round(gh * 0.36)}px; letter-spacing:-0.01em; text-transform:uppercase; }}"
                       ".gl .sw { position:absolute; top:-20%; bottom:-20%; width:30%; left:-40%; background:linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.28), rgba(255,255,255,0)); transform:skewX(-18deg); }")
            html.append(f'<div class="gl" id="g{i}" style="left:{x0 * 100:.1f}%;top:{y0 * 100:.1f}%"><span>{f.get("text", "")}</span><i class="sw"></i></div>')
            js.append(f'tlc.fromTo(q("#g{i}"), {{ opacity: 0, scale: 0.6, filter: "blur(8px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.42, ease: "back.out(1.6)", immediateRender: false }}, {f["at"]:.3f});'
                      f'tlc.fromTo(q("#g{i} .sw"), {{ left: "-40%" }}, {{ left: "120%", duration: 0.7, ease: "power2.inOut", immediateRender: false }}, {f["at"] + 0.35:.3f});')
            for m in f.get("moves", []):
                js.append(f'tlc.to(q("#g{i}"), {{ left: "{m["x"] * 100:.1f}%", top: "{m["y"] * 100:.1f}%", duration: 0.5, ease: "power3.inOut" }}, {m["at"]:.3f});')
            if f.get("pulse"):
                js.append(f'tlc.fromTo(q("#g{i}"), {{ scale: 1 }}, {{ scale: 0.9, duration: 0.09, ease: "power2.in", yoyo: true, repeat: 1, immediateRender: false }}, {f["pulse"]:.3f});'
                          f'tlc.fromTo(q("#g{i}"), {{ boxShadow: "inset 0 0 0 1.5px rgba(255,255,255,0.18), 0 12px 30px rgba(0,0,0,0.5)" }}, {{ boxShadow: "inset 0 0 0 3px {ACC}, 0 12px 30px rgba(0,0,0,0.5)", duration: 0.15, immediateRender: false }}, {f["pulse"]:.3f});')
            if f.get("until") and f["until"] < E - 0.05:
                js.append(f'tlc.fromTo(q("#g{i}"), {{ opacity: 1, filter: "blur(0px)" }}, {{ opacity: 0, filter: "blur(8px)", duration: 0.22, ease: "power2.in", immediateRender: false }}, {f["until"] - 0.22:.3f});')
        elif k == "rec":
            m = round(w * 0.06); L = round(w * 0.09); t = max(2, round(w / 160))
            css.append(f".vf i {{ position:absolute; width:{L}px; height:{L}px; border-color:rgba(255,255,255,0.85); border-style:solid; border-width:0; }}"
                       f".rec {{ position:absolute; left:{m + t + 6}px; top:{m + t + 6}px; display:flex; align-items:center; gap:{round(w * 0.015)}px; color:#fff; font-weight:700; font-size:{round(w * 0.045)}px; letter-spacing:0.04em; text-shadow:0 1px 4px rgba(0,0,0,0.6); }}"
                       f".rec b {{ width:{round(w * 0.035)}px; height:{round(w * 0.035)}px; border-radius:50%; background:#ff3b30; }}"
                       f".tc {{ position:absolute; right:{m + t + 6}px; top:{m + t + 6}px; color:#fff; font-weight:600; font-size:{round(w * 0.04)}px; font-variant-numeric:tabular-nums; text-shadow:0 1px 4px rgba(0,0,0,0.6); }}")
            html.append(f'<div class="vf"><i style="left:{m}px;top:{m}px;border-left-width:{t}px;border-top-width:{t}px"></i><i style="right:{m}px;top:{m}px;border-right-width:{t}px;border-top-width:{t}px"></i>'
                        f'<i style="left:{m}px;bottom:{m}px;border-left-width:{t}px;border-bottom-width:{t}px"></i><i style="right:{m}px;bottom:{m}px;border-right-width:{t}px;border-bottom-width:{t}px"></i></div>'
                        f'<div class="rec"><b id="rb"></b>REC</div><div class="tc">4K · 30</div>')
            n = int((E - S) / 0.5) + 1
            js.append(f'for (let k = 0; k < {n}; k++) tlc.set(q("#rb"), {{ opacity: k % 2 ? 0.15 : 1 }}, {S:.3f} + k * 0.5);')
        elif k == "takeover":
            css.append(".to { position:absolute; inset:0; opacity:0; } .to img { width:100%; height:100%; object-fit:cover; display:block; }")
            html.append(f'<div class="to" id="to"><img src="{f["src"]}" alt="" /></div>')
            js.append(f'tlc.fromTo(q("#to"), {{ opacity: 0, scale: 1.12, filter: "blur(14px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.35, ease: "power2.out", immediateRender: false }}, {f["at"]:.3f});'
                      f'tlc.fromTo(q("#to img"), {{ scale: 1 }}, {{ scale: 1.06, duration: {max(0.5, E - f["at"]):.2f}, ease: "none", immediateRender: false }}, {f["at"]:.3f});')
    HELP = ('const tlc = { fromTo: (a, b, c, t) => tl.fromTo(a, b, c, Math.max(S, t)), to: (a, b, t) => tl.to(a, b, Math.max(S, t)), set: (a, b, t) => tl.set(a, b, Math.max(S, t)) };\n'
            'const q = (s) => CARD + " " + s;')
    return f"<style>\n" + "\n".join(css) + f"\n</style>\n<div class=\"fx\">\n" + "\n".join(html) + f"\n</div>\n<script>\n{HELP}\n" + "\n".join(js) + "\n</script>\n"
