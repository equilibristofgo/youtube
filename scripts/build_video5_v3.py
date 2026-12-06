#!/usr/bin/env python3
"""
Orquestador Maestro V3 — Video 5 Director's Cut (3 Voces + Animaciones Lentas + Logs Internos MCP):
- Narrador en off: kokoro-tts (em_alex, speed=0.90, CPU) -> acento español estable
- Jose en cámara (SadTalker XPU): f5-tts (jose, speed=0.90, GPU) -> reutiliza 13/14 de V2 + solo 1 nuevo
- Jarvis (Orbe holográfico): kokoro-tts (em_santa, speed=0.92, CPU) -> reutiliza 13/14 de V2 + solo 1 nuevo
- Star Wars V3: ~30% más lento para lectura cómoda
- Slidev V3: Factory >=42s, DuckXray 8 pasos >=64s (~8s/paso), 3 tarjetas de tráfico/logs reales

Uso:
  python3 build_video5_v3.py --stage audio
  python3 build_video5_v3.py --stage assets
  python3 build_video5_v3.py --stage assemble
"""
import argparse
import json
import math
import random
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFont

YOUTUBE_DIR = Path("/home/jose/workspace/equilibristofgo/youtube")
POST_DIR = YOUTUBE_DIR / "05-post"
SCRIPT_JSON = POST_DIR / "audio" / "guion_video5_gojig_v3.json"
AUDIO_V2_DIR = POST_DIR / "audio" / "v2"
AUDIO_V3_DIR = POST_DIR / "audio" / "v3"
MANIFEST_JSON = AUDIO_V3_DIR / "manifest_audio_v3.json"
CLIPS_V2_DIR = POST_DIR / "clips" / "v2"
CLIPS_V3_DIR = POST_DIR / "clips" / "v3"
MICRO_DIR = CLIPS_V3_DIR / "micro"
WORK_DIR = POST_DIR / "output" / "work_v3"
FINAL_OUT = POST_DIR / "output" / "video5_gojig_mcp_v3_directors_cut_1080p.mp4"

AVATAR_IMG = Path("/home/jose/workspace/sandbox/media/avatars/presentador_podcast_avatar.png")
SADTALKER_DIR = Path("/home/jose/workspace/sandbox/SadTalker")
SADTALKER_SCRIPT = Path("/home/jose/workspace/sandbox/video_production/sadtalker/generate_avatar.py")
TTS_URL = "http://localhost:8880"
FPS = 25

# IDs cuyo texto cambió respecto a V2 (no reutilizar de V2)
CHANGED_IDS = {
    "s01_intro_factoria",
    "s15_duck_xray_zoom",
    "s15b_json_proxy",
    "s15b2_logs_internos",
    "s15c_json_mcp",
    "s15d_macro_jarvis",
    "s15e_macro_jose",
}


def get_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip()
    return float(out)


