# Guion y Arco Narrativo — Episodio 06: «Del Sandbox al Mundo Real: Cómo Meter un Harness MCP en 51.000 Líneas de Go *Legacy* (en 12 GB de VRAM)»

**Puente directo desde el Episodio 05:**
> En el Episodio 05 demostramos que un modelo local pequeño en 12 GB de VRAM puede programar Go sin alucinar cuando lo rodeas de un arnés determinista MCP (`gojig`) con 11 herramientas de Go.  
> **La pregunta inevitable de los comentarios:** *«Muy bonito en sandboxes limpios de 3 archivos… pero ¿qué pasa cuando sueltas ese MCP en un repositorio real de producción con 7 años de historia, 224 archivos, 51.000 líneas y cientos de warnings heredados?»*

Este episodio responde **en directo** usando un proyecto open-source real muy conocido en la comunidad Go: **`TwiN/gatus`** (224 archivos `.go`, 1.712 commits, 0 `.golangci.yml`).

---

## Cómo visualizar «cómo se mueve» el MCP por dentro

En el Vídeo 5 usamos el esquema de Rayos X (`IDE → Proxy → MCP → Go`). En el Vídeo 6 lo evolucionamos a un **mapa visual de 4 capas** (Slidev animado + clips 1080p de VS Code Web):

```mermaid
flowchart LR
    IDE["VS Code Web + Continue.dev"] -->|"Directo (0 proxy, XML tool_calls)"| LLM["llama.cpp Vulkan (12 GB)\nQwen3.5-9B Q4_K_M"]
    IDE -->|"JSON-RPC stdio"| MCP["gojig MCP"]
    MCP --> L0["1. Búsqueda 3 Niveles\n(0 tokens · AST + BM25)"]
    MCP --> L1["2. Minería Git + AST\n(0,22s · 1.712 commits)"]
    MCP --> L2["3. Shrinking Baseline\n(555 deuda congelada)"]
    MCP --> L3["4. Lint por Paquete\n(628ms vs 25,6s · 40x)"]
```

Cada vez que el agente da un paso en el vídeo, **se ilumina en el diagrama qué herramienta determinista de Go se ha movido a 0 tokens** antes de tocar el LLM.

---

## Estructura en 5 Actos (~14–16 min)

