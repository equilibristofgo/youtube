# Avatar Gopher Equilibrista (*Equilibrist of Go*)

Generador modular 3D con estética 2D (*Blender Freestyle*) y dicción real por fonemas en español (**Rhubarb Lip Sync 1.14.0**) para animar los episodios de YouTube e imprimir la mascota oficial en 3D.

## Qué incluye
- `gopher_equilibrista_animator.py`: construye el Gopher Equilibrista (cápsula continua, chaleco en V con solapas, pajarita y lentejuelas, brazos orgánicos continuos con Armature real y manos, párpados esféricos con pestañas), sincroniza la boca al `.wav` con Rhubarb Lip Sync, exporta frames RGBA transparentes, el `.blend` editable y un `.stl` 100 % *watertight* (100 mm).
- `render_gopher.sh`: script de un solo comando para generar `.mp4` demo, `.webm` con fondo transparente (VP9 alpha), `.stl` y `.blend` a partir de cualquier `.wav` de tus posts (`05-post`, `06-post`, `07-post`, etc.).
- `output/`: resultados listos del piloto sincronizado con `06-post/audio/wav/s01_jose_bienvenida.wav`.

## Requisitos del entorno (ya instalados en el host)
- **Blender 4.3+** (`blender` en `PATH`)
- **ffmpeg** con `libx264` y `libvpx-vp9`
- **Rhubarb Lip Sync 1.14.0** en `/mnt/registry-data/general-backup/venvs/rhubarb/rhubarb` *(0 bytes en `/`; si no estuviera presente, el script hace fallback automático a envolvente RMS).*

## Uso rápido

### 1. Generar el Gopher hablando para una escena `.wav`
```bash
cd /home/jose/workspace/equilibristofgo/youtube/avatar
./render_gopher.sh ../06-post/audio/wav/s01_jose_bienvenida.wav gopher_equilibrista 8.0
```
*(Para renderizar un audio completo, pasa su duración en segundos en el 3er parámetro, p. ej. `27.0`.)*

### 2. Superponer el Gopher transparente sobre una slide o vídeo 1080p
```bash
ffmpeg -i ../06-post/output/video6_gojig_legacy_1080p.mp4 \
  -c:v libvpx-vp9 -i output/gopher_equilibrista_overlay.webm \
  -filter_complex "[1:v]scale=340:-1[g];[0:v][g]overlay=30:H-h-30:shortest=1" \
  -c:a copy salida_con_gopher.mp4
```

### 3. Impresión 3D (OrcaSlicer)
Abre directamente `output/gopher_equilibrista_print.stl` en **OrcaSlicer**: está verificado como sólido 100 % *watertight* (`100 mm` de alto, apoyado en `Z = 0`).
