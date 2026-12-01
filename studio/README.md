# Worth The Buy studio – updated scripts (2026-12-01)

Copy these over the plugin's `skills/run-worththebuy-pipeline/scripts/` before rendering:

    cp $HOME/worththebuy/studio/*.py $HOME/worththebuy/studio/*.sh <plugin scripts dir>/

- Swedish videos: spec `"lang": "sv"` → Swedish on-screen texts (LÄNK I BIO, FALLET LÖST, FALL #, ANIMERAD · AI-GENERERAD) and closing line "Länk i bio. Fallet löst.". add_voices.py then uses the Swedish voice (Piper sv_SE-nst-medium, run `bash setup_sv_voice.sh` once; needs espeak-ng from setup_tts.sh). `"voice_pitch"` (default 1.1) sets the product's pitch, Boxy is 0.9.
- Real product clip: `python3 append_real_clip.py <video_rost.mp4> <owner's clip or photo> --sec 3` adds 3 s of the real product with "Så här ser den ut på riktigt" + "LÄNK I BIO". Only footage the owner filmed.