### Acto 1 — El Gancho y la Simplificación del Stack (0:00 – 2:30)
- **Recap en 20 s del Episodio 5:** teníamos OVMS + `ovms-tool-proxy` porque `Qwen2.5-Coder-7B` devolvía ```` ```json ```` en texto plano.
- **Upgrade de la Parte 2:** pasamos a **`llama.cpp` + Vulkan** (`make up-qwen35-9b`, 1 comando en `docker-compose.yml`) con **`Qwen3.5-9B` (`Q4_K_M`, 5,3 GB)**.
- **Prueba cara a cara real en la misma Intel Arc B580 (12 GB):**
  - Probamos `OpenVINO/Qwen3.5-9B-int4-ov` en **OVMS `2026.5.0`** (incluso acotando `--cache_size 3`) → al incluir los grafos del *Visual Language Model* completo sobre OpenCL, **rompe al arrancar con `CL_OUT_OF_RESOURCES` (exit 139)**.
  - En cambio, el mismo **`Qwen3.5-9B` (`Q4_K_M`, 5,3 GB, solo texto sin proyector de visión)** en **`llama.cpp` + Vulkan** (`make up-qwen35-9b`) arranca en 14 s, cabe 100% en GPU (`-ngl 99 -fa on -ctk q8_0 -ctv q8_0`), saca **114 tok/s prompt / 23 tok/s gen** y con `--jinja --reasoning-budget 0` emite **`finish_reason: "tool_calls"` nativo**. **Adiós `ovms-tool-proxy`.**

### Acto 2 — El Choque con un Repo *Legacy* Real: `TwiN/gatus` (2:30 – 5:30)
- Abrimos `TwiN/gatus` en VS Code Web (**224 archivos, 51k LOC, 1.712 commits**).
- **Visualización de la Búsqueda en 3 Niveles (clip `cmd/record_clip.py --workspace /tmp/gatus --action phase2`):**
  - *Nivel 0 (`-relative`):* localiza los 5 símbolos de `AlertProvider` sin leer 51k LOC.
  - *Nivel 1 (`-discover`):* valida librerías y licencias (MIT/Apache/BSD).
  - *Nivel 2 (`-inspect-pkg`):* extrae en <1 s las firmas reales de `github.com/TwiN/logr` y `github.com/gofiber/fiber/v2` (`(*Ctx).SendStatus`, `SendString`…) directo del AST.
- **Honestidad de ingeniería — «Los 5 golpes de realidad»:** enseñamos en 1 diapositiva rápida qué se rompió al pasar de 3 archivos a 224 (contratos hermanos de 51 KB → tope 6 KB; 231 falsos positivos de interfaces → acotado al paquete; `MaxTokens: 1024` truncando archivos → `4096`). *Esto genera una credibilidad enorme.*

### Acto 3 — «Git Propone, el Humano Decide» (`go_mine_conventions`, 5:30 – 8:30)
- En un repo de 7 años hay estilos mezclados. ¿Qué reglas ponemos sin discutir 3 horas?
- **Clip en vivo (0,22 s):** `./bin/gojig -mine-conventions -workspace /tmp/gatus`.
- **El momento "wow" del vídeo:** en 220 ms `gojig` analiza 1.712 commits y descubre:
  - `github.com/TwiN/logr` (**210 usos**) vs. **1 único `log.Printf` olvidado en `watchdog/alerting.go:57`** (¡justo 7 líneas debajo de `logr.Infof`!).
  - Propone la regla `.clef/mined_conventions.go` y elige automáticamente **`Canonical example: storage/store/sql/sql.go`**.
- Explicamos el `Canonical example`: **0 tokens en el prompt inicial**, y solo si el modelo viola la pared, `gojig` le inyecta el ejemplo real del propio repo.

### Acto 4 — El *Shrinking Baseline* en Acción: Deuda a `0` y Reglas Promovidas (8:30 – 11:30)
- **El problema clásico *legacy*:** activas `golangci-lint` v2 (perfil comunitario embebido, sin `.golangci.yml` en `gatus`) y te explotan **555 violaciones heredadas** (`errcheck: 216`, `revive: 183`, `gosec: 66`…).
- **La solución visual (`-baseline-snapshot`):** congelamos esas 555 en `.clef/baseline.json` con huellas AST inmunes a cambios de línea:
  1. Código viejo → **no bloquea**.
  2. Violación nueva → **bloqueada en 628 ms** (lint acotado al paquete tocado `./watchdog` frente a **25,6 s** del repo entero: **40× más rápido**).
  3. **Cerrar el círculo — Deuda a `0` → Regla promovida a obligatoria sin excepciones:**
     - **Fix 1 (`structured_logging`: `1 → 0`):** migramos el único `log.Printf` olvidado en `watchdog/alerting.go:57` a `logr.Infof` con la regla `.clef/mined_conventions.go` activa → **0 excepciones** en los 51k LOC.
     - **Fix 2 (`nilerr`: `5 → 0`):** limpiamos las únicas 5 incidencias de `nilerr` del repo → enseñamos el `git diff .clef/baseline.json` **solo en rojo (`-`)** bajando de **`555 → 550`** (`nilerr: 5 → 0`) y promovemos `nilerr` a guardarraíl estricto sin deuda heredada.

### Acto 5 — Clímax en Vivo: Feature Real `GET /api/v1/summary` en `TwiN/gatus` + HUD de Rayos X (11:30 – 15:00)
- **La feature elegida (máximo impacto visual + toca todas las capas de `gojig`):**
  - Añadir **`GET /api/v1/summary`** en `api/api.go` + `api/endpoint_status.go` devolviendo `{"total": N, "healthy": H, "unhealthy": U, "status": "UP"|"DEGRADED"}` usando `fiber/v2`, `TwiN/logr` y `store.Get()`.
- **El flujo en pantalla (Idea 1 + Idea 4):**
  1. Arrancamos **`TwiN/gatus` de verdad** en local (`http://localhost:8080`): enseñamos el dashboard real y comprobamos que `/api/v1/summary` devuelve `404`.
  2. Le pedimos a **`gojig` + `Qwen3.5-9B` (Vulkan, 0 proxy)** implementar `GET /api/v1/summary` con las reglas minadas (`.clef/mined_conventions.go` + `Canonical example`) y el *Shrinking Baseline* (555 violaciones heredadas congeladas) activos.
  3. **HUD sincronizado desde `traces.jsonl` en la esquina inferior del vídeo**, cambiando de color en tiempo real:
     - `🟢 [0 TOKENS] Nivel 0 + Nivel 2 AST (fiber/v2 + TwiN/logr)`
     - `🔵 [Qwen3.5-9B · 5,3 GB VRAM] Parche quirúrgico`
     - `🔴 [0 TOKENS · 628 ms] Regla .clef → inyecta Canonical example` *(si rebota)*
     - `🟢 [0 TOKENS · 628 ms] golangci-lint v2 + Baseline (555 congeladas) + go test -race ./api PASS`
  4. **Recargamos `http://localhost:8080/api/v1/summary`** en el navegador y vemos el JSON real en verde respondiendo sobre el estado vivo de los endpoints de `Gatus`.

### Acto 6 — Experimento A/B con Datos Reales y Gancho a Parte 3 (15:00 – 16:30)
- **Gráfica real de `traces.jsonl` (`-ab-summary`):**
  - `zero-token`: **3.294 tokens** (2.327 prompt) · 46,7 s
  - `one-liner`: **3.539 tokens** (+245 prompt) · **45,8 s**
  - `full-dsl`: **4.052 tokens** (+694 prompt, **+23% gasto**) · 51,2 s
- **Moraleja:** no metas tus reglas de arquitectura en el *system prompt* en formato DSL; ponlas en paredes ejecutables (`.clef/*.go` + `.clef/baseline.json`) y enseña ejemplos reales solo cuando toque.
- **Gancho al Episodio 07 (Parte 3 + Generador de PRs Open-Source):**
  - *«Hemos encontrado y verificado arreglos reales en `TwiN/gatus` (como el bug de `sql.ErrNoRows` en `sql.go` o el último `log.Printf` en `watchdog/alerting.go`). Para no perder todo este trabajo sobre librerías open-source, en el próximo episodio construiremos un **generador automático de Pull Requests verificados** (rama limpia, tests `-race` en verde, descripción con evidencia y confirmación humana — cero AI slop), junto con el salto a **Parte 3**: APIs Contract-First con OpenAPI (`oapi-codegen` + `kin-openapi`), BBDD determinista con `sqlc` y documentación viva para humanos y LLMs (`llms.txt` + ADRs).»*
