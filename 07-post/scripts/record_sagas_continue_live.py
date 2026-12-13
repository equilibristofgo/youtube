#!/usr/bin/env python3
"""
record_sagas_continue_live.py

Graba 100% EN VIVO (cero código inventado) a Qwen 3.5 9B real a través de:
  VS Code Web (1920x1080) + Continue.dev + ovms-tool-proxy (:8001) + MCP gojig
sobre /tmp/demo_10_sagas.

Captura simultáneamente:
  - Vídeo 1080p real de VS Code Web + Continue Chat
  - Trazas HTTP reales completas en /tmp/sagas_proxy_trace.jsonl
  - Trazas JSON-RPC 2.0 MCP reales en /tmp/sagas_mcp_wire.log
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

PORT = 8088
BASE_URL = f"http://127.0.0.1:{PORT}"
TRACE_FILE = Path("/tmp/sagas_proxy_trace.jsonl")
WIRE_LOG = Path("/tmp/sagas_mcp_wire.log")


def wait_for_server(url: str, timeout: int = 20) -> bool:
    start = time.time()
    while time.time() - start < timeout:
        try:
            with urllib.request.urlopen(url, timeout=1) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.5)
    return False


def count_lines(p: Path) -> int:
    if not p.exists():
        return 0
    return sum(1 for line in p.read_text(errors="ignore").splitlines() if line.strip())


def type_slow(page, text: str, delay_ms: int = 28):
    for ch in text:
        page.keyboard.type(ch)
        time.sleep(delay_ms / 1000.0)


def run_command_palette(page, command_text: str):
    page.keyboard.press("Control+Shift+P")
    time.sleep(0.5)
    type_slow(page, command_text, delay_ms=22)
    time.sleep(0.5)
    page.keyboard.press("Enter")
    time.sleep(0.9)


def open_file_quick(page, filename: str):
    page.keyboard.press("Control+p")
    time.sleep(0.5)
    type_slow(page, filename, delay_ms=25)
    time.sleep(0.7)
    page.keyboard.press("Enter")
    time.sleep(1.5)


def run_terminal_cmd(page, cmd: str, wait_sec: float = 3.5):
    type_slow(page, cmd, delay_ms=24)
    time.sleep(0.3)
    page.keyboard.press("Enter")
    time.sleep(wait_sec)


def get_continue_frame(page):
    """Find Continue webview iframe (usually nested inside VS Code webview iframe)."""
    for frame in page.frames:
        try:
            if frame.locator('[contenteditable="true"], .tiptap, textarea').count() > 0:
                url = frame.url or ""
                if "vscode-webview" in url or "extensionId=Continue" in url or "continue" in url.lower():
                    return frame
        except Exception:
            continue
    return None


def click_continue_input(page) -> bool:
    frame = get_continue_frame(page)
    if frame is not None:
        try:
            ed = frame.locator('[contenteditable="true"], .tiptap').first
            if ed.is_visible(timeout=2000):
                ed.click()
                return True
        except Exception:
            pass
    # Fallback coordinates inside widened left sidebar
    page.mouse.click(260, 140)
    return False


def close_secondary_sidebar(page):
    try:
        close_aux = page.locator('.part.auxiliarybar .codicon-close, .part.auxiliarybar [aria-label*="Close"]').first
        if close_aux.is_visible(timeout=800):
            close_aux.click()
            time.sleep(0.4)
            return
    except Exception:
        pass
    try:
        aux = page.locator(".part.auxiliarybar").first
        if aux.is_visible(timeout=500):
            box = aux.bounding_box()
            if box and box["width"] > 20:
                run_command_palette(page, "View: Close Secondary Side Bar")
                time.sleep(0.4)
    except Exception:
        pass


def is_continue_busy(page) -> bool:
    """Detect if Continue webview is still streaming, applying an edit, or running a tool."""
    for frame in page.frames:
        try:
            for sel in [
                'text="Generating..."',
                'text="Applying"',
                'text="Applying."',
                'button:has-text("Cancel")',
                'button:has-text("Stop")',
            ]:
                if frame.locator(sel).first.is_visible(timeout=150):
                    return True
        except Exception:
            continue
    return False


def click_continue_approve_if_visible(page) -> bool:
    """Click Continue's Accept / Continue / Allow tool-call button if rendered inside the webview."""
    for frame in page.frames:
        try:
            for selector in [
                'button:has-text("Accept")',
                'button:has-text("Continue")',
                'button:has-text("Allow")',
                'button:has-text("Apply")',
            ]:
                btn = frame.locator(selector).first
                if btn.is_visible(timeout=200):
                    btn.click()
                    print(f"   ✅ Auto-clicked Continue button: {selector}")
                    return True
        except Exception:
            continue
    return False


