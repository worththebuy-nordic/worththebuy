"""v3 scene for NOCO GB40 (Swedish labels): problem (−15°, car won't start) -> STOP -> clamps on, engine starts
-> petrol up to 6 L / diesel up to 3 L -> flashlight -> USB charges the phone -> before/after."""
import math
from make_video import font, WHITE, MINT, SOFT
from make_mascot import ease_out

STAGE = (16, 70, 84); NIGHT = (22, 28, 56); SNOW = (236, 242, 250)
CAR = (70, 120, 190); CAR_D = (44, 80, 140); GLASS = (150, 190, 220)
RED = (226, 60, 56); BLACK = (24, 24, 28); TRIM = (255, 176, 40)
F = lambda n: font("InterDisplay-Black.otf", n)

def panel(d, label=None, col=NIGHT, x0=150, x1=930, right=False):
    d.rounded_rectangle((x0, 780, x1, 1030), radius=40, fill=col)
    d.rounded_rectangle((x0, 990, x1, 1030), radius=20, fill=SNOW)
    if label:
        f = F(40)
        lx = x1 - 35 - d.textlength(label, font=f) if right else x0 + 35
        d.text((lx, 796), label, font=f, fill=SOFT)

def snowfall(d, t, x0=170, x1=910):
    for k in range(14):
        x = x0 + (k * 53 + 17 * math.sin(t * 2 + k)) % (x1 - x0)
        y = 790 + ((t * 70 + k * 37) % 195)
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=SNOW)

def car(d, x, bot, running, t, hood=False, frost=True, k=1.0):
    w = 330 * k; jig = (2 * math.sin(t * 40)) if running else 0
    by = bot - 30 * k + jig
    d.rounded_rectangle((x, by - 70 * k, x + w, by), radius=int(22 * k), fill=CAR)
    d.polygon([(x + w * 0.22, by - 70 * k), (x + w * 0.34, by - 125 * k), (x + w * 0.66, by - 125 * k), (x + w * 0.78, by - 70 * k)], fill=CAR_D)
    d.polygon([(x + w * 0.27, by - 74 * k), (x + w * 0.36, by - 116 * k), (x + w * 0.49, by - 116 * k), (x + w * 0.49, by - 74 * k)], fill=GLASS)
    d.polygon([(x + w * 0.52, by - 74 * k), (x + w * 0.52, by - 116 * k), (x + w * 0.64, by - 116 * k), (x + w * 0.73, by - 74 * k)], fill=GLASS)
    if frost:
        d.rounded_rectangle((x + w * 0.32, by - 128 * k, x + w * 0.68, by - 118 * k), radius=5, fill=SNOW)
    for wx in (x + w * 0.2, x + w * 0.8):
        d.ellipse((wx - 32 * k, bot - 62 * k, wx + 32 * k, bot + 2), fill=(30, 30, 36))
        d.ellipse((wx - 13 * k, bot - 43 * k, wx + 13 * k, bot - 17 * k), fill=(160, 166, 178))
    hl = (255, 240, 170) if running else (90, 96, 110)
    d.ellipse((x + w - 22 * k, by - 58 * k, x + w + 4 * k, by - 38 * k), fill=hl)
    if running and not hood:
        d.polygon([(x + w + 2, by - 54 * k), (x + w + 120 * k, by - 80 * k), (x + w + 120 * k, by - 10 * k)], fill=(255, 240, 170, 70))
        for j in range(3):
            u = (t * 1.6 + j / 3) % 1
            r = (8 + 20 * u) * k
            d.ellipse((x - 10 - 70 * u * k - r, by - 18 * k - 20 * u - r, x - 10 - 70 * u * k + r, by - 18 * k - 20 * u + r), fill=(220, 226, 236, int(200 * (1 - u))))
    if hood:
        hx = x + w * 0.8
        d.polygon([(x + w * 0.66, by - 70 * k), (hx + 10, by - 150 * k), (hx + 30, by - 140 * k), (x + w * 0.72, by - 68 * k)], fill=CAR_D)
        d.rounded_rectangle((hx - 30 * k, by - 100 * k, hx + 30 * k, by - 70 * k), radius=5, fill=(50, 54, 62))
        d.ellipse((hx - 22 * k, by - 108 * k, hx - 10 * k, by - 98 * k), fill=RED)
        d.ellipse((hx + 10 * k, by - 108 * k, hx + 22 * k, by - 98 * k), fill=(120, 124, 134))
        return (hx - 16 * k, by - 104 * k), (hx + 16 * k, by - 104 * k)
    return None

def starter(d, x, bot, s=1.0, lamp=False):
    w, h = 74 * s, 88 * s
    d.rounded_rectangle((x - w / 2, bot - h, x + w / 2, bot), radius=int(14 * s), fill=(40, 44, 52), outline=TRIM, width=5)
    d.rounded_rectangle((x - w * 0.18, bot - h - 8 * s, x + w * 0.18, bot - h + 4), radius=4, fill=(70, 76, 88))
    d.ellipse((x - 7 * s, bot - h - 6 * s, x + 7 * s, bot - h + 2 * s), fill=(255, 248, 210) if lamp else (120, 120, 120))
    for k2 in range(4):
        d.ellipse((x - 20 * s + k2 * 13 * s - 4, bot - 22 * s, x - 20 * s + k2 * 13 * s + 4, bot - 14 * s), fill=(110, 230, 150))
    return (x - w * 0.3, bot - h * 0.6), (x + w * 0.3, bot - h * 0.6)

