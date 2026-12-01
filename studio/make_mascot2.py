"""Boxy-sketcher för fler produkter. Usage: python3 make_mascot2.py thermopro|anker [--frames]"""
import os, sys, math, json, subprocess
from PIL import Image, ImageDraw
from make_video import W, H, FPS, font, BG, MINT, WHITE, SOFT, DARK, chrome
from make_mascot import (draw_plug, draw_box, eyes, mouth, bubble, back, ease_out, BOX_X, PLUG_X, CHAR_Y, CORAL)

ORANGE = (240, 128, 48); ORANGE_D = (196, 96, 30)
GRAPH = (58, 66, 78); GRAPH_D = (38, 44, 54)

# ---------- characters (same signature) ----------
def draw_thermo(d, cx, cy, s, talking, phase, mood, look, blink, t, face=True):
    # handheld wireless display unit with a probe cable
    w, h = s * 0.82, s * 1.25
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=int(s * 0.18), fill=ORANGE, outline=ORANGE_D, width=6)
    d.rounded_rectangle((cx - w * 0.38, cy - h * 0.38, cx + w * 0.38, cy + h * 0.12), radius=int(s * 0.08), fill=(225, 238, 230))
    # little antenna
    d.rounded_rectangle((cx + w * 0.22, cy - h / 2 - s * 0.22, cx + w * 0.34, cy - h / 2 + 4), radius=8, fill=ORANGE_D)
    # buttons
    for bx in (-0.22, 0, 0.22):
        d.ellipse((cx + bx * w - s * 0.05, cy + h * 0.27 - s * 0.05, cx + bx * w + s * 0.05, cy + h * 0.27 + s * 0.05), fill=ORANGE_D)
    if face:
        eyes(d, cx, cy - h * 0.2, s * 0.085, look, mood, blink)
        mouth(d, cx, cy + h * 0.0, s * 0.24, talking, phase, mood)
    # probe cable + probe
    d.line((cx - w / 2 + 10, cy + h * 0.3, cx - w * 0.85, cy + h * 0.55), fill=(150, 160, 170), width=8)
    d.line((cx - w * 0.85, cy + h * 0.55, cx - w * 0.85, cy + h * 0.2), fill=(200, 205, 210), width=12)

def draw_bank(d, cx, cy, s, talking, phase, mood, look, blink, t, face=True):
    # slim power bank with built-in cable loop
    w, h = s * 0.72, s * 1.3
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=int(s * 0.16), fill=GRAPH, outline=GRAPH_D, width=6)
    # LED dots (charge level)
    for k in range(4):
        on = (k < 3) or (int(t * 2) % 2 == 0)
        d.ellipse((cx - w * 0.3 + k * w * 0.2 - 7, cy + h * 0.36 - 7, cx - w * 0.3 + k * w * 0.2 + 7, cy + h * 0.36 + 7),
                  fill=MINT if on else GRAPH_D)
    # built-in cable loop on top
    d.arc((cx - w * 0.28, cy - h / 2 - s * 0.38, cx + w * 0.28, cy - h / 2 + s * 0.05), 180, 360, fill=(30, 34, 40), width=14)
    d.rectangle((cx + w * 0.2, cy - h / 2 - s * 0.16, cx + w * 0.36, cy - h / 2 - s * 0.04), fill=(200, 205, 210))
    if face:
        # white "screen" area for the face
        d.rounded_rectangle((cx - w * 0.4, cy - h * 0.36, cx + w * 0.4, cy + h * 0.18), radius=int(s * 0.1), fill=(235, 240, 244))
        eyes(d, cx, cy - h * 0.18, s * 0.08, look, mood, blink)
        mouth(d, cx, cy + h * 0.03, s * 0.22, talking, phase, mood)

