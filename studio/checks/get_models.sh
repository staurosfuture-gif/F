#!/bin/bash
# bash get_models.sh : installs two speech recognisers (about 1.1 GB) into /home/claude/asr, for hear.py. Safe to run twice.
set -e; mkdir -p /home/claude/asr; cd /home/claude/asr; pip install -q --break-system-packages sherpa-onnx; U=https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models
for f in sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8 sherpa-onnx-whisper-small.en; do [ -d $f ] || { curl -fsSL --retry 3 -o m.tar.bz2 $U/$f.tar.bz2; tar xjf m.tar.bz2; rm m.tar.bz2; }; done
sha256sum -c --quiet <<S
742e2e690c0e3c4196a7563c78152828e6c11a8c91f8c9152844ea8541355837  sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/encoder.int8.onnx
b6678f0e972a038eb45f0f891c3a6be4a810131570e1d4b4702112a7b5aacfbb  sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/encoder.int8.weights
4d097bae3bac5c96018d5293ba39f1b657296102b142affda40378f38b020f41  sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/decoder.int8.onnx
77a29f3e5ac7d37074e0af465391b80f314015d5b97f0f90c6c7767f1d56f428  sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/joiner.int8.onnx
8bdac288f369aa94ee2194059238c465ed82ea9d47ee8fa4a8c0a891873e462f  sherpa-onnx-whisper-small.en/small.en-encoder.int8.onnx
710ccf890e10f3faa15f51ec346081a2723c9f3adb6e4da81c6573a5a6f877fb  sherpa-onnx-whisper-small.en/small.en-decoder.int8.onnx
S
echo ASR READY
