#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p build
while read -r url; do
    file="build/${url##*/}"
    if [ ! -f "$file" ]; then
        curl -fsSL --retry 2 "https://huggingface.co/$url" -o "$file.part"
        mv "$file.part" "$file"
    fi
done <pilot/models.txt
sha256sum -c pilot/checksums
[ -x build/native/bin/python ] || uv venv --python python3 build/native
CMAKE_BUILD_PARALLEL_LEVEL=5 uv pip install --python build/native/bin/python llama-cpp-python==0.3.16
build/native/bin/python -m pilot.local
python3 -m pilot.score
