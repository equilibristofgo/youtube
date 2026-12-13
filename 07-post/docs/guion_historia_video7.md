# Guion y Arco Narrativo — Episodio 07 (Capítulo Final de `gojig`): «Transparencia Total, Contratos Estrictos y PRs Verificados (Parte 3)»

**Puente directo desde el Episodio 06:**
> En el Episodio 05 construimos `gojig` sobre sandboxes limpios.  
> En el Episodio 06 lo soltamos en un repo *legacy* real de producción (`TwiN/gatus`, 51.000 LOC, 1.712 commits), minamos convenciones con Git + AST, congelamos 555 warnings con el *Shrinking Baseline* e implementamos `GET /api/v1/summary` en local sobre 12 GB de VRAM.  
> **La reflexión inevitable antes de cerrar la trilogía:** *«Cuando automatizas tantas cosas buenas por debajo de un MCP, llega un momento en que pierdes la visión de todo lo que se está ejecutando. Ni el humano que vuelve al repo dos meses después ni el LLM que invoca las tools tienen claro qué guardarraíles están realmente activos aquí y ahora.»*

Este capítulo final arranca **abriendo la caja negra en directo** con una nueva capacidad de introspección viva (`go_explain_harness` + **Recibo de Guardarraíles**), hace un **repaso completo de toda la arquitectura que hemos construido en Go**, y remata con el salto a **Parte 3** (PRs open-source verificados, APIs *Contract-First*, BBDD determinista, seguridad y documentación viva para humanos y LLMs).

---

## Mapa Visual Completo de `gojig` (Rayos X del Harness)

```mermaid
flowchart LR
    User["Humano / IDE\n(VS Code + Continue / CLI)"] -->|"MCP stdio / -explain"| MCP["gojig MCP Server\n(13 Tools)"]
    MCP --> EXP["go_explain_harness\n(Introspección viva + Playbooks)"]
    MCP --> P1["Phase 1: Plan\nRouter · gopls rename/refs · DAG"]
    P1 --> P2["Phase 2: Apply\nGit Tx · AST Skeleton · 6KB Sibling\nFuzzy Patch + goimports · MissingMethod"]
    P2 --> P3["Phase 3: Verification Ladder\ngopls · vet · golangci-lint/ruleguard\nBaseline · SSA nilness/align · TDD+Cov\ntest -race · leaks · gremlins · fuzz · escape"]
    P3 --> REC["📋 Guardrail Receipt\n(Recibo 1 línea en cada ejecución)"]
```

---

## Acto 1 — Abrir la Caja Negra: Repaso Detallado de Todo lo que Hace `gojig` por Dentro (0:00 – 4:30)

**Idea central (la paradoja de la automatización):**
Cuanto mejor funcionan los guardarraíles en Go, menos los notas… hasta que olvidas todo lo que te está protegiendo. Por eso antes de añadir una sola pieza más en el capítulo final, enseñamos **`go_explain_harness`** (y su versión CLI instantánea `./bin/gojig -explain`), que **no lee un README estático** sino que **inspecciona en vivo** binarios en `PATH`, `.golangci.yml` o preset embebido, reglas `.clef/*.go` parseadas por AST, conteo actual de `.clef/baseline.json`, DAG de paquetes, targets `Fuzz*`/`Benchmark*` y el último **Recibo de Guardarraíles**.

### Inventario Completo de los 18 Mecanismos y Guardarraíles Activos

#### 🔹 Phase 1 — Plan & Contexto Quirúrgico (*Read-Only*)
1. **Decision Router (`CLEF_ENDPOINT` o SLM local):** clasifica si la tarea es crear archivo nuevo, modificar existente o renombrar, acotando el foco al símbolo exacto en vez de volcar todo el repo al prompt.
2. **Rename Determinista a 0 Tokens (`gopls rename`):** si el objetivo pide renombrar un símbolo, `gojig` esquiva al LLM y aplica el refactor en todo el workspace de forma determinista y sin dejar referencias rotas.
3. **Grafo de Símbolos y Referencias (`gopls` LSP):** localiza todos los *callers* y archivos dependientes antes de escribir una sola línea.
4. **Ordenación Topológica Multi-Paquete (DAG):** ordena los paquetes *leaf-to-root* (`domain → repo → service`) e inyecta los esqueletos exportados *upstream*.