def cables(d, a, b, pr, pb, k=1.0):
    k = max(0.0, min(1.0, k))
    for (sx, sy), (ex, ey), col in ((a, pr, RED), (b, pb, BLACK)):
        mx, my = sx + (ex - sx) * k, sy + (ey - sy) * k - 30 * math.sin(math.pi * k)
        d.line([(sx, sy), ((sx + mx) / 2, max(sy, my) + 25), (mx, my)], fill=col, width=7, joint="curve")
        d.rounded_rectangle((mx - 8, my - 10, mx + 8, my + 10), radius=3, fill=col)

def phone(d, x, y, level):
    d.rounded_rectangle((x - 40, y - 70, x + 40, y + 70), radius=14, fill=(30, 32, 40), outline=(90, 96, 110), width=4)
    d.rounded_rectangle((x - 32, y - 60, x + 32, y + 60), radius=8, fill=(236, 240, 246))
    d.rounded_rectangle((x - 20, y - 30, x + 20, y + 38), radius=6, outline=(40, 44, 52), width=4)
    d.rectangle((x - 8, y - 38, x + 8, y - 30), fill=(40, 44, 52))
    hh = 60 * level
    col = RED if level < 0.2 else MINT
    d.rectangle((x - 15, y + 33 - hh, x + 15, y + 33), fill=col)

def scene_start(d, t, T, label, pull=1.0, running=False, lamp=False, beam=0.0, right=False):
    panel(d, label, right=right)
    pr_pb = car(d, 210, 995, running, T, hood=True, frost=not running)
    a, b = starter(d, 760, 990, 1.0, lamp)
    cables(d, a, b, pr_pb[0], pr_pb[1], pull)
    return pr_pb

def props(img, d, i, t, T):
    if i in (0, 1):
        panel(d, None)
        car(d, 230, 995, False, T)
        snowfall(d, T)
        d.text((640, 800), "-15°", font=F(56), fill=(170, 210, 255))
        if i == 0 and (int(T * 3) % 2 == 0):
            d.text((600, 900), "klick...", font=F(44), fill=WHITE)
        d.rounded_rectangle((780, 920, 860, 960), radius=8, outline=RED, width=5)
        d.rectangle((860, 932, 868, 948), fill=RED)
        d.rectangle((788, 928, 800, 952), fill=RED)
    elif i == 2:
        k = ease_out(t / 0.7)
        running = t > 0.95
        scene_start(d, t, T, "KLÄMMOR PÅ", pull=k, running=running)
        if running:
            d.text((560, 800), "BRUM!", font=F(44), fill=MINT)
    elif i == 3:
        scene_start(d, t, T, "1000 A TOPP", running=True, right=True)
    elif i == 4:
        panel(d, "MOTORER")
        car(d, 190, 995, True, T, frost=False, k=0.85)
        for j, (txt, col) in enumerate((("BENSIN  ≤ 6 L", TRIM), ("DIESEL  ≤ 3 L", MINT))):
            if t > 0.15 + j * 0.45:
                y = 850 + j * 70
                d.rounded_rectangle((560, y, 900, y + 56), radius=18, fill=(10, 40, 50))
                d.text((580, y + 6), txt, font=F(38), fill=col)
    elif i == 5:
        k = ease_out(t / 0.5)
        panel(d, "LED-LAMPA", (12, 14, 26))
        on = t > 0.3
        if on:
            g = int(60 + 60 * k)
            d.polygon([(760, 898), (560, 800), (520, 980)], fill=(g + 40, g + 36, g - 10))
        car(d, 210, 995, False, T, hood=True, frost=False)
        starter(d, 760, 990, 1.0, lamp=on)
        if on:
            for yy in (820, 860, 900, 940):
                d.line([(752, 898), (600, 898 + (yy - 898) * 0.75)], fill=(255, 248, 200), width=4)
    elif i == 6:
        panel(d, "USB")
        car(d, 190, 995, True, T, frost=False, k=0.85)
        starter(d, 640, 990, 1.0)
        lvl = 0.08 + 0.85 * ease_out(t / 1.2)
        d.line([(660, 950), (720, 975), (800, 975), (830, 960)], fill=(230, 230, 236), width=6, joint="curve")
        phone(d, 840, 890, lvl)
    else:
        panel(d, None, (84, 40, 44), 150, 530)
        panel(d, None, STAGE, 550, 930)
        d.text((350, 988), "FÖRE", font=F(36), fill=(170, 50, 50)); d.text((790, 988), "EFTER", font=F(36), fill=(20, 130, 90))
        car(d, 190, 995, False, T, k=0.75)
        snowfall(d, T, 170, 510)
        car(d, 570, 995, True, T, frost=False, k=0.75)
