# Escaleta Técnica y Plan de Producción: Agente Neuro-Simbólico en Go

**Correspondencia Blog:** `blog/content/posts/05-post.md`  
**Objetivo del Vídeo:** Demostrar cómo construir un agente autónomo de código en Go con MCP, búsqueda semántica en 3 niveles, guardarraíles estáticos y entorno de desarrollo en VS Code Web, sin despilfarrar tokens de LLM ni romper código.  
**Duración Estimada:** ~18-20 minutos.  
**Elenco / Voces:**
* **Jose (Avatar / Locución principal):** Ingeniero pragmatico y conductor de la sesión.
* **Jarvis (Orbe Holográfico / Voces Kokoro):** Copiloto socrático, inquisitivo, plantea dudas de arquitectura, costes y latencias.
**Elementos Visuales:**
* **Prólogo Espacial 3D (Blender):** Créditos inclinados estilo Star Wars sobre fondo estelar (El despertar de los Guardarraíles).
* **Clips Automatizados en VS Code Web (Playwright 1080p):** Tareas en vivo de `go_discover_package`, `go_inspect_package`, `go_search_relative_code` y modo `-human`.
* **Tarjetas Técnicas de Arquitectura & Código:** Diagrama Neuro-Simbólico (Sistema 1 + Sistema 2), AST de Go, Delve dlv rpc2.

---

## ⏱️ Estructura Temporal y Bloques de la Escaleta

### 🌌 Bloque 0: Prólogo Cinematográfico 3D (00:00 - 01:15)
* **Formato Visual:** Blender Headless Render en 1080p, texto amarillo con ángulo de 60º desvaneciéndose en campo de estrellas con música espacial orquestal y sonido de barrido.
* **Tema Narrativo:** *Episodio V: El Despertar de los Guardarraíles*. La tiranía de los contextos de 200k tokens, el delirio de los LLMs y la resistencia de los compiladores fuertemente tipados.
* **Transición:** Zoom rápido hacia el IDE / Avatar de Jose.

---

### 🎙️ Bloque 1: El Diagnóstico y el Enfoque Neuro-Simbólico (01:15 - 04:00)
* **Visual:** Jose en Fullscreen / Split con tarjeta de arquitectura.
* **Contenido:**
  1. ¿Por qué fallan Cursor, Devin y Claude Engineer en proyectos serios? La trampa de la fuerza bruta y el reescrito masivo de archivos.
  2. La división cognitiva de Daniel Kahneman:
     - **Sistema 1 (opcional):** `Clef-Flash` (9B en Vulkan) o enrutamiento directo por Qwen (`CLEF_ENDPOINT=qwen`) para liberar 6,8 GB de VRAM en GPUs de 12 GB.
     - **Sistema 2:** `Qwen 2.5 Coder 7B INT4` (`4,2 GB` en Intel Arc B580 bajo OpenVINO — stack ganador estable en 12 GB tras comprobar `CL_OUT_OF_RESOURCES` del 14B en sesiones encadenadas).
     - **Context Provider & 11 Herramientas Go:** catálogo ejecutable en `equilibristofgo/sandbox/15_golang_tools/` (`gopls`, `go/parser`+`go/types`, `goimports`, `go vet`, `nilness`, `fieldalignment`, `-race`+leaks, `dlv`, `golangci-lint`+`ruleguard`, `gremlins`, `fuzz`+`-gcflags="-m"`).
* **Intervención Jarvis (Orbe):** "¿Por qué no dejar que un modelo frontera como Claude 3.5 Sonnet lea todo el repositorio y decida él solo?" -> Jose rebate con latencia, coste de tokens y alucinaciones de imports.

---

### 🌐 Bloque 2: El Entorno VS Code Web y la Búsqueda en 3 Niveles (04:00 - 09:30)
* **Visual:** Grabaciones automáticas en VS Code Web (`code serve-web` en localhost:8088 vía Playwright en 1080p) + Jose PiP en esquina inferior derecha.
* **Escena 2.1 | Nivel 1: Descubrimiento Open-Source (`go_discover_package`) (04:00 - 05:45):**
  - Prompt del usuario en VS Code Web: *"Necesito un rate limiter para mi API HTTP"*.
  - Clip de VS Code Web lanzando la tarea: BM25 + Trigram Fuzzy Matcher sobre Awesome-Go y subrepositorios oficiales.
  - Filtro automático de licencias permisivas (MIT, Apache 2.0).
  - Cero tokens de Qwen gastados en encontrar la librería idónea (`go.uber.org/ratelimit`).
* **Escena 2.2 | Embeddings Semánticos Locales (05:45 - 07:00):**
  - Explicación del módulo `internal/embeddings/`: modelo denso `bge-large-en-v1.5` y el asombroso fallback en Go puro que resuelve similitud semántica en **64 microsegundos**.
