#!/usr/bin/env python3
"""
record_vscode_clip.py

Grabador automatizado "cero-manos" de clips 1080p en VS Code Web + Playwright
para la fábrica de vídeo de Equilibristas de Golang (/youtube/05-post/clips/).

Soporta:
  - discover / inspect / relative / all (Tasks de VS Code Web)
  - funnel (simula a Jose escribiendo y ejecutando el Embudo: ruleguard + MCP + gremlins en terminal integrado)
  - continue_chat (abre el panel de Continue en VS Code Web y escribe un prompt como Jose)
"""

import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

DEFAULT_WORKSPACE = Path("/home/jose/workspace/sandbox/golang/mpc")
DEFAULT_CLIPS_DIR = Path("/home/jose/workspace/equilibristofgo/youtube/05-post/clips")
PORT = 8088
BASE_URL = f"http://127.0.0.1:{PORT}"


def wait_for_server(url: str, timeout: int = 15) -> bool:
    import urllib.request
    start = time.time()
    while time.time() - start < timeout:
        try:
            with urllib.request.urlopen(url, timeout=1) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.5)
    return False


def type_slow(page, text: str, delay_ms: int = 45):
    for ch in text:
        page.keyboard.type(ch)
        time.sleep(delay_ms / 1000.0)


def run_command_palette(page, command_text: str):
    page.keyboard.press("Control+Shift+P")
    time.sleep(0.5)
    type_slow(page, command_text, delay_ms=30)
    time.sleep(0.5)
    page.keyboard.press("Enter")
    time.sleep(0.8)


def open_file_quick(page, filename: str):
    page.keyboard.press("Control+p")
    time.sleep(0.6)
    type_slow(page, filename, delay_ms=35)
    time.sleep(0.8)
    page.keyboard.press("Enter")
    time.sleep(1.5)


def run_terminal_cmd(page, cmd: str, wait_sec: float = 4.0):
    type_slow(page, cmd, delay_ms=35)
    time.sleep(0.3)
    page.keyboard.press("Enter")
    time.sleep(wait_sec)


