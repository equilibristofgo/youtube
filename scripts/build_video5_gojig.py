#!/usr/bin/env python3
"""
build_video5_gojig.py

Fábrica automatizada completa para el Episodio 05: gojig (Agente Neuro-Simbólico MCP en Go).
Fases (--stage):
  - audio:    sintetiza las 22 locuciones con kokoro-tts (Jose=em_alex, Jarvis=em_santa)
  - assets:   renderiza Prólogo Star Wars 3D (Blender), 5 bumpers, Orbe reactivo Jarvis y tarjetas Jose/Outro
  - assemble: sincroniza cada clip 1080p con su WAV (tpad / setpts) y ensambla el máster final 1080p
  - all:      ejecuta audio -> assets -> assemble
"""

import argparse
import json
import math
import os
import subprocess
import sys
import time
import wave
from pathlib import Path
import requests
from PIL import Image, ImageDraw, ImageFont

YOUTUBE_DIR = Path("/home/jose/workspace/equilibristofgo/youtube")
POST_DIR = YOUTUBE_DIR / "05-post"
AUDIO_DIR = POST_DIR / "audio"
CLIPS_DIR = POST_DIR / "clips"
BUMPERS_DIR = CLIPS_DIR / "bumpers"
TARJETAS_DIR = POST_DIR / "tarjetas"
OUTPUT_DIR = POST_DIR / "output"
SEGMENTS_DIR = Path("/tmp/video5_segments")

SCRIPT_JSON = AUDIO_DIR / "guion_video5_gojig.json"
MANIFEST_JSON = AUDIO_DIR / "manifest_audio.json"
FINAL_MP4 = OUTPUT_DIR / "video5_gojig_mcp_final_1080p.mp4"

TTS_URL = os.environ.get("TTS_BASE_URL", "http://localhost:8880")
FPS = 25

BUMPERS = {
    "bumper_01_factoria": {
        "part": "BLOQUE 01 // LA FACTORÍA GOJIG",
        "title": "Un 7B Local dentro de un Embudo Determinista",
        "subtitle": "Continue.dev + ovms-tool-proxy + gojig MCP en 12 GB VRAM",
    },
    "bumper_02_11_tools": {
        "part": "BLOQUE 02 // LAS 11 HERRAMIENTAS DE GO",
        "title": "El Arsenal Determinista a Cero Tokens",
        "subtitle": "gopls · AST · goimports · vet · nilness · -race · Delve · ruleguard · gremlins · fuzz",
    },
    "bumper_03_continue_mcp": {
        "part": "BLOQUE 03 // DEMO REAL EN VIVO",
        "title": "De 6 a 50 Líneas de Strategy en VS Code Web",
        "subtitle": "Continue.dev + binario real gojig MCP + Rayos X paso a paso",
    },
    "bumper_04_embudo_escalado": {
        "part": "BLOQUE 04 // ESCALADO Y 12 GB VRAM",
        "title": "12 Patrones GoF, Pet Clinic y Online Store",
        "subtitle": "-92,2% en tokens con contexto quirúrgico y veredicto honesto 7B vs 14B",
    },
    "bumper_05_debate_jarvis": {
        "part": "BLOQUE 05 // DEBATE TÉCNICO",
        "title": "Jose vs. Jarvis (Orbe Holográfico)",
        "subtitle": "Por qué Go nativo para MCP y cómo evitar bucles infinitos",
    },
}