def load_font(size: int, bold: bool = False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def wait_tts(timeout: int = 90):
    for _ in range(timeout):
        try:
            with urllib.request.urlopen(f"{TTS_URL}/v1/models", timeout=2) as r:
                if r.status == 200:
                    return
        except Exception:
            pass
        time.sleep(1)
    raise RuntimeError(f"TTS no respondió en {TTS_URL} tras {timeout}s")


def switch_tts(target: str, stop_other: str):
    subprocess.run(["docker", "stop", stop_other], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["docker", "start", target], check=True, stdout=subprocess.DEVNULL)
    wait_tts(120)
    print(f"✅ {target} operativo en {TTS_URL}/v1/models")


def synth_one(speaker: str, text: str, out_wav: Path):
    if speaker == "jose":
        payload = {"model": "f5-tts", "input": text, "voice": "jose", "response_format": "wav", "speed": 0.90}
    elif speaker == "narrator":
        payload = {"model": "kokoro", "input": text, "voice": "em_alex", "response_format": "wav", "speed": 0.90}
    else:
        payload = {"model": "kokoro", "input": text, "voice": "em_santa", "response_format": "wav", "speed": 0.92}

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
    print("\n================ V3 STAGE 1: SÍNTESIS AUDIO (3 VOCES: em_alex + jose + jarvis) ================")
    AUDIO_V3_DIR.mkdir(parents=True, exist_ok=True)
    scenes = json.loads(SCRIPT_JSON.read_text(encoding="utf-8"))

    # 0. Reutilizar WAVs de V2 para jose y jarvis que NO cambiaron
    reused = 0
    for sc in scenes:
        sid = sc["id"]
        out_wav = AUDIO_V3_DIR / f"{sid}.wav"
        v2_wav = AUDIO_V2_DIR / f"{sid}.wav"
        if not out_wav.exists() and sc["speaker"] in ("jose", "jarvis") and sid not in CHANGED_IDS and v2_wav.exists():
            shutil.copy2(v2_wav, out_wav)
            reused += 1
    print(f"♻️ Reutilizados {reused} WAVs de V2 (Jose en cámara + Jarvis sin cambios)")

    # 1. Sintetizar todos los pendientes de kokoro (narrator em_alex + jarvis em_santa) en CPU
    kokoro_pending = [s for s in scenes if s["speaker"] in ("narrator", "jarvis") and not (AUDIO_V3_DIR / f"{s['id']}.wav").exists()]
    if kokoro_pending:
        switch_tts("kokoro-tts", "f5-tts")
        for i, sc in enumerate(kokoro_pending, 1):
            out_wav = AUDIO_V3_DIR / f"{sc['id']}.wav"
            tag = "ALEX" if sc["speaker"] == "narrator" else "JARVIS"
            print(f"🎙️ [{tag} kokoro {i:02d}/{len(kokoro_pending)}] {sc['id']}...")
            synth_one(sc["speaker"], sc["text"], out_wav)
            print(f"   ✓ {out_wav.name}: {get_duration(out_wav):.2f}s")

    # 2. Sintetizar pendientes de jose (f5-tts GPU) -> en V3 solo s15e_macro_jose!
    jose_pending = [s for s in scenes if s["speaker"] == "jose" and not (AUDIO_V3_DIR / f"{s['id']}.wav").exists()]
    if jose_pending:
        subprocess.run(["docker", "stop", "ovms"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        switch_tts("f5-tts", "kokoro-tts")
        for i, sc in enumerate(jose_pending, 1):
            out_wav = AUDIO_V3_DIR / f"{sc['id']}.wav"
            print(f"🎙️ [JOSE f5-tts {i:02d}/{len(jose_pending)}] {sc['id']}...")
            synth_one("jose", sc["text"], out_wav)
            print(f"   ✓ {out_wav.name}: {get_duration(out_wav):.2f}s")

    subprocess.run(["docker", "stop", "f5-tts", "kokoro-tts"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    manifest = []
    total_dur = 0.0
    for sc in scenes:
        wav_path = AUDIO_V3_DIR / f"{sc['id']}.wav"
        dur = get_duration(wav_path)
        total_dur += dur
        entry = dict(sc)
        entry["wav"] = str(wav_path)
        entry["duration_sec"] = round(dur, 3)
        manifest.append(entry)

    MANIFEST_JSON.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n✅ Manifest V3 guardado en {MANIFEST_JSON} (locución total: {total_dur/60:.2f} min)")


def make_micro_transition(label: str, out_mp4: Path) -> Path:
    MICRO_DIR.mkdir(parents=True, exist_ok=True)
    out_png = out_mp4.with_suffix(".png")

    img = Image.new("RGBA", (1920, 1080), (9, 13, 22, 255))
    draw = ImageDraw.Draw(img)
    for x in range(0, 1920, 80):
        draw.line([(x, 0), (x, 1080)], fill=(20, 28, 46, 255), width=1)
    for y in range(0, 1080, 80):
        draw.line([(0, y), (1920, y)], fill=(20, 28, 46, 255), width=1)

    f_lbl = load_font(42, bold=True)
    bbox = draw.textbbox((0, 0), label, font=f_lbl)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 60, 34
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


def render_star_wars_v3(duration_sec: float) -> Path:
    """Prólogo Star Wars V3 un ~30% más lento que V2 para lectura pausada y cómoda."""
    CLIPS_V3_DIR.mkdir(parents=True, exist_ok=True)
    out_mp4 = CLIPS_V3_DIR / "prologo_star_wars_ep5_v3.mp4"
    if out_mp4.exists() and out_mp4.stat().st_size > 20000:
        print(f"⏭️ Reutilizando {out_mp4.name}")
        return out_mp4
    dur = max(24, int(math.ceil(duration_sec)) + 1)
    total_frames = dur * FPS
    print(f"🌌 Renderizando Star Wars V3 lento ({dur}s @ 1080p)...")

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
    # 31% más lento que V2: arranca ya visible en el tercio bajo y termina suavemente arriba
    start_scroll = -int(win_h * 0.30)
    end_scroll = int(src_h - win_h * 0.42)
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
        raise RuntimeError("Error renderizando Star Wars V3")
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


def render_jose_sadtalker_fullhd(wav_path: Path, out_mp4: Path, subtitle: str):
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
    print("\n================ V3 STAGE 2: ACTIVOS (STAR WARS LENTO + REUTILIZACIÓN V2 + DELTA V3) ================")
    CLIPS_V3_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))
    by_id = {s["id"]: s for s in manifest}

    # 1. Star Wars V3 lento (~31% más pausado)
    render_star_wars_v3(by_id["s00_prologo"]["duration_sec"])

    # 2. Micro-transiciones (reutilizar de V2 si no cambió el ID)
    MICRO_DIR.mkdir(parents=True, exist_ok=True)
    for sc in manifest:
        lbl = sc.get("micro_before")
        if lbl:
            out_m = MICRO_DIR / f"micro_{sc['id']}.mp4"
            v2_m = CLIPS_V2_DIR / "micro" / f"micro_{sc['id']}.mp4"
            if not out_m.exists():
                if sc["id"] not in CHANGED_IDS and v2_m.exists():
                    shutil.copy2(v2_m, out_m)
                else:
                    make_micro_transition(lbl, out_m)
    print("✅ Micro-transiciones V3 listas.")

    # 3. Jarvis orbs (reutilizar 13/14 de V2, renderizar solo s15d_macro_jarvis)
    for sc in manifest:
        if sc["visual_type"] == "jarvis":
            out_j = CLIPS_V3_DIR / f"jarvis_{sc['id']}.mp4"
            v2_j = CLIPS_V2_DIR / f"jarvis_{sc['id']}.mp4"
            if not out_j.exists() and sc["id"] not in CHANGED_IDS and v2_j.exists():
                shutil.copy2(v2_j, out_j)
            else:
                render_jarvis_fullhd(Path(sc["wav"]), out_j, sc.get("subtitle", ""))

    # 4. SadTalker Jose (reutilizar 13/14 de V2, renderizar solo s15e_macro_jose en XPU!)
    subprocess.run(["docker", "stop", "ovms", "f5-tts", "kokoro-tts"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for sc in manifest:
        if sc["visual_type"] == "jose_avatar":
            out_a = CLIPS_V3_DIR / f"jose_{sc['id']}.mp4"
            v2_a = CLIPS_V2_DIR / f"jose_{sc['id']}.mp4"
            if not out_a.exists() and sc["id"] not in CHANGED_IDS and v2_a.exists():
                shutil.copy2(v2_a, out_a)
            else:
                render_jose_sadtalker_fullhd(Path(sc["wav"]), out_a, sc.get("subtitle", ""))
    print("✅ Todos los activos V3 listos.")


def normalize_segment(video_in: Path, audio_wav: Path | None, out_mp4: Path, is_image: bool = False):
    if audio_wav is not None:
        dur = get_duration(audio_wav) + 0.35
    else:
        dur = get_duration(video_in)

    if is_image:
        cmd = [
            "ffmpeg", "-y", "-loglevel", "error",
            "-loop", "1", "-t", f"{dur:.3f}", "-i", str(video_in),
            "-i", str(audio_wav),
            "-vf", f"scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#090d16,fps={FPS},format=yuv420p",
            "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
            "-t", f"{dur:.3f}", str(out_mp4),
        ]
        subprocess.run(cmd, check=True)
        return

    if audio_wav is None:
        cmd = [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(video_in),
            "-vf", f"scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#090d16,fps={FPS},format=yuv420p",
            "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
            str(out_mp4),
        ]
        subprocess.run(cmd, check=True)
        return

    v_dur = get_duration(video_in)
    if v_dur >= dur:
        pts_factor = dur / max(v_dur, 0.1)
        vf = f"setpts={pts_factor:.5f}*PTS,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#090d16,fps={FPS},format=yuv420p"
    else:
        pad_tail = dur - v_dur + 0.2
        vf = f"tpad=stop_mode=clone:stop_duration={pad_tail:.3f},scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#090d16,fps={FPS},format=yuv420p"

    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(video_in),
        "-i", str(audio_wav),
        "-vf", vf,
        "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
        "-t", f"{dur:.3f}", str(out_mp4),
    ]
    subprocess.run(cmd, check=True)


def stage_assemble():
    print("\n================ V3 STAGE 3: ENSAMBLAJE DIRECTOR'S CUT V3 1080p ================")
    manifest = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))
    shutil.rmtree(WORK_DIR, ignore_errors=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    FINAL_OUT.parent.mkdir(parents=True, exist_ok=True)

    concat_list: list[Path] = []
    idx = 0

    for sc_i, sc in enumerate(manifest, 1):
        sid = sc["id"]
        vtype = sc["visual_type"]
        wav = Path(sc["wav"])

        bumper = sc.get("bumper_before")
        if bumper:
            b_src = POST_DIR / "clips" / "bumpers" / f"{bumper}.mp4"
            idx += 1
            b_out = WORK_DIR / f"{idx:03d}_{bumper}.mp4"
            normalize_segment(b_src, None, b_out, is_image=False)
            concat_list.append(b_out)

        if sc.get("micro_before"):
            m_src = MICRO_DIR / f"micro_{sid}.mp4"
            idx += 1
            m_out = WORK_DIR / f"{idx:03d}_micro_{sid}.mp4"
            normalize_segment(m_src, None, m_out, is_image=False)
            concat_list.append(m_out)

        idx += 1
        seg_out = WORK_DIR / f"{idx:03d}_{sid}.mp4"
        print(f"🎞️ [{sc_i:02d}/{len(manifest)}] {sid} ({vtype}, audio={sc['duration_sec']:.1f}s)...")

        if vtype == "starwars":
            normalize_segment(CLIPS_V3_DIR / "prologo_star_wars_ep5_v3.mp4", wav, seg_out)
        elif vtype == "factory_comic":
            normalize_segment(CLIPS_V3_DIR / "clip_factoria_gojig_comic_v3_1080p.mp4", wav, seg_out)
        elif vtype == "duck_xray":
            normalize_segment(CLIPS_V3_DIR / "clip_duck_xray_zoom_v3_1080p.mp4", wav, seg_out)
        elif vtype == "image":
            normalize_segment(YOUTUBE_DIR / sc["image"], wav, seg_out, is_image=True)
        elif vtype == "clip":
            normalize_segment(YOUTUBE_DIR / sc["clip"], wav, seg_out)
        elif vtype == "jarvis":
            normalize_segment(CLIPS_V3_DIR / f"jarvis_{sid}.mp4", None, seg_out)
        elif vtype == "jose_avatar":
            normalize_segment(CLIPS_V3_DIR / f"jose_{sid}.mp4", None, seg_out)
        elif vtype == "outro":
            normalize_segment(POST_DIR / "tarjetas" / "card_outro_gojig_1080p.png", wav, seg_out, is_image=True)
        else:
            raise ValueError(f"visual_type desconocido: {vtype}")

        concat_list.append(seg_out)

    list_file = WORK_DIR / "concat.txt"
    list_file.write_text("\n".join(f"file '{p.as_posix()}'" for p in concat_list) + "\n", encoding="utf-8")

    print(f"🚀 Concatenando {len(concat_list)} segmentos -> {FINAL_OUT} ...")
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(list_file),
            "-c:v", "copy", "-c:a", "copy", "-movflags", "+faststart",
            str(FINAL_OUT),
        ],
        check=True,
    )
    shutil.rmtree(WORK_DIR, ignore_errors=True)
    dur = get_duration(FINAL_OUT)
    mb = FINAL_OUT.stat().st_size / (1024 * 1024)
    print(f"\n🎉 ¡DIRECTOR'S CUT V3 CONSTRUIDO CON ÉXITO!")
    print(f"   📹 Archivo:  {FINAL_OUT}")
    print(f"   ⏱️ Duración: {dur:.1f}s ({dur/60:.2f} min)")
    print(f"   💾 Tamaño:   {mb:.1f} MB")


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

