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

Por un lado tenemos el **Sistema 1**: un modelo ligero y ultra-rápido, `Clef-Flash` de 9 billones de parámetros, corriendo en local sobre Vulkan con `llama.cpp`. En menos de 100 milisegundos y con un coste despreciable, este modelo clasifica la intención del programador: ¿necesita tests? ¿es una refactorización de renombrado? ¿requiere buscar librerías externas?

Por otro lado, tenemos el **Context Provider**: el servidor de lenguaje oficial de Go, `gopls`, que nos dice de forma matemática y exacta qué símbolos existen, dónde se usan y qué archivos se verán afectados. Cero tokens gastados.

Y solo cuando el contexto está quirúrgicamente delimitado, entra en acción el **Sistema 2**: `Qwen-Coder` de 14 billones de parámetros en nuestra GPU Intel Arc B580 bajo OpenVINO. Pero no reescribe archivos enteros: genera bloques mínimos de reemplazo, tolerantes a variaciones de espacios en blanco.

Y antes de dar por bueno cualquier cambio, una batería implacable de guardarraíles analiza el código."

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

## 🛡️ ESCENA 4: LOS GUARDARRAÍLES Y EL MODO "LLM HUMANO"
*(Pantalla dividida: Terminal en VS Code Web y diagrama de guardarraíles activándose secuencialmente.)*

**Jose:**  
"Una vez que el código es generado, no confiamos a ciegas. El agente activa una cadena de verificación determinista:

1. **Satisfacción de Interfaces:** Si el cambio modificó una interfaz, el compilador mediante `go/types.MissingMethod` detecta qué método falta y genera el stub de la firma en 0 tokens.
2. **SSA Nilness:** Mediante el análisis de asignación estática única, rastreamos el flujo de ejecución antes de lanzar los tests. Si existe la posibilidad matemática de desreferenciar un puntero nulo, el parche se rechaza de inmediato.
3. **Fieldalignment:** Comprobamos que el padding en memoria de 64 bits esté optimizado.
4. **Detector de Fugas de Goroutines y Race Detector:** Ejecutamos `go test -race`. Si dos goroutines colisionan en memoria, el agente guía la corrección hacia primitivas seguras como `sync/atomic`.
5. **Delve Runtime Snapshots:** Si un test unitario falla, Delve inyecta un breakpoint efímero de un solo disparo en la línea del error, extrayendo las variables locales en tiempo de ejecución para explicárselas a Qwen-Coder.

Y si no queremos consumir ni un solo vatio de GPU, tenemos el flag `-human`. El agente nos prepara el archivo de prompt con todos los contratos de AST, nosotros escribimos las dos líneas en VS Code Web, y el agente se encarga de pasar los tests, aplicar `goimports` y sellar el commit de Git automáticamente."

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
Segundo, hay un límite estricto de reintentos.
Y tercero, la transacción Git: antes de tocar nada se hace un stash automático. Si tras los intentos el código no compila o no pasa los tests al 100%, el agente hace un rollback limpio y te devuelve el workspace intacto. Nunca dejamos un repositorio en estado roto."

**Jarvis:**  
"Una última cuestión: ¿por qué elegir VS Code Web sobre un navegador en lugar del entorno de escritorio tradicional para vuestras grabaciones y flujos de trabajo?"

**Jose:**  
"Por puro determinismo y desacoplamiento. Al correr sobre `code serve-web`, podemos automatizar la navegación con Playwright en resolución exacta de 1080p, sin depender del gestor de ventanas del sistema operativo, permitiendo generar demostraciones automáticas con un solo comando en `record_clip.py`."

---

## 🏁 ESCENA 6: CIERRE Y CONCLUSIONES
*(Plano frontal de Jose. Aparecen tarjetas con el enlace al repositorio y al blog.)*

**Jose:**  
"En resumen, amigos: los modelos de lenguaje son extraordinarios para razonar sobre intenciones, pero pésimos compiladores. El secreto de los agentes de software maduros no está en hacer ventanas de contexto de un millón de tokens, sino en rodear a los modelos pequeños de herramientas deterministas que hagan el trabajo pesado.

Tenéis todo el código disponible en el repositorio de GitHub en `sandbox/golang/mpc`, con cinco sandboxes listos para probar, los scripts para lanzar VS Code Web y la herramienta de grabación automática.

Si os ha gustado este enfoque neuro-simbólico, dejad un buen like, suscribíos al canal, y pasaos por el blog en equilibristofgo.github.io para leer el artículo técnico en detalle.

¡Nos vemos en el siguiente código, equilibristas!"