def load_font(size: int, bold: bool = True):
    path = (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    )
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def get_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def ensure_kokoro():
    subprocess.run(["docker", "stop", "f5-tts"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["docker", "start", "kokoro-tts"], check=True, stdout=subprocess.DEVNULL)
    for _ in range(45):
        for ep in ("/v1/models", "/docs", "/health", "/"):
            try:
                r = requests.get(f"{TTS_URL}{ep}", timeout=2)
                if r.status_code == 200:
                    print(f"✅ kokoro-tts listo en {TTS_URL}{ep}")
                    return
            except Exception:
                pass
        time.sleep(1.5)
    raise RuntimeError("Timeout esperando a kokoro-tts en :8880")


def stage_audio():
    print("\n================ STAGE 1: SÍNTESIS DE AUDIO ================")
    ensure_kokoro()
    scenes = json.loads(SCRIPT_JSON.read_text(encoding="utf-8"))
    manifest = []
    total_dur = 0.0

    for sc in scenes:
        sid = sc["id"]
        speaker = sc["speaker"]
        wav_path = AUDIO_DIR / f"{sid}.wav"
        voice = "em_alex" if speaker == "jose" else "em_santa"

        if not wav_path.exists() or wav_path.stat().st_size < 4000:
            print(f"🎙️ [{speaker.upper():6s}] {sid} ({voice})...")
            resp = requests.post(
                f"{TTS_URL}/v1/audio/speech",
                json={"model": "kokoro", "input": sc["text"], "voice": voice, "response_format": "wav"},
                timeout=180,
            )
            resp.raise_for_status()
            raw_tmp = AUDIO_DIR / f"{sid}.raw.wav"
            raw_tmp.write_bytes(resp.content)
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_tmp), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(wav_path)],
                check=True,
            )
            raw_tmp.unlink(missing_ok=True)
        else:
            print(f"⏭️ Reutilizando {wav_path.name}")

        dur = get_duration(wav_path)
        total_dur += dur
        entry = dict(sc)
        entry["wav"] = str(wav_path)
        entry["duration_sec"] = round(dur, 3)
        manifest.append(entry)
        print(f"   ✓ {wav_path.name}: {dur:.2f}s")

    MANIFEST_JSON.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n✅ Manifest guardado en {MANIFEST_JSON} (duración total locución: {total_dur/60:.2f} min)")


def make_bumper(bid: str, spec: dict) -> Path:
    BUMPERS_DIR.mkdir(parents=True, exist_ok=True)
    out_mp4 = BUMPERS_DIR / f"{bid}.mp4"
    out_png = BUMPERS_DIR / f"{bid}.png"

    img = Image.new("RGBA", (1920, 1080), (11, 15, 25, 255))
    draw = ImageDraw.Draw(img)
    for x in range(0, 1920, 80):
        draw.line([(x, 0), (x, 1080)], fill=(22, 30, 48, 255), width=1)
    for y in range(0, 1080, 80):
        draw.line([(0, y), (1920, y)], fill=(22, 30, 48, 255), width=1)

    draw.rectangle([(150, 160), (1770, 920)], outline=(56, 189, 248, 255), width=3)
    draw.rectangle([(162, 172), (1758, 908)], outline=(30, 48, 72, 255), width=1)

    f_badge = load_font(26, bold=True)
    f_title = load_font(56, bold=True)
    f_sub = load_font(30, bold=False)

    badge = spec["part"]
    bbox = draw.textbbox((0, 0), badge, font=f_badge)
    bw = bbox[2] - bbox[0]
    draw.rounded_rectangle([(230, 300), (230 + bw + 48, 358)], radius=8, fill=(14, 38, 62, 255), outline=(56, 189, 248, 255), width=2)
    draw.text((254, 314), badge, font=f_badge, fill=(56, 189, 248, 255))
    draw.text((230, 415), spec["title"], font=f_title, fill=(244, 248, 255, 255))
    draw.text((230, 520), spec["subtitle"], font=f_sub, fill=(148, 163, 184, 255))
    draw.line([(230, 620), (1680, 620)], fill=(56, 189, 248, 120), width=3)
    draw.text((230, 650), "EQUILIBRISTAS DE GOLANG · EPISODIO 05 · github.com/equilibristofgo/gojig", font=load_font(24, bold=True), fill=(250, 204, 21, 255))

    img.convert("RGB").save(out_png)
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-loop", "1", "-t", "2.6", "-i", str(out_png),
            "-f", "lavfi", "-t", "2.6", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
            "-vf", "fade=t=in:st=0:d=0.35,fade=t=out:st=2.2:d=0.4",
            "-r", str(FPS), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast",
            "-c:a", "aac", "-b:a", "192k", "-shortest", str(out_mp4),
        ],
        check=True,
    )
    return out_mp4