#### 🔹 Phase 2 — Apply & Protección de Contexto
5. **Transacciones y Rollback Automático en Git (`transaction.go`):** guarda *snapshot* antes de editar; si Phase 3 converge hace *commit* limpio con el objetivo, y si agota rondas revierte el workspace intacto.
6. **AST Skeletonizer & Contratos de Paquetes Hermanos (`skeleton.go`, `sibling_contracts.go`):** comprime los archivos referenciados y contratos hermanos a solo firmas exportadas (con tope de **6 KB** para no reventar el KV-cache local de 12 GB).
7. **Parcheo Tolerante a Espacios + `goimports`/`gofmt` Canónico (`patch.go`):** aplica parches quirúrgicos y normaliza imports y formato Go en cada escritura.
8. **Step 2.5 — Satisfacción de Interfaces (`go/types.MissingMethod`, `interface_check.go`):** detecta métodos faltantes en tipos concretos editados y genera los stubs exactos a 0 tokens.

#### 🔹 Phase 3 — La *Verification Ladder* (Escalera de Verificación Determinista)
9. **Step 1 — Diagnósticos de Compilación (`gopls`):** errores de tipos, símbolos indefinidos y sintaxis acotados estrictamente a los archivos tocados.
10. **Step 1.5 — `go vet ./...` (`vet.go`):** caza bugs que compilan limpio (`copylocks`, `lostcancel`, errores de `atomic`, formatos `printf`, código inalcanzable).
11. **Step 1.5b — Style & Architecture Harness (`golangci-lint` v2 + `ruleguard` + *Shrinking Baseline*):**
    - Perfiles comunitarios embebidos (`minimal`, `standard`, `strict`, `off`) si el repo no tiene `.golangci.yml`, y traducción transparente v1→v2 si tiene config legacy.
    - Carga dinámica de reglas AST `.clef/*.go` sin recompilar, con **`Canonical example:`** (0 tokens hasta que se viola la regla; entonces inyecta el archivo ejemplar real del repo).
    - **Shrinking Baseline (`.clef/baseline.json`):** congela deuda heredada con huellas AST inmunes a cambios de línea, bloquea cualquier violación nueva y encoge el baseline automáticamente al limpiar código.
12. **Step 1.6 — Analizadores `go/ssa` `nilness` y `fieldalignment` (`static_analyzers.go`):** detecta desreferencias `nil` garantizadas por flujo SSA y avisa de desperdicio de *padding* en structs.
13. **Step 2 — Closed-Loop TDD & Análisis de Cobertura (`coverage.go`):** ejecuta `go test -coverprofile`, localiza bloques con 0 ejecuciones y sintetiza tests faltantes.
14. **Step 3 — Tests Unitarios + `-race` Auto-Healing + Detector de *Goroutine Leaks* (`race_filter.go`, `leak_detector.go`):** ejecuta `go test -race`, parsea el reporte de *data race* para repararlo quirúrgicamente y verifica que no queden goroutines colgadas en paquetes concurrentes.
15. **Step 3.5 — Mutation Testing (`gremlins`, `mutation.go`):** muta el código tras pasar los tests; si sobreviven mutantes (`LIVED`), los devuelve al bucle para endurecer los *assertions* (no-op limpio si `gremlins` no está en `PATH`).
16. **Step 3.6 — Short Fuzz Testing (`go test -fuzz`, `fuzz.go`):** descubre automáticamente funciones `Fuzz*` en el paquete y ejecuta campañas cortas de 2 s para cazar *panics* o casos límite; si cae un input, lo mete al bucle de reparación.
17. **Step 3.7 — Escape Analysis & Quick Benchmarks (`-gcflags=-m` y `-benchmem`, `optimizer.go`):** reporta escapes al *heap* en los archivos tocados y, si hay `Benchmark*`, emite telemetría rápida de `ns/op`, `B/op` y `allocs/op`.

