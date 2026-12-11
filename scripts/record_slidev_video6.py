#!/usr/bin/env python3
"""
Compila slides_video6_gojig.md con Slidev y captura las 6 tarjetas 1920x1080 en PNG
para el Episodio 06 (gojig Parte 2: Campo Minado Legacy + Taller de Precisión).
"""
import shutil
import subprocess
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

SLIDEV_DIR = Path("/home/jose/workspace/equilibristofgo/youtube/slidev")
TARJETAS_DIR = Path("/home/jose/workspace/equilibristofgo/youtube/06-post/tarjetas")
DIST_DIR = Path("/tmp/slidev_video6_dist")
PORT = 3099
URL = f"http://127.0.0.1:{PORT}"

SLIDE_FILES = [
    "slide_01_vulkan_vs_ovms_1080p.png",
    "slide_02_busqueda_3_niveles_1080p.png",
    "slide_03_mineria_git_1080p.png",
    "slide_04_shrinking_baseline_1080p.png",
    "slide_05_acto5_summary_hud_1080p.png",
    "slide_06_ab_benchmark_1080p.png",
]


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


def main():
    shutil.rmtree(DIST_DIR, ignore_errors=True)
    subprocess.run(
        [str(SLIDEV_DIR / "node_modules/.bin/slidev"), "build", "slides_video6_gojig.md", "--out", str(DIST_DIR)],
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
        TARJETAS_DIR.mkdir(parents=True, exist_ok=True)

        with sync_playwright() as p:
            exe = "/usr/bin/chromium" if Path("/usr/bin/chromium").exists() else None
            browser = p.chromium.launch(headless=True, executable_path=exe)
            ctx = browser.new_context(viewport={"width": 1920, "height": 1080})
            page = ctx.new_page()
            page.goto(f"{URL}/", wait_until="networkidle", timeout=30000)

            for idx, fname in enumerate(SLIDE_FILES, 1):
                if idx > 1:
                    page.keyboard.press("ArrowRight")
                time.sleep(1.2)
                out_png = TARJETAS_DIR / fname
                page.screenshot(path=str(out_png))
                print(f"📸 [{idx}/{len(SLIDE_FILES)}] {out_png.name} ({out_png.stat().st_size // 1024} KB)")

            ctx.close()
            browser.close()
    finally:
        server.terminate()
        shutil.rmtree(DIST_DIR, ignore_errors=True)

    print("✅ Todas las tarjetas Slidev del Episodio 06 generadas en 1080p.")


if __name__ == "__main__":
    main()
