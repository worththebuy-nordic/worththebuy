"""Swedish TTS: Piper sv_SE-nst-medium (VITS) via onnxruntime + espeak-ng phonemes."""
import json, subprocess, sys, re, wave, os
import numpy as np, onnxruntime as ort
D = os.environ.get("SV_VOICE_DIR", os.path.join(os.environ.get("WTB_WORK", os.path.expanduser("~/wtb")), "sv_voice"))
ESPEAK = os.environ.get("ESPEAK", "/opt/espeak/bin/espeak-ng")
cfg = json.load(open(f"{D}/sv_SE-nst-medium.onnx.json"))
IDS = cfg["phoneme_id_map"]; SR = cfg["audio"]["sample_rate"]
sess = ort.InferenceSession(f"{D}/sv_SE-nst-medium.onnx", providers=["CPUExecutionProvider"])

def phonemes(text):
    out = []
    for part in re.findall(r"[^.!?,;:]+[.!?,;:]*", text):
        p = subprocess.run([ESPEAK, "-q", "-v", "sv", "--ipa", part.strip()], capture_output=True, text=True).stdout
        p = " ".join(p.split()).replace("_", "")
        punct = re.findall(r"[.!?,;:]+$", part.strip())
        if punct: p += punct[0][-1]
        out.append(p)
    return " ".join(out)

def synth(text, out, length_scale=1.0, noise=0.667, noise_w=0.8):
    ph = phonemes(text)
    ids = [IDS["^"][0], IDS["_"][0]]
    for c in ph:
        if c in IDS: ids += IDS[c] + IDS["_"]
    ids += IDS["$"]
    x = np.array([ids], dtype=np.int64)
    audio = sess.run(None, {"input": x, "input_lengths": np.array([x.shape[1]], dtype=np.int64),
                            "scales": np.array([noise, length_scale, noise_w], dtype=np.float32)})[0].squeeze()
    audio = np.clip(audio / max(0.01, np.abs(audio).max()) * 0.9, -1, 1)
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((audio * 32767).astype(np.int16).tobytes())
    return ph, len(audio) / SR

if __name__ == "__main__":
    print(synth(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.0))