#### 🔹 Transversales (Rescate, Control de Coste y Auditoría)
18. **Delve One-Shot + Stagnation Breaker + `go mod tidy` + Flight Recorder + Modo `-human`:**
    - **Delve (`dlv rpc2`):** captura locales, argumentos y *stack trace* en un disparo sin bloquear cuando falla un test semántico.
    - **Stagnation Breaker:** si el mismo error o mutante se repite 2 rondas seguidas, corta antes para no quemar tokens en bucle.
    - **`go mod tidy` automático** al añadir dependencias.
    - **Flight Recorder (`traces.jsonl`) + `metrics.DefaultTracker`** (tokens y latencia por fase) + **Modo `-human`** (0 tokens LLM).
    - **📋 Recibo de Guardarraíles (`VerificationReceipt`):** al final de cada `go_verify_and_autofix` o `implement_go_feature`, imprime en una línea exactamente qué pasó, qué se auto-reparó y qué se saltó:
      ```text
      📋 Guardrail Receipt (1 round(s)): gopls ✓ | go vet ✓ | golangci-lint ✓ [standard] | ssa/nilness ✓ | go test ✓ | go test -race ✓ | leaks ⊘ [no concurrency] | gremlins ⊘ [not in PATH] | go test -fuzz ⊘ [no Fuzz* targets] | escape ℹ [0 heap escapes]
      ```

---

### Las 13 Tools MCP y sus Playbooks Ideales de Uso (Humano + LLM)

En el vídeo enseñamos cómo `go_explain_harness(scope="workflows")` le entrega tanto al desarrollador como al propio LLM la **receta recomendada de encadenamiento** (sin inflar el *system prompt*, respetando *Zero-Token Until Needed*):

| Escenario | Secuencia ideal de tools | Por qué funciona |
| :--- | :--- | :--- |
| **1. Onboarding de repo (nuevo o legacy)** | `go_explain_harness` → `go_lint_preset` → `go_mine_conventions` → `go_baseline_snapshot` | Ves qué está activo, fijas estándar base, Git propone convenciones que el humano aprueba y congelas deuda vieja sin bloquear PRs. |
| **2a. Feature estándar (rápida)** | `implement_go_feature` | Ejecuta Plan → Apply → toda la *Verification Ladder* con rollback automático si no converge. |
| **2b. Cambio sensible / multi-paquete** | `go_plan_impact` → `go_apply_feature` → `go_verify_and_autofix` | Permite auditar símbolo objetivo, archivos referenciados y DAG antes de tocar disco. |
| **3. Reutilizar código del propio repo** | `go_search_relative_code` → `implement_go_feature` | Encuentra *helpers* y patrones propios del dominio (Nivel 0) para no duplicar lógica. |
| **4. Adoptar librería externa sin alucinar APIs** | `go_discover_package` → `go_inspect_package` → `implement_go_feature` | Valida licencia/reputación (Nivel 1) y extrae firmas reales del AST (Nivel 2) antes de generar una sola línea. |
| **5. Refactor de renombrado (0 tokens)** | `implement_go_feature("rename X to Y")` | Dispara `gopls rename` determinista en todo el workspace a 0 tokens de generación. |
| **6. Bug sutil en runtime / tests** | `go_debug_snapshot` → `go_verify_and_autofix` | Captura locales, argumentos y *stack* en un disparo con Delve sin bloquear el proceso. |
| **7. Convertir comentario de PR en guardarraíl** | `go_add_style_rule(..., canonical_example="...")` | 0 tokens mientras el modelo lo haga bien; inyección quirúrgica del ejemplo real solo si tropieza. |

---

### Guía Visual Offline (`-explain-format=html` / `mermaid`) y el «Doble Candado» (*Dogfooding* de `gojig`)

Para que un humano entienda **en 10 segundos** el viaje completo de su código (sin leer código fuente ni gastar 1 token de LLM):
- **Dashboard HTML autocontenido (`./bin/gojig -explain -explain-format=html -explain-out=harness.html`):** flujo clicable por fases (`Phase 1 → Phase 2 → Phase 3 → Cross-Cutting`), tarjetas con texto libre explicativo (`Explanation`) filtrables por categoría, radiografía del DAG de paquetes, buscador instantáneo de reglas `.clef/*.go` y playbooks con ejemplos copiables de CLI y MCP.
- **Mermaid vivo (`-explain-format=mermaid` y embebido en `markdown`):** `flowchart TD` con semáforo real (`active` / `on-demand` / `degraded` / `inactive`) y subgrafo del DAG del repo.
- **`./bin/gojig --help` agrupado en 5 secciones** + variables de entorno + 6 bloques de ejemplos reales.
- **Extensible por diseño para Parte 3:** cada guardarraíl declara `HarnessPhase` + `Order` (en múltiplos de 10) + `Category` + `FlowLabel` + `Explanation` + `RegisterGuardrail(...)`. Cuando en Parte 3 añadamos `govulncheck`, `sqlc`, `oapi-codegen` o `go_prepare_pr`, **caen solos en su hueco exacto del flujo visual** sin tocar el renderizador.

