#!/usr/bin/env python3
"""
Orquestador Maestro — Episodio 07 v2 (Capítulo Final de gojig: Transparencia Total, Living Docs Antora, 10_sagas & Multi-Lenguaje):
- Conserva intactos los activos ya renderizados (s00..s08) y renderiza las nuevas escenas profundas (s09..s16):
  - Tarjetas técnicas 1080p generadas desde el código real de sandboxes/10_sagas y trazas MCP_WIRE_LOG
  - Gopher Equilibrista 3D (Blender + Rhubarb Lip Sync): kokoro-tts (em_alex)
  - Jarvis (Orbe holográfico 1080p full y PiP sobre código/trazas): kokoro-tts (em_santa)
  - Jose (SadTalker XPU — solo apertura, punto medio y cierre): f5-tts (jose)
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import textwrap
import time
import urllib.request
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont

YOUTUBE_DIR = Path("/home/jose/workspace/equilibristofgo/youtube")
GOJIG_DIR = Path("/home/jose/workspace/equilibristofgo/gojig")
POST_DIR = YOUTUBE_DIR / "07-post"
AVATAR_DIR = YOUTUBE_DIR / "avatar"
SCRIPT_JSON = POST_DIR / "audio" / "guion_video7_gojig.json"
AUDIO_DIR = POST_DIR / "audio" / "wav"
MANIFEST_JSON = AUDIO_DIR / "manifest_audio_v7.json"
TARJETAS_DIR = POST_DIR / "tarjetas"
CLIPS_DIR = POST_DIR / "clips"
MICRO_DIR = CLIPS_DIR / "micro"
WORK_DIR = POST_DIR / "output" / "work_v7"
FINAL_OUT = POST_DIR / "output" / "video7_gojig_part3_1080p.mp4"

TTS_URL = "http://localhost:8880"
FPS = 25


def get_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip()
    return float(out)


def load_font(size: int, bold: bool = False, mono: bool = False):
    if mono:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
        ]
    else:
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
    elif speaker == "gopher":
        payload = {"model": "kokoro", "input": text, "voice": "em_alex", "response_format": "wav", "speed": 0.92}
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


def generate_technical_cards():
    """Genera tarjetas 1080p nítidas con el código real de sandboxes/10_sagas y trazas reales de MCP_WIRE_LOG."""
    TARJETAS_DIR.mkdir(parents=True, exist_ok=True)

    def make_split_card(out_name: str, header: str, left_title: str, left_lines: list[str], right_title: str, right_lines: list[str], accent=(56, 189, 248)):
        img = Image.new("RGBA", (1920, 1080), (7, 13, 22, 255))
        draw = ImageDraw.Draw(img)
        for x in range(0, 1920, 64):
            draw.line([(x, 0), (x, 1080)], fill=(14, 26, 42, 255), width=1)
        for y in range(0, 1080, 64):
            draw.line([(0, y), (1920, y)], fill=(14, 26, 42, 255), width=1)

        draw.rounded_rectangle([(44, 28), (1876, 98)], radius=12, fill=(11, 24, 40, 245), outline=accent + (230,), width=2)
        draw.text((72, 46), header, font=load_font(30, bold=True), fill=(240, 249, 255, 255))

        # Left pane
        draw.rounded_rectangle([(44, 122), (945, 975)], radius=14, fill=(10, 19, 32, 245), outline=(36, 62, 92, 255), width=2)
        draw.text((70, 144), left_title, font=load_font(24, bold=True), fill=accent + (255,))
        draw.line([(70, 184), (920, 184)], fill=(30, 54, 80, 255), width=2)
        f_code = load_font(19, mono=True)
        y = 202
        for ln in left_lines[:31]:
            draw.text((70, y), ln[:76], font=f_code, fill=(226, 232, 240, 255))
            y += 24

        # Right pane (leave bottom-right clear for PiP avatar)
        draw.rounded_rectangle([(975, 122), (1876, 975)], radius=14, fill=(10, 19, 32, 245), outline=(36, 62, 92, 255), width=2)
        draw.text((1002, 144), right_title, font=load_font(24, bold=True), fill=(52, 211, 153, 255))
        draw.line([(1002, 184), (1850, 184)], fill=(30, 54, 80, 255), width=2)
        y = 202
        for ln in right_lines[:20]:
            draw.text((1002, y), ln[:74], font=f_code, fill=(203, 213, 225, 255))
            y += 24

        img.convert("RGB").save(TARJETAS_DIR / out_name)

    # 1. card_s10_mcp_wire.png
    wire_lines = [
        '<<< {"id":1,"method":"initialize","params":{"clientInfo":{"name":"gojig-demo"}}}',
        '>>> {"id":1,"result":{"serverInfo":{"name":"go-clef-agent","version":"1.1.0"}}}',
        '<<< {"id":2,"method":"tools/list"}  -> 19 MCP tools exposed',
        '<<< {"id":3,"method":"tools/call","params":{"name":"go_init_workspace"}}',
        '>>> created: .roo/mcp.json, .clef/lint_preset, .clef/repo-map.md',
        '<<< {"id":4,"method":"tools/call","params":{"name":"go_generate_contracts",',
        '      "arguments":{"enforce_rules":true}}}',
        '>>> rule_file: ".clef/contract_first.go" (OpenAPI + sqlc walls)',
        '',
        '# Prompt inicial (10_sagas):',
        '"Construye un orquestador de Sagas de pedidos con:',
        '  1) openapi.yaml (POST /sagas/orders, GET /sagas/orders/{id})',
        '  2) asyncapi.yaml (7 tópicos MQTT + inventory/compensate)',
        '  3) sql/schema.sql + sql/queries.sql (sqlc, sin SELECT *)"',
    ]
    cf_rule = (GOJIG_DIR / "sandboxes/10_sagas/.clef/contract_first.go").read_text(encoding="utf-8").splitlines()
    make_split_card(
        "card_s10_mcp_wire.png",
        "SANDBOX 10_SAGAS // MCP_WIRE_LOG REAL + PAREDES CONTRACT-FIRST",
        "sandboxes/10_sagas/mcp_calls.jsonl (JSON-RPC stdio)",
        wire_lines,
        ".clef/contract_first.go (ruleguard generado a 0 tokens)",
        cf_rule,
        accent=(56, 189, 248),
    )

    # 2. card_s11_broker_sql.png
    broker_lines = (GOJIG_DIR / "sandboxes/10_sagas/broker/mqtt.go").read_text(encoding="utf-8").splitlines()
    store_lines = (GOJIG_DIR / "sandboxes/10_sagas/store/saga_store.go").read_text(encoding="utf-8").splitlines()[67:102]
    audit_tail = [
        "",
        "── go_audit_contracts (-audit, 0 LLM tokens) ──",
        '  "openapi_spec": "openapi.yaml",   // 0 route drift',
        '  "asyncapi_spec": "asyncapi.yaml", // 0 MQTT topic drift',
        '  "sql_files_count": 2,             // 0 SELECT *, 0 SQLi',
        '  "secret_findings": 0,             // 0 hardcoded keys',
        '  "passed": true',
    ]
    make_split_card(
        "card_s11_broker_sql.png",
        "CAPAS HOJA // broker/mqtt.go + store/saga_store.go + go_audit_contracts",
        "broker/mqtt.go (MQTTBroker + MemoryMQTTBroker)",
        broker_lines[:31],
        "store/saga_store.go (SQL parametrizado + defer rows.Close())",
        store_lines[:13] + audit_tail,
        accent=(45, 212, 191),
    )

    # 3. card_s12_saga_api.png
    orch_lines = (GOJIG_DIR / "sandboxes/10_sagas/saga/orchestrator.go").read_text(encoding="utf-8").splitlines()[28:68]
    api_lines = (GOJIG_DIR / "sandboxes/10_sagas/api/http.go").read_text(encoding="utf-8").splitlines()[18:40]
    api_tail = [
        "",
        "── go test -race -v ./... (1.008s) ──",
        "  PASS TestOrderSagaCompletedAndCompensated",
        "  PASS TestHTTPAPIStartAndGetSaga (201, 200, 404)",
        "  PASS ExampleNewOrderSagaOrchestrator (COMPLETED 5)",
    ]
    make_split_card(
        "card_s12_saga_api.png",
        "ORQUESTACIÓN Y API // saga/orchestrator.go (compensación MQTT) + api/http.go",
        "saga/orchestrator.go (flujo + compensación payment/failed)",
        orch_lines[:31],
        "api/http.go (OpenAPI paths) + go test -race",
        api_lines[:14] + api_tail,
        accent=(251, 191, 36),
    )

    # 4. card_s14_pr_gate.png
    pr_left = [
        '<<< {"id":7,"method":"tools/call","params":{',
        '      "name":"go_prepare_pr",',
        '      "arguments":{"title":"feat(10_sagas): OpenAPI + SQL + MQTT"}}}',
        '',
        '>>> Verification Evidence (gojig — 0 LLM tokens):',
        '  - Branch:                              feat/07-post',
        '  - go vet ./...:                        PASS',
        '  - go test -race -count=1 ./...:        PASS',
        '  - Secret scan (native, 0 tokens):      PASS',
        '  - Living docs freshness (doc_state):   PASS (4/4 fresh)',
        '  - ready_for_sign_off:                  true',
        '',
        '> Human sign-off required:',
        '  git push -u origin feat/07-post',
        '  (gojig NEVER auto-pushes — zero AI slop)',
    ]
    pr_right = [
        "Si editas saga/orchestrator.go sin refrescar docs:",
        "  - Living docs freshness: FAIL",
        "  - Blocking Items Before PR:",
        "    x living docs stale for 1 slice(s): pkg:saga (stale)",
        "      -> run go_doc_next_slice / go_doc_commit_slice",
        "",
        "Si alguien deja un token ghp_... o api_key:",
        "  - Secret scan: FAIL",
        "  - ready_for_sign_off: false",
    ]
    make_split_card(
        "card_s14_pr_gate.png",
        "ENTREGA VERIFICADA // go_prepare_pr (4 GATES A 0 TOKENS + FIRMA HUMANA)",
        "Salida real de go_prepare_pr sobre sandboxes/10_sagas",
        pr_left,
        "Bloqueos deterministas (anti-drift y anti-secretos)",
        pr_right,
        accent=(52, 211, 153),
    )
    print("✅ 4 tarjetas técnicas 1080p generadas para s10, s11, s12 y s14.")


def stage_audio():
    print("\n================ V7 STAGE 1: SÍNTESIS AUDIO (solo escenas nuevas pendientes) ================")
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    scenes = json.loads(SCRIPT_JSON.read_text(encoding="utf-8"))

    subprocess.run(["docker", "stop", "gojig-qwen35-9b", "gojig-llama-7b", "ovms"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    kokoro_pending = [s for s in scenes if s["speaker"] in ("gopher", "jarvis") and not (AUDIO_DIR / f"{s['id']}.wav").exists()]
    if kokoro_pending:
        switch_tts("kokoro-tts", "f5-tts")
        for i, sc in enumerate(kokoro_pending, 1):
            out_wav = AUDIO_DIR / f"{sc['id']}.wav"
            tag = "GOPHER" if sc["speaker"] == "gopher" else "JARVIS"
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
    print(f"\n✅ Manifest V7 guardado en {MANIFEST_JSON} (locución total: {total_dur/60:.2f} min)")


def make_micro_transition(label: str, out_mp4: Path) -> Path:
    MICRO_DIR.mkdir(parents=True, exist_ok=True)
    out_png = out_mp4.with_suffix(".png")

    img = Image.new("RGBA", (1920, 1080), (7, 13, 22, 255))
    draw = ImageDraw.Draw(img)
    for x in range(0, 1920, 60):
        draw.line([(x, 0), (x, 1080)], fill=(15, 29, 46, 255), width=1)
    for y in range(0, 1080, 60):
        draw.line([(0, y), (1920, y)], fill=(15, 29, 46, 255), width=1)

    draw.line([(100, 100), (190, 100)], fill=(56, 189, 248, 220), width=3)
    draw.line([(100, 100), (100, 190)], fill=(56, 189, 248, 220), width=3)
    draw.line([(1820, 980), (1730, 980)], fill=(56, 189, 248, 220), width=3)
    draw.line([(1820, 980), (1820, 890)], fill=(56, 189, 248, 220), width=3)

    f_lbl = load_font(38, bold=True)
    bbox = draw.textbbox((0, 0), label, font=f_lbl)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 56, 32
    cx, cy = 960, 540
    draw.rounded_rectangle(
        [(cx - tw // 2 - pad_x, cy - th // 2 - pad_y), (cx + tw // 2 + pad_x, cy + th // 2 + pad_y)],
        radius=14,
        fill=(12, 26, 44, 255),
        outline=(56, 189, 248, 255),
        width=3,
    )
    draw.text((cx - tw // 2, cy - th // 2 - 4), label, font=f_lbl, fill=(240, 249, 255, 255))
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


def render_gopher_webm(wav_path: Path, name: str) -> Path:
    out_dir = CLIPS_DIR / "gopher_raw"
    out_dir.mkdir(parents=True, exist_ok=True)
    webm_path = out_dir / f"{name}_overlay.webm"
    if webm_path.exists() and webm_path.stat().st_size > 20000:
        print(f"⏭️ Reutilizando {webm_path.name}")
        return webm_path

    dur = get_duration(wav_path) + 0.25
    print(f"🐹 Blender + Rhubarb Gopher 3D ({dur:.1f}s) -> {name}")
    env = os.environ.copy()
    env["OUT_DIR"] = str(out_dir)
    env["FPS"] = "24"
    env["RES"] = "512"
    subprocess.run(
        [str(AVATAR_DIR / "render_gopher.sh"), str(wav_path), name, f"{dur:.2f}"],
        env=env,
        check=True,
    )
    return webm_path


def render_gopher_stage_fullhd(wav_path: Path, gopher_webm: Path, out_mp4: Path, card_title: str, bullets: list[str], subtitle: str):
    if out_mp4.exists() and out_mp4.stat().st_size > 20000:
        print(f"⏭️ Reutilizando {out_mp4.name}")
        return

    bg_png = out_mp4.with_suffix(".bg.png")
    bg = Image.new("RGBA", (1920, 1080), (8, 17, 30, 255))
    draw = ImageDraw.Draw(bg)
    for y in range(0, 1080, 4):
        ratio = y / 1080.0
        draw.rectangle([(0, y), (1920, y + 4)], fill=(int(8 + 10 * ratio), int(18 + 20 * ratio), int(34 + 28 * ratio), 255))
    for x in range(0, 1920, 64):
        draw.line([(x, 0), (x, 1080)], fill=(22, 46, 72, 110), width=1)
    for y in range(0, 1080, 64):
        draw.line([(0, y), (1920, y)], fill=(22, 46, 72, 110), width=1)

    draw.ellipse([(110, 190), (770, 850)], fill=(14, 48, 76, 130), outline=(56, 189, 248, 180), width=3)
    draw.ellipse([(180, 740), (700, 845)], fill=(12, 34, 56, 220), outline=(45, 212, 191, 210), width=3)

    draw.rounded_rectangle([(80, 42), (690, 100)], radius=10, fill=(12, 36, 60, 240), outline=(56, 189, 248, 255), width=2)
    draw.text((106, 57), "GOPHER EQUILIBRISTA // TALLER GOJIG", font=load_font(24, bold=True), fill=(56, 189, 248, 255))

    draw.rounded_rectangle([(840, 130), (1840, 880)], radius=20, fill=(10, 22, 38, 238), outline=(45, 212, 191, 200), width=2)
    draw.text((885, 175), card_title, font=load_font(36, bold=True), fill=(52, 211, 153, 255))
    draw.line([(885, 235), (1795, 235)], fill=(30, 64, 92, 255), width=2)

    f_bul = load_font(27, bold=False)
    cy = 265
    for b in bullets:
        wrapped = textwrap.wrap(b, width=50)
        for j, line in enumerate(wrapped):
            prefix = "▸ " if j == 0 else "  "
            draw.text((885, cy), prefix + line, font=f_bul, fill=(226, 232, 240, 255))
            cy += 40
        cy += 16

    draw.rectangle([(0, 950), (1920, 1080)], fill=(6, 12, 20, 225))
    draw.line([(0, 950), (1920, 950)], fill=(56, 189, 248, 220), width=3)
    draw.text((80, 992), subtitle, font=load_font(26, bold=False), fill=(226, 232, 240, 255))
    bg.convert("RGB").save(bg_png)

    dur = get_duration(wav_path) + 0.30
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-loop", "1", "-t", f"{dur:.3f}", "-i", str(bg_png),
            "-c:v", "libvpx-vp9", "-i", str(gopher_webm),
            "-i", str(wav_path),
            "-filter_complex", "[1:v]scale=660:660[g];[0:v][g]overlay=110:185:shortest=1[v]",
            "-map", "[v]", "-map", "2:a",
            "-r", str(FPS), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-t", f"{dur:.3f}", str(out_mp4),
        ],
        check=True,
    )
    bg_png.unlink(missing_ok=True)
    print(f"   ✓ {out_mp4.name}")


def render_gopher_pip_over_img(img_path: Path, wav_path: Path, gopher_webm: Path, out_mp4: Path, subtitle: str):
    if out_mp4.exists() and out_mp4.stat().st_size > 20000:
        print(f"⏭️ Reutilizando {out_mp4.name}")
        return

    frame_png = out_mp4.with_suffix(".frame.png")
    base = Image.open(img_path).convert("RGBA").resize((1920, 1080), Image.Resampling.LANCZOS)
    ov = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rectangle([(0, 995), (1920, 1080)], fill=(7, 13, 22, 225))
    od.line([(0, 995), (1920, 995)], fill=(52, 211, 153, 230), width=3)
    od.text((48, 1020), f"GOPHER EQUILIBRISTA // {subtitle}", font=load_font(25, bold=True), fill=(240, 253, 244, 255))
    od.ellipse([(1500, 625), (1890, 1015)], fill=(10, 24, 42, 215), outline=(56, 189, 248, 235), width=4)
    Image.alpha_composite(base, ov).convert("RGB").save(frame_png)

    dur = get_duration(wav_path) + 0.30
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-loop", "1", "-t", f"{dur:.3f}", "-i", str(frame_png),
            "-c:v", "libvpx-vp9", "-i", str(gopher_webm),
            "-i", str(wav_path),
            "-filter_complex", "[1:v]scale=390:390[g];[0:v][g]overlay=1500:625:shortest=1[v]",
            "-map", "[v]", "-map", "2:a",
            "-r", str(FPS), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-t", f"{dur:.3f}", str(out_mp4),
        ],
        check=True,
    )
    frame_png.unlink(missing_ok=True)
    print(f"   ✓ {out_mp4.name}")


def render_jarvis_pip_over_img(img_path: Path, wav_path: Path, out_mp4: Path, subtitle: str):
    """Superpone el Orbe Jarvis reactivo (360x360) en la esquina inferior derecha sobre una tarjeta técnica 1080p."""
    if out_mp4.exists() and out_mp4.stat().st_size > 20000:
        print(f"⏭️ Reutilizando {out_mp4.name}")
        return
    sys.path.insert(0, str(YOUTUBE_DIR / "scripts"))
    import generar_avatar_jarvis_orb as jarvis_mod

    duration, rms_vals = jarvis_mod.compute_rms_envelope(str(wav_path), FPS)
    font_badge = jarvis_mod.load_font(18)

    base = Image.open(img_path).convert("RGBA").resize((1920, 1080), Image.Resampling.LANCZOS)
    ov = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rectangle([(0, 995), (1920, 1080)], fill=(7, 13, 22, 230))
    od.line([(0, 995), (1920, 995)], fill=(45, 212, 191, 235), width=3)
    od.text((48, 1020), f"JARVIS // {subtitle}", font=load_font(25, bold=True), fill=(240, 253, 244, 255))
    od.rounded_rectangle([(1515, 625), (1885, 985)], radius=18, fill=(8, 16, 28, 235), outline=(45, 212, 191, 235), width=3)
    static_bg = Image.alpha_composite(base, ov)

    print(f"🔵 Orbe Jarvis PiP ({duration:.1f}s) -> {out_mp4.name}")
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
        orb_bytes = jarvis_mod.draw_orb_frame(340, 340, t, float(amp), font_badge)
        orb_img = Image.frombytes("RGBA", (340, 340), orb_bytes)
        frame = static_bg.copy()
        frame.paste(orb_img, (1530, 635), orb_img)
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"Error renderizando {out_mp4}")


def render_gopher_pip_over_video(vid_path: Path, wav_path: Path, gopher_webm: Path, out_mp4: Path, subtitle: str):
    """Superpone Gopher 3D + Rhubarb Lip Sync (330x330) y barra inferior sobre un clip real 1080p speed-fitted."""
    if out_mp4.exists() and out_mp4.stat().st_size > 20000:
        print(f"⏭️ Reutilizando {out_mp4.name}")
        return

    ov_png = out_mp4.with_suffix(".ov.png")
    ov = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rectangle([(0, 1002), (1920, 1080)], fill=(7, 13, 22, 232))
    od.line([(0, 1002), (1920, 1002)], fill=(52, 211, 153, 240), width=3)
    od.text((40, 1024), f"GOPHER EQUILIBRISTA // {subtitle}", font=load_font(23, bold=True), fill=(240, 253, 244, 255))
    od.ellipse([(1565, 660), (1895, 990)], fill=(10, 24, 42, 220), outline=(56, 189, 248, 240), width=4)
    ov.save(ov_png)

    dur = get_duration(wav_path) + 0.30
    v_dur = get_duration(vid_path)
    if v_dur >= dur:
        pts_factor = dur / max(v_dur, 0.1)
        bg_chain = f"[0:v]setpts={pts_factor:.5f}*PTS,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#070c14,fps={FPS}[bg]"
    else:
        pad_tail = dur - v_dur + 0.4
        bg_chain = f"[0:v]tpad=stop_mode=clone:stop_duration={pad_tail:.3f},scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#070c14,fps={FPS}[bg]"

    fc = f"{bg_chain};[bg][1:v]overlay=0:0[b1];[2:v]scale=330:330[g];[b1][g]overlay=1565:660:shortest=1[v]"
    print(f"🐹 Gopher PiP sobre vídeo real ({dur:.1f}s <- {v_dur:.1f}s) -> {out_mp4.name}")
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(vid_path),
            "-i", str(ov_png),
            "-c:v", "libvpx-vp9", "-i", str(gopher_webm),
            "-i", str(wav_path),
            "-filter_complex", fc,
            "-map", "[v]", "-map", "3:a",
            "-r", str(FPS), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-t", f"{dur:.3f}", str(out_mp4),
        ],
        check=True,
    )
    ov_png.unlink(missing_ok=True)
    print(f"   ✓ {out_mp4.name}")


def render_jarvis_pip_over_video(vid_path: Path, wav_path: Path, out_mp4: Path, subtitle: str):
    """Superpone el Orbe Jarvis reactivo (300x300) y barra inferior sobre un clip real 1080p speed-fitted."""
    if out_mp4.exists() and out_mp4.stat().st_size > 20000:
        print(f"⏭️ Reutilizando {out_mp4.name}")
        return
    sys.path.insert(0, str(YOUTUBE_DIR / "scripts"))
    import generar_avatar_jarvis_orb as jarvis_mod

    duration, rms_vals = jarvis_mod.compute_rms_envelope(str(wav_path), FPS)
    font_badge = jarvis_mod.load_font(16)

    # Renderizar solo el orbe 300x300 con canal alpha en qtrle (.mov) — ultra rápido
    orb_mov = out_mp4.with_suffix(".orb.mov")
    orb_cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgba", "-s", "300x300", "-r", str(FPS),
        "-i", "-",
        "-c:v", "qtrle", "-pix_fmt", "argb",
        str(orb_mov),
    ]
    proc = subprocess.Popen(orb_cmd, stdin=subprocess.PIPE)
    for idx, amp in enumerate(rms_vals):
        t = idx / float(FPS)
        orb_bytes = jarvis_mod.draw_orb_frame(300, 300, t, float(amp), font_badge)
        proc.stdin.write(orb_bytes)
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"Error generando orbe alpha {orb_mov}")

    ov_png = out_mp4.with_suffix(".ov.png")
    ov = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rectangle([(0, 1002), (1920, 1080)], fill=(7, 13, 22, 232))
    od.line([(0, 1002), (1920, 1002)], fill=(45, 212, 191, 240), width=3)
    od.text((40, 1024), f"JARVIS // {subtitle}", font=load_font(23, bold=True), fill=(240, 253, 244, 255))
    od.rounded_rectangle([(1580, 675), (1900, 995)], radius=18, fill=(8, 16, 28, 232), outline=(45, 212, 191, 240), width=3)
    ov.save(ov_png)

    dur = duration + 0.30
    v_dur = get_duration(vid_path)
    if v_dur >= dur:
        pts_factor = dur / max(v_dur, 0.1)
        bg_chain = f"[0:v]setpts={pts_factor:.5f}*PTS,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#070c14,fps={FPS}[bg]"
    else:
        pad_tail = dur - v_dur + 0.4
        bg_chain = f"[0:v]tpad=stop_mode=clone:stop_duration={pad_tail:.3f},scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#070c14,fps={FPS}[bg]"

    fc = f"{bg_chain};[bg][1:v]overlay=0:0[b1];[b1][2:v]overlay=1590:685:shortest=1[v]"
    print(f"🔵 Jarvis PiP sobre vídeo real ({dur:.1f}s <- {v_dur:.1f}s) -> {out_mp4.name}")
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(vid_path),
            "-i", str(ov_png),
            "-i", str(orb_mov),
            "-i", str(wav_path),
            "-filter_complex", fc,
            "-map", "[v]", "-map", "3:a",
            "-r", str(FPS), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-t", f"{dur:.3f}", str(out_mp4),
        ],
        check=True,
    )
    ov_png.unlink(missing_ok=True)
    orb_mov.unlink(missing_ok=True)
    print(f"   ✓ {out_mp4.name}")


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
    print("\n================ V7 STAGE 2: ACTIVOS (reutilizando s00..s08, renderizando s09..s16) ================")
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    generate_technical_cards()
    manifest = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))

    MICRO_DIR.mkdir(parents=True, exist_ok=True)
    for sc in manifest:
        lbl = sc.get("micro_before")
        if lbl:
            out_m = MICRO_DIR / f"micro_{sc['id']}.mp4"
            make_micro_transition(lbl, out_m)
    print("✅ Micro-transiciones V7 listas.")

    for sc in manifest:
        vtype = sc["visual_type"]
        wav = Path(sc["wav"])
        if vtype == "jarvis_pip_img":
            render_jarvis_pip_over_img(TARJETAS_DIR / sc["asset"], wav, CLIPS_DIR / f"jarvis_{sc['id']}.mp4", sc.get("subtitle", ""))
        elif vtype == "jarvis_pip_vid":
            render_jarvis_pip_over_video(CLIPS_DIR / sc["video_asset"], wav, CLIPS_DIR / f"jarvis_{sc['id']}.mp4", sc.get("subtitle", ""))
        elif vtype == "gopher_stage":
            out_g = CLIPS_DIR / f"gopher_{sc['id']}.mp4"
            if out_g.exists() and out_g.stat().st_size > 20000:
                print(f"⏭️ Reutilizando {out_g.name}")
                continue
            webm = render_gopher_webm(wav, sc["id"])
            render_gopher_stage_fullhd(
                wav, webm, out_g,
                sc.get("card_title", ""), sc.get("card_bullets", []), sc.get("subtitle", ""),
            )
        elif vtype == "gopher_pip_img":
            out_g = CLIPS_DIR / f"gopher_{sc['id']}.mp4"
            if out_g.exists() and out_g.stat().st_size > 20000:
                print(f"⏭️ Reutilizando {out_g.name}")
                continue
            webm = render_gopher_webm(wav, sc["id"])
            render_gopher_pip_over_img(
                TARJETAS_DIR / sc["asset"], wav, webm, out_g, sc.get("subtitle", ""),
            )
        elif vtype == "gopher_pip_vid":
            out_g = CLIPS_DIR / f"gopher_{sc['id']}.mp4"
            if out_g.exists() and out_g.stat().st_size > 20000:
                print(f"⏭️ Reutilizando {out_g.name}")
                continue
            webm = render_gopher_webm(wav, sc["id"])
            render_gopher_pip_over_video(
                CLIPS_DIR / sc["video_asset"], wav, webm, out_g, sc.get("subtitle", ""),
            )

    subprocess.run(["docker", "stop", "gojig-qwen35-9b", "ovms", "f5-tts", "kokoro-tts"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for sc in manifest:
        if sc["visual_type"] == "jose_avatar":
            render_jose_sadtalker_fullhd(Path(sc["wav"]), CLIPS_DIR / f"jose_{sc['id']}.mp4", sc.get("subtitle", ""))
    print("✅ Todos los activos V7 listos.")


def normalize_segment(video_in: Path, audio_wav: Path | None, out_mp4: Path):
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

    dur = get_duration(audio_wav) + 0.35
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
    print("\n================ V7 STAGE 3: ENSAMBLAJE MASTER 1080p ================")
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

        if vtype == "xray_intro":
            normalize_segment(CLIPS_DIR / "intro_xray_ep7_1080p.mp4", wav, out_seg)
        elif vtype == "jose_avatar":
            normalize_segment(CLIPS_DIR / f"jose_{sid}.mp4", None, out_seg)
        elif vtype in ("jarvis", "jarvis_pip_img", "jarvis_pip_vid"):
            normalize_segment(CLIPS_DIR / f"jarvis_{sid}.mp4", None, out_seg)
        elif vtype in ("gopher_stage", "gopher_pip_img", "gopher_pip_vid"):
            normalize_segment(CLIPS_DIR / f"gopher_{sid}.mp4", None, out_seg)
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
    print(f"\n🎉 VIDEO 07 MASTER v3 (100% CLIPS REALES + CAPÍTULO HONESTO v2) RENDERIZADO: {FINAL_OUT}")
    print(f"   ⏱️ Duración: {dur_total/60:.2f} min ({dur_total:.1f}s) | 📦 Tamaño: {size_mb:.1f} MB")


def main():
    parser = argparse.ArgumentParser(description="Build Video 07 v2 — gojig Parte 3 (10_sagas + MCP_WIRE_LOG + Multi-Lenguaje)")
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
