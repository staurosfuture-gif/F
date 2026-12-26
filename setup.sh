#!/bin/bash
# bash setup.sh [target] : puts the studio in place (default /home/claude) and installs what it needs. Safe to run twice.
set -e; T=${1:-/home/claude}; H=$(cd "$(dirname "$0")"; pwd); mkdir -p "$T"; cp -r "$H/studio/." "$T/"; cd "$T"
pip install -q --break-system-packages kokoro-onnx==0.6.1 pocketsphinx==5.1.1 soundfile pyloudnorm scipy numpy
(cd video && npm ci --silent); for d in video2 video3 video04 brand shorts; do ln -sfn ../video/node_modules $d/node_modules; done
mkdir -p tts_test; U=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
get(){ [ -f "tts_test/$2" ] && echo "$3  tts_test/$2" | sha256sum -c --quiet 2>/dev/null || { curl -fsSL --retry 3 -o "tts_test/$2" "$U/$1"; echo "$3  tts_test/$2" | sha256sum -c; }; }
get kokoro-v1.0.onnx model_full.onnx 7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5
get voices-v1.0.bin voices.bin bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d
for d in video video2 video3 video04; do mkdir -p $d/scenes $d/stills $d/out $d/audio; done; which ffmpeg node; echo READY