> **Momento "meta" del vídeo — `gojig` se aplica a sí mismo su propia medicina (Doble Candado anti-*drift*):**  
> *«Vale, muy bonito... ¿pero esto se mantiene solo y obligado o en dos meses estará desactualizado como cualquier README?»*  
> Lo cerramos con **doble candado** dentro del propio repo `gojig`:
> 1. **Reglas AST propias en `.clef/harness_rules.go` (`ruleguard` + `Canonical example:`):**
>    - `requireGuardrailExplanation`: prohíbe crear un `GuardrailSpec` sin `Category`, `FlowLabel` y texto libre `Explanation`.
>    - `requirePlaybookExamples`: prohíbe un `WorkflowPlaybook` sin `CLIExample` y `MCPExample`.
>    - `requireFlagUsageText`: prohíbe registrar flags CLI con ayuda vacía.
> 2. **Tests de contrato cruzado en `go test`:**
>    - `TestHarnessSelfConsistency`: valida todos los guardarraíles y playbooks.
>    - `TestMCPServerToolCatalogParity`: ejecuta `tools/list` real del servidor MCP y **exige paridad 1-a-1** con `DefaultToolCatalog()` (si añades `go_prepare_pr` en `server.go` y te olvidas del catálogo, `go test` falla al instante).
>    - `TestCLIFlagsDocumentedInHelp`: parsea el AST de `cmd/gojig/main.go` y exige que todos los flags registrados estén agrupados y documentados en `--help`.
>
> **Plano visual en el vídeo:** recargamos `harness.html` sobre el propio repo `gojig` y vemos aparecer las 3 reglas de `.clef/harness_rules.go` vigilando al propio `gojig`.

---

## Escaleta Actualizada — Reparto de Voces y Hallazgos Reales (Episodio 07 Final)

### Reparto de Voces (Protagonismo a Jarvis + Gopher Equilibrista)
- **Jose (`jose`, f5-tts + SadTalker)**: solo **3 intervenciones estratégicas** — apertura (gancho desde Ep. 06), punto de inflexión en mitad del vídeo (el giro hacia documentación viva reversa y Parte 3), y cierre de la trilogía.
- **Jarvis (`jarvis`, kokoro `em_santa` + Orbe holográfico)**: arquitecto del harness — explica `go_explain_harness`, el Doble Candado, el motor AST de entrevista reversa y los guardarraíles de Parte 3 (`go_audit_part3`, `go_prepare_pr`).
- **Gopher Equilibrista (`gopher`, kokoro `em_alex` + Avatar 3D Blender Freestyle con Lip Sync Rhubarb + fondo técnico)**: ingeniero práctico en el taller — recorre los hallazgos reales en `sandboxes/01..09`, enseña el portal Antora en vivo (buscador Lunr, enlaces a GitHub `#L`, `rules.adoc` Executable ADRs, cobertura real) y remata las demos!

---

### Acto 2 — El Mecanismo Reverso: Documentación Viva en Antora + `.clef/repo-map.md` (4:30 – 9:00)

**Idea central (inversión de control MCP → LLM):**
En vez de pedirle al LLM *"documenta este repo"* (quema contexto, alucina métodos y se pudre en una semana), **`gojig` actúa como entrevistador determinista**:
1. **Inspección AST (0 tokens)**: calcula `:gojig-ast-hash:`, extrae firmas exportadas, DAG hoja→raíz y *traits* estructurales.
2. **Entrevista dirigida (`go_doc_next_slice`)**: entrega 1 paquete acotado con preguntas concretas disparadas por los *traits* reales.
3. **Verificación anti-alucinación (`go_doc_commit_slice`)**: *dead-symbol check* sobre cada símbolo entre backticks antes de guardar `.clef/doc_state.json`.
4. **Doble audiencia sin *drift***:
   - **Humanos**: portal **Antora (`.adoc`)** con `partials/*-facts.adoc` (0 tokens, enlaces clicables a GitHub `#L`), `pages/*.adoc` (narrativa verificada), `pages/rules.adoc` (ADRs ejecutables desde `.clef/*.go`), `pages/evidence.adoc` (telemetría de tokens/tiempo + cobertura real `-coverpkg=./...` + `EVIDENCE.md`), buscador offline Lunr y selector superior de módulos.
   - **LLMs**: `.clef/repo-map.md` compacto generado a 0 tokens.

