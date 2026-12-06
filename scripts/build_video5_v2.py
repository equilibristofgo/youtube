#!/usr/bin/env python3
"""
build_video5_v2.py — Director's Cut V2 del Episodio 05 (gojig MCP)

Mejoras respecto a V1:
  - Voz clonada real de Jose en f5-tts (speed=0.90) + Jarvis en kokoro-tts (em_santa, speed=0.92)
  - Prólogo Star Wars sincronizado 1 a 1 al ritmo de lectura
  - Animaciones GojigFactoryComic y DuckXrayZoom renderizadas a la duración exacta de su WAV
  - Micro-transiciones visuales de respiro (1.4s) entre herramientas y bloques
  - 11 micro-reflexiones en dúo Jose (SadTalker animado) + Jarvis (Orbe reactivo)
  - 2 tarjetas 1080p con los JSON reales del tráfico MCP + macro-reflexión final en dúo
"""

import argparse
import json
import math
import os
import random
import subprocess
import sys
import time
from pathlib import Path
import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFont

YOUTUBE_DIR = Path("/home/jose/workspace/equilibristofgo/youtube")
POST_DIR = YOUTUBE_DIR / "05-post"
AUDIO_V2_DIR = POST_DIR / "audio" / "v2"
CLIPS_V2_DIR = POST_DIR / "clips" / "v2"
BUMPERS_DIR = POST_DIR / "clips" / "bumpers"
MICRO_DIR = CLIPS_V2_DIR / "micro"
TARJETAS_DIR = POST_DIR / "tarjetas"
OUTPUT_DIR = POST_DIR / "output"
SEGMENTS_DIR = Path("/tmp/video5_v2_segments")

SCRIPT_JSON = POST_DIR / "audio" / "guion_video5_gojig_v2.json"
MANIFEST_JSON = AUDIO_V2_DIR / "manifest_audio_v2.json"
FINAL_MP4 = OUTPUT_DIR / "video5_gojig_mcp_v2_directors_cut_1080p.mp4"

TTS_URL = os.environ.get("TTS_BASE_URL", "http://localhost:8880")
FPS = 25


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


def switch_tts(target: str, other: str):
    subprocess.run(["docker", "stop", other], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["docker", "start", target], check=True, stdout=subprocess.DEVNULL)
    for _ in range(50):
        for ep in ("/v1/models", "/docs", "/health", "/"):
            try:
                r = requests.get(f"{TTS_URL}{ep}", timeout=2)
                if r.status_code == 200:
                    print(f"✅ {target} operativo en {TTS_URL}{ep}")
                    return
            except Exception:
                pass
        time.sleep(1.5)
    raise RuntimeError(f"Timeout esperando a {target}")


def synth_one(speaker: str, text: str, out_wav: Path):
    if speaker == "jose":
        payload = {
            "model": "f5-tts",
            "input": text,
            "voice": "jose",
            "response_format": "wav",
            "speed": 0.90,
        }
    else:
        payload = {
            "model": "kokoro",
            "input": text,
            "voice": "em_santa",
            "response_format": "wav",
            "speed": 0.92,
        }

    resp = requests.post(f"{TTS_URL}/v1/audio/speech", json=payload, timeout=300)
    if resp.status_code != 200:
        raise RuntimeError(f"TTS HTTP {resp.status_code} ({speaker}): {resp.text[:300]}")

    raw_tmp = out_wav.with_suffix(".raw.wav")
    raw_tmp.write_bytes(resp.content)
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_tmp), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out_wav)],
        check=True,
    )
    raw_tmp.unlink(missing_ok=True)


