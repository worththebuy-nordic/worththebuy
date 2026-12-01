# -*- coding: utf-8 -*-
"""
lagg_till_roster.py – lägger till röster (text-till-tal) i maskotvideon.

Körs på din Chromebook i mappen ~/affiliate:
    source venv/bin/activate
    python3 lagg_till_roster.py worththebuy_tapo_maskot_v2.mp4

Skapar: worththebuy_tapo_maskot_rost.mp4
Kräver: ffmpeg (sudo apt install ffmpeg) och kokoro-onnx (pip install kokoro-onnx).
Röstmodellen laddas ner automatiskt första gången (ca 340 MB).
Den äldre, enklare rösten (Piper) används med flaggan --piper.
"""
import json, math, os, re, subprocess, sys, urllib.request, wave
from pathlib import Path

MAPP = Path(__file__).resolve().parent
ROSTER = Path(os.environ.get("WTB_WORK", str(Path.home() / "wtb"))) / "roster"
sys.path.insert(0, str(MAPP / "tts_shim"))

# Repliker och tider – exakt samma som i videon.
LINES = [
    ("box",  "Someone in this house is eating ALL the electricity.", 2.3),
    ("box",  "And I'm gonna find out who.", 1.6),
    ("plug", "Relax. I've got this.", 1.4),
    ("box",  "You? You're a plug.", 1.3),
    ("plug", "A SMART plug. I show what each device uses.", 2.2),
    ("box",  "Can I boss you around?", 1.4),
    ("plug", "Ask Alexa or Google Home. I work with both.", 2.0),
    ("box",  "Do I need some extra box for that?", 1.7),
    ("plug", "You ARE a box.", 1.2),
    ("box",  "...fair.", 1.0),
    ("plug", "Just Wi-Fi. No hub needed. No Wi-Fi at home? Skip me.", 2.4),
    ("box",  "Link in bio. Case closed.", 1.7),
]

# Röster (Piper, fri licens). Boxy: mörk mansröst. Uttaget: ljusare röst, lite uppväxlad.
VOICES = {
    "box":  {"model": "en_US-ryan-medium", "path": "en/en_US/ryan/medium", "pitch": 0.94},
    "plug": {"model": "en_US-amy-medium",  "path": "en/en_US/amy/medium",  "pitch": 1.12},
}
HF = "https://huggingface.co/rhasspy/piper-voices/resolve/main/"

# Kokoro: mer naturliga röster (Apache 2.0). Boxy: mansröst. Produkten: kvinnoröst, lite snabbare.
KOKORO = {"box": {"voice": "am_michael", "speed": 1.05}, "plug": {"voice": "af_heart", "speed": 1.12}}
KOKORO_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
_kokoro = None


