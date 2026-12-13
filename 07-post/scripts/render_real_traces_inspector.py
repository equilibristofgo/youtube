#!/usr/bin/env python3
"""
render_real_traces_inspector.py

Genera un inspector HTML interactivo y un clip 1080p con los mensajes 100% REALES
capturados por ovms-tool-proxy (:8001 -> qwen3.5:9b) y MCP_WIRE_LOG (gojig -serve-mcp).
Cero datos inventados: cada bloque se parsea directamente desde los archivos .jsonl y .log.
"""

import html
import json
import shutil
import subprocess
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

TRACES_DIR = Path("/home/jose/workspace/equilibristofgo/youtube/07-post/traces")
OUT_HTML = TRACES_DIR / "proxy_mcp_inspector.html"
OUT_MP4 = Path("/home/jose/workspace/equilibristofgo/youtube/07-post/clips/clip_10_sagas_real_proxy_traces_1080p.mp4")


def pretty_json(obj, max_chars=1800) -> str:
    s = json.dumps(obj, indent=2, ensure_ascii=False)
    if len(s) > max_chars:
        s = s[:max_chars] + "\n  ... [truncado para legibilidad; completo en .jsonl]"
    return s


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.strip():
            out.append(json.loads(line))
    return out


def load_mcp_wire(path: Path) -> list[tuple[str, dict]]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if line.startswith("<<< "):
            try:
                out.append(("CLIENT → MCP", json.loads(line[4:])))
            except Exception:
                pass
        elif line.startswith(">>> "):
            try:
                out.append(("MCP → CLIENT", json.loads(line[4:])))
            except Exception:
                pass
    return out


def last_user_or_tool_msg(msgs) -> tuple[str, str]:
    if not isinstance(msgs, list):
        return ("", "")
    for m in reversed(msgs):
        if not isinstance(m, dict):
            continue
        role = m.get("role", "")
        if role in ("user", "tool"):
            c = m.get("content", "")
            if isinstance(c, list):
                c = " ".join(x.get("text", "") for x in c if isinstance(x, dict))
            return (role, str(c))
    return ("", "")


def render_proxy_card(idx: int, label: str, d: dict, accent: str) -> str:
    ts = d.get("ts", "")
    lat = d.get("latency_ms", 0)
    model = d.get("model", "qwen3.5:9b")
    tools_n = d.get("tools_count", 0)
    native_n = d.get("native_tool_calls", 0)
    usage = d.get("usage") or {}
    pt = usage.get("prompt_tokens", 0)
    ct = usage.get("completion_tokens", 0)
    cached = (usage.get("prompt_tokens_details") or {}).get("cached_tokens", 0)
    role, req_text = last_user_or_tool_msg(d.get("request_messages"))
    if len(req_text) > 520:
        req_text = req_text[:520] + " ..."

    resp_content = (d.get("response_content") or "").strip()
    if len(resp_content) > 800:
        resp_content = resp_content[:800] + "\n... [ver .jsonl completo]"

    tc_html = ""
    tcs = d.get("response_tool_calls") or []
    if tcs:
        formatted_tcs = []
        for tc in tcs:
            fn = (tc.get("function") or {}) if isinstance(tc, dict) else {}
            raw_args = fn.get("arguments", "")
            try:
                parsed_args = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
            except Exception:
                parsed_args = raw_args
            # Truncate huge file content inside arguments for crisp readability
            if isinstance(parsed_args, dict) and "changes" in parsed_args and len(str(parsed_args["changes"])) > 650:
                parsed_args = dict(parsed_args)
                parsed_args["changes"] = str(parsed_args["changes"])[:650] + "\n... [resto del archivo Go real]"
            formatted_tcs.append({
                "id": tc.get("id", ""),
                "name": fn.get("name", ""),
                "arguments": parsed_args,
            })
        tc_html = f"""
        <div class="block tool">
          <div class="blk-title">NATIVE tool_calls ({native_n}) → Qwen 3.5 9B</div>
          <pre>{html.escape(pretty_json(formatted_tcs, 1400))}</pre>
        </div>"""

    resp_html = ""
    if resp_content:
        resp_html = f"""
        <div class="block resp">
          <div class="blk-title">ASSISTANT response_content</div>
          <pre>{html.escape(resp_content)}</pre>
        </div>"""

    return f"""
    <section class="card" style="border-left: 5px solid {accent};">
      <div class="card-head">
        <div>
          <span class="badge" style="background:{accent};">HTTP #{idx} · {html.escape(label)}</span>
          <span class="meta">POST /v1/chat/completions · <b>{html.escape(model)}</b> · {html.escape(ts)}</span>
        </div>
        <div class="pills">
          <span class="pill">⏱ {lat/1000:.2f}s</span>
          <span class="pill">🛠 {tools_n} tools</span>
          <span class="pill">📥 {pt} tok (cached {cached})</span>
          <span class="pill">📤 {ct} tok</span>
        </div>
      </div>
      <div class="grid2">
        <div class="block req">
          <div class="blk-title">REQUEST (último mensaje: {html.escape(role or 'system')})</div>
          <pre>{html.escape(req_text or '(mensajes de contexto)')}</pre>
        </div>
        <div>
          {resp_html}
          {tc_html}
        </div>
      </div>
    </section>"""