def render_star_wars_ep5(duration_sec: float) -> Path:
    """Renderiza el prólogo Star Wars 3D (perspectiva real + estrellas + fade al horizonte) en ~10s vía Pillow+FFmpeg."""
    import random
    import numpy as np

    out_mp4 = CLIPS_DIR / "prologo_star_wars_ep5.mp4"
    dur = max(18, int(math.ceil(duration_sec)) + 1)
    total_frames = dur * FPS
    print(f"🌌 Renderizando Prólogo Star Wars 3D ({dur}s @ 1080p, perspectiva Pillow+FFmpeg)...")

    # 1. Crear lienzo plano de texto amarillo de alta resolución
    crawl_lines = [
        "EPISODIO V",
        "EL DESPERTAR DE LOS GUARDARRAÍLES",
        "",
        "Hace no mucho tiempo, en un repositorio",
        "no tan lejano...",
        "",
        "La galaxia del software sucumbió ante el",
        "imperio de los contextos gigantes y la",
        "fuerza bruta de cientos de miles de tokens",
        "solo para cambiar tres líneas de código.",
        "",
        "Pero en los confines del código abierto,",
        "la resistencia de Golang presenta gojig:",
        "un arnés determinista y servidor MCP",
        "escrito íntegramente en Go puro.",
        "",
        "Uniendo un modelo local de 7B en 12 GB",
        "con las 11 herramientas del compilador:",
        "gopls, AST, goimports, go vet, nilness,",
        "-race, Delve, ruleguard, gremlins y fuzz.",
        "",
        "Preparaos para entrar en la factoría...",
    ]

    src_w, src_h = 1600, 2200
    text_canvas = Image.new("RGBA", (src_w, src_h), (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(text_canvas)
    f_ep = load_font(78, bold=True)
    f_sub = load_font(62, bold=True)
    f_body = load_font(52, bold=True)

    y = 80
    for idx, line in enumerate(crawl_lines):
        if line == "":
            y += 46
            continue
        fnt = f_ep if idx == 0 else (f_sub if idx == 1 else f_body)
        bbox = tdraw.textbbox((0, 0), line, font=fnt)
        tw = bbox[2] - bbox[0]
        tdraw.text(((src_w - tw) // 2, y), line, font=fnt, fill=(255, 218, 20, 255))
        y += 88 if idx <= 1 else 74

    # 2. Campo estelar fijo 1920x1080
    random.seed(42)
    bg_stars = Image.new("RGBA", (1920, 1080), (4, 6, 16, 255))
    sdraw = ImageDraw.Draw(bg_stars)
    for _ in range(280):
        sx = random.randint(0, 1919)
        sy = random.randint(0, 1079)
        r = random.choice([1, 1, 1, 2, 2, 3])
        br = random.randint(150, 255)
        sdraw.ellipse([(sx - r, sy - r), (sx + r, sy + r)], fill=(br, br, min(255, br + 15), 255))

    # 3. Matriz de transformación proyectiva (rectángulo fuente -> trapecio Star Wars)
    def find_coeffs(pa, pb):
        matrix = []
        for p1, p2 in zip(pa, pb):
            matrix.append([p1[0], p1[1], 1, 0, 0, 0, -p2[0] * p1[0], -p2[0] * p1[1]])
            matrix.append([0, 0, 0, p1[0], p1[1], 1, -p2[1] * p1[0], -p2[1] * p1[1]])
        A = np.array(matrix, dtype=np.float64)
        B = np.array(pb, dtype=np.float64).reshape(8)
        return np.linalg.solve(A, B).tolist()

    # Destino (trapecio en pantalla 1920x1080) -> Fuente (ventana deslizante 1600x1100)
    win_h = 1100
    dst_quad = [(640, 120), (1280, 120), (1920, 1080), (0, 1080)]
    src_quad = [(0, 0), (src_w, 0), (src_w, win_h), (0, win_h)]
    coeffs = find_coeffs(dst_quad, src_quad)

    # Máscara de desvanecimiento hacia el horizonte superior (y=120..420)
    fade_y = np.ones((1080, 1), dtype=np.float32)
    fade_y[:120, 0] = 0.0
    fade_y[120:420, 0] = np.linspace(0.0, 1.0, 300)

    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgba", "-s", "1920x1080", "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(total_frames):
        progress = f / float(max(1, total_frames - 1))
        # Deslizar ventana desde antes de empezar el texto hasta desaparecer arriba
        scroll_y = int(-win_h * 0.78 + progress * (src_h + win_h * 0.75))
        window = Image.new("RGBA", (src_w, win_h), (0, 0, 0, 0))
        window.paste(text_canvas, (0, -scroll_y))
        warped = window.transform((1920, 1080), Image.Transform.PERSPECTIVE, coeffs, Image.Resampling.BILINEAR)

        # Aplicar desvanecimiento al horizonte en el canal alfa
        arr = np.array(warped, dtype=np.float32)
        arr[:, :, 3] *= fade_y
        warped_faded = Image.fromarray(arr.astype(np.uint8), "RGBA")
        frame = Image.alpha_composite(bg_stars, warped_faded)
        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("Error renderizando prologo Star Wars")
    print(f"   ✓ {out_mp4.name}")
    return out_mp4


def render_jarvis_fullhd(wav_path: Path, out_mp4: Path, question_label: str):
    sys.path.insert(0, str(YOUTUBE_DIR / "scripts"))
    import generar_avatar_jarvis_orb as jarvis_mod

    duration, rms_vals = jarvis_mod.compute_rms_envelope(str(wav_path), FPS)
    font_badge = jarvis_mod.load_font(22)
    f_title = load_font(38, bold=True)
    f_sub = load_font(24, bold=False)

    print(f"🔵 Renderizando Orbe reactivo Jarvis ({duration:.1f}s @ 1080p) -> {out_mp4.name}")
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgba", "-s", "1920x1080", "-r", str(FPS),
        "-i", "-",
        "-i", str(wav_path),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for idx, amp in enumerate(rms_vals):
        t = idx / float(FPS)
        orb_bytes = jarvis_mod.draw_orb_frame(900, 900, t, float(amp), font_badge)
        orb_img = Image.frombytes("RGBA", (900, 900), orb_bytes)

        canvas = Image.new("RGBA", (1920, 1080), (10, 14, 23, 255))
        draw = ImageDraw.Draw(canvas)
        for x in range(0, 1920, 80):
            draw.line([(x, 0), (x, 1080)], fill=(20, 32, 52, 130), width=1)
        for y in range(0, 1080, 80):
            draw.line([(0, y), (1920, y)], fill=(20, 32, 52, 130), width=1)

        canvas.paste(orb_img, (510, 90), orb_img)
        draw.rounded_rectangle([(120, 40), (650, 98)], radius=10, fill=(14, 38, 62, 255), outline=(56, 189, 248, 255), width=2)
        draw.text((146, 55), "JARVIS // COPILOTO HOLOGRÁFICO", font=load_font(24, bold=True), fill=(56, 189, 248, 255))
        draw.text((120, 985), question_label, font=f_sub, fill=(203, 213, 225, 255))
        proc.stdin.write(canvas.tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg error renderizando {out_mp4}")


def make_jose_host_card() -> Path:
    TARJETAS_DIR.mkdir(parents=True, exist_ok=True)
    out_png = TARJETAS_DIR / "card_jose_debate_1080p.png"
    base = Image.open(YOUTUBE_DIR / "presentador_podcast_avatar.jpg").convert("RGBA").resize((1920, 1080), Image.Resampling.LANCZOS)
    overlay = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rectangle([(0, 880), (1920, 1080)], fill=(10, 14, 23, 215))
    draw.line([(0, 880), (1920, 880)], fill=(56, 189, 248, 220), width=4)
    draw.text((90, 912), "JOSE · EQUILIBRISTAS DE GOLANG", font=load_font(38, bold=True), fill=(248, 250, 252, 255))
    draw.text((90, 972), "Arquitectura Neuro-Simbólica MCP en Go puro · github.com/equilibristofgo/gojig", font=load_font(26, bold=False), fill=(56, 189, 248, 255))
    Image.alpha_composite(base, overlay).convert("RGB").save(out_png)
    return out_png


def make_outro_card() -> Path:
    TARJETAS_DIR.mkdir(parents=True, exist_ok=True)
    out_png = TARJETAS_DIR / "card_outro_gojig_1080p.png"
    img = Image.new("RGBA", (1920, 1080), (10, 14, 24, 255))
    draw = ImageDraw.Draw(img)
    for x in range(0, 1920, 80):
        draw.line([(x, 0), (x, 1080)], fill=(22, 30, 48, 255), width=1)
    for y in range(0, 1080, 80):
        draw.line([(0, y), (1920, y)], fill=(22, 30, 48, 255), width=1)

    draw.rounded_rectangle([(120, 110), (1800, 970)], radius=24, fill=(15, 23, 42, 255), outline=(56, 189, 248, 255), width=3)
    draw.text((200, 180), "EPISODIO 05 · EL DESPERTAR DE LOS GUARDARRAÍLES", font=load_font(26, bold=True), fill=(250, 204, 21, 255))
    draw.text((200, 240), "Código y Demos Listos para Clonar", font=load_font(62, bold=True), fill=(248, 250, 252, 255))

    boxes = [
        ("[01] REPO OFICIAL DEL AGENTE MCP", "github.com/equilibristofgo/gojig", (56, 189, 248)),
        ("[02] LAS 11 HERRAMIENTAS DE GO", "github.com/equilibristofgo/sandbox/15_golang_tools", (74, 222, 128)),
        ("[03] PRÓXIMO EPISODIO (06-POST)", "Parte 2: llama.cpp Vulkan · 12 GB VRAM · Ranger-Mini 0.6B CPU", (232, 121, 249)),
    ]
    y = 370
    for title, val, col in boxes:
        draw.rounded_rectangle([(200, y), (1720, y + 128)], radius=14, fill=(11, 18, 36, 255), outline=(*col, 220), width=3)
        draw.text((238, y + 20), title, font=load_font(22, bold=True), fill=(*col, 255))
        draw.text((238, y + 60), val, font=load_font(34, bold=True), fill=(248, 250, 252, 255))
        y += 158

    draw.text((200, 880), "EQUILIBRISTAS DE GOLANG · equilibristofgo.github.io · ¡NOS VEMOS EN EL SIGUIENTE CÓDIGO!", font=load_font(24, bold=True), fill=(148, 163, 184, 255))
    img.convert("RGB").save(out_png)
    return out_png


def stage_assets():
    print("\n================ STAGE 2: RENDER DE ACTIVOS ================")
    manifest = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))
    by_id = {m["id"]: m for m in manifest}

    for bid, spec in BUMPERS.items():
        p = make_bumper(bid, spec)
        print(f"🎬 Bumper listo: {p.name}")

    render_star_wars_ep5(by_id["s00_prologo"]["duration_sec"])
    make_jose_host_card()
    make_outro_card()
    print("🖼️ Tarjetas Jose Debate y Outro listas.")

    render_jarvis_fullhd(
        Path(by_id["s17_jarvis_q1"]["wav"]),
        CLIPS_DIR / "jarvis_s17_q1.mp4",
        "PREGUNTA 01 // ¿Por qué escribir un servidor MCP completo en Go nativo?",
    )
    render_jarvis_fullhd(
        Path(by_id["s19_jarvis_q2"]["wav"]),
        CLIPS_DIR / "jarvis_s19_q2.mp4",
        "PREGUNTA 02 // ¿Cómo evitar bucles infinitos con 11 guardarraíles estrictos?",
    )
    print("✅ Todos los activos visuales generados.")


def build_segment_video(visual_path: Path, wav_path: Path, out_mp4: Path, is_image: bool = False):
    dur_a = get_duration(wav_path)
    target_dur = dur_a + 0.45

    if is_image:
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-loop", "1", "-t", f"{target_dur:.3f}", "-i", str(visual_path),
                "-i", str(wav_path),
                "-vf", f"scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fade=t=in:st=0:d=0.3,fade=t=out:st={max(0.1, target_dur-0.3):.3f}:d=0.3",
                "-af", "apad=pad_dur=0.45,loudnorm=I=-16:TP=-1.5:LRA=11",
                "-r", str(FPS), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                "-t", f"{target_dur:.3f}", str(out_mp4),
            ],
            check=True,
        )
        return

    dur_v = get_duration(visual_path)
    if dur_v < target_dur:
        pad = target_dur - dur_v
        vf = f"scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,tpad=stop_mode=clone:stop_duration={pad:.3f}"
    else:
        ratio = target_dur / dur_v
        vf = f"scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setpts={ratio:.5f}*PTS"

    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(visual_path),
            "-i", str(wav_path),
            "-map", "0:v:0", "-map", "1:a:0",
            "-vf", vf,
            "-af", "apad=pad_dur=0.45,loudnorm=I=-16:TP=-1.5:LRA=11",
            "-r", str(FPS), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-t", f"{target_dur:.3f}", str(out_mp4),
        ],
        check=True,
    )