* **Escena 2.3 | Nivel 2: Inspección Quirúrgica de AST (`go_inspect_package`) (07:00 - 08:30):**
  - ¿Cómo evitar que el LLM invente métodos que no existen en la librería descargada?
  - Clip en VS Code Web: descarga efímera a caché (`go mod download -json`), parseo AST con `go/parser` y extracción limpia de esqueletos públicos exportados (`NewLimiter`, `Take`).
  - Inyección del contrato exacto en el prompt.
* **Escena 2.4 | Búsqueda Relativa de Código (08:30 - 09:30):**
  - Módulo `WorkspaceRelativeSearcher` en `sandboxes/05_discovery_and_relative`.
  - Proximidad semántica y de tipos (`target_type: APIGateway`) para encontrar constructores y middlewares afines.

---

### 🛡️ Bloque 3: Batería de Guardarraíles Deterministas (09:30 - 14:00)
* **Visual:** Tarjeta animada de validación secuencial + Terminal integrado en VS Code Web.
* **Escena 3.1 | La Filosofía Zero-Token (09:30 - 11:00):**
  - **Satisfacción de Interfaces (`go/types.MissingMethod`):** Si falta un método en un struct, se autogenera la firma mediante AST con coste 0 tokens de LLM.
  - **SSA Nilness:** `golang.org/x/tools/go/analysis/passes/nilness` detecta desreferencias a puntero nulo antes de ejecutar los tests.
  - **Fieldalignment:** Eliminación de padding en structs de 64 bits para optimizar memoria.
* **Escena 3.2 | Concurrencia y Debugging en Runtime (11:00 - 12:30):**
  - **Race Detector (`go test -race`):** Auto-detección y reparación de colisiones de memoria en `sandboxes/03_concurrency` hacia operaciones atómicas (`sync/atomic`).
  - **Delve dlv rpc2:** Breakpoint efímero no bloqueante ante fallos en tests: captura del call stack y variables locales inyectadas en el prompt de reparación.
* **Escena 3.3 | El Modo "LLM Humano" (12:30 - 13:30):**
  - Demostración de `./bin/go-clef-agent -human`: el agente prepara el contexto exacto en `.clef_human_prompt.md`, el desarrollador escribe 2-3 líneas en VS Code Web y el pipeline valida y hace commit transaccional. Coste: **0 tokens de inferencia generativa**.