def draw_plug_c(d, cx, cy, s, talking, phase, mood, look, blink, t, face=True):
    if face:
        return draw_plug(d, cx, cy, s, talking, phase, mood, look, blink, t)
    d.rounded_rectangle((cx - s / 2, cy - s * 0.6, cx + s / 2, cy + s * 0.6), radius=int(s * 0.2), fill=WHITE, outline=(205, 218, 222), width=6)
    d.ellipse((cx - s * 0.34, cy - s * 0.2, cx + s * 0.34, cy + s * 0.48), fill=(230, 238, 241))
    for dx in (-0.13, 0.13):
        d.ellipse((cx + dx * s - s * 0.045, cy + s * 0.14 - s * 0.045, cx + dx * s + s * 0.045, cy + s * 0.14 + s * 0.045), fill=(60, 70, 80))
    d.rounded_rectangle((cx - s * 0.06, cy - s * 0.5, cx + s * 0.06, cy - s * 0.42), radius=8, fill=MINT)

PRODUCTS = {
    "tapo_v2": {
        "out": "worththebuy_tapo_v2.mp4", "bpm": 140, "endcard": 1.6, "enter_at": 0,
        "char": draw_plug_c, "name": "TP-Link Tapo P110", "sub": "Smart plug with energy monitoring",
        "voices": {"plug": {"voice": "af_heart", "speed": 1.12}, "box": {"voice": "am_michael", "speed": 1.18}},
        "lines": [
            ("box",  "POV: your electricity bill just arrived", 1.9, "shock"),
            ("plug", "STOP.", 0.9, "shout"),
            ("plug", "Plug me in. I show what each device uses.", 1.9, "smug"),
            ("box",  "Voice control?", 0.9, "normal"),
            ("plug", "Alexa. Google Home. Both.", 1.3, "smug"),
            ("box",  "Extra hub?", 0.8, "normal"),
            ("plug", "Just Wi-Fi.", 0.9, "smug"),
            ("box",  "...okay, you can stay", 1.2, "shock"),
            ("box",  "Link in bio. Case closed.", 1.6, "smug"),
        ],
    },
    "anker_v2": {
        "out": "worththebuy_anker_v2.mp4", "bpm": 140, "endcard": 1.6, "enter_at": 0,
        "char": draw_bank, "name": "Anker Nano Power Bank", "sub": "10,000 mAh · built-in USB-C cable",
        "voices": {"plug": {"voice": "am_puck", "speed": 1.15}, "box": {"voice": "am_michael", "speed": 1.18}},
        "lines": [
            ("box",  "POV: your phone dies and you forgot the cable. Again.", 2.3, "sus"),
            ("plug", "STOP.", 0.9, "shout"),
            ("plug", "Cable's built in. USB-C.", 1.4, "smug"),
            ("box",  "How much juice?", 0.9, "normal"),
            ("plug", "10,000 mAh.", 1.3, "smug"),
            ("box",  "Fast?", 0.6, "normal"),
            ("plug", "Up to 30 watts.", 1.1, "smug"),
            ("box",  "...where have you been all my life", 1.5, "shock"),
            ("box",  "Link in bio. Case closed.", 1.6, "smug"),
        ],
    },
    "thermopro_v2": {
        "out": "worththebuy_thermopro_v2.mp4", "bpm": 140, "endcard": 1.6, "enter_at": 0,
        "char": draw_thermo, "name": "ThermoPro TP20", "sub": "Wireless meat thermometer · 2 probes",
        "voices": {"plug": {"voice": "bm_george", "speed": 1.0}, "box": {"voice": "am_michael", "speed": 1.18}},
        "lines": [
            ("box",  "POV: you keep opening the oven to check the meat", 2.1, "sus"),
            ("plug", "STOP.", 0.9, "shout"),
            ("plug", "Wireless. Probe stays in. Door stays shut.", 1.7, "smug"),
            ("box",  "Two things cooking?", 1.0, "normal"),
            ("plug", "Two probes.", 0.9, "smug"),
            ("box",  "Grill?", 0.7, "normal"),
            ("plug", "Grill. Oven. Both.", 1.1, "smug"),
            ("box",  "...I'm kind of obsessed with you", 1.4, "shock"),
            ("box",  "Link in bio. Case closed.", 1.6, "smug"),
        ],
    },
    "thermopro": {
        "out": "worththebuy_thermopro_maskot.mp4",
        "char": draw_thermo, "name": "ThermoPro TP20", "sub": "Wireless meat thermometer · 2 probes",
        "qmarks": True,
        "lines": [
            ("box",  "Somebody keeps opening the oven to check the meat.", 2.4, "sus"),
            ("box",  "Every. Five. Minutes.", 1.5, "sus"),
            ("plug", "That was you, Boxy.", 1.3, "smug"),
            ("box",  "...okay, it was me.", 1.3, "shock"),
            ("plug", "I'm a wireless meat thermometer. Keep the door shut.", 2.4, "smug"),
            ("box",  "What if I'm cooking two things?", 1.6, "normal"),
            ("plug", "I've got two temperature probes.", 1.7, "smug"),
            ("box",  "Grill or oven?", 1.1, "normal"),
            ("plug", "Both. I'm made for grill and oven.", 1.9, "smug"),
            ("box",  "So I can stop hovering?", 1.4, "normal"),
            ("plug", "Please.", 0.9, "smug"),
            ("box",  "Link in bio. Case closed.", 1.7, "smug"),
        ],
    },
    "anker": {
        "out": "worththebuy_anker_maskot.mp4",
        "char": draw_bank, "name": "Anker Nano Power Bank", "sub": "10,000 mAh · built-in USB-C cable",
        "qmarks": True,
        "lines": [
            ("box",  "Somebody's phone is ALWAYS dead.", 1.9, "sus"),
            ("box",  "And they never have a cable.", 1.6, "sus"),
            ("plug", "Sounds like a you problem.", 1.4, "smug"),
            ("box",  "Rude. Who are you?", 1.3, "normal"),
            ("plug", "Anker Nano. 10,000 mAh in your pocket.", 2.2, "smug"),
            ("box",  "And the cable?", 1.1, "normal"),
            ("plug", "Built in. USB-C. Can't forget it.", 1.9, "smug"),
            ("box",  "Is it fast?", 1.0, "normal"),
            ("plug", "Up to 30 watts of output.", 1.6, "smug"),
            ("box",  "...I'm keeping you.", 1.2, "shock"),
            ("plug", "No USB-C on your phone? Skip me.", 1.9, "normal"),
            ("box",  "Link in bio. Case closed.", 1.7, "smug"),
        ],
    },
}
ENDCARD = 2.6
# on-screen texts per language (spec "lang": "sv" for Swedish videos)
TXT = {"en": {"link": "LINK IN BIO", "closed": "CASE CLOSED", "illu": "Illustration", "case": "CASE", "ai": "ANIMATED · AI-GENERATED"},
       "sv": {"link": "LÄNK I BIO", "closed": "FALLET LÖST", "illu": "Illustration", "case": "FALL", "ai": "ANIMERAD · AI-GENERERAD"}}
