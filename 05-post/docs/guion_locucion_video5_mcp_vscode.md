# Guion Completo y Locución: Agente Neuro-Simbólico en Go (MCP + VS Code Web)

**Producción:** Equilibristas de Golang (Episodio 05)  
**Personajes:**
- **Jose:** Conductor, desarrollador y divulgador técnico.
- **Jarvis:** Asistente IA holográfico (voz analítica y formal).

---

## 🌌 ESCENA 0: PRÓLOGO CINEMATOGRÁFICO "STAR WARS OPENING CRAWL"
*(Efecto 3D con Blender: letras amarillas en perspectiva fugándose en un mar de estrellas.)*

```text
EPISODIO V: EL DESPERTAR DE LOS GUARDARRAÍLES

Hace no mucho tiempo, en un repositorio no tan lejano...

La galaxia del desarrollo de software ha sucumbido ante el imperio
de los Grandes Modelos de Lenguaje. Ingenieros de todo el mundo
vuelcan cientos de miles de tokens en ventanas de contexto colosales,
sólo para modificar tres líneas de código.

Los agentes de fuerza bruta alucinan paquetes imaginarios,
rompen contratos de interfaces y ocultan sus propios errores
bajo el velo del identificador en blanco.

Pero en los confines del código abierto, la resistencia de Golang
se alza con una nueva doctrina: la arquitectura Neuro-Simbólica.
Uniendo el Protocolo MCP, modelos locales de decisión,
búsqueda de paquetes en tres niveles y la batería implacable
de los guardarraíles del compilador.

Hoy abrimos las puertas de VS Code Web para presenciar
el equilibrio perfecto entre la inferencia probabilística
y la certeza determinista...
```

---

## 🎙️ ESCENA 1: INTRODUCCIÓN Y DIAGNÓSTICO
*(Plano frontal de Jose. En pantalla aparece el título: "Agente Neuro-Simbólico: Fin a la Fuerza Bruta de Tokens".)*

**Jose:**  
"¡Muy buenas a todos, gophers y equilibristas de Go! Bienvenidos a la quinta entrega de nuestra serie técnica.

En las sesiones anteriores vimos cómo construir una neurona artesanal en Go puro, cómo llevar la inferencia visual a 60 fotogramas por segundo con Ebiten y hasta cómo compilar para silicio libre en placas RISC-V con ensamblador RVV.

Pero hoy nos enfrentamos a un reto que afecta de lleno a nuestro día a día como desarrolladores: los agentes de código autónomos.

Seguro que habéis probado herramientas como Cursor, Devin o Claude Engineer. Y seguro que habéis vivido esa frustración: le pides añadir un campo a un struct, y el agente vuelca un archivo de mil líneas entero, borra comentarios, pierde imports esenciales o, peor aún, inventa funciones de librerías que no existen.

La fuerza bruta no escala. Volear cien mil tokens para cambiar tres líneas es un desperdicio económico y computacional. En Equilibristas de Golang creemos que la IA generativa solo debe actuar allí donde el software determinista no llega.

Y para demostrarlo, hoy os traemos el proyecto `sandbox/golang/mpc`: un Agente Neuro-Simbólico escrito íntegramente en Go, que implementa de forma nativa el Model Context Protocol, y que corre completamente en local apoyado en nuestra GPU Intel Arc y en un entorno automatizado con VS Code Web."

---

## 🏗️ ESCENA 2: ARQUITECTURA SISTEMA 1 Y SISTEMA 2
*(Entra tarjeta gráfica animada mostrando la división cognitiva: Clef-Flash, gopls MCP, Qwen-Coder y Guardarraíles.)*

**Jose:**  
"La arquitectura de nuestro agente se basa en la teoría de procesos duales de Daniel Kahneman: pensar rápido y pensar despacio.

