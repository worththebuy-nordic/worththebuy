#!/bin/bash
# Swedish voice for Worth The Buy: Piper sv_SE-nst-medium (MIT, NST dataset) fetched over git from GitHub
# (huggingface.co is blocked in the cloud workspace). Needs espeak-ng (setup_tts.sh) and onnxruntime.
set -e
DEST="${WTB_WORK:-$HOME/wtb}/sv_voice"
mkdir -p "$DEST"
if [ ! -s "$DEST/sv_SE-nst-medium.onnx" ]; then
  T=$(mktemp -d)
  git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/Nilshehe/Bob.git "$T/bob"
  (cd "$T/bob" && git checkout HEAD -- sv_SE-nst-medium.onnx sv_SE-nst-medium.onnx.json)
  [ "$(stat -c %s "$T/bob/sv_SE-nst-medium.onnx")" = "63104526" ] || { echo "unexpected model size"; exit 1; }
  mv "$T/bob/sv_SE-nst-medium.onnx" "$T/bob/sv_SE-nst-medium.onnx.json" "$DEST/"
  rm -rf "$T"
fi
echo "Swedish voice ready in $DEST"
