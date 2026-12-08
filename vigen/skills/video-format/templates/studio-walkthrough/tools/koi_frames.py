# Koi frames for the studio-walkthrough template (rules learned on claude-editor-walkthrough, 2026-12-03):
# - the koi is never a still: every frame of it in a card gets a muted video panel on top of the still;
# - a single frame while the koi talks (`live` card ids, or (card id, still) pairs in `live_srcs`) is the live plate
#   at the same moment (mediaStart = panel start), cropped on the face, so the mouth says what is heard;
# - a video takes its tile's place: the still under it is hidden (nothing shows through as it comes or goes), it
#   comes in when the tile does (a blur-in like the tile's) and leaves with the card (its own exit: blur when the card
#   blurs out, else cut on the card's last frame);
# - in a scene of several frames, one (`pick`: card id -> index) is the live take with a ring in the accent; the
#   others are clips of the koi's own reel (`stills` maps each still to its clip) at different offsets;
# - an options page (cardlib.options_page) gets the live take on the option that is clicked.
# mark_pips(): full scenes without the koi (cards and demo UIs, >= 3.5 s, not chapter cards) get `pip: true`: the shots skill
# then adds the live picture-in-picture (the presenter shrinks into the corner, zoomed on the face).
import json

def add_koi_frames(panels, cards, seams, stills, live=(), pick=None, live_srcs=(), ring="#FCA458", plate="assets/talking.mp4", focus="49.7% 40%", reel_len=52.6, lens=None,
                   fx=None, words=None, layout=None, fx_default=({"kind": "captions"},)):
    # stills: thumbnail -> the clip that plays over it (the koi's reel, or other creators' CC BY shorts);
    # lens: clip -> its length in s when it isn't the reel (clips start at varied offsets inside it)
    import re, json
    pick = pick or {}; KOI_STILLS = stills; REEL_LEN = reel_len; SEAMS = seams; LENS = lens or {}
    vk = [0]
    def ms_for(dur, src=None):
        vk[0] += 1; L = LENS.get(src, REEL_LEN); ms = (3.0 + 8.7 * vk[0]) % max(1.0, L * 0.84)
        return round(max(0.0, min(ms, L - dur - 0.1)), 2)
    # a single frame of the koi while it talks is the live plate (the lipsynced take at the same moment, cropped to
    # 9:16 on the face): the mouth says what the viewer hears. Rows, grids, results and players stay reel clips.
    LIVE = set(live)
    # in a scene of several frames, one is the live take, ringed: the line being said plays in it
    PICK = dict(pick)
    HIDE = {}   # card id -> CSS selectors of what the videos cover (hidden in the card)
    def card_out(cid, h):
        # the video leaves the way its card does: a blur when the card blurs out (its panel, or its own root fade)
        return "blur" if pmap[cid].get("out") == "blur" or 'out("#root"' in h else "cut"
    # a card's own entrance (shots panel `in`): a video waits for it to finish, else it sits in place while the card
    # still rises or blurs in around it
    IN_DUR = {"rise": 0.46, "blur": 0.36, "fade": 0.3, "pop": 0.42, "drop": 0.42, "whip": 0.36, "swing": 0.26}
    def add(cid, src, at, end, x, y, w, h, r, inn="blur", k=None, out=None, sel=None, html=""):
        at = max(at, pmap[cid]["start"] + IN_DUR.get(pmap[cid].get("in", "cut"), 0))
        if end - at < 0.4: return
        picked = k is not None and PICK.get(cid) == k
        live = cid in LIVE or (cid, src) in set(live_srcs) or picked
        p = {"id": f"{cid}-v{vk[0]}", "src": plate if live else KOI_STILLS[src], "start": round(at, 2), "end": round(end, 2), "layout": "over",
             "in": inn, "out": out or card_out(cid, html), "rect": {"x": round(x), "y": round(y), "w": round(w), "h": round(h), "r": r}}
        if picked: p["ring"] = ring
        if live: p["mediaStart"] = round(at, 3); p["focus"] = focus; vk[0] += 1
        else: p["mediaStart"] = ms_for(end - at, KOI_STILLS[src])
        panels.append(p)
        HIDE.setdefault(cid, set()).add(sel or f'img[src="{src}"]')
    pmap = {p["id"]: p for p in panels}
    for c in cards:
        h = open(c["file"]).read(); end = pmap[c["id"]]["end"]
        J = lambda name: json.loads(re.search(rf"const (?:[A-Z]+ = .*?, )?{name} = (\[.*?\]|\{{.*?\}}|null)(?:,|;)", h).group(1)) if re.search(rf"{name} = ", h) else None
        m_stage = re.search(r"const HEAD = (.*?), IT = (\[.*?\]), GAP = (\d+), MID = (\d+)", h)
        if m_stage:
            it = json.loads(m_stage.group(2)); gap, mid = int(m_stage.group(3)), int(m_stage.group(4))
            x = (1920 - (sum(i["w"] for i in it) + gap * (len(it) - 1))) / 2
            for k, i in enumerate(it):
                if i["src"] in KOI_STILLS:
                    lv = (c["id"], i["src"]) in set(live_srcs) and i.get("mark") is None and any(o.get("mark") for o in it)
                    mk = next((o["mark"] for o in it if o.get("mark")), None)
                    # the raw take dims away when the edited one is marked: it fades out there (its tile is empty)
                    add(c["id"], i["src"], i["at"], mk if lv else end, x, mid - i["h"] / 2, i["w"], i["h"], 18, k=k, out="fade" if lv else None, html=h)
                x += i["w"] + gap
            continue
        m_band = re.search(r"const IT = (\[.*?\]), Y = (\d+), HH = (\d+), G = (\d+);", h)
        if m_band:
            it = json.loads(m_band.group(1)); Y, HH, G = map(int, m_band.group(2, 3, 4))
            w = round(HH * 9 / 16); rowW = len(it) * w + (len(it) - 1) * G
            for k, i in enumerate(it):
                big = 1.15 if k == len(it) // 2 else 1
                add(c["id"], i["src"], i["at"], end, (1920 - rowW) / 2 + k * (w + G) - (big - 1) * w / 2, Y - (big - 1) * HH, w * big, HH * big, 14, html=h)
            continue
        m_grid = re.search(r"IT = (\[.*?\]), COLS = (\d+), Wd = (\d+), Ht = (\d+), GP = (\d+), TOP = (\d+);", h)
        if m_grid:
            it = json.loads(m_grid.group(1)); cols, w, hh, gp, top = map(int, m_grid.group(2, 3, 4, 5, 6))
            rowW = cols * w + (cols - 1) * gp
            for k, i in enumerate(it):
                add(c["id"], i["src"], i["at"], end, (1920 - rowW) / 2 + (k % cols) * (w + gp), top + (k // cols) * (hh + gp), w, hh, 12, k=k, html=h)
            continue
        m_lp = re.search(r"TI = (\[.*?\]), PH = (\{.*?\}|null);", h)
        if m_lp:
            ti = json.loads(m_lp.group(1)); ph = json.loads(m_lp.group(2))
            mw = re.search(r"const rowW = TI.length \* (\d+) \+ \(TI.length - 1\) \* (\d+)", h); my = re.search(r"top:\$\{(\d+)\}px;width:\d+px\"><div class=\"tl\" style=\"height:\$\{h\}px", h)
            tw, gap = int(mw.group(1)), int(mw.group(2)); ty = int(re.search(r'style="left:\$\{x\}px;top:\$\{(\d+)\}px', h).group(1))
            th = int(re.search(r"const h = t.h \|\| (\d+)", h).group(1))
            x = (1920 - (len(ti) * tw + (len(ti) - 1) * gap)) / 2
            for k, t in enumerate(ti):
                if t.get("src") in KOI_STILLS: add(c["id"], t["src"], t["at"], end, x, ty, tw, th, 18, k=k, html=h)
                x += tw + gap
            if ph and ph["src"] in KOI_STILLS: add(c["id"], ph["src"], ph["at"], end, 1320, 250, 400, 711, 30, html=h)
            continue
        m_box = re.search(r"\.ph \{ position:absolute; left:(\d+)px; top:(\d+)px; width:(\d+)px; height:(\d+)px; border-radius:22px;", h)
        m_img = re.search(r'<div class="ph" id="ph"><img src="([^"]+)"', h)
        if m_box and m_img and m_img.group(1) in KOI_STILLS:
            x, y, w, hh = map(int, m_box.groups())
            at_m = re.search(r'tlc.fromTo\(q\("#ph"\).*?, ([\d.]+)(?: \+ 0.05)?\);', h)
            a0 = float(at_m.group(1)) if at_m else c["start"]
            add(c["id"], m_img.group(1), a0, end, x, y, w, hh, 22, html=h)
            continue
        m_op = re.search(r"const R = (\[.*?\]), CL = (\{.*?\});", h)
        if m_op:
            rows, cl = json.loads(m_op.group(1)), json.loads(m_op.group(2))
            # the option that gets picked is the live take, ringed, from the moment its row appears
            vk[0] += 1
            a0 = rows[cl["row"]]["at"] + 0.1 + cl["col"] * 0.1      # when that option's tile comes in
            panels.append({"id": f"{c['id']}-v{vk[0]}", "src": plate, "start": round(a0, 2), "end": round(end, 2),
                           "layout": "over", "in": "blur", "out": card_out(c["id"], h), "rect": {"x": 560 + cl["col"] * 260, "y": 180 + cl["row"] * 440, "w": 230, "h": 409, "r": 16},
                           "mediaStart": round(a0, 3), "focus": focus, "ring": ring})
            HIDE.setdefault(c["id"], set()).add(f'#o{cl["row"]}_{cl["col"]} img')
            continue
        m_tl = re.search(r'const CL = .*?, VS = ("[^"]*"|null);', h)
        if m_tl and json.loads(m_tl.group(1)) in KOI_STILLS:
            add(c["id"], json.loads(m_tl.group(1)), c["start"], end, 760, 50, 400, 500, 10, inn="cut", html=h, sel=".pl img")


    for c in cards:
        if c["id"] in HIDE:
            with open(c["file"], "a") as f:
                f.write("<style>" + " ".join(f"{sel} {{ visibility: hidden; }}" for sel in sorted(HIDE[c["id"]])) + "</style>\n")   # viz-cards scopes it to the card

    # every live frame does what its line talks about (tools/frame_fx.py): an effects layer the frame's size, over
    # the take, synced to the words. fx: {card id: [effects]}; any other live frame gets fx_default (captions).
    if words is not None:
        from frame_fx import fx_card
        n0 = len(panels)
        for p in list(panels[:n0]):
            if p.get("src") != plate or p["id"].endswith("-pip") or not p.get("rect"): continue
            cid = p["id"].rsplit("-v", 1)[0]; eff = (fx or {}).get(cid, list(fx_default))
            if not eff: continue
            r = p["rect"]; fid = f"{p['id']}-fx"
            open(f"cards/{fid}.html", "w").write(fx_card(eff, words, round(r["w"]), round(r["h"]), p["start"], p["end"], layout or {}))
            cards.append({"id": fid, "kind": "html", "file": f"cards/{fid}.html", "start": p["start"], "end": p["end"], "size": {"w": round(r["w"]), "h": round(r["h"])}, "bg": "transparent"})
            panels.insert(panels.index(p) + 1, {"id": fid, "comp": f"cards/{fid}", "start": p["start"], "end": p["end"], "layout": "over", "rect": dict(r), "in": p.get("in", "cut"), "out": p.get("out", "cut")})


def mark_pips(panels, cards, min_dur=3.5, skip=lambda pid: False):
    koi_cards = {p["id"].rsplit("-v", 1)[0] for p in panels if p.get("src", "").endswith(".mp4")}
    for p in panels:
        # motion-graphic cards and demo UIs (ui-demo screens) alike: neither shows the presenter
        comp = str(p.get("comp", ""))
        if p["layout"] == "full" and (comp.startswith("cards/") or comp.startswith("ui-")) and p["id"] not in koi_cards and not skip(p["id"]) and p["end"] - p["start"] >= min_dur:
            p["pip"] = True
