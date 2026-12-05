# 🎬 Guía de Grabación Automatizada en VS Code Web + MCP (`1080p`)

Guía operativa de los scripts de grabación en [`scripts/`](../scripts/) para capturar demostraciones limpias y reproducibles en `1920×1080` (`.mp4` H.264) sobre **VS Code Web (`code serve-web`) + Playwright + FFmpeg**.

---

## 🛠️ Requisitos del Stack Local

1. **Servicios IA locales activos** (para clips con chat o MCP real):
   ```bash
   /home/jose/workspace/sandbox/golang/mpc/start_services.sh
   /home/jose/workspace/sandbox/golang/mpc/status_services.sh
   ```
   - `OVMS` (`qwen-coder-14b`): `http://127.0.0.1:8000/v3`
   - `Clef-Server` (`clef-flash-9b`): `http://127.0.0.1:8080/v1/systemone`
2. **Herramientas Go instaladas y accesibles desde el `PATH` del login shell (`~/.local/bin/`):**
   - **Importante (Continue.dev v2.0):** Continue sobrescribe el `env.PATH` definido en `config.yaml` con el `PATH` de tu *login shell* (`bash -lc`), donde por defecto **no** suele estar `~/go/bin`. Si `gopls` no está en ese `PATH`, `go-clef-agent` fallará al arrancar dentro de Continue antes de registrar sus herramientas MCP.
   - Instala las herramientas con `go install` (caen en `~/go/bin`) y enlázalas a `~/.local/bin/` (que sí está en el login shell):
     ```bash
     for bin in gopls ruleguard golangci-lint gremlins dlv; do
       [ -x "$HOME/go/bin/$bin" ] && ln -sf "$HOME/go/bin/$bin" "$HOME/.local/bin/$bin"
     done
     [ -x /usr/local/go/bin/go ] && ln -sf /usr/local/go/bin/go "$HOME/.local/bin/go"
     bash -lc 'which go gopls ruleguard golangci-lint gremlins'
     ```
3. **Extensiones en `code serve-web`** (`~/.vscode-server/extensions/`):
   - `continue.continue` (`v2.0.0`) — instalada vía `code-server --install-extension continue.continue`.
   - `rooveterinaryinc.roo-cline` (`v3.54.0`) — enlazada desde `~/.vscode/extensions/` + registrada en `~/.vscode-server/extensions/extensions.json`.

---

## 🎯 Modos de Grabación (`scripts/record_vscode_clip.py`)

Todos los clips se guardan por defecto en `youtube/05-post/clips/` (si pasas una ruta relativa en `--output`). El script confía automáticamente en el workspace (*Restricted Mode* → `Manage` → `Ctrl+Enter` → `Esc`) y cierra la barra lateral de Copilot para una toma limpia 1080p.

| `--action` | Qué graba | Cuándo usarlo |
|---|---|---|
| `continue_chat` | **Chat de Continue.dev + `ovms-tool-proxy` (`:8001`) + MCP `go-clef-agent` en vivo** junto al código fuente (`duck.go`, etc.). | **Recomendado oficial para planos de chat + MCP con Qwen 2.5 Coder 100% local (0 MB VRAM extra).** |
| `roo_chat` | **Chat de Roo Code + `ovms-tool-proxy` (`:8001`) + MCP `go-clef-agent` en vivo**. | Alternativa si quieres mostrar modos *Architect* / *Code* con Todo Lists. |
| `mcp_live` | Editor con código + terminal integrado ejecutando llamadas reales JSON-RPC al MCP (`mcp_call.py`), `ruleguard`, `go test -race` y `gremlins`. | **100% determinista** para demostrar el Embudo, diagnósticos AST y `gremlins 100%` en 1 minuto exacto. |
| `tools_demo` | **Demos 1080p de las 11 herramientas Go** en `equilibristofgo/sandbox/15_golang_tools/` (`--tool 01`..`11` o `--tool all`), abriendo el código + ejecutando rojo → verde en terminal. | **Escena 4 del vídeo** (clips cortos de 20–30 s por herramienta para insertar en el montaje). |
| `funnel` | Editor + terminal integrado pasando `ruleguard`, `go test -race` y `gremlins unleash` sobre cualquier sandbox. | Planos cortos de verificación técnica en cualquier patrón (`01_strategy` → `12_composite`, `08_pet_clinic`, `09_online_store`). |
| `discover` / `inspect` / `relative` / `all` | Lanza las *VS Code Tasks* de búsqueda en 3 niveles (`go_discover_package`, `go_inspect_package`, `go_search_relative_code`). | Bloque 2 del vídeo (Búsqueda en 3 Niveles). |

---

## 📋 Recetas Listas para Copiar y Pegar

