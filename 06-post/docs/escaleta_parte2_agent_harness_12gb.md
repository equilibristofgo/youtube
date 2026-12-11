# Escaleta y Roadmap — Parte 2 (`06-post`): Exprimir 12 GB de VRAM y Llevar el Embudo a Repositorios Reales (*Agent Harness* en Go)

**Continuación de:** [escaleta_agente_mcp_vscode_web.md](../../05-post/docs/escaleta_agente_mcp_vscode_web.md)  
**Estado:** Planificación inicial / Backlog técnico y narrativo  
**Objetivo del Vídeo:** Pasar del prototipo en sandboxes limpios a un *Agent Harness* de producción en local (12 GB VRAM) capaz de convivir con repositorios Go *legacy* reales, linters de comunidad y cero despilfarro de memoria ni tokens.

---

## 1. Presupuesto Real de 12 GB de VRAM: `Clef-Flash` Opcional y por qué un `14B` tampoco aguanta sin "tunear"

* **La realidad de los 12 GB (Intel Arc B580):**
  * `Qwen 2.5 Coder 7B INT4` (`4,2 GB`) + `Clef-Flash 9B` (`5,7 GB` + KV-cache ≈ `6,8 GB`) consumen **~11,7 GB** sin dejar margen.
  * `Clef-Flash` solo ejecuta 5 micro-clasificaciones de opción múltiple (~50–200 tokens). Gastar más de media GPU en eso no compensa en hardware doméstico.
* **Arquitectura `Clef` Opcional:**
  * Modo `CLEF_ENDPOINT=qwen` (o fallback determinista por heurística/AST donde se pueda) para enrutar esas 5 decisiones al propio `Qwen 2.5 Coder 14B INT4` (`max_tokens: 32`, `temperature: 0`).
  * `Clef-Flash` sigue soportado como opción para quien tenga >= 24 GB de VRAM o doble GPU, pero deja de ser requisito duro.
* **Por qué un `14B` puro tampoco aguanta sin "tunear":**
  * Sin `ovms-tool-proxy` (promoción de bloques JSON a `tool_calls` SSE) no dispara herramientas MCP en Continue/Roo.
  * Sin **Contexto Quirúrgico Nivel 2** (esqueletos hermanos + contrato TDD) y **`Stagnation Breaker`**, el `14B` también entra en bucles de alucinación cruzada y satura la KV-cache (~2 GB libres sobre los `9,9 GB` del modelo).
  * Opcional en CPU (0 MB VRAM): validador determinista + micro-evaluador de tool calls (tipo `Ranger-Mini 0.6B`, ~400 MB RAM).

---

## 2. Búsqueda Quirúrgica en 3 Niveles sobre un Repo Real (`TwiN/gatus`, 224 archivos / 51k LOC)

*(Nota narrativa: estos mecanismos ya están implementados en `gojig`, pero se quedaron fuera del corte final del Vídeo 5 porque en sandboxes pequeños no se apreciaba su impacto real. En un repo de producción con 224 archivos, 43 providers y 30+ dependencias son imprescindibles para no desbordar la KV-cache en 12 GB.)*

* **Nivel 0 — Búsqueda Relativa e Híbrida en el Workspace (`go_search_relative_code`):**
  * Combina embeddings locales opcionales con fallback puro en Go (**BM25 + trigramas**).
  * *Demo en `TwiN/gatus`:* localizar al instante cómo los 43 `alerting/provider/*` validan configuración o construyen peticiones HTTP sin leer los 224 archivos.
* **Nivel 1 — Descubrimiento Multi-Fuente de Paquetes Open-Source (`go_discover_package`):**
  * Busca en **Stdlib → `go.mod` local → Awesome-Go → GitHub/GitLab** filtrando por licencias permisivas (MIT, Apache-2.0, BSD) antes de inventar código o meter dependencias dudosas.
* **Nivel 2 — Inspección AST Quirúrgica de Paquetes Externos (`go_inspect_package`):**
  * Extrae las firmas exportadas reales desde la caché de módulos Go (p. ej. `github.com/TwiN/logr` o `github.com/gofiber/fiber/v2` en `gatus`) para que el SLM nunca alucine firmas ni parámetros de librerías externas.

---

## 3. Linter Genérico de Comunidad dentro del MCP (por defecto, sin configuración manual)

Actualmente `internal/agent/lint.go` solo dispara `golangci-lint` si el repo ya trae `.golangci.yml`. Para que el MCP aporte valor desde el minuto 0 en cualquier proyecto Go:

* **Opción recomendada:** integrar **`golangci-lint`** (el estándar de facto de la comunidad Go, que unifica >100 linters y ya incluye `staticcheck` y `gocritic`/`ruleguard`) con un **perfil base embebido ("community baseline")** cuando el workspace no tenga `.golangci.yml`.
* **Preset curado de alto valor y bajo ruido (comunidad Go):**
  * `staticcheck` (el analizador más respetado de la comunidad Go — bugs sutiles, deprecaciones, simplificaciones).
  * `errcheck` + `errorlint` (errores ignorados, `errors.Is`/`errors.As`, `%w`).
  * `revive` (estilo idiomático moderno, reemplazo mantenido de `golint`).
  * `gocritic` (que además es el motor donde vive `ruleguard`).
  * `bodyclose` + `nilerr` + `gosec` (fugas de `http.Response.Body`, retornos `nil` tras comprobar `err != nil`, seguridad básica).
  * `depguard` (para fronteras de paquetes en arquitectura hexagonal sin tener que escribir reglas custom).