Por un lado tenemos el **Sistema 1 (enrutamiento)**: en nuestras primeras pruebas usamos `Clef-Flash` (9B en Vulkan con `llama.cpp`) para clasificar en menos de 100 ms si la tarea crea, modifica o renombra código. Pero como este vídeo también va de **exprimir una GPU doméstica de 12 GB (Intel Arc B580)**, medimos el coste real en VRAM: `Clef 9B` consume ~6,8 GB solo para 5 micro-decisiones. Por eso en el código dejamos `Clef` opcional (`CLEF_ENDPOINT=qwen`) y comprobamos también qué pasa si apagamos Clef para subir a `Qwen 14B` vs. quedarnos con **`Qwen 2.5 Coder 7B INT4` solo (`4,2 GB`)**, dejando ~6–7 GB de VRAM libres y cero `CL_OUT_OF_RESOURCES` en el día a día.

Por otro lado, tenemos el **Context Provider**: el servidor de lenguaje oficial de Go, `gopls`, más el AST nativo (`go/parser`, `go/types`), que nos dicen de forma matemática qué símbolos existen, dónde se usan y qué contratos exportan los paquetes hermanos. Cero tokens gastados.

Y solo cuando el contexto está quirúrgicamente delimitado, entra en acción el **Sistema 2**: **`Qwen 2.5 Coder 7B INT4`** en nuestra Intel Arc B580 bajo OpenVINO (conectado a **Continue.dev** mediante nuestro micro-proxy Go `ovms-tool-proxy` de 0 MB VRAM + evaluador determinista de llamadas MCP). No reescribe repositorios a ciegas: aplica parches quirúrgicos tolerantes a espacios en blanco y, si el modelo devuelve un snippet suelto sin `package`, `patch.go` lo añade limpiamente sin machacar el archivo.

Y antes de dar por bueno cualquier cambio, una batería implacable de **11 herramientas deterministas de Go** analiza el código."

---

## 🌐 ESCENA 3: EL ENTORNO VS CODE WEB Y LA BÚSQUEDA EN 3 NIVELES
*(Transición a clip en alta definición grabado sobre VS Code Web con Playwright. Jose pasa a PiP.)*

**Jose:**  
"Para hacer este sistema visual, reproducible y cómodo de utilizar, hemos cambiado nuestro entorno de desarrollo y grabación: ahora utilizamos **VS Code Web** levantado localmente con `code serve-web`. 

Y además, para capturar cada interacción con total nitidez a 1080p, hemos creado un grabador con Playwright y Chromium sin cabeza que automatiza los clips de demostración. Vamos a verlo en acción con una de las mayores novedades del agente: el subsistema de búsqueda en tres niveles.

### Nivel 1: Descubrimiento Inteligente de Librerías
Imaginad que le pedimos al agente: *'Quiero implementar un rate limiter para limitar peticiones HTTP en mi API'*.
Tradicionalmente, un LLM intentaría alucinar una librería o pedirte que la pegues tú. Aquí, el agente invoca la herramienta MCP `go_discover_package`.
En pantalla veis cómo ejecuta un motor local BM25 con trigramas sobre el catálogo curado de Awesome-Go y subrepositorios oficiales de Go, combinándolo con GitHub API y filtrando únicamente paquetes con licencias de código abierto permisivas como MIT o Apache 2.0. En milisegundos localiza la librería estándar de la industria: `go.uber.org/ratelimit`.

### Embeddings Semánticos Locales
Para consultas conceptuales complejas, el agente cuenta con un contenedor local de embeddings densos con `bge-large-en-v1.5`. Pero lo fascinante es que si apagas el contenedor, el agente conmuta de forma transparente a un motor semántico puro en Go que resuelve la similitud coseno con BM25 en apenas **64 microsegundos**, sin depender de Docker ni GPUs.

### Nivel 2: Inspección Quirúrgica de AST
Una vez descubierto el paquete, ¿cómo evitamos que el LLM invente métodos alucinar una API?
Aquí entra `go_inspect_package`. El agente descarga de forma efímera la librería a la caché de Go, parsea su AST con `go/parser` y extrae única y exclusivamente las firmas públicas exportadas que coinciden con nuestro objetivo. En pantalla veis el esqueleto generado: el constructor `NewLimiter` y el método `Take`. Ese contrato exacto se inyecta en el prompt. Cero alucinaciones.

### Búsqueda Relativa en Workspace
Y para adaptar el cambio a la estructura existente del proyecto, la herramienta `go_search_relative_code` analiza el grafo de declaraciones alrededor de nuestro tipo de dominio, en este caso `APIGateway`, localizando interfaces y helpers afines sin escanear archivos innecesarios."