def tx(P, k): return TXT.get(P.get("lang", "en"), TXT["en"])[k]
import random

def endcard(P, t):
    img = BG.copy().convert("RGBA")
    d = ImageDraw.Draw(img)
    k = back(t / 0.35)
    cx, cy = W / 2, 820
    d.ellipse((cx - 330, cy - 330, cx + 330, cy + 330), fill=(26, 105, 112))
    P["char"](d, cx, cy + 10 + P.get("end_dy", 0), 420 * P.get("end_k", 1.0) * max(0.01, k), False, 0, "normal", 0, False, t, face=False)
    if t > 0.2:
        a = int(255 * ease_out((t - 0.2) / 0.3))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        f1 = font("InterDisplay-Black.otf", 72); f2 = font("Inter-SemiBold.otf", 44)
        dl.text(((W - dl.textlength(P["name"], font=f1)) / 2, 1130), P["name"], font=f1, fill=WHITE + (a,))
        dl.text(((W - dl.textlength(P["sub"], font=f2)) / 2, 1220), P["sub"], font=f2, fill=SOFT + (a,))
        img.alpha_composite(lay)
    if t > 0.45:
        kb = back((t - 0.45) / 0.3); pulse = 1 + 0.04 * abs(math.sin(t * 6))
        f3 = font("InterDisplay-Black.otf", max(1, int(96 * max(0.01, kb) * pulse)))
        txt = tx(P, "link"); tw = d.textlength(txt, font=f3)
        d.rounded_rectangle((W / 2 - tw / 2 - 50, 1320, W / 2 + tw / 2 + 50, 1320 + f3.size * 1.45), radius=60, fill=MINT)
        d.text((W / 2 - tw / 2, 1320 + f3.size * 0.18), txt, font=f3, fill=DARK)
        ay = 1320 + f3.size * 1.45 + 30 + abs(math.sin(t * 6)) * 20
        d.polygon([(W / 2 - 40, ay), (W / 2 + 40, ay), (W / 2, ay + 50)], fill=MINT)
    if t > 0.25 and P.get("stamp", True):
        ks = back((t - 0.25) / 0.2, 1.4)
        sf = font("InterDisplay-Black.otf", 86)
        txt = tx(P, "closed")
        tile = Image.new("RGBA", (760, 200), (0, 0, 0, 0)); dt = ImageDraw.Draw(tile)
        dt.rounded_rectangle((10, 20, 750, 180), radius=24, outline=CORAL + (235,), width=12)
        tw = dt.textlength(txt, font=sf); dt.text(((760 - tw) / 2, 45), txt, font=sf, fill=CORAL + (235,))
        sc = max(0.05, 2.2 - 1.2 * ks)
        tile = tile.resize((max(1, int(760 * sc * 0.7)), max(1, int(200 * sc * 0.7))), Image.BICUBIC).rotate(-12, expand=True, resample=Image.BICUBIC)
        img.alpha_composite(tile, (int(W / 2 - tile.width / 2 + 120), int(560 - tile.height / 2)))
    chrome(img)
    ImageDraw.Draw(img).text((80, 255), tx(P, "illu"), font=font("Inter-SemiBold.otf", 30), fill=SOFT)
    case_pill(img, P)
    return img.convert("RGB")