* **Complemento opcional:** exponer `go_lint_preset` en el MCP para activar perfiles (`minimal`, `standard`, `strict`) o respetar el `.golangci.yml` propio del equipo si ya existe.

---

## 4. Las 3 Evoluciones del Roadmap de `gojig` (inspiradas en *Agent Harness* / `/deterministify`)

### Evolución 1: `Canonical example: <ruta>` en `ruleguard` (`go_add_style_rule`)
* Ampliar `AddStyleRule` para aceptar un campo opcional `canonical_example` (ruta a un archivo real del repo que sigue bien el patrón).
* Incluirlo directamente en el `Report(...)` de `.clef/*.go` (`... | Canonical example: internal/order/strategy.go`).
* Al primer rebote de `ruleguard`, el orquestador puede inyectar quirúrgicamente el esqueleto/extracto de ese ejemplo canónico en el prompt de reparación de Qwen.

### Evolución 2: *Shrinking Baseline* (`.clef/baseline.json`) para Repositorios *Legacy*
* Problema: en un repo real con 5 años de historia, activar `golangci-lint` + `ruleguard` saca 200 errores en código antiguo y bloquea el pipeline.
* Solución:
  * Comando/herramienta `go_baseline_snapshot` que ejecuta las reglas actuales y guarda en `.clef/baseline.json` las violaciones existentes al nivel más fino posible (`archivo + regla + huella/símbolo`).
  * El embudo ignora las violaciones presentes en el baseline (no rompe código viejo), pero **bloquea cualquier violación nueva**.
  * **Regla de encogimiento (*only shrinks*):** si un fichero del baseline se edita y ya no viola la regla, el check avisa/limpia la entrada automáticamente para que la deuda técnica solo pueda bajar.

### Evolución 3: Minería de Convenciones desde Git (`go_mine_conventions`)
* Inspirado en el patrón *«Git proposes, the human decides»*:
  * Recorre el histórico de Git (`git log --follow --diff-filter=A`, `git log -S`) + AST de Go (`go/parser`) para detectar **patrones en competencia** (ej. `errors.New` vs errores tipados de dominio, `http.HandleFunc` vs `ServeMux` 1.22+, `sync.Mutex` vs `sync/atomic`, logging `log.Printf` vs `log/slog`).
  * Pondera por **Intención > Dirección temporal (curva de adopción) > Volumen**.
  * Genera tarjetas de propuesta para el humano (`-human`) y, para las aprobadas, crea automáticamente las reglas `.clef/*.go` + su test *Red/Green* + su `.clef/baseline.json`.

---

## 5. Experimento A/B en Vivo: ¿Aporta pasar `ruleguard` como contexto a Qwen?

Experimento con telemetría real (`traces.jsonl`) midiendo **tokens totales, latencia y tasa de acierto a la primera** en 3 modos sobre el mismo benchmark:

1. **Modo A — *Zero-Token until Violated* (baseline actual):** 0 tokens de reglas en el prompt inicial; Qwen solo ve el error de `ruleguard` si viola la pared.
2. **Modo B — *DSL completo en el prompt*:** inyectar los ficheros `.clef/*.go` enteros en el prompt inicial. *(Hipótesis: empeora en 7B/14B por ruido sintáctico del DSL `m.Match(...)` + coste fijo de tokens en cada turno + pérdida de foco).*
3. **Modo C — *One-liner preventivo + Canonical Example en rebote* (híbrido):**
   * Extraer automáticamente 1 línea en lenguaje natural por regla aplicable al paquete actual (~15–25 tokens/regla, sacada del texto de `Report(...)`, **nunca** el DSL).
   * Si aun así rebota, inyectar el `Canonical example` real en Go.
   * *(Hipótesis: punto óptimo cuando hay pocas reglas muy frecuentes como arquitectura hexagonal; el Modo A sigue ganando cuando hay muchas reglas raras que rara vez se disparan).*

---

## ✅ Próximos Pasos Técnicos (Vídeo 6 — Repo objetivo: `TwiN/gatus`)
1. [x] Implementar modo `CLEF_ENDPOINT=slm` / opcional en `internal/decision/` (pendiente benchmark comparativo `7B + Clef` vs `14B solo` en 12 GB VRAM).
2. [ ] Grabar demo de **Búsqueda en 3 Niveles** (`go_search_relative_code`, `go_discover_package`, `go_inspect_package`) sobre `TwiN/gatus` (224 archivos / 51k LOC).
3. [ ] Actualizar `golangci-lint` a v2 (Go 1.26) e integrar perfil embebido de comunidad (`minimal`/`standard`/`strict`) + lint acotado a paquetes tocados en `internal/agent/lint.go`.
4. [ ] Añadir `canonical_example` a `go_add_style_rule` (ej. `alerting/provider/slack/slack.go`) y `.clef/baseline.json` (*shrinking baseline*).
5. [ ] Prototipar `go_mine_conventions` sobre el historial de 7 años de `TwiN/gatus` (`interface{}` vs `any`, `log` vs `TwiN/logr`, `fmt.Errorf` `%w`, `http.NewRequest`).
6. [ ] Correr el experimento A/B (`Zero-Token` vs `DSL completo` vs `One-liner preventivo`) y guardar trazas para las gráficas del Vídeo 6.
