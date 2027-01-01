#!/bin/bash
# Once per conversation: installs only what is missing, then says what is ready.
#   setup.sh             voice + Blender, for the 3D videos
#   setup.sh --footage   voice + speech-to-text, for editing the person's own clips
#   setup.sh --flat      voice only, for drawn videos
set -u
C="${VIRAL_SHORTS_CACHE:-$HOME/.cache/viral-shorts}"; mkdir -p "$C"
need() { python3 -c "import $1" 2>/dev/null; }
get() { # url file sha256
  [ -s "$2" ] && return 0
  curl -fsSL --retry 2 -m 500 -o "$2.part" "$1" || { rm -f "$2.part"; return 1; }
  [ -z "${3:-}" ] || echo "$3  $2.part" | sha256sum -c --status || { echo "checksum mismatch: $2"; rm -f "$2.part"; return 1; }
  mv "$2.part" "$2"
}
P=()
need numpy || P+=(numpy); need scipy || P+=(scipy); need PIL || P+=(pillow); need soundfile || P+=(soundfile); need playwright || P+=(playwright)
python3 -c "from kokoro_onnx import Kokoro; Kokoro.create_timed" 2>/dev/null || P+=("kokoro-onnx>=0.6.1"); need onnx || P+=(onnx)
[ "${1:-}" = --footage ] && { need sherpa_onnx || P+=(sherpa-onnx); }
[ ${#P[@]} -eq 0 ] || pip install --break-system-packages -q "${P[@]}" 2>&1 | grep -v -i warning | tail -3

# Blender itself, as a Python module (430 MB). It fits exactly one Python version; if this Python is another one, Blender gets its own.
B=bpy==5.3.1; blender() { [ -x "$C/bpy/bin/python" ] || python3 -c "import importlib.util,sys; sys.exit(importlib.util.find_spec('bpy') is None)" 2>/dev/null; }
if [ -z "${1:-}" ] && ! blender; then
  pip install --break-system-packages -q "$B" >/dev/null 2>&1 || {
    command -v uv >/dev/null || pip install --break-system-packages -q uv >/dev/null 2>&1
    uv venv -q --python 3.13 "$C/bpy" && { uv pip install -q --python "$C/bpy/bin/python" "$B" numpy || uv pip install -q --python "$C/bpy/bin/python" "bpy>=5.2,<6" numpy; } || rm -rf "$C/bpy"
  }
fi

R=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
if [ ! -s "$C/kokoro-timed.onnx" ]; then
  get "$R/voices-v1.0.bin" "$C/voices-v1.0.bin" bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d &&
  get "$R/kokoro-v1.0.onnx" "$C/kokoro-v1.0.onnx" 7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5 &&
  python3 - "$C" <<'E'
# The model knows how long every sound lasts but does not report it. Expose that number, so captions match the voice exactly.
import sys, os, onnx
from onnx import helper, TensorProto
c = sys.argv[1]; m = onnx.load(f'{c}/kokoro-v1.0.onnx')
m.graph.node.append(helper.make_node('Identity', ['/encoder/Cast_output_0'], ['duration']))
m.graph.output.append(helper.make_tensor_value_info('duration', TensorProto.INT64, None))
onnx.save(m, f'{c}/tmp.onnx'); os.replace(f'{c}/tmp.onnx', f'{c}/kokoro-timed.onnx'); os.remove(f'{c}/kokoro-v1.0.onnx')
E
fi
if [ "${1:-}" = --footage ] && [ ! -d "$C/stt" ]; then
  N=sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8
  get "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/$N.tar.bz2" "$C/stt.tar.bz2" &&
  mkdir -p "$C/stt.tmp" && tar xjf "$C/stt.tar.bz2" -C "$C/stt.tmp" --strip-components=1 && mv "$C/stt.tmp" "$C/stt" && rm -f "$C/stt.tar.bz2"
fi
ok() { printf '%-22s %s\n' "$1" "$2"; }
command -v ffmpeg >/dev/null && ok ffmpeg ready || ok ffmpeg MISSING
{ command -v google-chrome || command -v chromium || command -v chromium-browser || ls "$HOME"/.cache/ms-playwright/chromium* ; } >/dev/null 2>&1 && ok browser ready || ok browser "MISSING (try: python3 -m playwright install chromium)"
[ -s "$C/kokoro-timed.onnx" ] && ok voice ready || ok voice "MISSING (GitHub may be blocked here; make a music-and-text video: scenes with \"dur\" instead of \"say\")"
[ -n "${1:-}" ] || { blender && ok Blender ready || ok Blender "MISSING (drawn videos still work: short.py new DIR --flat)"; }
[ "${1:-}" != --footage ] || { [ -d "$C/stt" ] && ok "speech to text" ready || ok "speech to text" MISSING; }