### 1. Clip de Chat Real con Roo Code invocando el MCP `go-clef-agent`
*(Requiere haber hecho una sola vez el clic de `Get Started` en Roo Code sobre `http://localhost:8088` con `OpenAI Compatible` → `http://127.0.0.1:8000/v3` → `qwen-coder-14b`.)*
```bash
python3 /home/jose/workspace/equilibristofgo/youtube/scripts/record_vscode_clip.py \
  --action roo_chat \
  --workspace /home/jose/workspace/sandbox/golang/mpc/sandboxes/07_design_patterns/01_strategy \
  --open-file duck.go \
  --goal "Usa la herramienta MCP implement_go_feature para añadir NewJetDuck(name string) *Duck en duck.go usando FlyRocketPowered y QuackSound" \
  --output clip_roo_mcp_live_1080p.mp4
```

### 2. Clip del Embudo + MCP en Terminal Integrado (100% determinista)
```bash
python3 /home/jose/workspace/equilibristofgo/youtube/scripts/record_vscode_clip.py \
  --action mcp_live \
  --open-file 01_strategy/duck.go \
  --sandbox sandboxes/07_design_patterns/01_strategy \
  --output clip_mcp_embudo_live_1080p.mp4
```

### 3. Clip de Chat con Continue.dev (visible en ventana con `--no-headless`)
```bash
python3 /home/jose/workspace/equilibristofgo/youtube/scripts/record_vscode_clip.py \
  --action continue_chat \
  --workspace /home/jose/workspace/sandbox/golang/mpc/sandboxes/07_design_patterns/01_strategy \
  --open-file duck.go \
  --goal "Usa la herramienta MCP implement_go_feature con goal: Add NewJetDuck(name string) *Duck in duck.go" \
  --output clip_continue_mcp_live_1080p.mp4 \
  --no-headless
```

### 4. Clips 1080p de las 11 Herramientas Go (`15_golang_tools/`)
```bash
# Grabar una herramienta concreta (01..11, p. ej. 09 = ruleguard, 10 = gremlins)
python3 /home/jose/workspace/equilibristofgo/youtube/scripts/record_vscode_clip.py \
  --action tools_demo --tool 09

# Grabar los 11 clips 1080p en lote automáticamente (clip_tool_01..11_1080p.mp4)
python3 /home/jose/workspace/equilibristofgo/youtube/scripts/record_vscode_clip.py \
  --action tools_demo --tool all
```

### 5. Modo Manual (para grabar con OBS controlando el ritmo)
```bash
/home/jose/workspace/equilibristofgo/youtube/scripts/start_vscode_web.sh \
  /home/jose/workspace/sandbox/golang/mpc/sandboxes/07_design_patterns/01_strategy
```
Abre `http://localhost:8088` en tu navegador.

---

## ⚠️ Notas Técnicas Aprendidas (Evitar Perder Tiempo)

- **OVMS + `ovms-tool-proxy` (0 MB VRAM extra):** `qwen-2.5-coder` en OVMS (`:8000`) envuelve los JSON de herramientas en bloques ```` ```json ... ``` ```` con `tool_calls: []`. Para que **Continue v2.0** y **Roo Code v3.54** disparen herramientas nativas usando **100% Qwen 2.5 Coder sin levantar otro modelo**, hemos creado [`bin/ovms-tool-proxy`](/home/jose/workspace/sandbox/golang/mpc/cmd/ovms-tool-proxy/main.go) en puerto `:8001` (con `-trace-file` opcional para depurar cada llamada):
  ```bash
  /home/jose/workspace/sandbox/golang/mpc/bin/ovms-tool-proxy \
    -listen 127.0.0.1:8001 \
    -upstream http://127.0.0.1:8000 \
    -trace-file /tmp/ovms_tool_proxy_trace.jsonl
  ```
  Apunta Continue (y Roo Code) a `http://127.0.0.1:8001/v3` y asegúrate de declarar `capabilities: [tool_use]` (no `tools`) en `config.yaml`.
- **Depuración de trazas en vivo:**
  - HTTP / tools promocionadas: `/tmp/ovms_tool_proxy_trace.jsonl`
  - JSON-RPC MCP crudo: añade `MCP_WIRE_LOG: "/tmp/go_clef_mcp_wire.log"` en el `env` de `go-clef-agent` en `config.yaml`.
  - Historial completo de Continue: `~/.continue/sessions/*.json`.
- **`ripgrep` en `code serve-web`:** VS Code renombró `@vscode/ripgrep` a `@vscode/ripgrep-universal`, lo que bloqueaba a Roo Code (`Could not find ripgrep binary`). Solucionado enlazando `rg` en `node_modules/@vscode/ripgrep/bin/rg` y `~/.local/bin/rg`.
- **Herramientas Go en `~/.local/bin/` (clave para Continue):** Además de mantener `"PATH": "/home/jose/go/bin:/usr/local/bin:/usr/bin:/bin"` en `.roo/mcp.json` y `config.yaml`, enlaza `go`, `gopls`, `ruleguard`, `golangci-lint`, `gremlins` y `dlv` en `~/.local/bin/` para que Continue (que sobrescribe `env.PATH` con el del login shell) siempre las encuentre.
- **Verificación rápida de cualquier clip grabado:** extraer el último fotograma útil con:
  ```bash
  ffmpeg -y -sseof -3 -i /home/jose/workspace/equilibristofgo/youtube/05-post/clips/<clip>.mp4 -vframes 1 /tmp/preview.png
  ```