def record_clip(
    action: str,
    workspace_dir: Path,
    open_file: str,
    query: str,
    pkg: str,
    goal: str,
    target_type: str,
    sandbox_rel: str,
    output_path: str,
    headless: bool = True,
):
    server_proc = None
    if not wait_for_server(BASE_URL, timeout=1):
        print(f"🚀 Iniciando servidor VS Code Web en puerto {PORT}...")
        server_cmd = [
            "code", "serve-web",
            "--port", str(PORT),
            "--host", "127.0.0.1",
            "--without-connection-token",
            "--accept-server-license-terms",
            "--default-folder", str(workspace_dir),
        ]
        server_proc = subprocess.Popen(server_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not wait_for_server(BASE_URL, timeout=20):
            if server_proc:
                server_proc.terminate()
            sys.exit(f"❌ Error: El servidor VS Code Web no respondió en {BASE_URL}")

    temp_video_dir = Path("/tmp/vscode_clips_raw")
    shutil.rmtree(temp_video_dir, ignore_errors=True)
    temp_video_dir.mkdir(parents=True, exist_ok=True)

    print(f"🎬 Iniciando grabación 1080p para acción: '{action}' (workspace: {workspace_dir})...")

    profile_dir = Path("/home/jose/.cache/vscode-web-playwright-profile")
    profile_dir.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=str(profile_dir),
            headless=headless,
            viewport={"width": 1920, "height": 1080},
            record_video_dir=str(temp_video_dir),
            record_video_size={"width": 1920, "height": 1080},
            args=[
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--window-size=1920,1080",
                "--start-maximized",
            ],
        )
        page = context.pages[0] if context.pages else context.new_page()

        target_url = f"{BASE_URL}?folder={workspace_dir}"
        page.goto(target_url, wait_until="networkidle", timeout=30000)
        time.sleep(3.5)

        # Confiar en el workspace si sale el banner de Restricted Mode (necesario para Continue/MCP)
        try:
            manage = page.locator("text=Manage").first
            if manage.is_visible(timeout=2000):
                manage.click()
                time.sleep(1.2)
                page.keyboard.press("Control+Enter")
                time.sleep(2.5)
                page.keyboard.press("Escape")
                time.sleep(2.0)
        except Exception:
            pass

        # Cerrar barra lateral secundaria (Copilot Chat) para una toma limpia 1080p
        run_command_palette(page, "View: Close Secondary Side Bar")
        time.sleep(0.6)

        if open_file:
            open_file_quick(page, open_file)

        if action in ("discover", "all"):
            run_command_palette(page, "Tasks: Run Task")
            type_slow(page, "Go: Descubrir Librer", delay_ms=30)
            time.sleep(0.5)
            page.keyboard.press("Enter")
            time.sleep(0.8)
            type_slow(page, query or "rate limiter", delay_ms=45)
            time.sleep(0.6)
            page.keyboard.press("Enter")
            time.sleep(5)

        if action in ("inspect", "all"):
            run_command_palette(page, "Tasks: Run Task")
            type_slow(page, "Go: Inspeccionar Paquete", delay_ms=30)
            time.sleep(0.5)
            page.keyboard.press("Enter")
            time.sleep(0.8)
            type_slow(page, pkg or "go.uber.org/ratelimit", delay_ms=40)
            time.sleep(0.5)
            page.keyboard.press("Enter")
            time.sleep(0.8)
            type_slow(page, goal or "take token rate limit", delay_ms=40)
            time.sleep(0.5)
            page.keyboard.press("Enter")
            time.sleep(6)

        if action in ("relative", "all"):
            run_command_palette(page, "Tasks: Run Task")
            type_slow(page, "Go: Búsqueda Relativa", delay_ms=30)
            time.sleep(0.5)
            page.keyboard.press("Enter")
            time.sleep(0.8)
            type_slow(page, query or "handle request rate limit", delay_ms=40)
            time.sleep(0.5)
            page.keyboard.press("Enter")
            time.sleep(0.8)
            type_slow(page, target_type or "APIGateway", delay_ms=40)
            time.sleep(0.5)
            page.keyboard.press("Enter")
            time.sleep(5)

        if action == "funnel":
            # Simula a Jose navegando el código y pasando el Embudo en el terminal integrado
            sb = sandbox_rel or "sandboxes/07_design_patterns/01_strategy"
            run_command_palette(page, "Terminal: Create New Terminal")
            time.sleep(1.5)
            run_terminal_cmd(page, f'export PATH="$PATH:$(go env GOPATH)/bin" && cd {sb}', wait_sec=1.5)
            run_terminal_cmd(page, "ruleguard -rules .clef/*.go ./... && echo '✅ RULEGUARD PASS'", wait_sec=3.5)
            run_terminal_cmd(page, "go test -race -v ./...", wait_sec=4.0)
            run_terminal_cmd(page, "gremlins unleash ./...", wait_sec=5.0)

        if action == "mcp_live":
            # Muestra el archivo en el editor y ejecuta llamadas REALES al MCP (go-clef-agent -serve-mcp) + Embudo en el terminal integrado
            sb = sandbox_rel or "sandboxes/07_design_patterns/01_strategy"
            run_command_palette(page, "Terminal: Create New Terminal")
            time.sleep(2.0)
            run_terminal_cmd(page, f'export PATH="$PATH:$(go env GOPATH)/bin" && cd {sb}', wait_sec=1.5)
            run_terminal_cmd(
                page,
                "python3 ../mcp_call.py --workspace . --tool go_add_style_rule --step demo_video --args '{\"linter\":\"errorlint\"}'",
                wait_sec=4.0,
            )
            run_terminal_cmd(page, "ruleguard -rules .clef/*.go ./... && echo '✅ RULEGUARD: 0 VIOLACIONES'", wait_sec=3.0)
            run_terminal_cmd(page, "go test -race -v ./...", wait_sec=4.0)
            run_terminal_cmd(page, "gremlins unleash ./...", wait_sec=5.0)

        if action == "roo_chat":
            # Abre el panel de Roo Code (ya conectado a go-clef-agent MCP vía .roo/mcp.json) y escribe el prompt como Jose
            page.locator('[aria-label="Roo Code"]').first.click()
            time.sleep(3.5)
            # Clic directo en el cuadro "Type your task here..." de Roo Code
            page.mouse.click(160, 960)
            time.sleep(0.6)
            prompt = goal or "Usa la herramienta MCP implement_go_feature de go-clef-agent para añadir NewJetDuck(name string) *Duck en duck.go usando FlyRocketPowered y QuackSound"
            type_slow(page, prompt, delay_ms=40)
            time.sleep(0.8)
            page.keyboard.press("Enter")
            time.sleep(95.0)

        if action == "continue_chat":
            # Limpia notificaciones y cierra la barra secundaria derecha (Copilot) para una toma limpia
            run_command_palette(page, "Notifications: Clear All Notifications")
            time.sleep(0.5)
            run_command_palette(page, "View: Close Secondary Side Bar")
            time.sleep(0.5)
            # Abre el panel de Continue en la barra lateral izquierda y arranca una sesión limpia
            run_command_palette(page, "Continue: New Session")
            time.sleep(3.5)
            run_command_palette(page, "Continue: Focus on Continue View")
            time.sleep(2.0)

            # Ensancha la barra lateral izquierda de Continue (~740px en 1920x1080) para leer bien el chat y los diffs
            try:
                sidebar = page.locator(".part.sidebar").first
                box = sidebar.bounding_box()
                if box and box["width"] < 680:
                    sash_x = box["x"] + box["width"]
                    sash_y = box["y"] + box["height"] / 2
                    page.mouse.move(sash_x, sash_y)
                    page.mouse.down()
                    page.mouse.move(740, sash_y, steps=12)
                    page.mouse.up()
                    time.sleep(0.8)
            except Exception:
                pass

            # Clic directo en el input de Continue para garantizar el foco tras mover el divisor
            page.mouse.click(260, 120)
            time.sleep(0.8)
            prompt = goal or "Usa la herramienta MCP implement_go_feature con goal: Add NewJetDuck(name string) *Duck in duck.go (keep package simuduck) using FlyRocketPowered and QuackSound"
            type_slow(page, prompt, delay_ms=40)
            time.sleep(0.8)
            page.keyboard.press("Enter")

            # Bucle de auto-aprobación (Ctrl+Enter) cuando Continue pide confirmar la llamada a herramienta MCP/Agent
            for _ in range(14):
                time.sleep(5.0)
                page.keyboard.press("Control+Enter")
            time.sleep(6.0)

        time.sleep(2)
        context.close()

    if server_proc:
        server_proc.terminate()

    recorded_files = list(temp_video_dir.glob("*.webm"))
    if not recorded_files:
        sys.exit("❌ Error: No se generó ningún archivo de vídeo.")

    raw_video = recorded_files[0]
    out_path = Path(output_path)
    if not out_path.is_absolute():
        out_path = DEFAULT_CLIPS_DIR / out_path
    out_path = out_path.resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if out_path.suffix.lower() == ".mp4":
        print(f"🔄 Convirtiendo a MP4 con ffmpeg ({out_path.name})...")
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(raw_video),
                "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-preset", "fast", str(out_path),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
    else:
        shutil.move(str(raw_video), str(out_path))

    shutil.rmtree(temp_video_dir, ignore_errors=True)
    print(f"🎉 ¡Clip grabado con éxito en: {out_path} ({out_path.stat().st_size // 1024} KB)!")


