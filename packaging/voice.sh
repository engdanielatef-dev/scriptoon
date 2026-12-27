#!/bin/sh
# the voice engine as its own small program (dist/voice)
set -e
python -m pip install -q -r requirements.txt pyinstaller
python -m PyInstaller --noconfirm --clean --onedir --console --name vm-voice --paths . --collect-all kokoro_onnx --collect-all espeakng_loader --collect-all phonemizer --collect-all onnxruntime --copy-metadata kokoro_onnx --workpath build/voice --specpath build --distpath build/out voice.py
mkdir -p dist; rm -rf dist/voice; mv build/out/vm-voice dist/voice