def stage_assemble():
    print("\n================ STAGE 3: ENSAMBLAJE FINAL 1080p ================")
    SEGMENTS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))

    concat_list = []
    idx = 0
    for sc in manifest:
        if sc.get("bumper_before"):
            bpath = BUMPERS_DIR / f"{sc['bumper_before']}.mp4"
            concat_list.append(bpath)

        idx += 1
        sid = sc["id"]
        wav_path = Path(sc["wav"])
        seg_out = SEGMENTS_DIR / f"{idx:02d}_{sid}.mp4"
        vtype = sc["visual_type"]

        print(f"🎞️ [{idx:02d}/{len(manifest)}] Ensamblando {sid} ({vtype}, audio={sc['duration_sec']:.1f}s)...")
        if vtype == "starwars":
            build_segment_video(CLIPS_DIR / "prologo_star_wars_ep5.mp4", wav_path, seg_out, is_image=False)
        elif vtype == "clip":
            build_segment_video(YOUTUBE_DIR / sc["clip"], wav_path, seg_out, is_image=False)
        elif vtype == "image":
            build_segment_video(YOUTUBE_DIR / sc["image"], wav_path, seg_out, is_image=True)
        elif vtype == "jarvis":
            jfile = CLIPS_DIR / ("jarvis_s17_q1.mp4" if sid == "s17_jarvis_q1" else "jarvis_s19_q2.mp4")
            # Ya trae el audio exacto incrustado, pero lo normalizamos con loudnorm + 0.45s tail
            build_segment_video(jfile, wav_path, seg_out, is_image=False)
        elif vtype == "jose_host":
            build_segment_video(TARJETAS_DIR / "card_jose_debate_1080p.png", wav_path, seg_out, is_image=True)
        elif vtype == "outro":
            build_segment_video(TARJETAS_DIR / "card_outro_gojig_1080p.png", wav_path, seg_out, is_image=True)
        else:
            raise ValueError(f"visual_type desconocido: {vtype}")

        concat_list.append(seg_out)

    concat_file = OUTPUT_DIR / "concat_video5_gojig.txt"
    concat_file.write_text("\n".join(f"file '{p.resolve()}'" for p in concat_list) + "\n", encoding="utf-8")

    print(f"🚀 Concatenando {len(concat_list)} segmentos -> {FINAL_MP4} ...")
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_file),
            "-c", "copy", "-movflags", "+faststart", str(FINAL_MP4),
        ],
        check=True,
    )
    dur = get_duration(FINAL_MP4)
    size_mb = FINAL_MP4.stat().st_size / (1024 * 1024)
    print(f"\n🎉 ¡VÍDEO FINAL CONSTRUIDO CON ÉXITO!")
    print(f"   📹 Archivo:  {FINAL_MP4}")
    print(f"   ⏱️ Duración: {dur:.1f}s ({dur/60:.2f} min)")
    print(f"   💾 Tamaño:   {size_mb:.1f} MB")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=["audio", "assets", "assemble", "all"], default="all")
    args = parser.parse_args()
    if args.stage in ("audio", "all"):
        stage_audio()
    if args.stage in ("assets", "all"):
        stage_assets()
    if args.stage in ("assemble", "all"):
        stage_assemble()


if __name__ == "__main__":
    main()

