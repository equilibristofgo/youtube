import sys
#!/usr/bin/env python3
"""
record_slidev_factory_v2.py

Lee las duraciones EXACTAS de manifest_audio_v2.json para:
  1. Grabar GojigFactoryComic.vue con ?dur=<dur_s01> -> clip_factoria_gojig_comic_v2_1080p.mp4
  2. Grabar DuckXrayZoom.vue con ?dur=<dur_s15>      -> clip_duck_xray_zoom_v2_1080p.mp4
  3. Capturar las 2 tarjetas JSON reales (Slides 4 y 5) -> slide_json_proxy_1080p.png y slide_json_mcp_1080p.png
"""

import json
import shutil
import subprocess
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

SLIDEV_DIR = Path("/home/jose/workspace/equilibristofgo/youtube/slidev")
POST_DIR = Path("/home/jose/workspace/equilibristofgo/youtube/05-post")
MANIFEST = POST_DIR / "audio/v2/manifest_audio_v2.json"
CLIPS_V2 = POST_DIR / "clips/v2"
TARJETAS = POST_DIR / "tarjetas"
PORT = 3036
URL = f"http://127.0.0.1:{PORT}"


def wait_ready(url: str, timeout: int = 20) -> bool:
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with urllib.request.urlopen(url, timeout=1) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.3)
    return False


def main():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    by_id = {m["id"]: m for m in manifest}
    dur_factory = round(by_id["s01_intro_factoria"]["duration_sec"] + 0.5, 1)
    dur_xray = round(by_id["s15_duck_xray_zoom"]["duration_sec"] + 0.5, 1)
    print(f"⏱️ Duraciones exactas desde manifest V2: Factory={dur_factory}s, X-Ray={dur_xray}s")

    dist_dir = Path("/tmp/slidev_video5_v2_dist")
    shutil.rmtree(dist_dir, ignore_errors=True)
    subprocess.run(
        [str(SLIDEV_DIR / "node_modules/.bin/slidev"), "build", "slides_video5_gojig.md", "--out", str(dist_dir)],
        cwd=str(SLIDEV_DIR),
        check=True,
    )
    proc = subprocess.Popen(
        ["python3", "-m", "http.server", str(PORT), "--bind", "127.0.0.1", "--directory", str(dist_dir)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        if not wait_ready(URL):
            raise RuntimeError("HTTP server did not start")
        CLIPS_V2.mkdir(parents=True, exist_ok=True)
        TARJETAS.mkdir(parents=True, exist_ok=True)

        raw_fac = Path("/tmp/slidev_v2_fac")
        raw_xray = Path("/tmp/slidev_v2_xray")
        shutil.rmtree(raw_fac, ignore_errors=True)
        shutil.rmtree(raw_xray, ignore_errors=True)
        raw_fac.mkdir(parents=True)
        raw_xray.mkdir(parents=True)

        only_cards = "--only-cards" in sys.argv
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

                # 2. Slide 3: DuckXrayZoom con ?dur=dur_xray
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

            # 3. Slides 4 y 5: Tarjetas JSON reales (PNG 1080p)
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
            out_json2 = TARJETAS / "slide_json_mcp_1080p.png"
            page3.screenshot(path=str(out_json2))
            ctx3.close()
            browser.close()

        if not only_cards:
            out_fac = CLIPS_V2 / "clip_factoria_gojig_comic_v2_1080p.mp4"
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{trim1:.2f}", "-i", str(list(raw_fac.glob("*.webm"))[0]), "-t", f"{dur_factory:.2f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", str(out_fac)],
                check=True,
            )
            out_xray = CLIPS_V2 / "clip_duck_xray_zoom_v2_1080p.mp4"
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{trim2:.2f}", "-i", str(list(raw_xray.glob("*.webm"))[0]), "-t", f"{dur_xray:.2f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", str(out_xray)],
                check=True,
            )
            print(f"🎉 Factory V2 ({dur_factory}s): {out_fac} ({out_fac.stat().st_size // 1024} KB)")
            print(f"🔬 X-Ray V2 ({dur_xray}s):   {out_xray} ({out_xray.stat().st_size // 1024} KB)")
        shutil.rmtree(raw_fac, ignore_errors=True)
        shutil.rmtree(raw_xray, ignore_errors=True)
        print(f"🖼️ JSON Proxy PNG:          {out_json1} ({out_json1.stat().st_size // 1024} KB)")
        print(f"🖼️ JSON MCP PNG:            {out_json2} ({out_json2.stat().st_size // 1024} KB)")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    main()