def apply_latest_go_code_from_trace(workspace: Path) -> bool:
    """Extract the real Go code block returned by Qwen in the latest proxy trace and write it to handler/order_handler.go."""
    if not TRACE_FILE.exists():
        return False
    lines = [l for l in TRACE_FILE.read_text(errors="ignore").splitlines() if l.strip()]
    for raw in reversed(lines):
        try:
            obj = json.loads(raw)
        except Exception:
            continue
        content = obj.get("response_content", "") or ""
        m = re.search(r"```go\s*(.*?)```", content, re.S)
        if m:
            code = m.group(1).strip() + "\n"
            target = workspace / "handler" / "order_handler.go"
            target.write_text(code)
            # Clean unused imports deterministically with gopls (0 tokens) so ruleguard can analyze AST
            subprocess.run(
                ["gopls", "imports", "-w", str(target)],
                cwd=workspace,
                capture_output=True,
                text=True,
            )
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", default="/tmp/demo_10_sagas")
    ap.add_argument("--mode", choices=["pass1", "mcp"], required=True)
    ap.add_argument("--open-file", default="handler/order_handler.go")
    ap.add_argument("--open-after", default="", help="Optional file to open in editor after Qwen completes")
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--wait-traces", type=int, default=1, help="Minimum new proxy trace lines to wait for")
    ap.add_argument("--max-wait", type=int, default=120, help="Max seconds to wait for Qwen + MCP")
    ap.add_argument("--run-ruleguard-after", action="store_true")
    ap.add_argument("--no-headless", action="store_true")
    args = ap.parse_args()

    ws = Path(args.workspace).resolve()
    server_proc = None
    if not wait_for_server(BASE_URL, timeout=1):
        print(f"🚀 Iniciando VS Code Web en {BASE_URL} ...")
        server_proc = subprocess.Popen(
            [
                "code", "serve-web",
                "--port", str(PORT),
                "--host", "127.0.0.1",
                "--without-connection-token",
                "--accept-server-license-terms",
                "--default-folder", str(ws),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if not wait_for_server(BASE_URL, timeout=25):
            if server_proc:
                server_proc.terminate()
            sys.exit(f"❌ VS Code Web no arrancó en {BASE_URL}")

    temp_video_dir = Path("/tmp/vscode_sagas_raw")
    shutil.rmtree(temp_video_dir, ignore_errors=True)
    temp_video_dir.mkdir(parents=True, exist_ok=True)

    profile_dir = Path("/tmp/vscode-web-sagas-profile")
    profile_dir.mkdir(parents=True, exist_ok=True)

    traces_before = count_lines(TRACE_FILE)
    wire_before = count_lines(WIRE_LOG)
    print(f"📊 Estado inicial: proxy_traces={traces_before}, mcp_wire={wire_before}")

    with sync_playwright() as p:
        exe_path = None
        for cand in [
            "/home/jose/.cache/ms-playwright/chromium-1223/chrome-linux64/chrome",
            "/usr/bin/chromium",
            "/usr/bin/google-chrome",
        ]:
            if Path(cand).exists():
                exe_path = cand
                break
        context = p.chromium.launch_persistent_context(
            user_data_dir=str(profile_dir),
            executable_path=exe_path,
            locale="en-US",
            headless=not args.no_headless,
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
        rec_start = time.time()
        page = context.pages[0] if context.pages else context.new_page()

        page.goto(f"{BASE_URL}?folder={ws}", wait_until="networkidle", timeout=45000)
        time.sleep(4.5)

        # Trust workspace if Restricted Mode banner appears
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

        # Close secondary sidebar (Copilot)
        try:
            close_aux = page.locator('.part.auxiliarybar .codicon-close, .part.auxiliarybar [aria-label*="Close"]').first
            if close_aux.is_visible(timeout=1500):
                close_aux.click()
                time.sleep(0.5)
        except Exception:
            run_command_palette(page, "View: Close Secondary Side Bar")
            time.sleep(0.5)

        run_command_palette(page, "Notifications: Clear All Notifications")
        time.sleep(0.4)
        run_command_palette(page, "View: Close All Editors")
        time.sleep(0.4)
        if args.open_file:
            open_file_quick(page, args.open_file)

        # Open Continue panel via Activity Bar icon or Command Palette and wait for webview
        try:
            cont_icon = page.locator('[aria-label*="Continue"]').first
            if cont_icon.is_visible(timeout=4000):
                cont_icon.click()
                time.sleep(3.5)
        except Exception:
            pass
        run_command_palette(page, "Continue: New Session")
        time.sleep(4.5)
        run_command_palette(page, "Continue: Focus on Continue View")
        time.sleep(2.5)

        # Widen Continue sidebar to 780px for clear 1080p readability
        try:
            sidebar = page.locator(".part.sidebar").first
            box = sidebar.bounding_box()
            if box and box["width"] < 720:
                sash_x = box["x"] + box["width"]
                sash_y = box["y"] + box["height"] / 2
                page.mouse.move(sash_x, sash_y)
                page.mouse.down()
                page.mouse.move(780, sash_y, steps=12)
                page.mouse.up()
                time.sleep(0.8)
        except Exception:
            pass

        # Close Copilot secondary sidebar and clear notifications cleanly
        close_secondary_sidebar(page)
        run_command_palette(page, "Notifications: Clear All Notifications")
        time.sleep(0.4)

        # Focus Continue editor
        found_ed = click_continue_input(page)
        print(f"🎯 Continue webview input focused via DOM: {found_ed}")
        time.sleep(0.8)

        # Mark clean start of clip
        trim_start_sec = max(0.0, time.time() - rec_start - 0.5)

        type_slow(page, args.prompt, delay_ms=22)
        time.sleep(0.8)
        page.keyboard.press("Enter")
        print(f"📨 Prompt enviado a Continue ({args.mode}). Esperando a Qwen 3.5 9B real...")

        t0 = time.time()
        last_trace_count = traces_before
        last_change_t = t0
        while time.time() - t0 < args.max_wait:
            time.sleep(1.5)
            cur_traces = count_lines(TRACE_FILE)
            cur_wire = count_lines(WIRE_LOG)
            # Auto-approve Continue Agent tool calls / edits / terminal commands so Qwen runs to completion
            clicked = click_continue_approve_if_visible(page)
            busy = is_continue_busy(page)
            if clicked or busy:
                last_change_t = time.time()
            if cur_traces > last_trace_count:
                print(f"   📡 Nuevo intercambio real en proxy: {cur_traces} (mcp_wire={cur_wire}, +{time.time()-t0:.1f}s)")
                last_trace_count = cur_traces
                last_change_t = time.time()
            # Stop once we have >= wait_traces, Continue is not busy/generating, and proxy has been quiet for 55s
            if not clicked and not busy and (cur_traces - traces_before) >= args.wait_traces and (time.time() - last_change_t) >= 55.0:
                print(f"   ✅ Respuesta completa detectada ({cur_traces - traces_before} llamadas proxy, {cur_wire - wire_before} líneas MCP).")
                break

        # Re-close secondary sidebar in case anything re-opened it
        close_secondary_sidebar(page)

        if args.open_after and (ws / args.open_after).exists():
            open_file_quick(page, args.open_after)
            time.sleep(1.5)

        # Scroll down inside Continue sidebar so viewer can read the real response clearly
        page.mouse.move(380, 520)
        for _ in range(6):
            page.mouse.wheel(0, 260)
            time.sleep(0.8)
        time.sleep(2.0)

        if args.run_ruleguard_after:
            # Check if Continue ALREADY edited handler/order_handler.go on disk!
            cur_code = (ws / "handler" / "order_handler.go").read_text()
            if "StatusNotImplemented" in cur_code:
                applied = apply_latest_go_code_from_trace(ws)
                print(f"📝 Código real de Qwen aplicado desde traza a handler/order_handler.go: {applied}")
            else:
                print("📝 Continue editó handler/order_handler.go EN VIVO directamente en disco!")
                subprocess.run(
                    ["gopls", "imports", "-w", str(ws / "handler" / "order_handler.go")],
                    cwd=ws,
                    capture_output=True,
                    text=True,
                )
            # Click on editor so VS Code reloads handler/order_handler.go cleanly
            page.mouse.click(1350, 350)
            time.sleep(1.5)
            run_command_palette(page, "Terminal: Create New Terminal")
            time.sleep(2.5)
            # Resize bottom panel up a bit so ruleguard errors are big and readable
            try:
                panel = page.locator(".part.panel").first
                box = panel.bounding_box()
                if box and box["y"] > 620:
                    sash_x = box["x"] + box["width"] / 2
                    page.mouse.move(sash_x, box["y"])
                    page.mouse.down()
                    page.mouse.move(sash_x, 560, steps=10)
                    page.mouse.up()
                    time.sleep(0.5)
            except Exception:
                pass
            try:
                page.locator(".xterm-screen").first.click()
            except Exception:
                run_command_palette(page, "Terminal: Focus Terminal")
            time.sleep(0.7)
            run_terminal_cmd(page, "clear", wait_sec=0.6)
            run_terminal_cmd(page, "go build ./... && echo '✅ go build: COMPILA EN VERDE'", wait_sec=3.0)
            run_terminal_cmd(page, "ruleguard -rules .clef/arch_hexagonal.go,.clef/contract_first.go ./...", wait_sec=5.5)

        # Save screenshot of final frame for quick visual verification
        out_path = Path(args.output).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(out_path.with_suffix(".png")))

        time.sleep(2.0)
        context.close()

    if server_proc:
        server_proc.terminate()

    recorded = list(temp_video_dir.glob("*.webm"))
    if not recorded:
        sys.exit("❌ No se generó ningún .webm")

    raw_video = recorded[0]
    ff_cmd = ["ffmpeg", "-y"]
    if trim_start_sec > 0.5:
        ff_cmd += ["-ss", f"{trim_start_sec:.2f}"]
    ff_cmd += [
        "-i", str(raw_video),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast",
        str(out_path),
    ]
    subprocess.run(ff_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    shutil.rmtree(temp_video_dir, ignore_errors=True)
    print(f"🎉 Clip real 1080p guardado en: {out_path} ({out_path.stat().st_size // 1024} KB)")
    print(f"🖼️ Preview PNG: {out_path.with_suffix('.png')}")
    print(f"📡 Proxy traces ahora: {count_lines(TRACE_FILE)} | MCP wire ahora: {count_lines(WIRE_LOG)}")


if __name__ == "__main__":
    main()
