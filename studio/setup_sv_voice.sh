#!/bin/bash
# Swedish voices for Worth The Buy (Piper VITS): nst (male, Boxy) + alma and lisa (female, product).
# huggingface.co is blocked in the cloud workspace, so: nst via git from GitHub, alma/lisa from sherpa-onnx GitHub releases.
# Needs espeak-ng (setup_tts.sh) and onnxruntime.
set -e
DEST="${WTB_WORK:-$HOME/wtb}/sv_voice"; mkdir -p "$DEST"; T=$(mktemp -d)
if [ ! -s "$DEST/sv_SE-nst-medium.onnx" ]; then
  git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/Nilshehe/Bob.git "$T/bob"
  (cd "$T/bob" && git checkout HEAD -- sv_SE-nst-medium.onnx sv_SE-nst-medium.onnx.json)
  [ "$(stat -c %s "$T/bob/sv_SE-nst-medium.onnx")" = "63104526" ] || { echo "unexpected nst model size"; exit 1; }
  mv "$T/bob/"sv_SE-nst-medium.onnx* "$DEST/"
fi
for v in alma lisa; do
  if [ ! -s "$DEST/sv_SE-$v-medium.onnx" ]; then
    curl -sSL -o "$T/$v.tar.bz2" "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-sv_SE-$v-medium.tar.bz2"
    tar xjf "$T/$v.tar.bz2" -C "$T"
    mv "$T/vits-piper-sv_SE-$v-medium/"sv_SE-$v-medium.onnx* "$DEST/"
  fi
done
rm -rf "$T"; echo "Swedish voices ready in $DEST"; ls "$DEST"
