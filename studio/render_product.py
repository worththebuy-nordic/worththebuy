"""Render one Worth The Buy v2 Boxy sketch from a spec file.

Usage: python3 render_product.py <spec.json> [--frames] [--outdir DIR]

spec.json:
{
  "key": "kindle",                         # short id, lowercase
  "name": "Kindle Paperwhite 16 GB",       # end card title (keep under ~24 chars)
  "sub": "E-reader · up to 12 weeks battery",
  "figure": "draw_reader",                 # a draw_* function in make_batch.py, OR a path to a .py file defining draw(...)
  "figure_scale": 1.25,                    # optional, makes small products bigger in the scene
  "end_k": 1.0, "end_dy": 0,               # optional end-card scale/offset if the figure overlaps the name
  "voice": {"voice": "bf_isabella", "speed": 1.0},   # Kokoro voice for the product
  "say": {"Battery?": "Battery?!"},        # optional: how a line should be spoken if it differs from the bubble text
  "lines": [["box", "POV: ...", 2.4, "shock"], ["plug", "STOP.", 0.9, "shout"], ...],
  "props": "props_<key>.py",                # optional v3: def props(img, d, i, t, T) draws the problem/solution scene
  "lang": "sv",                             # optional: "sv" = Swedish on-screen texts + Swedish voice (Piper sv_SE-nst) in add_voices.py
  "voice_pitch": 1.1                        # optional (sv): pitch of the product's voice; Boxy uses 0.9
}
Real product clip: after add_voices.py, run append_real_clip.py <..._rost.mp4> <owner's clip> to add 3 s of the real product at the end.
The closing line "Link in bio. Case closed." is appended automatically.
Writes worththebuy_<key>_v2.mp4 + worththebuy_<key>_v2.json (voice script for add_voices.py).
"""
import sys, os, json, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image

spec_path = sys.argv[1]
spec = json.load(open(spec_path))
outdir = sys.argv[sys.argv.index("--outdir") + 1] if "--outdir" in sys.argv else os.getcwd()
os.makedirs(outdir, exist_ok=True)
spec_dir = os.path.dirname(os.path.abspath(spec_path))
os.chdir(outdir)

import make_batch as B
import make_mascot2 as M

fig = spec["figure"]
if fig.endswith(".py"):
    path = fig if os.path.isabs(fig) else os.path.join(spec_dir, fig)
    sp = importlib.util.spec_from_file_location("figure_mod", path)
    mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod)
    fn = mod.draw
else:
    fn = getattr(B, fig)

P = {
    "out": f"worththebuy_{spec['key']}_v2.mp4",
    "char": B.wrap_char(fn, spec.get("figure_scale", 1.0)),
    "name": spec["name"], "sub": spec["sub"],
    "lines": [tuple(l[:4]) for l in spec["lines"]] + [B.CASE if spec.get("lang", "en") == "en" else ("box", "Länk i bio. Fallet löst.", 2.0, "smug")],
    "bpm": 140, "endcard": 1.6, "enter_at": 0,
    "voices": {"plug": {**spec.get("voice", {}), **({"pitch": spec["voice_pitch"]} if "voice_pitch" in spec else {}),
                        **({"sv_voice": spec["sv_voice"]} if "sv_voice" in spec else {})}, "box": B.BOXV},
    "say": spec.get("say", {}),
}
if spec.get("props"):
    pp = spec["props"] if os.path.isabs(spec["props"]) else os.path.join(spec_dir, spec["props"])
    sp2 = importlib.util.spec_from_file_location("props_mod", pp)
    pm = importlib.util.module_from_spec(sp2); sp2.loader.exec_module(pm)
    P["props"] = pm.props
for k in ("end_k", "end_dy", "char_dy", "hook", "case_no", "loop", "lang"):
    if k in spec: P[k] = spec[k]

if P.get("lang") == "sv" and spec.get("auto_timing", True):
    # tight pacing: each line lasts as long as its (cached) Swedish voice + a short beat, so nothing is sped up
    import sv_tts
    say = {"Länk i bio. Fallet löst.": "Länk i bio. Fallet... löst!", **spec.get("say", {})}
    vmap = {"box": "nst", "plug": spec.get("sv_voice", "alma")}
    new = []
    for who, text, dur, mood in P["lines"]:
        import re as _re
        parts = [x.strip() for x in _re.findall(r"[^?]+\?!?|[^?]+$", say.get(text, text)) if x.strip()] or [text]
        sec = sum(sv_tts.say(x, vmap[who])[1] for x in parts) + 0.10 * (len(parts) - 1)
        gap = 0.12 if mood != "shout" else 0.2
        d = max(0.7, sec + gap)
        if not new: d = max(d, 1.8)        # first line: time to read the hook
        new.append((who, text, round(d, 2), mood))
    P["lines"] = new
    print("timing:", " ".join(f"{l[2]:.2f}" for l in new), f"= {sum(l[2] for l in new):.1f} s")

if "--frames" in sys.argv:
    ims, acc = [], 0.0
    for i, l in enumerate(P["lines"]):
        if i in (0, 1, 2) or spec.get("props"): ims.append(M.frame_at(P, acc + l[2] * 0.7))
        acc += l[2]
    ims.append(M.frame_at(P, acc + 1.0))
    sheet = Image.new("RGB", (280 * len(ims), 500), "white")
    for i, im in enumerate(ims): sheet.paste(im.resize((270, 480)), (i * 280, 0))
    out = f"sheet_{spec['key']}.png"; sheet.save(out); print("frames:", os.path.join(outdir, out))
else:
    M.render(P)
    print("video:", os.path.join(outdir, P["out"]))
