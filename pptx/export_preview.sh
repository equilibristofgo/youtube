#!/usr/bin/env bash
# Convierte un archivo .pptx a PDF y a imágenes PNG 1920x1080 usando LibreOffice headless.
# Uso: ./export_preview.sh proximos_pasos.pptx [directorio_salida]

set -euo pipefail

PPTX_FILE="${1:-proximos_pasos.pptx}"
OUT_DIR="${2:-preview}"

mkdir -p "$OUT_DIR"

libreoffice --headless --convert-to pdf --outdir "$OUT_DIR" "$PPTX_FILE"

BASENAME="$(basename "${PPTX_FILE%.*}")"
PDF_FILE="$OUT_DIR/${BASENAME}.pdf"

pdftoppm -png -r 144 "$PDF_FILE" "$OUT_DIR/${BASENAME}_slide"
echo "Exportado PDF y capturas PNG en: $OUT_DIR/"

