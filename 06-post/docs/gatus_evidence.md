# Evidencias Reales — Parte 2 (`06-post`) sobre `TwiN/gatus` y `Qwen3.5-9B` (Vulkan 12 GB)

**Fecha de captura:** 2026-12-10  
**Hardware:** Intel Arc B580 (12 GB VRAM)  
**Repo objetivo:** `https://github.com/TwiN/gatus` (**224 archivos `.go`**, **1.712 commits**, sin `.golangci.yml` propio)  
**Versión `gojig`:** rama `feat/06-post` (commit `7e1a674`) + `golangci-lint v2.16.0` (Go `1.26.0`)

---

## 1. Motor Local en 12 GB VRAM: `llama.cpp` + Vulkan (adiós `ovms-tool-proxy`)

| Modelo | Motor | VRAM / Offload | Prompt eval | Generación | `tool_calls` nativas (`--jinja`) |
|---|---|---|---:|---:|---|
| `Qwen2.5-Coder-7B-Instruct` (`Q4_K_M`, 4,4 GB) | `llama.cpp` Vulkan | `-ngl 99 -fa on -ctk q8_0 -ctv q8_0` | **289 tok/s** | **30 tok/s** | Emite ```` ```json ```` en `content` (requiere plantilla Hermes o proxy) |
| **`Qwen3.5-9B` (`Q4_K_M`, 5,3 GB)** | **`llama.cpp` Vulkan** | **`-ngl 99 -fa on -ctk q8_0 -ctv q8_0`** | **114 tok/s** | **23 tok/s** | **✅ Nativo (`finish_reason: "tool_calls"`, `content: ""`, 0 proxy)** |
| `OpenVINO/Qwen3.5-9B-int4-ov` (VLM IR) | `OVMS 2026.5.0` (OpenCL) | `--target_device GPU --cache_size 3` | — | — | **❌ Crash al arrancar: `[GPU] clFinish, error code: -5 CL_OUT_OF_RESOURCES` (carga el servable VLM completo + visión en 12 GB)** |

**Arranque reproducible en 1 comando:**
```bash
make up-qwen35-9b MODELS_DIR=/home/jose/ia-server/models
```

---

## 2. Búsqueda Quirúrgica en 3 Niveles sobre `TwiN/gatus` (0 GPU / 0 tokens LLM)

### Nivel 0 — Búsqueda Relativa en Workspace (`go_search_relative_code`)
Comando:
```bash
./bin/gojig -workspace /tmp/gatus -relative "validate alert provider config" -target-type "AlertProvider"
```
- Escanea el AST + BM25/trigramas sobre el repo de 224 archivos sin GPU ni Docker.
- Devuelve los **5 símbolos más próximos** a `AlertProvider` en lugar de inyectar 51k LOC a la KV-cache.

### Nivel 1 — Descubrimiento Multi-Fuente (`go_discover_package`)
Comando:
```bash
./bin/gojig -workspace /tmp/gatus -discover "structured logging"
```
- Busca en Stdlib → `go.mod` → Awesome-Go → GitHub/GitLab con filtro estricto de licencias permisivas (MIT, Apache-2.0, BSD).

### Nivel 2 — Inspección AST de Paquetes Externos (`go_inspect_package`)
Comando:
```bash
./bin/gojig -workspace /tmp/gatus -inspect-pkg "github.com/TwiN/logr" -goal "log error formatted"
```
Resultado real inyectable al SLM (en <1 s):
```go
// === Contratos exportados de github.com/TwiN/logr (v0.3.1) ===
// Match: Error (Similitud: 3.006)
func Error(message string)

// Match: Log (Similitud: 2.916)
func Log(level Level, message string)