---

## 🛡️ ESCENA 4: LAS 11 HERRAMIENTAS GO DEL EMBUDO (`15_golang_tools`) Y EL MODO `-human`
*(Pantalla dividida: Terminal en VS Code Web ejecutando clips cortos rojo → verde de `equilibristofgo/sandbox/15_golang_tools/` — cada carpeta incluye su propio mini-guion de 20–30 s — y diagrama de guardarraíles activándose secuencialmente.)*

**Jose:**  
"Antes de ver el servidor MCP trabajando en piloto automático, quiero detenerme en **el verdadero secreto de por qué un 7B local puede competir con modelos gigantes en Go**: el ecosistema determinista del propio lenguaje. Hemos preparado 11 demos autocontenidas en `equilibristofgo/sandbox/15_golang_tools/` para que podáis probar cada herramienta en 10 segundos y entender qué papel cumple dentro del MCP:

1. **`01_gopls_lsp`:** referencias exactas y `gopls rename` sobre el AST a **0 tokens**.
2. **`02_go_ast_types`:** compresión de paquetes hermanos (`/* body omitted */`) y `go/types.MissingMethod` para generar firmas faltantes a **0 tokens**.
3. **`03_goimports`:** limpieza automática de imports huérfanos/faltantes y `gofmt` tras cada parche en `patch.go`.
4. **`04_go_vet`:** caza defectos que sí compilan (`copylocks` al pasar un `sync.Mutex` por valor, `lostcancel`).
5. **`05_ssa_nilness`:** análisis SSA estático que demuestra desreferencias a `nil` antes de correr los tests.
6. **`06_fieldalignment`:** auditoría de *padding* en structs de 64 bits (`24B → 16B`, -33% RAM).
7. **`07_race_leaks`:** `go test -race` + verificación de `runtime.NumGoroutine()` contra fugas.
8. **`08_delve_dlv`:** snapshots efímeros vía `dlv rpc2` (`go_debug_snapshot`) que capturan variables locales (`discount = 0`) en un fallo lógico.
9. **`09_golangci_ruleguard`:** **El Embudo y las Paredes** — reglas AST dinámicas `.clef/*.go` a 0 tokens hasta que el modelo viola un patrón.
10. **`10_gremlins_mutation`:** *mutation testing* que caza tests "de mentira" mutando `m.Count--` a `m.Count++` en 120 ms.
11. **`11_fuzz_and_escape`:** `go test -fuzz` (2,5 millones de ejecuciones en 2 s) y `-gcflags="-m"` para detectar escapes al heap.

Y si no queremos consumir ni un solo vatio de GPU, tenemos el flag `-human`: el agente prepara el contexto quirúrgico en `.clef_human_prompt.md`, nosotros editamos 2–3 líneas en VS Code Web y el Embudo valida, formatea y sella el commit automáticamente.

---

## 🧱 ESCENA 4B: EL EMBUDO EN ACCIÓN — CONTINUE.DEV + 12 PATRONES GOF + ESCALADO REAL
*(Guion detallado completo en [escena_embudo_paredes_gof.md](./escena_embudo_paredes_gof.md). Entra slide de Continue.dev + `ovms-tool-proxy` en `:8001` y clips 1080p en VS Code Web.)*

**Jose:**  
"Con esas 11 herramientas conectadas a **Continue.dev** mediante `go-clef-agent -serve-mcp` y nuestro proxy Go `ovms-tool-proxy` (0 MB de VRAM extra + validador determinista de argumentos MCP), sometimos a **`Qwen 2.5 Coder 7B INT4`** a tres pruebas de fuego reales:
- **12/12 patrones de *Head First Design Patterns*** (`01_strategy` a `12_composite`) + pack genérico `.clef/gof_generic.go` con **0 falsos positivos**.
- **Pet Clinic (`08_pet_clinic/`, 4 paquetes):** `gremlins` **26/26 (100%)** y la curva de contexto quirúrgico bajando de **52.410 → 4.088 tokens (-92,2%)**.
- **Online Store (`09_online_store/`, 6 paquetes, 20 compradores concurrentes `-race`):** **-27,1% menos tokens brutos siendo un 50% más grande**, a **\$0.00 de API** frente a ~\$0.10–\$0.18 en un modelo frontera en la nube."

