#!/usr/bin/env python3
"""
Graba los activos Slidev V3 sincronizados al segundo exacto con las nuevas duraciones del manifest V3:
- Slide 1: GojigFactoryComic.vue (pausado, min 42s) -> 05-post/clips/v3/clip_factoria_gojig_comic_v3_1080p.mp4
- Slide 3: DuckXrayZoom.vue (8 pasos, ~8.5s/paso, min 64s) -> 05-post/clips/v3/clip_duck_xray_zoom_v3_1080p.mp4
- Slide 4: Tarjeta JSON real Proxy (:8001) -> 05-post/tarjetas/slide_json_proxy_1080p.png
- Slide 5: Tarjeta Logs internos reales gojig (API <-> Guardarraíles) -> 05-post/tarjetas/slide_logs_internos_gojig_1080p.png
- Slide 6: Tarjeta JSON real MCP (stdio) -> 05-post/tarjetas/slide_json_mcp_1080p.png
"""
import json
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

SLIDEV_DIR = Path("/home/jose/workspace/equilibristofgo/youtube/slidev")
MANIFEST_V3 = Path("/home/jose/workspace/equilibristofgo/youtube/05-post/audio/v3/manifest_audio_v3.json")
CLIPS_V3 = Path("/home/jose/workspace/equilibristofgo/youtube/05-post/clips/v3")
TARJETAS = Path("/home/jose/workspace/equilibristofgo/youtube/05-post/tarjetas")
DIST_DIR = Path("/tmp/slidev_video5_v3_dist")
PORT = 3098
URL = f"http://127.0.0.1:{PORT}"


def wait_ready(url: str, timeout: int = 30) -> bool:
    for _ in range(timeout * 2):
        try:
            with urllib.request.urlopen(url, timeout=1) as r:
                if r.status == 200:
                    return True
        except Exception:
            pass
        time.sleep(0.5)
    return False


def get_v3_durations():
    dur_factory = 42.0
    dur_xray = 64.0
    if MANIFEST_V3.exists():
        data = {s["id"]: s["duration_sec"] for s in json.loads(MANIFEST_V3.read_text(encoding="utf-8"))}
        dur_factory = max(42.0, round(data.get("s01_intro_factoria", 38.0) + 1.0, 1))
        dur_xray = max(64.0, round(data.get("s15_duck_xray_zoom", 62.0) + 1.0, 1))
    return dur_factory, dur_xray


def main():
    only_cards = "--only-cards" in sys.argv
    dur_factory, dur_xray = get_v3_durations()
    print(f"⏱️ Duraciones V3 (pausadas): Factory={dur_factory}s, X-Ray 8 pasos={dur_xray}s (~{dur_xray/8:.1f}s/paso)")

    shutil.rmtree(DIST_DIR, ignore_errors=True)
    subprocess.run(
        [str(SLIDEV_DIR / "node_modules/.bin/slidev"), "build", "slides_video5_gojig.md", "--out", str(DIST_DIR)],
        cwd=str(SLIDEV_DIR),
        check=True,
    )

    server = subprocess.Popen(
        ["python3", "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
        cwd=str(DIST_DIR),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        if not wait_ready(URL):
            raise RuntimeError("HTTP server did not start")
        CLIPS_V3.mkdir(parents=True, exist_ok=True)
        TARJETAS.mkdir(parents=True, exist_ok=True)

        raw_fac = Path("/tmp/slidev_v3_fac")
        raw_xray = Path("/tmp/slidev_v3_xray")
        shutil.rmtree(raw_fac, ignore_errors=True)
        shutil.rmtree(raw_xray, ignore_errors=True)
        raw_fac.mkdir(parents=True)
        raw_xray.mkdir(parents=True)

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)

            if not only_cards:
                # 1. Slide 1: GojigFactoryComic con ?dur=dur_factory
                ctx1 = browser.new_context(viewport={"width": 1920, "height": 1080}, record_video_dir=str(raw_fac), record_video_size={"width": 1920, "height": 1080})
                page1 = ctx1.new_page()
                t0 = time.time()
                page1.goto(f"{URL}/?dur={dur_factory}", wait_until="networkidle", timeout=30000)
                trim1 = max(0.0, time.time() - t0)
                time.sleep(dur_factory + 0.5)
                ctx1.close()

                # 2. Slide 3: DuckXrayZoom (8 pasos) con ?dur=dur_xray
                ctx2 = browser.new_context(viewport={"width": 1920, "height": 1080}, record_video_dir=str(raw_xray), record_video_size={"width": 1920, "height": 1080})
                page2 = ctx2.new_page()
                t0 = time.time()
                page2.goto(f"{URL}/?dur={dur_xray}", wait_until="networkidle", timeout=30000)
                time.sleep(0.4)
                page2.keyboard.press("ArrowRight")
                time.sleep(0.4)
                page2.keyboard.press("ArrowRight")
                time.sleep(0.4)
                trim2 = max(0.0, time.time() - t0)
                time.sleep(dur_xray + 0.5)
                ctx2.close()

            # 3. Slides 4, 5 y 6: Tarjetas JSON Proxy, Logs Internos MCP y JSON MCP
            ctx3 = browser.new_context(viewport={"width": 1920, "height": 1080})
            page3 = ctx3.new_page()
            page3.goto(f"{URL}/", wait_until="networkidle", timeout=30000)
            for _ in range(3):
                time.sleep(0.4)
                page3.keyboard.press("ArrowRight")
            time.sleep(1.2)
            out_json1 = TARJETAS / "slide_json_proxy_1080p.png"
            page3.screenshot(path=str(out_json1))

            page3.keyboard.press("ArrowRight")
            time.sleep(1.2)
            out_logs = TARJETAS / "slide_logs_internos_gojig_1080p.png"
            page3.screenshot(path=str(out_logs))

            page3.keyboard.press("ArrowRight")
            time.sleep(1.2)
            out_json2 = TARJETAS / "slide_json_mcp_1080p.png"
            page3.screenshot(path=str(out_json2))
            ctx3.close()
            browser.close()

        if not only_cards:
            out_fac = CLIPS_V3 / "clip_factoria_gojig_comic_v3_1080p.mp4"
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{trim1:.2f}", "-i", str(list(raw_fac.glob("*.webm"))[0]), "-t", f"{dur_factory:.2f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", str(out_fac)],
                check=True,
            )
            out_xray = CLIPS_V3 / "clip_duck_xray_zoom_v3_1080p.mp4"
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{trim2:.2f}", "-i", str(list(raw_xray.glob("*.webm"))[0]), "-t", f"{dur_xray:.2f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", str(out_xray)],
                check=True,
            )
            print(f"🎉 Factory V3 ({dur_factory}s): {out_fac} ({out_fac.stat().st_size // 1024} KB)")
            print(f"🔬 X-Ray V3 ({dur_xray}s):   {out_xray} ({out_xray.stat().st_size // 1024} KB)")
        shutil.rmtree(raw_fac, ignore_errors=True)
        shutil.rmtree(raw_xray, ignore_errors=True)
        print(f"🖼️ JSON Proxy PNG:          {out_json1} ({out_json1.stat().st_size // 1024} KB)")
        print(f"🖼️ Logs Internos MCP PNG:   {out_logs} ({out_logs.stat().st_size // 1024} KB)")
        print(f"🖼️ JSON MCP PNG:            {out_json2} ({out_json2.stat().st_size // 1024} KB)")
    finally:
        server.terminate()
        server.wait()
        shutil.rmtree(DIST_DIR, ignore_errors=True)


if __name__ == "__main__":
    main()