def kokoro_tala(vem, text, ut):
    global _kokoro
    from kokoro_onnx import Kokoro
    ROSTER.mkdir(exist_ok=True)
    filer = []
    for namn in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        fil = ROSTER / namn
        if not fil.exists():
            print(f"Laddar ner röstmodell: {namn} (kan ta några minuter) …", flush=True)
            tmp = Path(str(fil) + ".part")
            urllib.request.urlretrieve(KOKORO_URL + namn, tmp)
            tmp.rename(fil)
        filer.append(str(fil))
    if _kokoro is None:
        _kokoro = Kokoro(*filer)
    v = KOKORO[vem]
    lang = "en-gb" if v["voice"].startswith("b") else "en-us"   # bf_/bm_ = brittiska röster
    try:
        samples, sr = _kokoro.create(rensa(text), voice=v["voice"], speed=v["speed"], lang=lang)
    except Exception as e:
        reserv = "am_michael" if vem == "box" else "af_heart"
        print(f"  Rösten '{v['voice']}' fungerade inte ({e}). Använder '{reserv}' i stället.", flush=True)
        samples, sr = _kokoro.create(rensa(text), voice=reserv, speed=v["speed"], lang="en-us")
    import array
    pcm = array.array("h", (int(max(-1.0, min(1.0, float(x))) * 32767) for x in samples))
    with wave.open(str(ut), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(int(sr)); wf.writeframes(pcm.tobytes())


def rensa(text):
    text = text.replace("POV:", "P O V,")
    if text.startswith("..."): text = text[3:]
    text = " ".join(w.lower() if w.isupper() and len(w) > 2 and "USB" not in w else w for w in text.split())
    return text.replace("mAh", "milliamp hours").replace("USB-C", "U S B C")
VOICE_GAIN = 1.6     # röstvolym
MUSIC_GAIN = 0.8     # musiken i videon (redan sänkt)


def kor(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"Fel när detta kördes:\n{' '.join(cmd)}\n{r.stderr[-800:]}")
    return r


def ladda_ner_rost(v):
    ROSTER.mkdir(exist_ok=True)
    onnx = ROSTER / f"{v['model']}.onnx"
    for fil, url in ((onnx, f"{HF}{v['path']}/{v['model']}.onnx"),
                     (Path(str(onnx) + ".json"), f"{HF}{v['path']}/{v['model']}.onnx.json")):
        if not fil.exists():
            print(f"Laddar ner röst: {fil.name} …", flush=True)
            tmp = Path(str(fil) + ".part")
            urllib.request.urlretrieve(url, tmp)
            tmp.rename(fil)
    return onnx


def tala(onnx, text, ut):
    """Skapar en wav-fil. Fungerar med både nya och gamla versioner av piper-tts."""
    from piper import PiperVoice
    voice = PiperVoice.load(str(onnx))
    text = rensa(text)
    with wave.open(str(ut), "wb") as wf:
        if hasattr(voice, "synthesize_wav"):
            voice.synthesize_wav(text, wf)
        else:
            voice.synthesize(text, wf)


def langd(wav):
    with wave.open(str(wav)) as w:
        return w.getnframes() / w.getframerate(), w.getframerate()


def talniva_db(wav):
    """Ungefärlig nivå (dBFS) på den talade delen av en wav-fil."""
    import array
    with wave.open(str(wav)) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        data = array.array("h", w.readframes(w.getnframes()))
    fr = int(sr * 0.02) * ch
    nivaer = []
    for k in range(0, len(data) - fr, fr):
        blk = data[k:k + fr]
        nivaer.append(math.sqrt(sum(x * x for x in blk) / len(blk)) / 32768)
    nivaer.sort()
    topp = nivaer[len(nivaer) // 2:] or [1e-6]
    return 20 * math.log10(max(1e-6, sum(topp) / len(topp)))


MAL_DB = {"shout": -11.0, "shock": -17.5}     # STOP: mycket högre än resten
MAL_DB_NORMAL = -19.0         # alla andra repliker lika starka


def atempo_kedja(f):
    delar = []
    while f > 2.0:
        delar.append("atempo=2.0"); f /= 2.0
    delar.append(f"atempo={f:.4f}")
    return ",".join(delar)


SV_PITCH = {"box": 0.98, "plug": 1.0}   # svenska: Boxy = nst (man), produkten = alma (kvinna)
SV_VOICE = {"box": "nst", "plug": "alma"}

def intonera(wav, text, mood):
    """Svensk satsmelodi: frågor stiger mot slutet, svar/påståenden sjunker lugnt i slutet."""
    fraga = text.rstrip().endswith(("?", "?!")) and mood != "shout"
    if mood == "shout": return
    d, _ = langd(wav)
    if fraga:   start, slut, mal, n = d * 0.30, d * 0.85, 1.35, 14   # tydlig uppgång, når toppen före sista stavelsen
    else:       start, slut, mal, n = d * 0.60, d * 0.95, 0.90, 8    # bestämd, avslutande nedgång
    LAT = 0.12                                          # rubberband-fördröjning: skicka kommandona lite tidigare
    cmds = ";".join(f"{max(0.0, start + (slut - start) * k / n - LAT):.3f} rubberband pitch {1 + (mal - 1) * (k / n) ** 1.2:.4f}" for k in range(1, n + 1))
    cf = Path(str(wav) + ".cmd"); cf.write_text(cmds)
    tmp = Path(str(wav) + ".int.wav")
    kor(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-af",
         f"apad=pad_dur=0.4,asendcmd=f={cf},rubberband=pitch=1.0:formant=preserved,atrim=0:{d:.3f}", str(tmp)])
    os.replace(tmp, wav); cf.unlink()


def sv_tala(vem, text, ut, mood="normal"):
    """Varje fråga/svar-del ("Mörkt? Lampan på.") får sin egen melodi: frågan stiger, svaret sjunker."""
    import shutil, re as _re, sv_tts
    delar = [d.strip() for d in _re.findall(r"[^?]+\?!?|[^?]+$", text) if d.strip()]
    if len(delar) <= 1:
        p, _ = sv_tts.say(text, SV_VOICE[vem])   # samma cache som render_product använder för tajmingen
        shutil.copy(p, ut); intonera(ut, text, mood); return
    filer = []
    for j, d in enumerate(delar):
        p, _ = sv_tts.say(d, SV_VOICE[vem])
        f = Path(str(ut) + f".del{j}.wav"); shutil.copy(p, f); intonera(f, d, mood); filer.append(f)
    inp = sum((["-i", str(f)] for f in filer), [])
    n = len(filer)
    kedja = "".join(f"[{k}:a]" + ("apad=pad_dur=0.10," if k < n - 1 else "") + f"anull[a{k}];" for k in range(n))
    kor(["ffmpeg", "-y", "-loglevel", "error", *inp, "-filter_complex",
         kedja + "".join(f"[a{k}]" for k in range(n)) + f"concat=n={n}:v=0:a=1[o]", "-map", "[o]", str(ut)])
    for f in filer: f.unlink()


def main(video, testlage=False, motor="kokoro"):
    if not Path(video).exists():
        sys.exit(f"Hittar inte videon: {video}")
    if subprocess.run(["which", "ffmpeg"], capture_output=True).returncode != 0:
        sys.exit("ffmpeg saknas. Kör: sudo apt install ffmpeg")
    ROSTER.mkdir(exist_ok=True)

    # Repliker: från <video>.json om den finns (varje sketch har en egen), annars Tapo-sketchen
    lines = None
    for kandidat in (Path(video).with_suffix(".json"),
                     Path(video).with_name(Path(video).stem.replace("_v2", "") + ".json")):
        if kandidat.exists():
            data = json.loads(kandidat.read_text(encoding="utf-8"))
            if isinstance(data, dict):            # nytt format: {"voices": {...}, "lines": [...]}
                for roll, inst in data.get("voices", {}).items():
                    KOKORO[roll] = {**KOKORO.get(roll, {}), **inst}
                if data.get("lang") == "sv" and motor == "kokoro":
                    motor = "sv"
                    pv = data.get("voices", {}).get("plug", {})
                    if "pitch" in pv: SV_PITCH["plug"] = pv["pitch"]
                    if "sv_voice" in pv: SV_VOICE["plug"] = pv["sv_voice"]
                data = data["lines"]
            lines = [(r["who"], r.get("say", r["text"]), r["dur"], r.get("mood", "normal")) for r in data]
            print(f"Läser repliker från {kandidat.name}")
            print("Röster: svenska (Piper sv_SE-nst)" if motor == "sv" else f"Röster: Boxy = {KOKORO['box']['voice']}, produkten = {KOKORO['plug']['voice']}")
            break
    if lines is None:
        if Path(video).stem.startswith("worththebuy_tapo_maskot"):
            lines = [(w, t, d, "normal") for w, t, d in LINES]   # första Tapo-sketchen
        else:
            sys.exit(f"Hittar inte replikfilen {Path(video).with_suffix('.json').name}. "
                     "Lägg den i samma mapp som videon (kolla att den inte heter '(1)' i slutet).")
    for gammal in ROSTER.glob("rad*.wav"):
        gammal.unlink()

    start, delar = 0.0, []
    for i, (vem, text, slot, mood) in enumerate(lines):
        v = VOICES[vem]
        raa = ROSTER / f"rad{i:02d}_raa.wav"
        if testlage:
            kor(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                 f"sine=frequency={300 if vem == 'box' else 600}:duration={0.12 * len(text.split())}",
                 "-ar", "22050", "-ac", "1", str(raa)])
        elif motor == "sv":
            sv_tala(vem, text, raa, mood)
        elif motor == "kokoro":
            kokoro_tala(vem, text, raa)
        else:
            tala(ladda_ner_rost(v), text, raa)
        sek, sr = langd(raa)
        mal = slot * 0.92                     # lämna en liten paus före nästa replik
        p = v["pitch"] if motor == "piper" else (SV_PITCH[vem] if motor == "sv" else 1.0)   # Kokoro-rösterna låter rätt utan tonhöjdsändring
        # tonhöjd: asetrate ändrar både ton och tempo; atempo ger rätt längd igen
        mal_langd = min(sek, mal)             # snabba bara upp om repliken inte får plats
        tempo = sek / mal_langd
        f = (sek / p) / mal_langd
        # Inlevelse: tonhöjd och effekter per känsla
        p *= {"shout": 1.10, "shock": 1.06}.get(mood, 1.0)
        if text.rstrip().endswith(("?", "?!")) and mood != "shout": p *= 1.06 if motor == "sv" else 1.03   # frågor: ljusare, nyfiken
        elif motor == "sv" and mood == "smug": p *= 0.98                                                      # svar: lugn och säker
        f = (sek / p) / mal_langd
        fx = {
            "shout": ",acompressor=threshold=-24dB:ratio=8:attack=2:release=60:makeup=4,"
                     "aecho=0.8:0.5:45|90:0.35|0.18,volume=2.6",
            "shock": "",
            "smug":  "",
        }.get(mood, "")
        polish = (",highpass=f=90,equalizer=f=250:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=3,"
                  "acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2") if motor == "sv" else ""
        filt = f"asetrate={int(sr * p)},aresample=44100,{atempo_kedja(f)}{polish}{fx}"
        klar = ROSTER / f"rad{i:02d}.wav"
        kor(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raa), "-af",
             f"{filt},apad=pad_dur=0.05", "-ac", "2", str(klar)])
        mal_db = MAL_DB.get(mood, MAL_DB_NORMAL)
        gain = 10 ** ((mal_db - talniva_db(klar)) / 20)
        delar.append((klar, start + 0.08, gain))
        print(f"Replik {i + 1:2d} ({vem}): {sek:.2f} s → passar i {mal:.2f} s"
              + (f" (snabbad {tempo:.2f}x)" if tempo > 1.001 else ""), flush=True)
        start += slot

    # Mixa: videons musik + alla repliker på sina tider
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", video]
    for f, _, _ in delar:
        cmd += ["-i", str(f)]
    filt = [f"[0:a]volume={MUSIC_GAIN}[m]"]
    for n, (_, t, g) in enumerate(delar, 1):
        ms = int(t * 1000)
        filt.append(f"[{n}:a]volume={g:.3f},adelay={ms}|{ms}[v{n}]")
    filt.append("".join(f"[v{n}]" for n in range(1, len(delar) + 1))
                + f"amix=inputs={len(delar)}:normalize=0,apad[vox]")
    filt.append("[vox]asplit=2[vx1][vx2]")
    # musiken sänks automatiskt när någon pratar (ducking) så rösterna hörs tydligt
    filt.append("[m][vx1]sidechaincompress=threshold=0.02:ratio=8:attack=5:release=300[md]")
    filt.append("[md][vx2]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.98:attack=1:release=30[a]")
    ut = str(Path(video).with_name(Path(video).stem.replace("_v2", "") + "_rost.mp4"))
    cmd += ["-filter_complex", ";".join(filt), "-map", "0:v", "-map", "[a]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", ut]
    kor(cmd)
    print(f"\nKlart! Videon med röster: {ut}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Användning: python3 lagg_till_roster.py <video.mp4>   (lägg <video>.json bredvid om det finns)")
    main(sys.argv[1], testlage="--test" in sys.argv, motor="piper" if "--piper" in sys.argv else "kokoro")
