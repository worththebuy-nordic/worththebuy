# Worth The Buy studio – updated scripts (2026-12-01)

Copy these over the plugin's `skills/run-worththebuy-pipeline/scripts/` before rendering:

    cp $HOME/worththebuy/studio/*.py $HOME/worththebuy/studio/*.sh <plugin scripts dir>/

- Swedish videos: spec `"lang": "sv"` → Swedish on-screen texts (LÄNK I BIO, FALLET LÖST, FALL #, ANIMERAD · AI-GENERERAD) and closing line "Länk i bio. Fallet löst.". Voices: Boxy = sv_SE-nst (male), product = `"sv_voice": "alma"` (female, default) or "lisa". Run `bash setup_sv_voice.sh` once (needs espeak-ng from setup_tts.sh). Timing is automatic for Swedish: each line lasts as long as its voice + a short beat (no speed-ups); the durations in the spec are ignored. Use "say" for how numbers/words are spoken. Example: example_noco40_sv_spec.json + example_props_noco40_sv.py (figure: project claude/specs/noco40/figure_noco40.py).
- Real product clip: `python3 append_real_clip.py <video_rost.mp4> <owner's clip or photo> --sec 3` adds 3 s of the real product with "Så här ser den ut på riktigt" + "LÄNK I BIO". Only footage the owner filmed.
