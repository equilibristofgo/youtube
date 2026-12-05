# Escena 3.4: El Embudo y las Paredes — Enseñando Patrones GoF a un 14B sin Inflar el Prompt

**Anexo a:** [guion_locucion_video5_mcp_vscode.md](./guion_locucion_video5_mcp_vscode.md) y [escaleta_agente_mcp_vscode_web.md](./escaleta_agente_mcp_vscode_web.md)  
**Evidencias reales y trazas MCP:** `sandbox/golang/mpc/sandboxes/07_design_patterns/`  
- [01_strategy/EVIDENCE.md](/home/jose/workspace/sandbox/golang/mpc/sandboxes/07_design_patterns/01_strategy/EVIDENCE.md) (`mcp_calls.jsonl`)  
- [02_decorator/EVIDENCE.md](/home/jose/workspace/sandbox/golang/mpc/sandboxes/07_design_patterns/02_decorator/EVIDENCE.md) (`mcp_calls.jsonl`)  
- [03_state/EVIDENCE.md](/home/jose/workspace/sandbox/golang/mpc/sandboxes/07_design_patterns/03_state/EVIDENCE.md) (`mcp_calls.jsonl`)

---

## 🎯 Idea Fuerza (Visual: Diagrama de Embudo vs. Prompt Gigante)

*(Entra tarjeta gráfica: a la izquierda un System Prompt de 200 líneas con "usa Strategy, usa Decorator, no hagas switch..." quemando tokens en cada llamada; a la derecha un Embudo con paredes `.clef/*.go` que cuestan **0 tokens** mientras el modelo lo haga bien y solo disparan un mensaje prescriptivo cuando el AST viola el patrón.)*

**Jose:**  
"Hasta ahora hemos visto guardarraíles de corrección: que compile, que no haya data races ni punteros nulos. Pero cualquier ingeniero senior sabe que el código generado por un LLM puede compilar, pasar los tests... y aun así ser **horrible de mantener**.

El error clásico es meter un libro de arquitectura en el *system prompt*. Un modelo local de 14 billones de parámetros como `Qwen-Coder` se satura, lo ignora a los tres turnos y encima te cobra esos tokens en cada inferencia.

Nuestra solución la llamamos **El Embudo y las Paredes**: cero tokens de arquitectura en el prompt. En su lugar, codificamos nuestras preferencias y patrones de diseño en reglas dinámicas de `ruleguard` dentro de `.clef/*.go` y las añadimos sobre la marcha mediante nuestra herramienta MCP `go_add_style_rule`. Si el modelo lo hace bien, coste cero. Si cae en un anti-patrón, choca contra una pared prescriptiva que le dice exactamente qué patrón usar."

**Jarvis (Orbe):**  
"Interesante, Jose. Pero una cosa es prohibir `time.Now()` y otra muy distinta guiar a un modelo local de 14B para implementar patrones clásicos de *Head First Design Patterns*. ¿De verdad funciona en la práctica o el modelo acaba atrapado en bucles infinitos?"

**Jose:**  
"No te lo cuento: te lo demuestro con **trazas reales del servidor MCP** sobre tres patrones clásicos de *Head First*: **Strategy**, **Decorator** y **State**."

---

## 🖥️ Slide Previa al Clip: ¿Cómo Habla el Chat del IDE con Nuestro MCP Local?

*(Tarjeta técnica / Slide 16:9 antes de entrar al clip de VS Code Web: diagrama `Desarrollador → Chat IDE (Roo Code / Continue) → MCP stdio (go-clef-agent) → Clef 9B + gopls + Qwen 14B + ruleguard + gremlins`.)*

**Jose:**  
"Antes de ver el clip en vivo dentro de VS Code Web, un detalle de ingeniería real que os va a ahorrar horas si montáis esto en casa con modelos locales:

- Nuestro servidor `go-clef-agent -serve-mcp` habla el estándar **MCP por stdio**, así que se conecta directo a **Continue.dev** (y también a Roo Code o Cursor).
- **El truco de 0 MB de VRAM (`ovms-tool-proxy`):** `qwen-2.5-coder` en OVMS devuelve las llamadas a herramientas como bloques ```` ```json ```` en texto plano, pero **Continue.dev** espera `tool_calls` nativos en formato OpenAI. En lugar de levantar un segundo modelo pesado en GPU, pusimos delante un micro-proxy en Go puro de ~120 líneas (`bin/ovms-tool-proxy` en el puerto `:8001`) que promociona ese JSON a `tool_calls` SSE estándar al vuelo.
- Resultado: **100% Qwen 2.5 Coder en OVMS** sin gastar un mega extra de VRAM, y en cuanto Continue dispara la llamada MCP (`implement_go_feature` o `go_add_style_rule`), quien toma el mando es nuestro **Embudo determinista en Go**."

---

## 🦆 Clip 1: Strategy (*SimUDuck*) — De `switch d.Kind` a Estrategias en Runtime

*(Pantalla: Terminal + VS Code Web mostrando `sandboxes/07_design_patterns/01_strategy/`.)*

**Jose:**  
"En el **Acto 1**, le pedimos a `Qwen-Coder` vía MCP `implement_go_feature` un requisito puramente de negocio, sin mencionar la palabra *Strategy*: añadir `Fly()` y `Quack()` para patos `mallard`, `rubber` y `decoy`. En **23,8 segundos**, Qwen cumple y todo está en verde... usando dos `switch d.Kind` monolíticos.

En el **Acto 2**, hago mi papel de arquitecto `-human` y llamo al MCP `go_add_style_rule` en **0,16 segundos** para crear `.clef/gof_strategy.go` con la regla `noSwitchOnDuckKind`: prohíbe `switch $d.Kind` fuera de los tests y sugiere inyectar `FlyBehavior` y `QuackBehavior`. `ruleguard` intercepta al instante las líneas 16 y 28 de `duck.go` con coste **0 tokens**.

En el **Acto 3**, al pasar de nuevo por el embudo, vemos dos cosas clave de la vida real:
- En un primer intento, Qwen comete un error de tipado en un parámetro y tras 6 rondas entra el **Rollback Transaccional**, dejando el repositorio intacto.
- Al acotar el objetivo, en **54 segundos** Qwen elimina todos los `switch` y genera un **Strategy idiomático en Go** con tipos función (`type FlyBehavior func() string`), constructores y `SetFlyBehavior(FlyRocketPowered)`.
- Y ojo al remate: nuestro paso de **Mutation Testing con `gremlins`** señaló 3 mutantes sin cubrir justo en `Display()`, donde Qwen había dejado un `strings.Split(d.Fly(), " ")[2]` propenso a *panic*. Lo blindamos y cerramos con **100% de eficacia de tests (4 de 4 mutantes eliminados)**."

---

## ☕ Clip 2: Decorator (*Starbuzz Coffee*) — De `[]string` Hardcodeado a Composición Apilable

*(Pantalla: Diff antes/después de `sandboxes/07_design_patterns/02_decorator/coffee.go`.)*

**Jose:**  
"Repetimos el experimento con *Starbuzz Coffee*. Sin mencionar *Decorator*, Qwen tarda **29,6 segundos** en añadir `Condiments []string` y un `switch` de strings en `Order.Cost()`.

Instalamos la pared `noStringlyTypedCondiments` vía MCP en **0,11 segundos** (`for _, $c := range $o.Condiments`). `ruleguard` bloquea la línea 38 y el embudo empuja a Qwen hacia la interfaz `Beverage` con decoradores apilables: `NewWhip(NewMocha(NewMocha(NewHouseBlend())))` — doble mocha con nata, 164 céntimos exactos, 0 violaciones de `ruleguard` y **100% en `gremlins` (6 de 6 mutantes eliminados)**."

---

## 🍬 Clip 3: State (*Gumball Machine*) — El Golpe Maestro de `gremlins`

*(Pantalla: Terminal con la salida real en rojo/verde de `gremlins unleash` sobre `03_state/gumball.go`.)*

**Jose:**  
"Y guardamos lo mejor para el final: la máquina de chicles del capítulo 10. En el Acto 1, Qwen escribe su máquina con `switch m.StateName`. Compila, pasa `go vet`, pasa `go test -race`... **pero `gremlins` detiene el pipeline en seco con 3 mutantes vivos (`LIVED`)**:
- Mutó `if count <= 0` a `if count < 0` y los tests pasaron.
- **Mutó `m.Count--` a `m.Count++`** — ¡la máquina *creaba* chicles al venderlos y los tests seguían en verde!
- Mutó `if m.Count == 0` a `if m.Count != 0` y nadie se enteró.

Instalamos la pared `noSwitchOnMachineState` vía MCP (`0,10s`) y Qwen refactoriza a un **Patrón State estilo Flyweight en Go** (`NoQuarterState`, `HasQuarterState`, `SoldOutState`, 0 `switch`). Además, por el camino cazamos en directo un límite real de `Clef-Flash` (su `batch size` de 512 tokens al recibir demasiados diagnósticos juntos) y lo resolvimos en 5 líneas truncando el estado de clasificación en `internal/decision/client.go`.

Con un toque final `-human` de 3 líneas de delegación y ordenando los campos del struct como pidió `fieldalignment` (bajando de 24 a 16 bytes de punteros), el resultado final pasa **todo**: `ruleguard`, `golangci-lint`, `go vet`, `go test -race` y **`gremlins` al 100% (6 de 6 mutantes eliminados)**."

**Jarvis (Orbe):**  
"Impresionante, Jose. Además me gusta que no hayáis ocultado los rollbacks ni el ajuste del batch size de Clef. Pero tengo dos dudas críticas: primero, ¿qué pasa si estas reglas `.clef` solo sirven para `Duck` y `Condiments`? ¿No acabas teniendo falsos positivos al generalizarlas? Y segundo, ¿escala esto a patrones con concurrencia o desacoplamiento como **Observer**, **Singleton** o **Command**?"

**Jose:**  
"¡Justo ahí es donde se demuestra si el embudo es de juguete o de producción! Hemos ampliado el experimento a **Observer**, **Singleton** y **Command** — y además hemos montado un **pack genérico** en `generic_rules/.clef/gof_generic.go` con su propio test de **Precisión vs. Recall**:

- **Observer (*Weather Station*):** Qwen acopló `w.MaxTemp` dentro de `WeatherStation`. Tras inyectar la pared vía MCP (`0,16s`), refactorizó en **29 segundos** y **0 ediciones humanas** al patrón Observer completo (`Register`/`Remove`/`Update`) con **100% en `gremlins` (5/5 Killed)**, matando incluso un mutante que invertía `observer == o` por `observer != o` en `Remove`.
- **Singleton (*Chocolate Boiler*):** La joya de la concurrencia. El singleton perezoso (`if instance == nil`) pasaba `go test` en verde, pero reventaba con `WARNING: DATA RACE` bajo `-race` y disparaba nuestra regla `preferSyncOnceForSingleton`. Al migrar a `sync.Once` + `sync.Mutex`, Qwen cayó en un clásico de Go: **deadlock por mutex no reentrante** (`Fill()` llamando a `IsEmpty()` bajo el mismo lock). Con 3 líneas `-human`, 32 goroutines concurrentes pasan `go test -race` con **0 data races**.
- **Command (*Home Automation Remote*):** De un `switch action` acoplado a `Light`/`Fan`, la pared `noSwitchOnRemoteAction` llevó a Qwen (`41,1s`, **0 ediciones humanas**) a crear la interfaz `Command` + `Undo()` y devolver `error` en `SetCommand`, matando **10 de 10 mutantes en `gremlins`**.

Y sobre los **falsos positivos**, aplicamos una arquitectura en dos capas:
1. **Reglas genéricas conservadoras (`gof_generic.go`):** usan forma estructural (≥3 `case`, `for range []string` + `switch`, llamadas secuenciales `Update/Notify` sobre 2 campos distintos), tipos reales con `go/types` y exclusiones explícitas por rol (`parser.go`, `factory.go`, `cli.go`, `_test.go`). Resultado en nuestro banco de pruebas: **6/6 Recall y 0 falsos positivos** en todos los sandboxes.
2. **Reglas quirúrgicas de dominio (`go_add_style_rule`):** las añades sobre la marcha cuando cazas un vicio específico de tu proyecto.

Así es como un modelo local de 14B compite en arquitectura limpia con modelos diez veces más grandes: no a base de prompts infinitos, sino con **un embudo determinista, reglas sin falsos positivos y un humano poniendo las paredes adecuadas**."

---

## 🐾 Gran Final: Pet Clinic Hexagonal — Local (Intel Arc B580) vs. Modelo Frontera en la Nube (Gemini)

*(Tarjeta final de telemetría real sobre `sandboxes/08_pet_clinic/`: 4 paquetes `domain/`, `pricing/`, `repo/`, `service/` combinando Decorator + Strategy + Observer + Facade + `sync.RWMutex` bajo `arch_hexagonal.go` + `gof_generic.go` + `gremlins`.)*

**Jarvis (Orbe):**  
"Vale, Jose, los 12 patrones aislados están muy bien. Pero en una app real multi-paquete como la clásica **Pet Clinic**, ¿cuánto tarda de verdad, cuántos tokens gasta y cuánto costaría hacerla directamente con un modelo frontera como Gemini en la nube?"

**Jose:**  
"Hemos medido cada segundo y cada token con telemetría real en el servidor MCP sobre `sandboxes/08_pet_clinic/`:
- **Resultado técnico:** 4 capas en verde (`ruleguard` hexagonal + GoF genérico, `golangci-lint`, `go vet`, `go test -race` con 16 goroutines y **`gremlins` 26/26 Killed — 100% eficacia**).
- **En local (`Clef 9B` + `Qwen 2.5 Coder 7B INT4` bajo el alias `qwen-coder-14b` + toque `-human` en `service/`):**
  - *(Nota honesta de hardware: todos los benchmarks de los 12 patrones GoF, Pet Clinic y Online Store se ejecutaron en realidad con **`Qwen 2.5 Coder 7B INT4` (`4,2 GB`)** + **`Clef-Flash 9B Q4` (`5,7 GB`)** conviviendo dentro de los **12 GB de VRAM** de la Intel Arc B580 — lo que da todavía más mérito a los resultados.)*
  - Las 3 pasadas limpias sumaron solo **99 segundos y 12.712 tokens** (`repo/` salió en **1.237 tokens**).
  - Contando **todos** los reintentos y rollbacks reales (donde `gremlins` cazó `totalCents < 0` vs `<= 0` y donde Qwen tropezó con firmas cruzadas en `service/`), fueron **12 minutos 46 segundos y 140.758 tokens locales**... a **\$0.00 de API** (~0,005 € de electricidad en la Intel Arc B580).
- **Con un modelo frontera en la nube (tipo Gemini Pro / Neon) desde cero:**
  - Lo resolvería en **~1 minuto** (sin atascarse en el pegamento multi-paquete de `service/`), consumiendo unos **30k–50k tokens** totales, con un coste aproximado de **\$0.07 a \$0.13** por sesión completa.

---

### 💾 Sacándole Partido a los 12 GB de VRAM: ¿Compensa Gastar 6,8 GB en Clef-Flash?

*(Tarjeta técnica 16:9 de presupuesto de VRAM en Intel Arc B580 — 12 GB totales: barra apilada comparando `7B + Clef 9B` vs `14B + Clef 9B` vs `14B solo`.)*

**Jose:**  
"Y ya que este vídeo va también de **exprimir al máximo una GPU doméstica de 12 GB**, toca ser brutalmente honestos con la ingeniería real:
- `Qwen 2.5 Coder 7B INT4` (`4,2 GB`) + `Clef-Flash 9B` (`5,7 GB` + KV-cache ≈ `6,8 GB`) suman **~11,7 GB** → entran con calzador en 12 GB, sin margen para subir a `Qwen 14B` (`7,9 GB` + `2 GB` KV-cache = `9,9 GB`), porque `14B + Clef 9B` se va a **~16,7 GB** (imposible en 12 GB).
- Cuando miramos el código de `orchestrator.go`, resulta que **Clef-Flash 9B solo hacía 5 micro-clasificaciones de opción múltiple** (~50–200 tokens: crear/modificar/renombrar, elegir fichero, elegir símbolo, revisar diagnósticos y decidir si faltan tests).
- **Decisión de arquitectura y prueba empírica en 12 GB (sin filtros):**
  - Apagamos `clef-server` y enrutamos esas 5 decisiones directamente a Qwen (`CLEF_ENDPOINT=qwen`, `max_tokens: 32`, `temperature: 0`), liberando toda la GPU para probar el **`Qwen 2.5 Coder 14B INT4` real (`7,9 GB`)** en sesiones de trabajo reales sin grabación ni Playwright (`cache_size: 1`, `max_num_seqs: 1`).
  - **Resultado real en la Intel Arc B580 (12 GB):** el 14B dio un salto enorme en precisión (editó `duck.go` en `1-shot` limpio en 2.024 tokens), pero al encadenar tareas pesadas del día a día (`09_online_store/checkout/` seguido de `discount/`) saltó **`[GPU] clFinish, error code: -5 CL_OUT_OF_RESOURCES`** en OpenVINO OpenCL incluso con solo el 12,7% de la caché de 1 GB usada.
  - **Stack ganador oficial para el día a día en 12 GB:** **`Qwen 2.5 Coder 7B INT4` solo (`4,2 GB`, `CLEF_ENDPOINT=qwen`)**. Deja **~6–7 GB de VRAM libres** para sesiones largas en Continue sin un solo cuelgue... y hace **todavía más impactante** el resultado del vídeo: todo lo que habéis visto (12 patrones GoF, Pet Clinic y Online Store al 100% en `gremlins` y `-race`) lo resuelve un **7B INT4 local** gracias al Embudo.
- Y si queremos una capa extra de evaluación de calidad de llamadas MCP sin tocar la VRAM, añadimos en nuestro proxy Go (`ovms-tool-proxy`) un **validador determinista de esquema/argumentos (`0 ms`, `0 MB VRAM`)** + hook opcional para un juez ultraligero en CPU tipo **Ranger-Mini 0.6B** (~400 MB RAM, **0 MB VRAM**)."

---

*(Tarjeta de gráfica en pantalla: **Curva de Contexto Quirúrgico vs. Gasto Real** en `service/clinic.go`, frente a `15,353 bytes` del repo completo.)*

**Jose:**  
"Y aquí viene el experimento más revelador de toda la sesión. Al analizar por qué `service/` había quemado **52.410 tokens** en reintentos, aplicamos dos mejoras quirúrgicas al orquestador (`BuildSiblingPackageContracts`, `BuildSamePackageTestContext` y un `Stagnation Breaker` tras 2 rondas idénticas) y medimos cómo varía el contexto frente al código completo (`15.353 bytes`):
- **Nivel 0 (solo `clinic.go`, `330 B` = 2,1% del repo):** demasiado ciego → alucinaciones cruzadas → **52.410 tokens (`333,8s`)**.
- **Nivel 1 (+ esqueletos exportados de `domain`/`pricing`/`repo`, `2.945 B` = 19,2%):** 0 alucinaciones entre paquetes → **18.963 tokens (`93,2s`, -63,8%)**.
- **Nivel 2 (+ contrato TDD `clinic_test.go`, `4.918 B` = 32,0% del repo):** 0 errores de firmas ni de tests → **4.088 tokens (`21,95s`, -92,2% tokens y -93,4% tiempo)**.

Fijaos en la paradoja: **inyectar 4,6 KB de contexto quirúrgico (y constante aunque el proyecto crezca a 500 archivos) ahorró 48.322 tokens**. Ni fuerza bruta enviando el repo entero, ni contexto a ciegas: **el punto dulce exacto**.

Y para demostrar que eso escala de verdad, lanzamos un último proyecto **un 50% más grande**: **Online Store (`sandboxes/09_online_store/`, 6 paquetes, `20.088 bytes`, 7 patrones GoF y 20 compradores concurrentes bajo `-race`)**. Con el Contexto Quirúrgico Nivel 2 y el `Stagnation Breaker` activos desde el minuto cero:
- **4 paquetes salieron a la primera** (`domain`: `1.707 tok`, `payment`: `3.210 tok`, `inventory`: `3.405 tok`, `notify`: `5.085 tok`).
- El total bruto bajó de **140.758 tokens (`12m 46s`)** en Pet Clinic a **102.608 tokens (`9m 25s`)** en Online Store: **-27,1% menos tokens y -26,2% menos tiempo siendo un 50% más grande**, con **0 alucinaciones** al cruzar 5 paquetes hermanos en `checkout/` y **100% de cobertura de mutantes en `gremlins`**.

La conclusión honesta con la que cerramos este episodio es clara: **un modelo frontera en la nube gana en velocidad y pegamento multi-paquete por unos 10–18 céntimos; el agente neuro-simbólico local gana en privacidad total y coste marginal cero**. Pero el verdadero protagonista de ambos mundos es **el Embudo**: `gopls`, `ruleguard`, `-race` y `gremlins` convierten tanto a un 14B local como a un modelo frontera en ingeniería determinista verificable."

