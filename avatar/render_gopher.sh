#!/usr/bin/env bash
set -euo pipefail

# Uso:
#   ./render_gopher.sh <ruta_audio.wav> [nombre_salida] [max_segundos]
# Ejemplo:
#   ./render_gopher.sh ../06-post/audio/wav/s01_jose_bienvenida.wav s01_gopher 8.0

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WAV="${1:?Indica la ruta a un archivo .wav}"
NAME="${2:-gopher_equilibrista}"
MAX_SEC="${3:-8.0}"
FPS="${FPS:-24}"
RES="${RES:-512}"
OUT_DIR="${OUT_DIR:-$SCRIPT_DIR/output}"
FRAMES_DIR="$OUT_DIR/frames_${NAME}"

mkdir -p "$OUT_DIR"
rm -rf "$FRAMES_DIR"

blender --background --python "$SCRIPT_DIR/gopher_equilibrista_animator.py" -- \
  --wav "$WAV" \
  --out-dir "$OUT_DIR" \
  --name "$NAME" \
  --max-sec "$MAX_SEC" \
  --fps "$FPS" \
  --res "$RES" \
  --transparent \
  --export-stl

# 1) Video demo MP4 con audio mezclado
ffmpeg -y -framerate "$FPS" -i "$FRAMES_DIR/frame_%04d.png" -t "$MAX_SEC" -i "$WAV" \
  -filter_complex "color=c=#E6F6FA:s=${RES}x${RES}:r=${FPS}[bg];[bg][0:v]overlay=shortest=1:format=auto[v]" \
  -map "[v]" -map 1:a -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest \
  "$OUT_DIR/${NAME}_demo.mp4" 2>/dev/null

# 2) Overlay WebM VP9 con fondo transparente (alpha) para superponer en slides/codigo
ffmpeg -y -framerate "$FPS" -i "$FRAMES_DIR/frame_%04d.png" -t "$MAX_SEC" -i "$WAV" \
  -map 0:v -map 1:a -c:v libvpx-vp9 -pix_fmt yuva420p -auto-alt-ref 0 -b:v 1M -c:a libopus -shortest \
  "$OUT_DIR/${NAME}_overlay.webm" 2>/dev/null

# Limpiar secuencia intermedia de PNGs para no llenar disco
rm -rf "$FRAMES_DIR"

echo "Listo:"
echo "  MP4 demo:       $OUT_DIR/${NAME}_demo.mp4"
echo "  WebM alpha:     $OUT_DIR/${NAME}_overlay.webm"
echo "  STL watertight: $OUT_DIR/${NAME}_print.stl"
echo "  Blender rig:    $OUT_DIR/${NAME}.blend"
