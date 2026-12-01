"""Append a short clip of the REAL product (filmed by the owner) to a finished Worth The Buy video.

Usage: python3 append_real_clip.py <video_rost.mp4> <owner_clip.(mp4|mov|jpg|png)> [--sec 3] [--start 0] [--lang sv] [--out OUT.mp4]

- The clip is scaled/cropped to 1080x1920, its own sound is removed, the music tail keeps playing quietly.
- A label is drawn on top: "Så här ser den ut på riktigt" + "LÄNK I BIO" (or English with --lang en).
- A still photo works too (slow zoom).
Only use footage the owner filmed or owns. Never Amazon or manufacturer images/video.
"""
import sys, os, subprocess, json, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw
from make_video import W, H, font, MINT, DARK, WHITE

def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default

video, clip = sys.argv[1], sys.argv[2]
sec = float(arg("--sec", 3)); start = float(arg("--start", 0)); lang = arg("--lang", "sv")
out = arg("--out", video.replace(".mp4", "_real.mp4"))
T = {"sv": ("Så här ser den ut på riktigt", "LÄNK I BIO"), "en": ("The real thing", "LINK IN BIO")}[lang]

tmp = tempfile.mkdtemp()
# overlay label
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
d.rectangle((0, 0, W, 420), fill=(8, 38, 48, 170))
f1 = font("InterDisplay-Black.otf", 64); f2 = font("InterDisplay-Black.otf", 84)
d.text(((W - d.textlength(T[0], font=f1)) / 2, 270), T[0], font=f1, fill=WHITE)
tw = d.textlength(T[1], font=f2); y = H - 380
d.rounded_rectangle((W / 2 - tw / 2 - 50, y, W / 2 + tw / 2 + 50, y + 125), radius=60, fill=MINT)
d.text((W / 2 - tw / 2, y + 16), T[1], font=f2, fill=DARK)
d.polygon([(W / 2 - 40, y + 150), (W / 2 + 40, y + 150), (W / 2, y + 200)], fill=MINT)
ovp = os.path.join(tmp, "ov.png"); ov.save(ovp)

info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                  "stream=r_frame_rate", "-of", "json", video], capture_output=True, text=True).stdout)
fps = info["streams"][0]["r_frame_rate"]
is_img = clip.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".heic"))
src = (["-loop", "1", "-t", str(sec), "-i", clip] if is_img else ["-ss", str(start), "-t", str(sec), "-i", clip])
vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
      + (f"zoompan=z='min(zoom+0.0012,1.12)':d=1:s={W}x{H}:fps={fps}," if is_img else f"fps={fps},")
      + "setsar=1,format=yuv420p")
part = os.path.join(tmp, "real.mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *src, "-i", ovp,
                "-f", "lavfi", "-t", str(sec), "-i", "anullsrc=r=44100:cl=stereo",
                "-filter_complex", f"[0:v]{vf}[c];[c][1:v]overlay=0:0,format=yuv420p[v]",
                "-map", "[v]", "-map", "2:a", "-t", str(sec), "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                "-c:a", "aac", "-b:a", "192k", "-ar", "44100", part], check=True)
# join: main video + real clip (short crossfade on video, music tail fades out under the clip)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                           capture_output=True, text=True).stdout)
xf = 0.25; off = dur - xf
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", part, "-filter_complex",
                f"[0:v]fps={fps},format=yuv420p,setsar=1[a0];[1:v]fps={fps},format=yuv420p,setsar=1[b0];"
                f"[a0][b0]xfade=transition=fade:duration={xf}:offset={off:.3f}[v];"
                f"[0:a]aresample=44100,apad=pad_dur={sec},afade=t=out:st={dur - 0.2:.3f}:d={sec},alimiter=limit=0.98[a]",
                "-map", "[v]", "-map", "[a]", "-t", f"{dur + sec - xf:.3f}", "-c:v", "libx264", "-crf", "18",
                "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out],
               check=True)
print("video:", out)