def main():
    parser = argparse.ArgumentParser(description="Grabador automatizado de clips 1080p en VS Code Web (YouTube 05-post)")
    parser.add_argument(
        "--action",
        choices=["discover", "inspect", "relative", "funnel", "mcp_live", "continue_chat", "roo_chat", "all"],
        default="funnel",
        help="Acción específica a grabar en el clip",
    )
    parser.add_argument("--workspace", default=str(DEFAULT_WORKSPACE), help="Directorio del workspace de VS Code Web")
    parser.add_argument("--open-file", default="duck.go", help="Archivo a abrir al inicio con Quick Open")
    parser.add_argument("--sandbox", default="sandboxes/07_design_patterns/01_strategy", help="Ruta relativa del sandbox para --action funnel")
    parser.add_argument("--query", default="", help="Query para búsqueda (discover o relative)")
    parser.add_argument("--pkg", default="", help="Ruta de paquete para inspect")
    parser.add_argument("--goal", default="", help="Prompt/objetivo para inspect o continue_chat")
    parser.add_argument("--target-type", default="", help="Tipo Go para acotar la búsqueda relativa")
    parser.add_argument("--output", default="clip_embudo_1080p.mp4", help="Nombre o ruta de salida (.mp4/.webm; relativo a 05-post/clips/)")
    parser.add_argument("--no-headless", action="store_true", help="Mostrar ventana de Chromium durante la grabación")

    args = parser.parse_args()
    record_clip(
        action=args.action,
        workspace_dir=Path(args.workspace).resolve(),
        open_file=args.open_file,
        query=args.query,
        pkg=args.pkg,
        goal=args.goal,
        target_type=args.target_type,
        sandbox_rel=args.sandbox,
        output_path=args.output,
        headless=not args.no_headless,
    )


if __name__ == "__main__":
    main()

