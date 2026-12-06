# Metadatos y Estrategia de Arranque — Video 5 (V3 Director's Cut)

- **Vídeo master:** `05-post/output/video5_gojig_mcp_v3_directors_cut_1080p.mp4` (`14:09`, `1920x1080`, `25 fps`, `72.7 MB`)
- **Idioma:** Español (`es`) · **Categoría YouTube:** Ciencia y tecnología (`28`)

---

## 1. Opciones de Título (≤ 70 caracteres para móvil)

1. **(Recomendado — Alto CTR + Keywords):**
   `Cómo un LLM Local 7B Programa Go sin Alucinar: 11 Guardarraíles + MCP` *(69 chars)*
2. **(Enfoque API abierta / MCP):**
   `Creé un Servidor MCP en Go (gojig) para APIs Locales: 11 Herramientas` *(69 chars)*
3. **(Curiosidad / Reto técnico):**
   `¿Puede un 7B Local Escribir Go de Producción? El Embudo MCP (gojig)` *(67 chars)*

---

## 2. Descripción (Lista para copiar y pegar)

```text
¿Puede un modelo local de 7B en 12 GB de VRAM escribir Go de producción sin alucinar? Sí, si lo rodeas de un arnés determinista. Mientras harnesses de pago como Antigravity, Cursor o Claude Code ya traen su orquestación cerrada, aquí abrimos el capó de gojig: un servidor MCP en Go puro para cualquiera que trabaje contra APIs locales o remotas.

🔗 Repositorios de este episodio:
• Agente y servidor MCP (gojig): https://github.com/equilibristofgo/gojig
• Las 11 demos autocontenidas de herramientas Go: https://github.com/equilibristofgo/sandbox/tree/main/15_golang_tools

En este episodio vemos en vivo las 11 herramientas del compilador de Go funcionando a 0 tokens, lanzamos Continue.dev + Qwen 2.5 Coder 7B contra gojig en VS Code Web y destripamos con rayos X y trazas JSON reales el bucle interno: IDE → API #1 → MCP → [Guardarraíles Go ↔ API #2] → IDE ("0 tokens… ¡hasta que un guardarraíl falla!").

⏱️ CAPÍTULOS:
00:00 Prólogo: El Despertar de los Guardarraíles
00:28 La Factoría gojig (APIs abiertas vs. harnesses de pago)
01:10 Mapa de las 11 herramientas deterministas de Go
01:39 01 · gopls (LSP y contexto quirúrgico)
02:15 02 · go/ast & go/types (árbol sintáctico y tipos)
02:49 03 · goimports & gofmt (formato sin gastar tokens)
03:23 04 · go vet (locks y errores clásicos)
03:56 05 · SSA & nilness (detección de nil en tiempo estático)
04:31 06 · fieldalignment (optimización de structs en memoria)
05:05 07 · go test -race & goleak (concurrencia y fugas)
05:40 08 · Delve (depuración real en Go)
06:12 09 · ruleguard & paredes .clef (arquitectura ejecutable)
06:47 10 · Gremlins (mutation testing real)
07:18 11 · go test -fuzz & Escape Analysis
07:51 Demo en vivo: VS Code Web + Continue + gojig MCP (duck.go)
08:22 Rayos X en 8 pasos: el bucle API ↔ Guardarraíles (0 tokens… hasta que falla)
09:43 Evidencia 1/3: JSON real en ovms-tool-proxy (:8001)
10:07 Evidencia 2/3: Logs internos reales de gojig (API #2 + Retry)
10:46 Evidencia 3/3: Contrato JSON-RPC 2.0 por stdio
11:08 Macro-reflexión con Jarvis: el LLM es intercambiable, el Embudo es permanente
11:47 Escalado real: 12 patrones GoF, Pet Clinic, Online Store y lección de 12 GB VRAM
12:32 Debate técnico con Jarvis (por qué Go nativo y cómo evitar bucles infinitos)
13:38 Cierre y adelanto Episodio 06 (llama.cpp Vulkan + Ranger-Mini 0.6B CPU)

⚙️ Stack real del vídeo:
• GPU: Intel Arc B580 (12 GB VRAM)
• Modelo: Qwen 2.5 Coder 7B INT4 en OpenVINO Model Server (OVMS)
• Proxy Go (0 MB VRAM extra): ovms-tool-proxy (:8001)
• IDE + Cliente MCP: VS Code Web + Continue.dev + gojig -serve-mcp

#Golang #MCP #LocalLLM
```

---

## 3. Tags (478 / 500 caracteres)

```text
golang,go,mcp,model context protocol,mcp server go,gojig,llm local,qwen 2.5 coder 7b,continue dev,vs code,openvino,intel arc b580,ai coding,agentes ia,guardarrailes,gopls,ruleguard,gremlins,mutation testing go,go vet,go test race,fieldalignment,delve go,fuzzing go,openai api local,json rpc mcp,programacion go,equilibristas de golang,desarrollo software ia
```

---

## 4. Comentario Fijado (para activar interacción en las primeras 2 horas)

```text
¡Tenéis todo el código listo para clonar y probar en local! 👇
• Servidor MCP gojig: https://github.com/equilibristofgo/gojig
• Las 11 demos de herramientas Go: https://github.com/equilibristofgo/sandbox/tree/main/15_golang_tools

Pregunta para abrir debate: ¿usáis un harness cerrado (Antigravity, Cursor, Claude Code) o estáis montando vuestro propio arnés contra APIs locales/remotas? ¿Cuál de las 11 herramientas de Go os parece más infravalorada?
```

---

## 5. Estrategia de Miniatura (1280 × 720)

- **Regla de oro:** máximo **3–4 palabras** grandes y legibles en móvil, alto contraste sobre fondo oscuro `#090d16`.
- **Composición recomendada:**
  - **Izquierda (40%):** Tu retrato (avatar/foto con buena luz y contorno cian sutil).
  - **Derecha (60%):**
    - Badge superior amarillo/ámbar: `7B LOCAL · API`
    - Titular gigante blanco + verde esmeralda: **`11 GUARDARRAÍLES`** / **`EN GO PURO`**
    - Pastilla inferior estilo terminal: `MCP · 0 TOKENS*` + icono verde `✓ PASS`
- **Test de los 2 segundos:** que se entienda sin leer el título: *"un modelo pequeño de 7B controlado por 11 guardarraíles de Go vía MCP"*.

