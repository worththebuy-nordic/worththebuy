"""Swedish TTS for Worth The Buy: Piper VITS voices (sv_SE nst / alma / lisa) via onnxruntime + espeak-ng phonemes.
synth(text, out, voice) writes a wav; say(text, voice) returns a cached wav path (same audio for timing and mixing)."""
import json, subprocess, sys, re, wave, os, hashlib
import numpy as np, onnxruntime as ort
WORK = os.environ.get("WTB_WORK", os.path.expanduser("~/wtb"))
D = os.environ.get("SV_VOICE_DIR", os.path.join(WORK, "sv_voice"))
CACHE = os.path.join(WORK, "sv_cache")
ESPEAK = os.environ.get("ESPEAK", "espeak-ng")
# per voice: faster than default, calmer/smoother (lower noise) for a friendlier tone
SETTINGS = {"nst": dict(length_scale=0.86, noise=0.45, noise_w=0.55),
            "alma": dict(length_scale=0.88, noise=0.5, noise_w=0.6),
            "lisa": dict(length_scale=0.88, noise=0.5, noise_w=0.6)}
_s = {}

def _load(voice):
    if voice not in _s:
        base = os.path.join(D, f"sv_SE-{voice}-medium.onnx")
        cfg = json.load(open(base + ".json"))
        _s[voice] = (ort.InferenceSession(base, providers=["CPUExecutionProvider"]), cfg["phoneme_id_map"], cfg["audio"]["sample_rate"])
    return _s[voice]

# words espeak-ng says badly in Swedish -> spelling that comes out right
FIX = {r"\bUSB-C\b": "U S B C", r"\bUSB\b": "U S B", r"\bmAh\b": "milliamperetimmar", r"\bLED\b": "L E D",
       r"\bWi-?Fi\b": "vajfaj", r"\bapp(en)?\b": r"äpp\1", r"\bPOV\b": "", r"\bok\b": "okej", r"\bmax\b": "max"}

def normalize(text):
    for k, v in FIX.items(): text = re.sub(k, v, text)
    text = text.replace("…", ",").replace("...", ",").replace("−", "minus ").replace("°", " grader")
    return re.sub(r"\s+", " ", text).strip(" ,:")

def phonemes(text):
    out = []
    for part in re.findall(r"[^.!?,;:]+[.!?,;:]*", text):
        part = part.strip()
        if not part: continue
        p = subprocess.run([ESPEAK, "-q", "-v", "sv", "--ipa", part], capture_output=True, text=True).stdout
        p = " ".join(p.split()).replace("_", "")
        punct = re.findall(r"[.!?,;:]+$", part)
        if punct: p += punct[0][-1]
        out.append(p)
    return " ".join(out)

def synth(text, out, voice="nst", **kw):
    sess, IDS, SR = _load(voice)
    st = {**SETTINGS.get(voice, {}), **kw}
    ph = phonemes(normalize(text))
    ids = [IDS["^"][0], IDS["_"][0]]
    for c in ph:
        if c in IDS: ids += IDS[c] + IDS["_"]
    ids += IDS["$"]
    x = np.array([ids], dtype=np.int64)
    audio = sess.run(None, {"input": x, "input_lengths": np.array([x.shape[1]], dtype=np.int64),
                            "scales": np.array([st["noise"], st["length_scale"], st["noise_w"]], dtype=np.float32)})[0].squeeze()
    # trim silence at both ends so timing is tight
    thr = 0.02 * np.abs(audio).max(); nz = np.where(np.abs(audio) > thr)[0]
    if len(nz): audio = audio[max(0, nz[0] - 400): nz[-1] + 1200]
    audio = np.clip(audio / max(0.01, np.abs(audio).max()) * 0.9, -1, 1)
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((audio * 32767).astype(np.int16).tobytes())
    return ph, len(audio) / SR

def say(text, voice="nst"):
    """cached synthesis: returns (path, seconds)"""
    os.makedirs(CACHE, exist_ok=True)
    h = hashlib.sha1(f"{voice}|{SETTINGS.get(voice)}|{text}".encode()).hexdigest()[:16]
    p = os.path.join(CACHE, f"{voice}_{h}.wav")
    if not os.path.exists(p): synth(text, p, voice)
    with wave.open(p) as w: return p, w.getnframes() / w.getframerate()

if __name__ == "__main__":
    print(synth(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "nst"))
