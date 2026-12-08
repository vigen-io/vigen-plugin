# The planning page's thumbnails: each line's own animation (cardlib.scene) rendered to a 420x747 PNG.
# python3 render_scenes.py kind kind …   (cardlib.scene kinds, or a project scenes.py with scene(kind)) -> assets/media/scene-N.png
import glob, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.getcwd())
import cardlib as C
try:
    import scenes as P; scene = P.scene
except ImportError: scene = C.scene
CHROME = (sorted(glob.glob(os.path.expanduser("~/.cache/puppeteer/chrome-headless-shell/*/*/chrome-headless-shell"))) or [os.environ.get("CHROME_PATH", "")])[-1]
fonts = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
os.makedirs("work/scenes", exist_ok=True)
for k, kind in enumerate(sys.argv[1:], 1):
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Inter; font-weight: 100 900; src: url("file://{fonts}/Inter.ttf"); }}
@font-face {{ font-family: Newsreader; font-weight: 200 800; src: url("file://{fonts}/Newsreader.ttf"); }}
html, body {{ margin: 0; width: 420px; height: 747px; overflow: hidden; }} body > div {{ width: 420px; height: 747px; }}
</style></head><body>{scene(kind)}</body></html>"""
    f = os.path.abspath(f"work/scenes/{kind}.html"); open(f, "w").write(html)
    out = os.path.abspath(f"assets/media/scene-{k}.png")
    subprocess.run([CHROME, "--headless", "--hide-scrollbars", "--window-size=420,747", f"--screenshot={out}", "--allow-file-access-from-files", f"file://{f}"], capture_output=True, check=True)
    print(out, os.path.getsize(out))