def render_mcp_card(direction: str, payload: dict, source_label: str) -> str:
    method = payload.get("method")
    is_req = direction.startswith("CLIENT")
    accent = "#38bdf8" if is_req else "#22c55e"
    title = f"{direction} · {method or 'JSON-RPC result'} (id={payload.get('id', '-')})"

    # Compact tools/list so the card shows real tool names cleanly instead of 9KB schema dump
    display_obj = payload
    if isinstance(payload.get("result"), dict) and "tools" in payload["result"]:
        tools = payload["result"]["tools"]
        display_obj = {
            "jsonrpc": payload.get("jsonrpc"),
            "id": payload.get("id"),
            "result": {
                "tools_count": len(tools),
                "tool_names": [t.get("name") for t in tools],
            },
        }
    elif isinstance(payload.get("result"), dict) and "content" in payload["result"]:
        # Pretty-format inner text block from MCP tool response
        contents = payload["result"].get("content", [])
        if contents and isinstance(contents[0], dict) and "text" in contents[0]:
            txt = contents[0]["text"]
            if "Tool error:" in txt:
                accent = "#ef4444"
            display_obj = {
                "jsonrpc": payload.get("jsonrpc"),
                "id": payload.get("id"),
                "isError": payload["result"].get("isError", False),
                "content_text": txt,
            }

    return f"""
    <section class="card mcp" style="border-left: 5px solid {accent};">
      <div class="card-head">
        <div>
          <span class="badge" style="background:{accent};color:#0b1120;">{html.escape(title)}</span>
          <span class="meta">MCP_WIRE_LOG · {html.escape(source_label)}</span>
        </div>
        <div class="pills"><span class="pill">JSON-RPC 2.0 · stdio</span></div>
      </div>
      <div class="block">
        <pre>{html.escape(pretty_json(display_obj, 1800))}</pre>
      </div>
    </section>"""


