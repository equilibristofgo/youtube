#!/usr/bin/env python3
"""
Orquestador Maestro — Episodio 06 (gojig Parte 2: Campo Minado Legacy + Taller de Precisión):
- Estética nueva: Radar de Campo Minado (555 minas -> 550) + Calibre de Taller gojig (sin Star Wars ni factoría)
- 3 Voces:
  - Narrador en off: kokoro-tts (em_alex, speed=0.90, CPU)
  - Jarvis (Orbe holográfico): kokoro-tts (em_santa, speed=0.92, CPU)
  - Jose en cámara (SadTalker XPU): f5-tts (jose, speed=0.90, GPU)
- Slides Slidev 1080p + Clip real VS Code Web sobre TwiN/gatus (/home/jose/workspace/gatus_demo)

Uso:
  python3 build_video6_gojig.py --stage audio
  python3 build_video6_gojig.py --stage assets
  python3 build_video6_gojig.py --stage assemble
  python3 build_video6_gojig.py --stage all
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

import requests
from PIL import Image, ImageDraw, ImageFont

YOUTUBE_DIR = Path("/home/jose/workspace/equilibristofgo/youtube")
POST_DIR = YOUTUBE_DIR / "06-post"
SCRIPT_JSON = POST_DIR / "audio" / "guion_video6_gojig.json"
AUDIO_DIR = POST_DIR / "audio" / "wav"
MANIFEST_JSON = AUDIO_DIR / "manifest_audio_v6.json"
TARJETAS_DIR = POST_DIR / "tarjetas"
CLIPS_DIR = POST_DIR / "clips"
MICRO_DIR = CLIPS_DIR / "micro"
WORK_DIR = POST_DIR / "output" / "work_v6"
FINAL_OUT = POST_DIR / "output" / "video6_gojig_legacy_1080p.mp4"

TTS_URL = "http://localhost:8880"
FPS = 25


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


def wait_tts(timeout: int = 120):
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
    print("\n================ V6 STAGE 1: SÍNTESIS AUDIO (3 VOCES: em_alex + jarvis + jose) ================")
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    scenes = json.loads(SCRIPT_JSON.read_text(encoding="utf-8"))

    # Stop LLM containers so GPU is free for f5-tts
    subprocess.run(["docker", "stop", "gojig-qwen35-9b", "gojig-llama-7b", "ovms"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    kokoro_pending = [s for s in scenes if s["speaker"] in ("narrator", "jarvis") and not (AUDIO_DIR / f"{s['id']}.wav").exists()]
    if kokoro_pending:
        switch_tts("kokoro-tts", "f5-tts")
        for i, sc in enumerate(kokoro_pending, 1):
            out_wav = AUDIO_DIR / f"{sc['id']}.wav"
            tag = "ALEX" if sc["speaker"] == "narrator" else "JARVIS"
            print(f"🎙️ [{tag} kokoro {i:02d}/{len(kokoro_pending)}] {sc['id']}...")
            synth_one(sc["speaker"], sc["text"], out_wav)
            print(f"   ✓ {out_wav.name}: {get_duration(out_wav):.2f}s")

    jose_pending = [s for s in scenes if s["speaker"] == "jose" and not (AUDIO_DIR / f"{s['id']}.wav").exists()]
    if jose_pending:
        switch_tts("f5-tts", "kokoro-tts")
        for i, sc in enumerate(jose_pending, 1):
            out_wav = AUDIO_DIR / f"{sc['id']}.wav"
            print(f"🎙️ [JOSE f5-tts {i:02d}/{len(jose_pending)}] {sc['id']}...")
            synth_one("jose", sc["text"], out_wav)
            print(f"   ✓ {out_wav.name}: {get_duration(out_wav):.2f}s")

    subprocess.run(["docker", "stop", "f5-tts", "kokoro-tts"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    manifest = []
    total_dur = 0.0
    for sc in scenes:
        wav_path = AUDIO_DIR / f"{sc['id']}.wav"
        dur = get_duration(wav_path)
        total_dur += dur
        entry = dict(sc)
        entry["wav"] = str(wav_path)
        entry["duration_sec"] = round(dur, 3)
        manifest.append(entry)

    MANIFEST_JSON.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n✅ Manifest V6 guardado en {MANIFEST_JSON} (locución total: {total_dur/60:.2f} min)")


def make_micro_transition(label: str, out_mp4: Path) -> Path:
    MICRO_DIR.mkdir(parents=True, exist_ok=True)
    out_png = out_mp4.with_suffix(".png")

    img = Image.new("RGBA", (1920, 1080), (8, 13, 20, 255))
    draw = ImageDraw.Draw(img)
    # Workshop blueprint grid
    for x in range(0, 1920, 60):
        draw.line([(x, 0), (x, 1080)], fill=(16, 28, 42, 255), width=1)
    for y in range(0, 1080, 60):
        draw.line([(0, y), (1920, y)], fill=(16, 28, 42, 255), width=1)

    # Precision caliper corner ticks
    draw.line([(100, 100), (180, 100)], fill=(16, 185, 129, 220), width=3)
    draw.line([(100, 100), (100, 180)], fill=(16, 185, 129, 220), width=3)
    draw.line([(1820, 980), (1740, 980)], fill=(16, 185, 129, 220), width=3)
    draw.line([(1820, 980), (1820, 900)], fill=(16, 185, 129, 220), width=3)

    f_lbl = load_font(40, bold=True)
    bbox = draw.textbbox((0, 0), label, font=f_lbl)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 60, 34
    cx, cy = 960, 540
    draw.rounded_rectangle(
        [(cx - tw // 2 - pad_x, cy - th // 2 - pad_y), (cx + tw // 2 + pad_x, cy + th // 2 + pad_y)],
        radius=14,
        fill=(12, 26, 40, 255),
        outline=(16, 185, 129, 255),
        width=3,
    )
    draw.text((cx - tw // 2, cy - th // 2 - 4), label, font=f_lbl, fill=(240, 253, 244, 255))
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


def render_radar_jig_intro(duration_sec: float) -> Path:
    """
    Intro animada 1080p: Radar de Campo Minado Legacy + Plantilla/Calibre de Taller gojig.
    (Sustituye a Star Wars y a la factoría con una identidad fresca para el Episodio 06).
    """
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    out_mp4 = CLIPS_DIR / "intro_radar_jig_ep6_1080p.mp4"
    if out_mp4.exists() and out_mp4.stat().st_size > 20000:
        print(f"⏭️ Reutilizando {out_mp4.name}")
        return out_mp4

    dur = max(16, int(math.ceil(duration_sec)) + 1)
    total_frames = dur * FPS
    print(f"📡 Renderizando Intro Radar Campo Minado + Jig ({dur}s @ 1080p)...")

    # Pre-generate deterministic minefield blips representing legacy violations in TwiN/gatus
    random.seed(606)
    cx, cy = 540, 540
    max_r = 410
    blips = []
    for i in range(110):
        ang = random.uniform(0, 2 * math.pi)
        rad = max_r * math.sqrt(random.uniform(0.06, 0.96))
        bx = int(cx + rad * math.cos(ang))
        by = int(cy + rad * math.sin(ang))
        is_defused = i < 6  # 5 nilerr + 1 structured_logging turn emerald!
        blips.append((bx, by, ang, is_defused))

    # Static background blueprint + radar rings
    bg = Image.new("RGBA", (1920, 1080), (7, 12, 20, 255))
    bdraw = ImageDraw.Draw(bg)
    for x in range(0, 1920, 48):
        bdraw.line([(x, 0), (x, 1080)], fill=(14, 24, 38, 255), width=1)
    for y in range(0, 1080, 48):
        bdraw.line([(0, y), (1920, y)], fill=(14, 24, 38, 255), width=1)

    for r in (100, 200, 300, max_r):
        bdraw.ellipse([(cx - r, cy - r), (cx + r, cy + r)], outline=(24, 64, 78, 255), width=2)
    bdraw.line([(cx - max_r - 24, cy), (cx + max_r + 24, cy)], fill=(24, 64, 78, 200), width=1)
    bdraw.line([(cx, cy - max_r - 24), (cx, cy + max_r + 24)], fill=(24, 64, 78, 200), width=1)

    # Right panel: Workshop Jig Spec Card
    f_kicker = load_font(24, bold=True)
    f_title = load_font(62, bold=True)
    f_sub = load_font(30, bold=False)
    f_stat = load_font(26, bold=True)

    rx = 1040
    bdraw.rounded_rectangle([(rx, 150), (1830, 930)], radius=18, fill=(11, 20, 33, 240), outline=(45, 212, 191, 180), width=2)
    bdraw.text((rx + 44, 190), "EPISODIO 06 // EQUILIBRISTAS DE GOLANG", font=f_kicker, fill=(45, 212, 191, 255))
    bdraw.text((rx + 44, 240), "CAMPO MINADO", font=f_title, fill=(248, 250, 252, 255))
    bdraw.text((rx + 44, 312), "LEGACY + GOJIG", font=f_title, fill=(251, 191, 36, 255))
    bdraw.text((rx + 44, 405), "TwiN/gatus · 224 archivos · 51.000 LOC", font=f_sub, fill=(148, 163, 184, 255))
    bdraw.text((rx + 44, 448), "Intel Arc B580 (12 GB VRAM) · llama.cpp Vulkan", font=f_sub, fill=(148, 163, 184, 255))

    bdraw.line([(rx + 44, 515), (1785, 515)], fill=(30, 58, 82, 255), width=2)
    bdraw.text((rx + 44, 548), "▶ CALIBRE GIT + AST:   1.712 commits en 0,22 s", font=f_stat, fill=(56, 189, 248, 255))
    bdraw.text((rx + 44, 608), "▶ SHRINKING BASELINE:  555 minas → 550 (nilerr: 0)", font=f_stat, fill=(251, 191, 36, 255))
    bdraw.text((rx + 44, 668), "▶ LINT POR PAQUETE:    628 ms vs 25,6 s (40x)", font=f_stat, fill=(52, 211, 153, 255))
    bdraw.text((rx + 44, 728), "▶ CORTE EN VIVO:       GET /api/v1/summary → 200", font=f_stat, fill=(52, 211, 153, 255))
    bdraw.text((rx + 44, 830), "github.com/equilibristofgo/gojig", font=f_sub, fill=(226, 232, 240, 255))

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
        t = f / float(FPS)
        sweep = (t * 1.15) % (2 * math.pi)
        frame = bg.copy()
        ov = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)

        # Sweeping radar wedge
        deg_end = math.degrees(sweep)
        deg_start = deg_end - 38
        od.pieslice([(cx - max_r, cy - max_r), (cx + max_r, cy + max_r)], start=deg_start, end=deg_end, fill=(45, 212, 191, 42))
        ex = int(cx + max_r * math.cos(sweep))
        ey = int(cy + max_r * math.sin(sweep))
        od.line([(cx, cy), (ex, ey)], fill=(45, 212, 191, 230), width=3)

        # Draw mine blips (amber = frozen baseline, emerald = defused in Acto 4)
        for bx, by, bang, is_defused in blips:
            diff = (sweep - bang) % (2 * math.pi)
            alpha = max(70, int(255 * max(0.0, 1.0 - diff / 4.2)))
            if is_defused and t > dur * 0.55:
                col = (52, 211, 153, alpha)
                rad_b = 7
            else:
                col = (251, 191, 36, alpha)
                rad_b = 4
            od.ellipse([(bx - rad_b, by - rad_b), (bx + rad_b, by + rad_b)], fill=col)

        # Live counter badge under radar
        count_val = 555 if t < dur * 0.55 else 550
        badge_col = (251, 191, 36, 255) if count_val == 555 else (52, 211, 153, 255)
        od.rounded_rectangle([(270, 975), (810, 1038)], radius=12, fill=(11, 20, 33, 240), outline=badge_col, width=2)
        od.text((302, 991), f"RADAR LEGACY // MINAS ACTIVAS: {count_val}", font=f_kicker, fill=badge_col)

        comp = Image.alpha_composite(frame, ov)
        proc.stdin.write(comp.tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("Error renderizando intro Radar+Jig")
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

        canvas = Image.new("RGBA", (1920, 1080), (8, 13, 21, 255))
        draw = ImageDraw.Draw(canvas)
        for x in range(0, 1920, 80):
            draw.line([(x, 0), (x, 1080)], fill=(16, 30, 48, 255), width=1)
        for y in range(0, 1080, 80):
            draw.line([(0, y), (1920, y)], fill=(16, 30, 48, 255), width=1)

        canvas.paste(orb_img, (510, 90), orb_img)
        draw.rounded_rectangle([(120, 40), (680, 98)], radius=10, fill=(14, 38, 62, 255), outline=(45, 212, 191, 255), width=2)
        draw.text((146, 55), "JARVIS // RADAR & COPILOTO GOJIG", font=f_badge, fill=(45, 212, 191, 255))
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
    draw.rectangle([(0, 895), (1920, 1080)], fill=(8, 13, 21, 215))
    draw.line([(0, 895), (1920, 895)], fill=(45, 212, 191, 235), width=4)
    draw.text((88, 922), "JOSE · EQUILIBRISTAS DE GOLANG", font=load_font(34, bold=True), fill=(248, 250, 252, 255))
    draw.text((88, 976), subtitle, font=load_font(26, bold=False), fill=(45, 212, 191, 255))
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
    print("\n================ V6 STAGE 2: ACTIVOS (RADAR INTRO + JARVIS + SADTALKER) ================")
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))
    by_id = {s["id"]: s for s in manifest}

    render_radar_jig_intro(by_id["s00_radar_intro"]["duration_sec"])

    MICRO_DIR.mkdir(parents=True, exist_ok=True)
    for sc in manifest:
        lbl = sc.get("micro_before")
        if lbl:
            out_m = MICRO_DIR / f"micro_{sc['id']}.mp4"
            if not out_m.exists():
                make_micro_transition(lbl, out_m)
    print("✅ Micro-transiciones V6 listas.")

    for sc in manifest:
        if sc["visual_type"] == "jarvis":
            out_j = CLIPS_DIR / f"jarvis_{sc['id']}.mp4"
            render_jarvis_fullhd(Path(sc["wav"]), out_j, sc.get("subtitle", ""))

    subprocess.run(["docker", "stop", "gojig-qwen35-9b", "ovms", "f5-tts", "kokoro-tts"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for sc in manifest:
        if sc["visual_type"] == "jose_avatar":
            out_a = CLIPS_DIR / f"jose_{sc['id']}.mp4"
            render_jose_sadtalker_fullhd(Path(sc["wav"]), out_a, sc.get("subtitle", ""))
    print("✅ Todos los activos V6 listos.")


def normalize_segment(video_in: Path, audio_wav: Path | None, out_mp4: Path, is_image: bool = False):
    dur = (get_duration(audio_wav) + 0.35) if audio_wav is not None else get_duration(video_in)

    if is_image:
        cmd = [
            "ffmpeg", "-y", "-loglevel", "error",
            "-loop", "1", "-t", f"{dur:.3f}", "-i", str(video_in),
            "-i", str(audio_wav),
            "-vf", f"scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#070c14,fps={FPS},format=yuv420p",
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
            "-vf", f"scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#070c14,fps={FPS},format=yuv420p",
            "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
            str(out_mp4),
        ]
        subprocess.run(cmd, check=True)
        return

    v_dur = get_duration(video_in)
    if v_dur >= dur:
        pts_factor = dur / max(v_dur, 0.1)
        vf = f"setpts={pts_factor:.5f}*PTS,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#070c14,fps={FPS},format=yuv420p"
    else:
        pad_tail = dur - v_dur + 0.2
        vf = f"tpad=stop_mode=clone:stop_duration={pad_tail:.3f},scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#070c14,fps={FPS},format=yuv420p"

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
    print("\n================ V6 STAGE 3: ENSAMBLAJE MASTER 1080p ================")
    manifest = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))
    shutil.rmtree(WORK_DIR, ignore_errors=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    FINAL_OUT.parent.mkdir(parents=True, exist_ok=True)

    concat_list: list[Path] = []
    seg_idx = 0

    for sc in manifest:
        sid = sc["id"]
        vtype = sc["visual_type"]
        wav = Path(sc["wav"])

        if sc.get("micro_before"):
            m_in = MICRO_DIR / f"micro_{sid}.mp4"
            if m_in.exists():
                seg_idx += 1
                m_out = WORK_DIR / f"{seg_idx:03d}_micro_{sid}.mp4"
                normalize_segment(m_in, None, m_out)
                concat_list.append(m_out)

        seg_idx += 1
        out_seg = WORK_DIR / f"{seg_idx:03d}_{sid}.mp4"

        if vtype == "radar_intro":
            normalize_segment(CLIPS_DIR / "intro_radar_jig_ep6_1080p.mp4", wav, out_seg)
        elif vtype == "jose_avatar":
            normalize_segment(CLIPS_DIR / f"jose_{sid}.mp4", None, out_seg)
        elif vtype == "jarvis":
            normalize_segment(CLIPS_DIR / f"jarvis_{sid}.mp4", None, out_seg)
        elif vtype == "slide_img":
            normalize_segment(TARJETAS_DIR / sc["asset"], wav, out_seg, is_image=True)
        elif vtype == "video_clip":
            clip_path = CLIPS_DIR / sc["asset"]
            if not clip_path.exists():
                # Fallback to slide_02 if live clip was not recorded
                normalize_segment(TARJETAS_DIR / "slide_02_busqueda_3_niveles_1080p.png", wav, out_seg, is_image=True)
            else:
                normalize_segment(clip_path, wav, out_seg)
        else:
            raise ValueError(f"Unknown visual_type: {vtype}")

        concat_list.append(out_seg)
        print(f"🎞️ [{seg_idx:02d}] {out_seg.name} ({get_duration(out_seg):.2f}s)")

    list_file = WORK_DIR / "concat_list.txt"
    list_file.write_text("\n".join(f"file '{p.resolve()}'" for p in concat_list) + "\n", encoding="utf-8")

    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(list_file),
            "-c", "copy",
            str(FINAL_OUT),
        ],
        check=True,
    )
    dur_total = get_duration(FINAL_OUT)
    size_mb = FINAL_OUT.stat().st_size / (1024 * 1024)
    print(f"\n🎉 VIDEO 06 MASTER RENDERIZADO: {FINAL_OUT}")
    print(f"   ⏱️ Duración: {dur_total/60:.2f} min ({dur_total:.1f}s) | 📦 Tamaño: {size_mb:.1f} MB")


def main():
    parser = argparse.ArgumentParser(description="Build Video 06 — gojig Parte 2 (Campo Minado Legacy + Taller de Precisión)")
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