def stage_audio():
    print("\n================ V2 STAGE 1: SÍNTESIS AUDIO (f5-tts jose 0.90 + kokoro jarvis 0.92) ================")
    AUDIO_V2_DIR.mkdir(parents=True, exist_ok=True)
    scenes = json.loads(SCRIPT_JSON.read_text(encoding="utf-8"))

    # 1. Agrupar todas las líneas de Jose en f5-tts (GPU XPU)
    jose_pending = [s for s in scenes if s["speaker"] == "jose" and not (AUDIO_V2_DIR / f"{s['id']}.wav").exists()]
    if jose_pending:
        subprocess.run(["docker", "stop", "ovms"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        switch_tts("f5-tts", "kokoro-tts")
        for i, sc in enumerate(jose_pending, 1):
            out_wav = AUDIO_V2_DIR / f"{sc['id']}.wav"
            print(f"🎙️ [JOSE f5-tts {i:02d}/{len(jose_pending)}] {sc['id']}...")
            synth_one("jose", sc["text"], out_wav)
            print(f"   ✓ {out_wav.name}: {get_duration(out_wav):.2f}s")

    # 2. Agrupar todas las líneas de Jarvis en kokoro-tts (CPU)
    jarvis_pending = [s for s in scenes if s["speaker"] == "jarvis" and not (AUDIO_V2_DIR / f"{s['id']}.wav").exists()]
    if jarvis_pending:
        switch_tts("kokoro-tts", "f5-tts")
        for i, sc in enumerate(jarvis_pending, 1):
            out_wav = AUDIO_V2_DIR / f"{sc['id']}.wav"
            print(f"🔵 [JARVIS kokoro {i:02d}/{len(jarvis_pending)}] {sc['id']}...")
            synth_one("jarvis", sc["text"], out_wav)
            print(f"   ✓ {out_wav.name}: {get_duration(out_wav):.2f}s")

    # Parar ambos contenedores TTS para dejar libre toda la GPU a SadTalker
    subprocess.run(["docker", "stop", "f5-tts", "kokoro-tts"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    manifest = []
    total_dur = 0.0
    for sc in scenes:
        wav_path = AUDIO_V2_DIR / f"{sc['id']}.wav"
        dur = get_duration(wav_path)
        total_dur += dur
        entry = dict(sc)
        entry["wav"] = str(wav_path)
        entry["duration_sec"] = round(dur, 3)
        manifest.append(entry)

    MANIFEST_JSON.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n✅ Manifest V2 guardado en {MANIFEST_JSON} (locución total: {total_dur/60:.2f} min)")


def make_micro_transition(label: str, out_mp4: Path) -> Path:
    MICRO_DIR.mkdir(parents=True, exist_ok=True)
    out_png = out_mp4.with_suffix(".png")

    img = Image.new("RGBA", (1920, 1080), (9, 13, 22, 255))
    draw = ImageDraw.Draw(img)
    for x in range(0, 1920, 80):
        draw.line([(x, 0), (x, 1080)], fill=(20, 28, 46, 255), width=1)
    for y in range(0, 1080, 80):
        draw.line([(0, y), (1920, y)], fill=(20, 28, 46, 255), width=1)

    f_lbl = load_font(44, bold=True)
    bbox = draw.textbbox((0, 0), label, font=f_lbl)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 64, 34
    cx, cy = 960, 540
    draw.rounded_rectangle(
        [(cx - tw // 2 - pad_x, cy - th // 2 - pad_y), (cx + tw // 2 + pad_x, cy + th // 2 + pad_y)],
        radius=18,
        fill=(14, 32, 54, 255),
        outline=(56, 189, 248, 255),
        width=3,
    )
    draw.text((cx - tw // 2, cy - th // 2 - 4), label, font=f_lbl, fill=(248, 250, 252, 255))
    img.convert("RGB").save(out_png)

    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-loop", "1", "-t", "1.4", "-i", str(out_png),
            "-f", "lavfi", "-t", "1.4", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
            "-vf", "fade=t=in:st=0:d=0.25,fade=t=out:st=1.1:d=0.3",
            "-r", str(FPS), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast",
            "-c:a", "aac", "-b:a", "192k", "-shortest", str(out_mp4),
        ],
        check=True,
    )
    return out_mp4


def render_star_wars_v2(duration_sec: float) -> Path:
    """Prólogo Star Wars sincronizado 1 a 1 con s00_prologo a velocidad calmada de lectura."""
    CLIPS_V2_DIR.mkdir(parents=True, exist_ok=True)
    out_mp4 = CLIPS_V2_DIR / "prologo_star_wars_ep5_v2.mp4"
    dur = max(20, int(math.ceil(duration_sec)) + 1)
    total_frames = dur * FPS
    print(f"🌌 Renderizando Star Wars V2 pausado ({dur}s @ 1080p)...")

    crawl_lines = [
        "EPISODIO V",
        "EL DESPERTAR DE LOS GUARDARRAÍLES",
        "",
        "Hace no mucho tiempo,",
        "en un repositorio no tan lejano...",
        "",
        "La galaxia del software sucumbió",
        "ante la fuerza bruta de los",
        "contextos gigantes.",
        "",
        "Pero en los confines del código abierto,",
        "la resistencia de Golang presenta gojig:",
        "un arnés determinista y servidor MCP",
        "escrito en Go puro,",
        "",
        "uniendo un modelo local de 7B",
        "con las 11 herramientas del compilador...",
    ]

    src_w, src_h = 1600, 1550
    text_canvas = Image.new("RGBA", (src_w, src_h), (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(text_canvas)
    f_ep = load_font(78, bold=True)
    f_sub = load_font(60, bold=True)
    f_body = load_font(54, bold=True)

    y = 60
    for idx, line in enumerate(crawl_lines):
        if line == "":
            y += 42
            continue
        fnt = f_ep if idx == 0 else (f_sub if idx == 1 else f_body)
        bbox = tdraw.textbbox((0, 0), line, font=fnt)
        tw = bbox[2] - bbox[0]
        tdraw.text(((src_w - tw) // 2, y), line, font=fnt, fill=(255, 218, 20, 255))
        y += 88 if idx <= 1 else 74

    random.seed(42)
    bg_stars = Image.new("RGBA", (1920, 1080), (4, 6, 16, 255))
    sdraw = ImageDraw.Draw(bg_stars)
    for _ in range(280):
        sx = random.randint(0, 1919)
        sy = random.randint(0, 1079)
        r = random.choice([1, 1, 1, 2, 2, 3])
        br = random.randint(150, 255)
        sdraw.ellipse([(sx - r, sy - r), (sx + r, sy + r)], fill=(br, br, min(255, br + 15), 255))

    def find_coeffs(pa, pb):
        matrix = []
        for p1, p2 in zip(pa, pb):
            matrix.append([p1[0], p1[1], 1, 0, 0, 0, -p2[0] * p1[0], -p2[0] * p1[1]])
            matrix.append([0, 0, 0, p1[0], p1[1], 1, -p2[1] * p1[0], -p2[1] * p1[1]])
        A = np.array(matrix, dtype=np.float64)
        B = np.array(pb, dtype=np.float64).reshape(8)
        return np.linalg.solve(A, B).tolist()

    win_h = 1100
    dst_quad = [(620, 130), (1300, 130), (1920, 1080), (0, 1080)]
    src_quad = [(0, 0), (src_w, 0), (src_w, win_h), (0, win_h)]
    coeffs = find_coeffs(dst_quad, src_quad)

    fade_y = np.ones((1080, 1), dtype=np.float32)
    fade_y[:130, 0] = 0.0
    fade_y[130:420, 0] = np.linspace(0.0, 1.0, 290)

    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgba", "-s", "1920x1080", "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    # Recorrido calmado: empieza con el título visible entrando abajo y sube al ritmo de la voz
    start_scroll = -int(win_h * 0.55)
    end_scroll = int(src_h - win_h * 0.10)
    for f in range(total_frames):
        progress = f / float(max(1, total_frames - 1))
        scroll_y = int(start_scroll + progress * (end_scroll - start_scroll))
        window = Image.new("RGBA", (src_w, win_h), (0, 0, 0, 0))
        window.paste(text_canvas, (0, -scroll_y))
        warped = window.transform((1920, 1080), Image.Transform.PERSPECTIVE, coeffs, Image.Resampling.BILINEAR)
        arr = np.array(warped, dtype=np.float32)
        arr[:, :, 3] *= fade_y
        frame = Image.alpha_composite(bg_stars, Image.fromarray(arr.astype(np.uint8), "RGBA"))
        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("Error renderizando Star Wars V2")
    print(f"   ✓ {out_mp4.name}")
    return out_mp4


def render_jarvis_fullhd(wav_path: Path, out_mp4: Path, subtitle: str):
    if out_mp4.exists() and out_mp4.stat().st_size > 20000:
        print(f"⏭️ Reutilizando {out_mp4.name}")
        return
    sys.path.insert(0, str(YOUTUBE_DIR / "scripts"))
    import generar_avatar_jarvis_orb as jarvis_mod

    duration, rms_vals = jarvis_mod.compute_rms_envelope(str(wav_path), FPS)
    font_badge = jarvis_mod.load_font(22)
    f_badge = load_font(24, bold=True)
    f_sub = load_font(26, bold=False)

    print(f"🔵 Orbe Jarvis ({duration:.1f}s) -> {out_mp4.name}")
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
            draw.line([(x, 0), (x, 1080)], fill=(20, 32, 52, 255), width=1)
        for y in range(0, 1080, 80):
            draw.line([(0, y), (1920, y)], fill=(20, 32, 52, 255), width=1)

        canvas.paste(orb_img, (510, 90), orb_img)
        draw.rounded_rectangle([(120, 40), (650, 98)], radius=10, fill=(14, 38, 62, 255), outline=(56, 189, 248, 255), width=2)
        draw.text((146, 55), "JARVIS // COPILOTO HOLOGRÁFICO", font=f_badge, fill=(56, 189, 248, 255))
        draw.text((120, 985), subtitle, font=f_sub, fill=(226, 232, 240, 255))
        proc.stdin.write(canvas.tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"Error renderizando {out_mp4}")


def render_jose_sadtalker(wav_path: Path, out_mp4: Path, subtitle: str):
    if out_mp4.exists() and out_mp4.stat().st_size > 20000:
        print(f"⏭️ Reutilizando {out_mp4.name}")
        return
    raw_avatar = out_mp4.with_suffix(".raw.mp4")
    print(f"🧑‍💻 SadTalker Jose XPU -> {out_mp4.name}")
    subprocess.run(
        [
            "python3", str(YOUTUBE_DIR / "scripts/generar_avatar_sadtalker.py"),
            "--image", str(YOUTUBE_DIR / "presentador_podcast_avatar.jpg"),
            "--audio", str(wav_path),
            "--mode", "full_still",
            "--size", "256",
            "--enhancer", "none",
            "--device", "xpu",
            "--output", str(raw_avatar),
        ],
        check=True,
    )
    # Componer lower-third limpio sobre el vídeo 16:9 animado de SadTalker
    overlay_png = out_mp4.with_suffix(".overlay.png")
    ov = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)
    draw.rectangle([(0, 895), (1920, 1080)], fill=(10, 14, 23, 210))
    draw.line([(0, 895), (1920, 895)], fill=(56, 189, 248, 230), width=4)
    draw.text((88, 922), "JOSE · EQUILIBRISTAS DE GOLANG", font=load_font(34, bold=True), fill=(248, 250, 252, 255))
    draw.text((88, 976), subtitle, font=load_font(26, bold=False), fill=(56, 189, 248, 255))
    ov.save(overlay_png)

    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(raw_avatar),
            "-i", str(overlay_png),
            "-filter_complex", "[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080[bg];[bg][1:v]overlay=0:0",
            "-r", str(FPS), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            str(out_mp4),
        ],
        check=True,
    )
    raw_avatar.unlink(missing_ok=True)
    overlay_png.unlink(missing_ok=True)


def stage_assets():
    print("\n================ V2 STAGE 2: ACTIVOS (STAR WARS + MICRO-TRANSICIONES + JARVIS + SADTALKER) ================")
    CLIPS_V2_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))
    by_id = {m["id"]: m for m in manifest}

    # 1. Star Wars V2 pausado
    render_star_wars_v2(by_id["s00_prologo"]["duration_sec"])

    # 2. Micro-transiciones de respiro
    for sc in manifest:
        mlbl = sc.get("micro_before")
        if mlbl:
            mp = MICRO_DIR / f"micro_{sc['id']}.mp4"
            make_micro_transition(mlbl, mp)
    print("✅ Micro-transiciones generadas.")

    # 3. Orbes reactivos de Jarvis (CPU)
    for sc in manifest:
        if sc["visual_type"] == "jarvis":
            render_jarvis_fullhd(
                Path(sc["wav"]),
                CLIPS_V2_DIR / f"jarvis_{sc['id']}.mp4",
                sc.get("subtitle", "JARVIS // ANÁLISIS TÉCNICO"),
            )

    # 4. Avatares animados de Jose con SadTalker (GPU Intel Arc XPU)
    for sc in manifest:
        if sc["visual_type"] == "jose_avatar":
            render_jose_sadtalker(
                Path(sc["wav"]),
                CLIPS_V2_DIR / f"jose_{sc['id']}.mp4",
                sc.get("subtitle", "github.com/equilibristofgo/gojig"),
            )
    print("✅ Todos los activos V2 generados.")


def build_segment_video(visual_path: Path, wav_path: Path, out_mp4: Path, is_image: bool = False):
    dur_a = get_duration(wav_path)
    target_dur = dur_a + 0.45

    if is_image:
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-loop", "1", "-t", f"{target_dur:.3f}", "-i", str(visual_path),
                "-i", str(wav_path),
                "-vf", f"scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fade=t=in:st=0:d=0.25,fade=t=out:st={max(0.1, target_dur-0.25):.3f}:d=0.25",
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
    print("\n================ V2 STAGE 3: ENSAMBLAJE DIRECTOR'S CUT 1080p ================")
    SEGMENTS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))

    concat_list = []
    for idx, sc in enumerate(manifest, 1):
        if sc.get("bumper_before"):
            concat_list.append(BUMPERS_DIR / f"{sc['bumper_before']}.mp4")
        if sc.get("micro_before"):
            concat_list.append(MICRO_DIR / f"micro_{sc['id']}.mp4")

        sid = sc["id"]
        wav_path = Path(sc["wav"])
        seg_out = SEGMENTS_DIR / f"{idx:02d}_{sid}.mp4"
        vtype = sc["visual_type"]

        print(f"🎞️ [{idx:02d}/{len(manifest)}] {sid} ({vtype}, audio={sc['duration_sec']:.1f}s)...")
        if vtype == "starwars":
            build_segment_video(CLIPS_V2_DIR / "prologo_star_wars_ep5_v2.mp4", wav_path, seg_out)
        elif vtype == "factory_comic":
            build_segment_video(CLIPS_V2_DIR / "clip_factoria_gojig_comic_v2_1080p.mp4", wav_path, seg_out)
        elif vtype == "duck_xray":
            build_segment_video(CLIPS_V2_DIR / "clip_duck_xray_zoom_v2_1080p.mp4", wav_path, seg_out)
        elif vtype == "clip":
            build_segment_video(YOUTUBE_DIR / sc["clip"], wav_path, seg_out)
        elif vtype == "image":
            build_segment_video(YOUTUBE_DIR / sc["image"], wav_path, seg_out, is_image=True)
        elif vtype == "jarvis":
            build_segment_video(CLIPS_V2_DIR / f"jarvis_{sid}.mp4", wav_path, seg_out)
        elif vtype == "jose_avatar":
            build_segment_video(CLIPS_V2_DIR / f"jose_{sid}.mp4", wav_path, seg_out)
        elif vtype == "outro":
            build_segment_video(TARJETAS_DIR / "card_outro_gojig_1080p.png", wav_path, seg_out, is_image=True)
        else:
            raise ValueError(f"visual_type desconocido: {vtype}")

        concat_list.append(seg_out)

    concat_file = OUTPUT_DIR / "concat_video5_v2.txt"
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
    print(f"\n🎉 ¡DIRECTOR'S CUT V2 CONSTRUIDO CON ÉXITO!")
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

