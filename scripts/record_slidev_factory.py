#!/usr/bin/env python3
"""
Graba la animación cómic de 15s (Slide 1: GojigFactoryComic.vue) a 1080p MP4
y captura la Slide Resumen (Slide 2) a 1080p PNG desde youtube/slidev/slides_video5_gojig.md.
"""

import shutil
import subprocess
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

SLIDEV_DIR = Path("/home/jose/workspace/equilibristofgo/youtube/slidev")
OUT_CLIP = Path("/home/jose/workspace/equilibristofgo/youtube/05-post/clips/clip_factoria_gojig_comic_15s_1080p.mp4")
OUT_XRAY = Path("/home/jose/workspace/equilibristofgo/youtube/05-post/clips/clip_duck_xray_zoom_1080p.mp4")
OUT_SLIDE = Path("/home/jose/workspace/equilibristofgo/youtube/05-post/tarjetas/slide_resumen_gojig_1080p.png")
PORT = 3035
URL = f"http://127.0.0.1:{PORT}"


def wait_ready(url: str, timeout: int = 30) -> bool:
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with urllib.request.urlopen(url, timeout=1) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.5)
    return False


def main():
    dist_dir = Path("/tmp/slidev_video5_dist")
    shutil.rmtree(dist_dir, ignore_errors=True)
    print("🏗️ Compilando Slidev (slides_video5_gojig.md)...")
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
        if not wait_ready(URL, timeout=15):
            raise RuntimeError("HTTP server did not start in time")
        time.sleep(0.5)

        raw_dir = Path("/tmp/slidev_factory_raw")
        shutil.rmtree(raw_dir, ignore_errors=True)
        raw_dir.mkdir(parents=True, exist_ok=True)

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(
                viewport={"width": 1920, "height": 1080},
                record_video_dir=str(raw_dir),
                record_video_size={"width": 1920, "height": 1080},
            )
            page = ctx.new_page()
            rec_start = time.time()
            page.goto(f"{URL}/", wait_until="networkidle", timeout=30000)
            trim_start = max(0.0, time.time() - rec_start)
            # Grabar 15.8s completos de la animación cómic (1 ciclo entero hasta ¡COMMIT VERDE 100%!)
            time.sleep(15.8)
            ctx.close()

            # Capturar Slide 2 (Resumen) como PNG 1080p nítido
            ctx2 = browser.new_context(viewport={"width": 1920, "height": 1080})
            page2 = ctx2.new_page()
            page2.goto(f"{URL}/", wait_until="networkidle", timeout=30000)
            time.sleep(0.8)
            page2.keyboard.press("ArrowRight")
            time.sleep(1.5)
            OUT_SLIDE.parent.mkdir(parents=True, exist_ok=True)
            page2.screenshot(path=str(OUT_SLIDE))
            ctx2.close()

            # Grabar Slide 3 (DuckXrayZoom: 7 pasos x 4s = 28s) a 1080p
            raw_xray_dir = Path("/tmp/slidev_xray_raw")
            shutil.rmtree(raw_xray_dir, ignore_errors=True)
            raw_xray_dir.mkdir(parents=True, exist_ok=True)
            ctx3 = browser.new_context(
                viewport={"width": 1920, "height": 1080},
                record_video_dir=str(raw_xray_dir),
                record_video_size={"width": 1920, "height": 1080},
            )
            page3 = ctx3.new_page()
            xray_rec_start = time.time()
            page3.goto(f"{URL}/", wait_until="networkidle", timeout=30000)
            time.sleep(0.5)
            page3.keyboard.press("ArrowRight")
            time.sleep(0.5)
            page3.keyboard.press("ArrowRight")
            time.sleep(0.4)
            xray_trim_start = max(0.0, time.time() - xray_rec_start)
            time.sleep(28.4)
            ctx3.close()
            browser.close()

        webms = list(raw_dir.glob("*.webm"))
        if not webms:
            raise RuntimeError("No webm generated")

        OUT_CLIP.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-ss", f"{trim_start:.2f}",
                "-i", str(webms[0]),
                "-t", "15.5",
                "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-preset", "fast", str(OUT_CLIP),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        shutil.rmtree(raw_dir, ignore_errors=True)

        xray_webms = list(raw_xray_dir.glob("*.webm"))
        if xray_webms:
            subprocess.run(
                [
                    "ffmpeg", "-y",
                    "-ss", f"{xray_trim_start:.2f}",
                    "-i", str(xray_webms[0]),
                    "-t", "28.0",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-preset", "fast", str(OUT_XRAY),
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
            )
            shutil.rmtree(raw_xray_dir, ignore_errors=True)

        print(f"🎉 Animación cómic 15s: {OUT_CLIP} ({OUT_CLIP.stat().st_size // 1024} KB)")
        print(f"🔬 Animación X-Ray Zoom 28s: {OUT_XRAY} ({OUT_XRAY.stat().st_size // 1024} KB)")
        print(f"🖼️ Slide resumen 1080p: {OUT_SLIDE} ({OUT_SLIDE.stat().st_size // 1024} KB)")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    main()