// Match: (*Logger).Error (Similitud: 2.671)
func (logger *Logger) Error(message string)
```

---

## 3. Minería de Convenciones desde Git (`go_mine_conventions` — 0,22 s)

Comando:
```bash
./bin/gojig -mine-conventions -workspace /tmp/gatus
```

Escaneó **121 archivos de producción** (`_test.go` excluidos) cruzando `go/parser` + `git log --diff-filter=A` (1.712 commits) en **0,222 s**:

| Propuesta | Patrón moderno vs. legacy | Conteo | Confianza | `Canonical example` auto-elegido | Archivo(s) legacy |
|---|---|---:|---:|---|---|
| **`structured_logging`** | `github.com/TwiN/logr` vs. `log.Print*` | **210 vs. 1** | **0.90** | `storage/store/sql/sql.go` | **`watchdog/alerting.go`** (único rezagado) |
| **`error_wrapping`** | `fmt.Errorf(... %w ...)` vs. `%v/%s` | **41 vs. 67** | **0.61** | `alerting/provider/github/github.go` | `alerting/provider/bark/bark.go`, `discord.go`, ... |
| **`any_vs_interface`** | `any` vs. `interface{}` | **4 vs. 60** (`5% → 9%`) | **0.52** | `alerting/alert/alert.go` | `api/badge.go`, `api/chart.go`, ... |

> **Escena estrella para el Vídeo 06:** *«Git propone, el humano decide»* — en 0,22 s `gojig` descubre que `gatus` usa `TwiN/logr` en 210 sitios y tiene **1 único `log.Print*` olvidado en `watchdog/alerting.go`**, generando automáticamente la regla `.clef/mined_conventions.go` con `Canonical example: storage/store/sql/sql.go`.

---

## 4. *Shrinking Baseline* + Linter Comunitario Embebido (`-baseline-snapshot` — 25,6 s)

Comando (sin que `TwiN/gatus` tenga `.golangci.yml`):
```bash
./bin/gojig -baseline-snapshot -workspace /tmp/gatus
```

Resultado real: **166 violaciones heredadas** congeladas en `.clef/baseline.json` (huellas `file + rule + enclosingFunc + normalizedCodeLine` inmunes a cambios de número de línea):

| Linter (`standard` preset) | Incidencias congeladas |
|---|---:|
| `errcheck` | 50 *(tope por defecto)* |
| `revive` | 50 *(tope por defecto)* |
| `gosec` | 27 |
| `staticcheck` | 15 |
| `gocritic` | 11 |
| `errorlint` | 5 |
| `nilerr` | 5 |
| `bodyclose` | 3 |
| **Total** | **166** |

- Cualquier código antiguo sigue pasando en verde (0 fricción).
- Cualquier violación **nueva** se bloquea en Phase 3 (lint acotado al paquete modificado).
- Al limpiar un archivo, las entradas resueltas **se borran automáticamente** de `.clef/baseline.json` (*only shrinks*).

---

## 5. Actualización de Evidencias Reales (Hardening Legacy 51k LOC + Benchmark A/B)

### A. Snapshot Completo Sin Truncar (`max-issues-per-linter: 0`) y Aceleración 40× por Paquete
Al quitar el tope por defecto de 50 incidencias de `golangci-lint`, el baseline real completo de `TwiN/gatus` es de **555 incidencias heredadas** (en 224 archivos):

| Linter (`standard` preset) | Incidencias reales (sin tope) |
|---|---:|
| `errcheck` | **216** |
| `revive` | **183** |
| `gosec` | **66** |
| `gocritic` | **30** |
| `errorlint` | **23** |
| `bodyclose` | **17** |
| `staticcheck` | **15** |
| `nilerr` | **5** |
| **Total congelado en `.clef/baseline.json`** | **555** |

**Velocidad del embudo en Phase 3 (mismo hardware):**
- Lint del módulo completo (`./...`, 224 archivos): **25.600 ms (25,6 s)**
- Lint acotado al paquete tocado (`./watchdog`): **628 ms** (**~40× más rápido**)

### B. Nivel 2 AST sobre `github.com/gofiber/fiber/v2` (`v2.52.16`)
```bash
./bin/gojig -workspace /tmp/gatus -inspect-pkg "github.com/gofiber/fiber/v2" -goal "send status json response"
```
Firmas reales extraídas del AST en <1 s (0 GPU / 0 tokens):
- `func (c *Ctx) SendStatus(status int) error` (similitud `9.708`)
- `func (c *Ctx) SendStream(stream io.Reader, size ...int) error` (`6.524`)
- `func (c *Ctx) SendString(body string) error` (`6.058`)

### C. Los 5 "golpes de realidad" al llevar un harness de sandboxes (3 archivos) a un repo *legacy* (224 archivos / 51k LOC)
Todos descubiertos y resueltos en vivo sobre `TwiN/gatus` (commit `e71f4bc`):
1. **Colisión de símbolos en Phase 1:** buscar subcadenas de símbolos exportados en 224 archivos empató `Alert` (929 referencias en 51 archivos) → añadido *fast-path* de archivo explícito (`watchdog/alerting.go`).
2. **Desbordamiento de KV-cache (HTTP 400):** los contratos de paquetes hermanos crecieron de ~800 B en sandboxes a **51,7 KB** en `gatus` → tope determinista de **6 KB** para 12 GB VRAM.
3. **Ruido del guardrail de interfaces:** escanear los 224 archivos disparó **231 pares ajenos** fuera del paquete editado → acotado exclusivamente a `touchedDirs`.
4. **Baseline truncado a 50 y ruta raíz:** `golangci-lint` truncaba en 50 (`166` vs `555` reales) y Phase 3 buscaba `.clef/baseline.json` en el subpaquete → `max-issues-per-linter: 0` y resolución siempre en la raíz del repo.
5. **Truncado de salida en archivos largos (`MaxTokens`):** `1024` tokens cortaba archivos *legacy* de >80 líneas → subido a `4096` tokens + `--reasoning-budget 0` en `Qwen3.5-9B`.

Con los 5 arreglos aplicados, `gojig` + **`Qwen3.5-9B` (Vulkan)** completó el ciclo completo sobre `TwiN/gatus/watchdog/alerting.go` en **Ronda 1/6 (primera pasada)** filtrando las 555 violaciones heredadas, pasando `go vet`, `golangci-lint` v2, `go test -race ./watchdog` y detector de fugas de goroutines (2 llamadas LLM, **6.778 tokens**).

### D. Experimento A/B en Vivo (`Qwen3.5-9B` Vulkan — `traces.jsonl` → `-ab-summary`)

| Rule Mode | Runs | Avg Prompt Tok | Avg Output Tok | Avg Total Tok | Avg Rounds | Avg Latency |
|---|---:|---:|---:|---:|---:|---:|
| **`zero-token`** | 1 | **2.327** | 967 | **3.294** | 2.00 | 46,7 s |
| **`one-liner`** | 1 | **2.572** *(+245)* | 967 | **3.539** | 2.00 | **45,8 s** |
| **`full-dsl`** | 1 | **3.021** *(+694)* | 1.031 | **4.052** *(+23%)* | 2.00 | 51,2 s |

> **Conclusión visual:** inyectar el DSL completo de `ruleguard` en el prompt cuesta **+23% de tokens** y **+5,4 s** de latencia sin mejorar la precisión. El *One-Liner* preventivo solo añade **+245 tokens**, y *Zero-Token + Canonical Example al rebotar* sigue siendo el baseline más ligero.

---

## 6. Cierre del Círculo en `gatus_demo` (Acto 4 + Acto 5 Verificados en Vivo)

**Workspace persistente:** `/home/jose/workspace/gatus_demo`

### Acto 4 — Deuda a `0` y Reglas Promovidas (Sin Excepciones)
1. **Fix 1 (`structured_logging`: `1 → 0`):**
   - Migrado el único `log.Printf` olvidado de todo el repo (`watchdog/alerting.go:57`) a `logr.Infof` y eliminado el import `"log"`.
   - Activada la regla `.clef/mined_conventions.go` (`preferStructuredLogging` + `Canonical example: storage/store/sql/sql.go`) con **0 violaciones** en todo el repo.
   - `go test -race ./watchdog`: **PASS (8,5 s)** · `-mine-conventions` confirma **0 usos legacy** de `log.Print*`.
2. **Fix 2 (`nilerr`: `5 → 0`, *Shrinking Baseline* `555 → 550`):**
   - `config/endpoint/placeholder.go`: simplificadas las firmas internas `resolveJSONPathPlaceholder` y `resolveContextPlaceholder` de `(string, error)` a `string` (nunca devolvían error).
   - `storage/store/sql/sql.go:557` (`HasEndpointStatusNewerThan`): bug real corregido — ahora solo devuelve `false, nil` si `errors.Is(err, sql.ErrNoRows)` y propaga errores reales de BBDD.
   - `config/config.go:266,271` (`walkConfigDir`): ahora solo ignora `fs.ErrNotExist` y propaga errores reales de sistema de archivos.
   - Tests `-race`: `./config` (1,05 s), `./config/endpoint` (7,44 s), `./storage/store/sql` (15,99 s) — **100% PASS**.
   - **Resultado del *Shrinking Baseline*:** `.clef/baseline.json` encogió de **`555 → 550`** entradas, con **`nilerr: 5 → 0`** (regla promovida a obligatoria sin deuda heredada).

### Acto 5 — Feature Real `GET /api/v1/summary` Verificada en `Gatus` Vivo
- Implementada en `api/summary.go` (`EndpointSummary` + `SummaryResponse`), registrada en `api/api.go` (`GET /api/v1/summary`) y cubierta por `api/summary_test.go` (`TestEndpointSummary` probando `UP` y `DEGRADED`).
- Verificación completa:
  - `go test -race ./api`: **100% PASS (1,28 s)**.
  - `ruleguard -rules .clef/mined_conventions.go ./api ./watchdog`: **CLEAN (0 violaciones)**.
  - **Prueba HTTP real contra `Gatus` arrancado en `:8089`:**
    ```json
    GET http://127.0.0.1:8089/api/v1/summary => HTTP 200
    {"total":1,"healthy":1,"unhealthy":0,"status":"UP"}
    ```