def case_pill(img, P):
    """'CASE #013' pill under the logo (series feeling)."""
    n = P.get("case_no")
    if not n: return
    d = ImageDraw.Draw(img); f = font("InterDisplay-Black.otf", 34)
    txt = f"{tx(P, 'case')} #{int(n):03d}"; tw = d.textlength(txt, font=f)
    x1 = W - 150; x0 = x1 - tw - 44
    d.rounded_rectangle((x0, 244, x1, 292), radius=24, fill=CORAL)
    d.text((x0 + 22, 249), txt, font=f, fill=WHITE)

def hook_banner(img, P, t):
    """Big on-screen hook for the first line, visible from frame 1."""
    txt = P.get("hook")
    if not txt: return
    d = ImageDraw.Draw(img); f = font("InterDisplay-Black.otf", 66)
    words, lines, cur = txt.upper().split(), [], ""
    for w_ in words:
        test = (cur + " " + w_).strip()
        if d.textlength(test, font=f) > 860 and cur: lines.append(cur); cur = w_
        else: cur = test
    lines.append(cur)
    lh = 78; bh = len(lines) * lh + 40
    bw = max(d.textlength(l, font=f) for l in lines) + 70
    k = 1.0 if t < 0 else min(1.0, 0.85 + t / 0.15 * 0.15)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    x0, y0 = (W - bw) / 2, 318
    dl.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=30, fill=(255, 255, 255, 245))
    for j, l in enumerate(lines):
        dl.text(((W - dl.textlength(l, font=f)) / 2, y0 + 20 + j * lh), l, font=f, fill=CORAL)
    if k < 0.999:
        lay = lay.resize((int(W * k), int(H * k)), Image.BILINEAR)
        img.alpha_composite(lay, (int(W / 2 * (1 - k)), int((y0 + bh / 2) * (1 - k))))
    else:
        img.alpha_composite(lay)