* **Escena 3.4 | El Embudo y las Paredes: Enseñando Patrones GoF a un 7B con `ruleguard` + `gremlins` (13:30 - 16:00):**
  - *Slide previa (IDE → MCP local):* `go-clef-agent -serve-mcp` conectado a **Continue.dev** (con barra lateral ensanchada `~740px` y `capabilities: [tool_use]`) gracias a nuestro proxy Go **`ovms-tool-proxy` (`:8001`, 0 MB VRAM extra + validador determinista de esquema MCP)**, con Roo Code como alternativa secundaria.
  - *Demos individuales de las 11 herramientas Go:* [equilibristofgo/sandbox/15_golang_tools/](file:///home/jose/workspace/equilibristofgo/sandbox/15_golang_tools/README.md) (cada carpeta con ejemplo rojo → verde y su guion de clip de 20–30 s).
  - *Principio Zero-Token until Violated:* en lugar de meter 200 líneas de arquitectura en el system prompt, las reglas viven en `.clef/*.go` (`ruleguard`) y `.golangci.yml` a **0 tokens** hasta que Qwen las viola.
  - *Demo real en 3 actos sobre `sandboxes/07_design_patterns/` (basado en Head First Design Patterns):*
    1. **Strategy (*SimUDuck*):** Qwen genera `switch d.Kind` (`23.86s`, compila y pasa tests). El humano inyecta `noSwitchOnDuckKind` vía MCP `go_add_style_rule` (`0.16s`). `ruleguard` intercepta las líneas 16 y 28 y Qwen refactoriza a `FlyBehavior`/`QuackBehavior` idiomáticos en Go (`54.06s`). `gremlins` detecta 3 mutantes `NOT COVERED` en un `strings.Split` peligroso de `Display()` → blindaje final a **100% Test Efficacy (4/4 Killed)**.
    2. **Decorator (*Starbuzz Coffee*):** Qwen mete `Condiments []string` + `switch` (`29.60s`). Pared `noStringlyTypedCondiments` vía MCP (`0.11s`) → Qwen migra a `Beverage` + decoradores apilables `NewWhip(NewMocha(NewMocha(NewHouseBlend())))` → **100% Test Efficacy (6/6 Killed)**.
    3. **State (*Gumball Machine*):** El golpe maestro de **Mutation Testing (`gremlins`)**: Qwen escribe un `switch m.StateName` que pasa `go vet` y `go test -race`, pero `gremlins` caza **3 mutantes vivos (`LIVED`)** incluyendo `m.Count--` mutado a `m.Count++` sin que ningún test se enterase. Tras inyectar `noSwitchOnMachineState` vía MCP y cerrar la transición con toque `-human` → Patrón State estilo Flyweight + `fieldalignment` (`24B → 16B`) + **100% Test Efficacy (6/6 Killed)**.
    4. **Catálogo completo 12/12 de *Head First Design Patterns* y Pack Genérico anti-falsos-positivos (`generic_rules/.clef/gof_generic.go`):** completados también **Observer**, **Singleton (`-race` + deadlock mutex)**, **Command**, **Factory Method**, **Adapter**, **Template Method**, **Facade**, **Proxy** y **Composite** — todos `ALL GREEN` (`ruleguard` local + genérico, `golangci-lint`, `go vet`, `go test -race`, `gremlins`), con **6/6 Recall y 0 falsos positivos** en el pack genérico.
    5. **Gran Final · Escalado Real (Pet Clinic 4 paq. vs. Online Store 6 paq.) + Comparativa Nube (Gemini):**
       - *Pet Clinic (`08_pet_clinic/`, 4 paq., `15.3 KB`):* `gremlins` **26/26 (100%)**, curva de contexto quirúrgico en `service/` (`52,410` → `18,963` → **`4,088` tokens**, **-92,2%**).
       - *Online Store (`09_online_store/`, 6 paq., `20.1 KB`, 7 patrones GoF + 20 compradores `-race`):* **4 paquetes a la primera** (`13,407` tok limpios / `102,608` brutos = **-27,1% menos tokens siendo un 50% más grande**), **\$0.00 API** vs. ~**\$0.10–\$0.18** en modelo frontera nube.
  - *Guion detallado:* [escena_embudo_paredes_gof.md](./escena_embudo_paredes_gof.md).

---

### 🤖 Bloque 4: El Gran Debate Técnico: Jose vs Jarvis (14:00 - 17:30)
* **Visual:** Plano compartido: Jose a la izquierda, Orbe pulsante reactivo de Jarvis a la derecha con ondas de audio.
* **Ronda de Preguntas de Jarvis:**
  1. **Jarvis:** *"Jose, el protocolo MCP fue impulsado principalmente por Anthropic en TypeScript y Python. ¿Qué ventajas reales ofrece reescribir un agente completo y el servidor MCP en Go nativo?"*  
     -> **Jose:** Rendimiento de inicio en frío, concurrencia ligera con goroutines sobre canales JSON-RPC, binario único estático desplegable en cualquier entorno y acceso directo al compilador `go/types` y `gopls`.
  2. **Jarvis:** *"¿No temes que al obligar al agente a pasar por gopls, vet, nilness, fieldalignment y race detector, el bucle de feedback sea demasiado estricto y el agente se quede atascado en bucles infinitos de reparación?"*  
     -> **Jose:** Explicación del matching tolerante a espacios en blanco en `patch.go`, el límite de reintentos y el rollback transaccional con Git Stash que restaura el estado limpio si no se llega al 100% de éxito.
  3. **Jarvis:** *"Muchos desarrolladores piensan que VS Code Web es solo un editor ligero en el navegador. ¿Por qué usarlo como entorno oficial de grabación y desarrollo para este proyecto?"*  
     -> **Jose:** Estandarización de la resolución (1080p exacto con Playwright), ausencia de dependencias de ventana local y capacidad de automatizar demostraciones repetibles y deterministas.

---

### 🎬 Bloque 5: Cierre, Conclusiones y Código Fuente (17:30 - 19:00)
* **Visual:** Jose en Fullscreen con enlaces en pantalla y tarjetas finales.
* **Contenido:**
  - Repaso de la visión: los agentes de código del futuro serán híbridos, con el compilador actuando como copiloto supervisor de la IA.
  - Enlaces al repositorio `sandbox/golang/mpc`, sandboxes listos para clonar y ejecutar.
  - **Ganchos hacia la Parte 2 (`06-post`):** dejar caer brevemente las preguntas que abriremos en el próximo episodio (sin desviar el foco de las herramientas Go de este vídeo):
    1. *¿Compensa gastar 6,8 GB de una GPU de 12 GB en Clef-Flash o es mejor dejarlo opcional y exprimir Qwen 14B tuneado?*
    2. *¿Qué pasa cuando llevas este embudo a un repo Go con 5 años de código legacy y 200 errores de golpe? (Baseline que solo encoge + minería de convenciones desde Git).*
    3. *Experimento A/B en vivo: Zero-Token vs. pasar las reglas de `ruleguard` como contexto al LLM.*
  - Llamada a la acción (suscripción, comentarios en el blog y feedback de la comunidad).