---

## 🤖 ESCENA 5: DIÁLOGO CON JARVIS (EL ORBE HOLOGRÁFICO)
*(Plano dual: Jose a la izquierda; el orbe pulsante reactivo de Jarvis a la derecha.)*

**Jarvis:**  
"Fascinante despliegue, Jose. Sin embargo, el protocolo MCP fue diseñado inicialmente por Anthropic con SDKs en TypeScript y Python. ¿Qué ventajas reales aporta reescribir un agente completo y el servidor MCP en Go nativo?"

**Jose:**  
"La primera ventaja es la inmediatez: tiempo de arranque casi instantáneo y una huella de memoria minúscula. Concurrencia nativa gestionando las conexiones JSON-RPC sobre stdio con goroutines y canales. Pero sobre todo: estar dentro de Go nos da acceso nativo a las librerías del compilador: `go/parser`, `go/types`, `gopls` y `golang.org/x/tools`. En Python tendrías que parsear la salida de terminales externas con expresiones regulares frágiles; aquí interactuamos con el AST en memoria."

**Jarvis:**  
"Comprendo la pureza arquitectónica. No obstante, al someter cada cambio a gopls, vet, nilness, fieldalignment y al race detector, ¿no corremos el riesgo de crear un pipeline excesivamente rígido donde el modelo quede atrapado en bucles de autocorrección infinitos?"

**Jose:**  
"Es un riesgo real, y por eso hemos implementado tres salvaguardas:
Primero, nuestro parser de parches en `patch.go` tolera variaciones de espacios en blanco y tabs típicas de los modelos pequeños.
Segundo, hay un límite estricto de reintentos y un **Stagnation Breaker** que corta tras 2 rondas con el mismo error idéntico para no quemar tokens.
Y tercero, la transacción Git: antes de tocar nada se hace un stash automático. Si tras los intentos el código no compila o no pasa los tests al 100%, el agente hace un rollback limpio y te devuelve el workspace intacto. Nunca dejamos un repositorio en estado roto."

**Jarvis:**  
"Una última cuestión: ¿por qué elegir VS Code Web sobre un navegador en lugar del entorno de escritorio tradicional para vuestras grabaciones y flujos de trabajo?"

**Jose:**  
"Por puro determinismo y desacoplamiento. Al correr sobre `code serve-web`, podemos automatizar la navegación con Playwright en resolución exacta de 1080p, sin depender del gestor de ventanas del sistema operativo, permitiendo generar demostraciones automáticas con un solo comando en `record_vscode_clip.py`."

---

## 🏁 ESCENA 6: CIERRE Y CONCLUSIONES
*(Plano frontal de Jose. Aparecen tarjetas con el enlace al repositorio y al blog.)*

**Jose:**  
"En resumen, amigos: los modelos de lenguaje son extraordinarios para razonar sobre intenciones, pero pésimos compiladores. El secreto de los agentes de software maduros no está en hacer ventanas de contexto de un millón de tokens, sino en rodear a un **7B local** de **11 herramientas deterministas de Go** que hagan el trabajo pesado.

Tenéis todo el código disponible en GitHub:
- El agente MCP y los **9 sandboxes** (incluidos los 12 patrones GoF, Pet Clinic y Online Store) en `sandbox/golang/mpc`.
- Las **11 demos autocontenidas** (una por herramienta, listas para ejecutar rojo → verde) en `equilibristofgo/sandbox/15_golang_tools`.
- Y la guía + scripts de grabación en VS Code Web (`record_vscode_clip.py`).

Y en el próximo episodio (`06-post`) abriremos la Parte 2: cómo exprimir aún más una GPU de 12 GB con `llama.cpp`/Vulkan, evaluadores ligeros en CPU como **Ranger-Mini 0.6B** y benchmarks comparados.

Si os ha gustado este enfoque neuro-simbólico, dejad un buen like, suscribíos al canal, y pasaos por el blog en equilibristofgo.github.io para leer el artículo técnico en detalle.

¡Nos vemos en el siguiente código, equilibristas!"