def frame_at(P, T):
    LINES = P["lines"]; total = sum(l[2] for l in LINES)
    if T >= total: return endcard(P, T - total)
    enter_line = P.get("enter_at", 2)
    acc = 0.0
    for i, (who, text, dur, mood) in enumerate(LINES):
        if T < acc + dur: break
        acc += dur
    t = T - acc
    img = BG.copy().convert("RGBA"); d = ImageDraw.Draw(img)
    if P.get("props"):
        # v3 problem→solution: product-specific scene, drawn behind the characters
        P["props"](img, d, i, T - sum(l[2] for l in LINES[:i]), T)
        d = ImageDraw.Draw(img)
    CY0 = CHAR_Y + P.get("char_dy", 0)
    for cx, w in ((BOX_X, 300), (PLUG_X, 220)):
        d.ellipse((cx - w / 2, CY0 + 230, cx + w / 2, CY0 + 270), fill=(8, 38, 48))
    talking = t < dur * 0.85
    box_mood = mood if who == "box" else ("shock" if mood == "shout" else ("sus" if i < 3 else "normal"))
    other_mood = (mood if mood != "shout" else "sus") if who == "plug" else ("smug" if i > 2 else "normal")
    blink = lambda off: ((T + off + 1.0) % 2.7) < 0.12
    plug_in = (1.0 if enter_line == 0 else back((T - sum(l[2] for l in LINES[:enter_line])) / 0.35)) if i >= enter_line else 0
    bb = 1 + (0.05 * abs(math.sin(t * 9)) if who == "box" and talking else 0)
    pb = 1 + (0.06 * abs(math.sin(t * 9)) if who == "plug" and talking else 0)
    flinch = -60 * math.sin(min(1, t / 0.35) * math.pi) if (who == "box" and mood == "shock") else 0
    draw_box(d, BOX_X, CY0 + flinch - (bb - 1) * 120, 330 * bb, who == "box" and talking, t,
             box_mood, 1 if i >= 2 else math.sin(T * 2), blink(0))
    if plug_in > 0:
        P["char"](d, PLUG_X, CY0 + 30 + (1 - plug_in) * 700 - (pb - 1) * 100, 250 * pb * max(0.01, plug_in),
                  who == "plug" and talking, t, other_mood, -1, blink(1.3), T)
    if i < 2 and P.get("enter_at", 2) != 0 and not P.get("props"):
        f = font("InterDisplay-Black.otf", 90)
        for n, (qx, qy) in enumerate(((140, 960), (470, 920))):
            d.text((qx, qy + math.sin(T * 4 + n) * 15), "?", font=f, fill=MINT)
    if mood == "shout":
        ks = back(t / 0.18)
        fbig = font("InterDisplay-Black.otf", max(10, int(260 * ks)))
        dd0 = ImageDraw.Draw(img); tw = dd0.textlength(text, font=fbig)
        dd0.text(((W - tw) / 2 + 8, 520 + 8), text, font=fbig, fill=(8, 38, 48))
        dd0.text(((W - tw) / 2, 520), text, font=fbig, fill=CORAL)
        if t < 0.1:
            img = Image.blend(img, Image.new("RGBA", (W, H), (255, 90, 60, 255)), 0.35 * (1 - t / 0.1))
    else:
        bubble(img, text, who, t / 0.22, t, instant=(i == 0))
    if mood == "shout" and t < 0.45:
        rnd = random.Random(int(T * 30))
        amp = 26 * (1 - t / 0.45)
        img = img.transform(img.size, Image.AFFINE, (1, 0, rnd.uniform(-amp, amp), 0, 1, rnd.uniform(-amp, amp)), fillcolor=(11, 51, 64, 255))
    k = ease_out(t / 0.18); s = 1.04 - 0.04 * k
    if s > 1.001 and T > 0.05:
        w2, h2 = int(W * s), int(H * s)
        img = img.resize((w2, h2), Image.BILINEAR).crop(((w2 - W) // 2, (h2 - H) // 2, (w2 - W) // 2 + W, (h2 - H) // 2 + H))
    chrome(img)
    dd = ImageDraw.Draw(img); fs = font("Inter-SemiBold.otf", 30)
    ai = tx(P, "ai")
    dd.rounded_rectangle((80, 244, 80 + dd.textlength(ai, font=fs) + 36, 290), radius=22, fill=(32, 100, 115))
    dd.text((98, 250), ai, font=fs, fill=SOFT)
    case_pill(img, P)
    if i == 0: hook_banner(img, P, t)
    return img.convert("RGB")

def render(P):
    total = sum(l[2] for l in P["lines"])
    EC = P.get("endcard", ENDCARD)
    n = int((total + EC) * FPS)
    tmp = "m2.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    LOOP = 0.45 if P.get("loop") else 0.0       # last frames fade back into frame 1 so the Short loops seamlessly
    first = frame_at(P, 0.0) if LOOP else None
    for f in range(n):
        T = f / FPS; fr = frame_at(P, T)
        if LOOP and T > total + EC - LOOP:
            fr = Image.blend(fr, first, min(1.0, (T - (total + EC - LOOP)) / LOOP))
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    if p.wait() != 0: sys.exit("render failed")
    os.replace(tmp, "m2_video.mp4")
    starts, acc = [], 0.0
    for l in P["lines"]: starts.append(acc); acc += l[2]
    bpm = P.get("bpm", 116); beats = int((total + EC) / (60 / bpm)) + 1
    subprocess.run(["python3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "music.py"), "m2_music.wav", str(bpm), str(beats), "",
                    ",".join(f"{x:.3f}" for x in starts + [total, total + 0.45])], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "m2_video.mp4", "-i", "m2_music.wav", "-map", "0:v",
                    "-map", "1:a", "-c:v", "copy", "-af", "volume=0.35", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    P["out"]], check=True)
    # repliker för röstprogrammet
    SAY = {"STOP.": "STOP!!", "Grill?": "Grill?!", "Fast?": "Fast?!", "Two probes.": "Two probes!",
           "Just Wi-Fi.": "Just Wi-Fi!", "Extra hub?": "Extra hub?!",
           "Grill. Oven. Both.": "Grill! Oven! Both!",
           "...I'm kind of obsessed with you": "Wait... I'm kind of obsessed with you!",
           "...okay, you can stay": "Okay... okay, you can stay!",
           "...where have you been all my life": "Wait... where have you been all my life?!",
           "Link in bio. Case closed.": "Link in bio. Case... closed.",
           "Länk i bio. Fallet löst.": "Länk i bio. Fallet... löst!"}
    SAY.update(P.get("say", {}))
    data = [{"who": w, "text": tx, "say": SAY.get(tx, tx), "dur": du, "mood": mo} for w, tx, du, mo in P["lines"]]
    if P.get("voices") or P.get("lang"): data = {"voices": P.get("voices", {}), "lang": P.get("lang", "en"), "lines": data}
    json.dump(data, open(P["out"].replace(".mp4", ".json"), "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    P = PRODUCTS[sys.argv[1]]
    if "--frames" in sys.argv:
        total = sum(l[2] for l in P["lines"]); acc = 0; ims = []
        for i, l in enumerate(P["lines"]):
            if i in (0, 2, 4, 6, 9): ims.append(frame_at(P, acc + l[2] * 0.6))
            acc += l[2]
        ims.append(frame_at(P, total + 1.5))
        sheet = Image.new("RGB", (370 * len(ims), 640), "white")
        for k, im in enumerate(ims): sheet.paste(im.resize((360, 640)), (k * 370, 0))
        sheet.save(f"sheet_{sys.argv[1]}.png")
    else:
        render(P)