#### Diario de Hallazgos Reales Iterando `sandboxes/01` → `09` (para contar en el vídeo)
| Sandbox | Qué descubrimos al probarlo en real | Ajuste concreto en `gojig` |
|---|---|---|
| **`01_task_service`** | Paquete pequeño = 1 slice; `RWMutex`, aliasing `*Task`, orden de `map`, solo `1/10` doc comments (10%), `ListTasks`/`CompleteTask` sin tests. | Motor base `doc_interview.go` + `doc_antora.go` + flujo incremental completo (**subimos cobertura al 100.0%** + `ExampleNewMemoryTaskService` + 100% doc comments para demostrar que desaparecen todos los avisos). |
| **`02_http_api`** | 4 rutas `HandleFunc`, 4 status codes JSON, `0/13` doc comments, archivo `server.go:166` truncado (`expected '}'`), y Asciidoctor interpretando `{id}` como atributo! | Detectores `http_handler`/`http_routes`/`http_status_codes`, AST parcial tolerante con *trait* `[syntax]`, escape `\{id}` en AsciiDoc, y flujo incremental (**subimos cobertura al 97.2%** + `ExampleNewServer`). |
| **`03_concurrency`** | Concurrencia sin `Mutex` (`sync/atomic`, `sync.WaitGroup`, `go func`), `BenchmarkBankAccount`, y el *dead-symbol check* rechazó nombres `Test*`/`Benchmark*` reales; hereda `go.mod` padre. | Detector `concurrency_primitives` + `Benchmark*`/`Fuzz*`, registro de `Test*`/`Benchmark*` en `knownSymbols`, y búsqueda de `go.mod` en ancestros (**95.5%** cobertura sin tocar código — *nota vídeo: solo subimos cobertura en 01 y 02*). |
| **`04_clean_arch`** | 3 paquetes (`domain → repo → service`): orden topológico hoja→raíz; *dead-symbol check* rechazó `Product.ID`/`Stock` en `repo`; `go test -cover` marcaba `38.5%` (falso 0% en `repo`). | Orden Kahn + herencia de `knownSymbols` desde `InternalDeps` + enlaces `xref:` entre capas + **`-coverpkg=./...`** (cobertura real sube de `38.5%` a **`76.9%`**) + enlaces clicables a GitHub `#L`. |
| **`05_discovery_and_relative`** | `package main` limpio con `context.Context` e interfaz inyectada (100% doc comments). | Verificado en 1 turno limpio (`0` warnings). |
| **`06_style_harness`** | 4 archivos `.clef/*.go` con reglas `ruleguard` (`noDirectTimeNow`, `domainNoInfra`, etc.). | Generador de **`pages/rules.adoc` (Executable ADRs a 0 tokens)** parseando `.clef/*.go` con enlaces `#L` a GitHub. |
| **`07_design_patterns`** | 12 patrones GoF + `generic_rules` + archivos `tools.go` (`//go:build tools`). | Filtro automático de `tools.go`; **31 archivos Antora** generados en 1 disparo a 0 tokens dentro de 1 solo componente. |
| **`08_pet_clinic` & `09_online_store`** | 4 y 6 paquetes con DAG profundo + 12 reglas `.clef/*.go` + `EVIDENCE.md` real. | Portal completo de **9 componentes (`01`..`09`)** con 0 warnings, `rules.adoc`, `EVIDENCE.md` importado y `.clef/repo-map.md`. |

---