def build_html() -> str:
    sections = [
        (
            "1. Pasada 1 — Sin guardarraíles: Qwen mete *sql.DB, \"your-repo/db\" y columnas inventadas en handler/",
            "Pass 1 (Sin MCP)",
            "#f59e0b",
            "sagas_pass1_proxy_trace.jsonl",
            None,
        ),
        (
            "2. Paso 2 — Pregunta humana 1: Qwen lee contratos y crea domain/saga.go puro + go_audit_contracts",
            "Paso 2 (Dominio)",
            "#38bdf8",
            "sagas_step2_proxy_trace.jsonl",
            "sagas_step2_mcp_wire.log",
        ),
        (
            "3. Paso 4c — Bucle cerrado real: Qwen llama 4 veces a go_verify_and_autofix hasta Clean: true",
            "Paso 4c (Autofix)",
            "#a855f7",
            "sagas_step4c_proxy_trace.jsonl",
            "sagas_step4c_mcp_wire.log",
        ),
        (
            "4. Paso 5c — go vet caza string(int64) en vivo y el humano corrige bugs lógicos de la saga",
            "Paso 5c (go vet)",
            "#fb7185",
            "sagas_step5c_proxy_trace.jsonl",
            "sagas_step5c_mcp_wire.log",
        ),
        (
            "5. Paso 6a — Orquestador real con puertos SagaStore + EventBus (Clean: true + Audit PASS)",
            "Paso 6a (Orquestador)",
            "#22d3ee",
            "sagas_step6a_proxy_trace.jsonl",
            "sagas_step6a_mcp_wire.log",
        ),
        (
            "6. Paso 6c — Deadlock de sync.Mutex resuelto por Qwen → go test -race PASS + go_audit_contracts PASS",
            "Paso 6c (Tests -race PASS)",
            "#22c55e",
            "sagas_step6c_proxy_trace.jsonl",
            "sagas_step6c_mcp_wire.log",
        ),
        (
            "7. Paso 7 (v2 A/B Proof) — -mcp-phase build (4.139 vs 5.762 tok) + anti_stubs.go + SNIPPET ±5L → STATUS: PASS en 45s (0 read_file)",
            "Paso 7 (v2 A/B Proof)",
            "#10b981",
            "sagas_step7_v2_proxy_trace.jsonl",
            "sagas_step7_v2_mcp_wire.log",
        ),
    ]

    cards = []
    for title, label, accent, proxy_file, wire_file in sections:
        cards.append(f'<h2 class="sec-title">{html.escape(title)}</h2>')
        if wire_file:
            for direction, payload in load_mcp_wire(TRACES_DIR / wire_file):
                if payload.get("method") in ("initialize", "notifications/initialized", "tools/list"):
                    continue
                if isinstance(payload.get("result"), dict) and "tools" in payload["result"]:
                    continue
                cards.append(render_mcp_card(direction, payload, wire_file))
        entries = load_jsonl(TRACES_DIR / proxy_file)
        shown = 0
        for i, d in enumerate(entries, 1):
            if d.get("tools_count", 0) == 0 and (d.get("usage") or {}).get("completion_tokens", 0) < 15:
                continue
            # Keep the most informative calls per step (first, MCP tool calls, and final summary)
            tcs = [tc.get("function", {}).get("name", "") for tc in (d.get("response_tool_calls") or []) if isinstance(tc, dict)]
            is_interesting = (shown == 0) or any(n.startswith("gojig_") or n in ("create_new_file", "single_find_and_replace", "edit_existing_file") for n in tcs) or (i == len(entries))
            if not is_interesting:
                continue
            cards.append(render_proxy_card(i, label, d, accent))
            shown += 1
            if shown >= 4 and i < len(entries):
                continue

    body = "\n".join(cards)
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8" />
<title>ovms-tool-proxy + MCP Wire Inspector — 100% Real (qwen3.5:9b)</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 28px 36px 60px;
    background: #0b1120; color: #e2e8f0;
    font-family: 'Inter', system-ui, -apple-system, sans-serif;
  }}
  header {{
    display: flex; justify-content: space-between; align-items: center;
    border-bottom: 1px solid #1e293b; padding-bottom: 16px; margin-bottom: 24px;
  }}
  h1 {{ margin: 0; font-size: 26px; color: #f8fafc; }}
  .sub {{ color: #94a3b8; font-size: 14px; margin-top: 4px; }}
  .live-pill {{
    background: rgba(34,197,94,0.16); color: #4ade80; border: 1px solid #22c55e;
    padding: 8px 14px; border-radius: 999px; font-weight: 700; font-size: 13px;
  }}
  .sec-title {{
    margin: 28px 0 14px; font-size: 18px; color: #38bdf8;
    border-bottom: 1px dashed #334155; padding-bottom: 6px;
  }}
  .card {{
    background: #111827; border: 1px solid #1f2937; border-radius: 10px;
    padding: 14px 16px; margin-bottom: 16px; box-shadow: 0 8px 24px rgba(0,0,0,0.35);
  }}
  .card-head {{
    display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;
    gap: 10px; margin-bottom: 10px;
  }}
  .badge {{
    display: inline-block; padding: 4px 10px; border-radius: 6px;
    font-size: 12px; font-weight: 800; color: #0b1120; margin-right: 10px;
  }}
  .meta {{ color: #94a3b8; font-size: 13px; }}
  .pills {{ display: flex; gap: 8px; flex-wrap: wrap; }}
  .pill {{
    background: #1e293b; color: #cbd5e1; border: 1px solid #334155;
    padding: 3px 9px; border-radius: 6px; font-size: 12px; font-family: monospace;
  }}
  .grid2 {{ display: grid; grid-template-columns: 1fr 1.25fr; gap: 12px; }}
  .block {{
    background: #090e1a; border: 1px solid #1e293b; border-radius: 8px;
    padding: 10px 12px; margin-bottom: 8px;
  }}
  .block.tool {{ border-color: #38bdf8; }}
  .block.resp {{ border-color: #22c55e; }}
  .blk-title {{
    font-size: 11px; font-weight: 700; text-transform: uppercase;
    letter-spacing: 0.06em; color: #94a3b8; margin-bottom: 6px;
  }}
  pre {{
    margin: 0; white-space: pre-wrap; word-break: break-word;
    font-family: 'JetBrains Mono', 'Fira Code', monospace;
    font-size: 13px; line-height: 1.45; color: #e2e8f0;
  }}
</style>
</head>
<body>
  <header>
    <div>
      <h1>📡 ovms-tool-proxy (:8001) + gojig MCP Wire Inspector</h1>
      <div class="sub">Tráfico 100% REAL · Intel Arc B580 Vulkan (qwen3.5:9b) · Continue.dev + gojig -serve-mcp · /tmp/demo_10_sagas</div>
    </div>
    <div class="live-pill">● 100% CAPTURED LIVE · ZERO MOCKS</div>
  </header>
  {body}
</body>
</html>"""


def record_scroll_clip(html_path: Path, out_mp4: Path):
    temp_dir = Path("/tmp/proxy_inspector_vid")
    shutil.rmtree(temp_dir, ignore_errors=True)
    temp_dir.mkdir(parents=True, exist_ok=True)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    exe_path = None
    for cand in [
        "/home/jose/.cache/ms-playwright/chromium-1223/chrome-linux64/chrome",
        "/usr/bin/chromium",
    ]:
        if Path(cand).exists():
            exe_path = cand
            break

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=exe_path, headless=True, args=["--no-sandbox"])
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            record_video_dir=str(temp_dir),
            record_video_size={"width": 1920, "height": 1080},
        )
        page = context.new_page()
        page.goto(html_path.as_uri(), wait_until="load")
        time.sleep(2.0)
        page.screenshot(path=str(out_mp4.with_suffix(".png")))

        total_h = page.evaluate("document.body.scrollHeight")
        max_scroll = max(0, total_h - 1080)
        steps = 45
        for i in range(1, steps + 1):
            y = int(max_scroll * (i / steps))
            page.evaluate(f"window.scrollTo({{top: {y}, behavior: 'smooth'}})")
            time.sleep(0.55)
        time.sleep(2.0)
        context.close()
        browser.close()

    raw = list(temp_dir.glob("*.webm"))[0]
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(raw), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", str(out_mp4)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )
    shutil.rmtree(temp_dir, ignore_errors=True)
    print(f"🎉 Clip de trazas reales guardado en: {out_mp4} ({out_mp4.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    OUT_HTML.write_text(build_html(), encoding="utf-8")
    print(f"✅ HTML generado: {OUT_HTML} ({OUT_HTML.stat().st_size // 1024} KB)")
    record_scroll_clip(OUT_HTML, OUT_MP4)