### Acto 3 — Contratos, SQL, Seguridad, Quickstart y `go_prepare_pr` (9:00 – 12:30)
- **`go_audit_contracts` / `-audit` (0 tokens, [part3_guardrails.go](file:///home/jose/workspace/equilibristofgo/gojig/internal/agent/part3_guardrails.go))**:
  - **OpenAPI Contract-First**: valida `openapi.yaml` 3.x y cruza rutas contra el AST Go (`openapi_route_drift`).
  - **SQL Safety Determinista**: caza SQL injection (`+` / `fmt.Sprintf`), `SELECT *`, y ausencia de `defer rows.Close()` (+ `sqlc vet` si está instalado).
  - **Seguridad (0 dependencias)**: escáner nativo de secretos hardcodeados (private keys, AWS, GitHub tokens, credenciales).
  - **Performance**: comparador de `ns/op` y `allocs/op` contra `.clef/bench_baseline.txt`.
- **`go_generate_contracts` / `-generate-contracts -enforce-contract-rules` (0 tokens, [contracts_gen.go](file:///home/jose/workspace/equilibristofgo/gojig/internal/agent/contracts_gen.go))**:
  - **OpenAPI + `sqlc` en el mismo patrón**: genera `ServerInterface`, DTOs y `Querier` tipado desde `openapi.yaml` y `queries.sql` a 0 tokens, y crea `.clef/contract_first.go` con paredes `ruleguard` (`openapiFirstRoutes`, `sqlcFirstQueries`) que **obligan al LLM a ir primero al YAML/SQL en vez de picar *boilerplate* a mano**.
- **Glosario Antora (`[glossary]`), Búsqueda Unificada y `-human` Workbench**:
  - **`pages/glossary.adoc`** (diccionario de dominio automático con tipos y errores centinela + términos de negocio) y modo **no destructivo** (`-doc-out`, `-doc-module=tech`) para integrarse en repos que ya tienen `docs/antora.yml` sin pisar nada.
  - **`go_search_relative_code`** ahora indexa también `.clef/doc_state.json`, `glossary` y `.clef/repo-map.md` (memoria arquitectónica activa).
  - **`-human` enriquecido** ([human.go](file:///home/jose/workspace/equilibristofgo/gojig/internal/agent/human.go)): añade *Human Workbench Context* con enlaces `file://...#L...` a reglas `.clef`, `repo-map.md`, `glossary.adoc` y comando `go test -v -race`.
- **`go_init_workspace` / `-init` (Arranque en 1 comando en un repo nuevo)**:
  - Sondea binarios, crea `.roo/mcp.json` (sin pisar), fija preset `standard`, genera `.clef/repo-map.md` e imprime los 4 pasos de arranque.
- **`go_prepare_pr` / `-prepare-pr` (0 tokens, [pr_prep.go](file:///home/jose/workspace/equilibristofgo/gojig/internal/agent/pr_prep.go))**:
  - Ejecuta `go vet`, `go test -race`, escáner de secretos y **gate de frescura de living docs (`stale_slices == 0`)**, redacta la descripción de PR con evidencia y exige **firma humana obligatoria** (nunca hace `git push` automático).
- **Total final del harness**: **19 tools MCP** + **10 playbooks** + **21 guardarraíles** visibles en `harness.html`, todo blindado por el Doble Candado (`go test -race ./internal/... ./cmd/gojig` 100% verde).

---

### Acto 3b — Bonus Técnico: *«¿Se puede montar esto igual para Java o React/TypeScript?»*
**Sí — la arquitectura neuro-simbólica de `gojig` es 100% agnóstica del lenguaje**; solo cambian las herramientas deterministas detrás del mismo servidor MCP:

| Capa del Harness | Go (`gojig`) | Java / Spring | React / TypeScript |
|---|---|---|---|
| **LSP / Tipos / Rename 0-tok** | `gopls` | `Eclipse JDT LS` | `tsserver` / `tsc --noEmit` |
| **Lint + Paredes Arquitectónicas** | `golangci-lint` + `ruleguard` (`.clef/*.go`) | `Checkstyle`/`PMD`/`SpotBugs` + **`ArchUnit`** | `ESLint`/`Biome` + **`dependency-cruiser`** / `eslint-plugin-boundaries` |
| **Contratos API / BBDD (0-tok)** | `oapi-codegen` + `sqlc` | `OpenAPI Generator` + **`jOOQ`** | `openapi-typescript` / `Orval` + **`Zod`** |
| **Mutation Testing** | `gremlins` | **`PITest`** | **`Stryker`** |
| **Cobertura + Tests** | `go test -race -coverpkg` | `JUnit 5` + **`JaCoCo`** | `Vitest --coverage` + `Playwright` |
| **Patrón común (invariante)** | *Zero-Token Until Violated* · *Shrinking Baseline* · *Canonical Example* · *Reverse MCP Antora Docs* · `go_prepare_pr` con firma humana | Idéntico | Idéntico |

---

### Acto 4 — Cierre de la Trilogía (12:30 – 14:00)
- **Jose (cierre)**: el futuro de la programación con IA local en Go no es prompts más largos ni modelos gigantes en la nube, sino **mejores guardarraíles deterministas, documentación viva sin *drift* y transparencia total** en 12 GB de VRAM.


---

## 🎬 Versión Final v3 Renderizada (100% Clips Reales + Capítulo Honesto v2 — 12:51)

- **Master 1080p:** `youtube/07-post/output/video7_gojig_part3_1080p.mp4` (`12.86 min`, `118.9 MB`, `1920x1080` H.264 25fps + AAC 48kHz stereo, 0.06s A/V delta)
- **Evidencia real enlazable desde el blog:** `gojig/sandboxes/10_sagas/proxy_mcp_inspector.html` (`156 KB`, Pasos 1 → 7 reales del proxy `:8001` + `MCP_WIRE_LOG`)

### Capítulos exactos para la descripción de YouTube
```text
00:00 — Episodio 07 · Transparencia Total, Documentación Viva y Parte 3
00:18 — Apertura · La paradoja de automatizar demasiado bien
00:43 — go_explain_harness · Introspección viva sin READMEs obsoletos
01:06 — Dashboard HTML autocontenido (-explain-format=html)
01:27 — Dogfooding · El Doble Candado anti-drift
01:54 — Iteración real sobre 01_task_service, 02_http_api, 03_concurrency y 04_clean_arch
02:35 — Inversión de control MCP -> LLM + Doble Audiencia
03:07 — Punto de inflexión · De documentar a entregar en Parte 3
03:27 — Portal Antora (10 componentes) · rules.adoc Executable ADRs + Buscador Lunr
03:55 — Por qué las Sagas necesitan contratos estrictos (OpenAPI + AsyncAPI MQTT + SQL)
04:28 — Paso 1 EN VIVO (sin guardarraíles) · Qwen 3.5 9B alucina import, mete *sql.DB e inventa columnas
05:00 — Paso 1b EN VIVO (MCP gojig) · ruleguard caza openapiFirstRoutes y revierte vía Git
05:25 — Paso 2 EN VIVO (Pregunta humana 1) · Qwen lee contratos y clava domain/saga.go puro
05:52 — Paso 3 EN VIVO · Qwen crea service/orchestrator.go con los 7 tópicos MQTT (y falla el import)
06:19 — Paso 4 EN VIVO · Lo bueno: Qwen encadena 4 rondas autónomas con go_verify_and_autofix hasta Clean: true
06:47 — Paso 5 EN VIVO · Revisión humana (stubs + select moneda-al-aire) + go vet caza string(int64)
07:12 — Paso 6a EN VIVO · service/orchestrator.go de 89 líneas: puertos reales, Clean: true y Audit PASS
07:39 — Paso 6c EN VIVO · Deadlock real de sync.Mutex cazado y resuelto en 54.8s -> go test -race PASS
08:08 — Proxy :8001 + MCP_WIRE_LOG · Mensajes HTTP y JSON-RPC 2.0 100% reales (en sandboxes/10_sagas/)
08:40 — Antora [glossary] + búsqueda unificada + modo no destructivo (-doc-module=tech) + -human
09:12 — Entrega verificada · go_prepare_pr + traza JSON-RPC real (firma humana obligatoria)
09:42 — Balance honesto en 12 GB VRAM: lo bueno, lo malo y las mejoras v2 de gojig
10:37 — Prueba A/B v2 EN VIVO (45.6s) · 4.139 vs 5.762 tok, 0 read_file, anti_stubs.go -> STATUS: PASS
11:23 — Cómo replicar el patrón neuro-simbólico de gojig en Java/Spring y React/TypeScript
12:03 — Cierre de la trilogía · 21 Tools MCP, 11 Playbooks, 23 Guardarraíles, 10 Sandboxes
```
