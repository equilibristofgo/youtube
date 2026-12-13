# Metadatos y Estrategia YouTube — Episodio 07 (`gojig` Parte 3 · Final de Trilogía)

- **URL YouTube (subido como `unlisted`):** https://youtu.be/YVqDe9m93m4 (`ID: YVqDe9m93m4`)
- **Vídeo master v3:** `07-post/output/video7_gojig_part3_1080p.mp4` (`12:51`, `1920×1080`, `25 fps`, `118.9 MB`)
- **Idioma:** Español (`es`) · **Categoría YouTube:** Ciencia y tecnología (`28`)
- **Trilogía completa:**
  - Ep. 05: *Cómo un LLM Local 7B Programa Go sin Alucinar: 11 Guardarraíles + MCP*
  - Ep. 06: *Cómo Meter un Agente IA Local en Código Legacy (555 Errores → 0 Deuda)* (`https://youtu.be/fkZylg2VsLQ`)
  - **Ep. 07 (este):** Cierre de la trilogía + evidencia 100% real de `Qwen 3.5 9B` + mejoras v2 del Harness.

---

## 1. Tendencias YouTube en Español Detectadas (Por qué encaja este vídeo)

1. **Boom de *"Agent Harness"* e *Inner Loop vs. Outer Loop* (CodelyTV y ecosistema arquitectura):** el debate actual en español gira en torno a que el cuello de botella no es el modelo sino el *harness*, los contratos y los guardarraíles (*Spec-Driven* vs. *Vibe Coding*). Este vídeo muestra un **Agent Harness real, open-source y con trazas crudas**, respondiendo directamente a la teoría con evidencia ejecutable.
2. **Ola de *Qwen 3.5* en local (8–12 GB VRAM):** casi todos los vídeos en español sobre Qwen 3.5 se quedan en demos rápidas en LM Studio. Mostrar una sesión **sin maquillaje** (alucinaciones reales, deadlock de `sync.Mutex`, desbordamiento de contexto por 31 schemas y solución A/B real) diferencia el vídeo al instante.
3. **MCP más allá del "Hola Mundo" (`Tools` + `Prompts` + `notifications/tools/list_changed`):** todavía hay muy poco contenido real sobre optimización de contexto MCP para modelos locales pequeños.

---

## 2. Título Seleccionado (≤ 70 caracteres para móvil)

**`Documentación Viva, OpenAPI y Qwen 3.5 9B Local: Cierre de gojig MCP`** *(68 chars)*
- **Miniatura:** `07-post/tarjetas/miniatura_video7_1280x720.jpg` (`1280×720`)

### Alternativas descartadas (referencia A/B)
1. `Probé Qwen 3.5 9B en 12 GB VRAM sin Trucos: Agent Harness + MCP Real` *(68 chars)*
2. `Adiós Vibe Coding: Mi Agent Harness MCP Real con Qwen 3.5 (12 GB VRAM)` *(70 chars)*
3. `Lo Bueno y lo Malo de Programar con Qwen 3.5 9B Local + MCP (Sin Humo)` *(70 chars)*
4. `Un LLM Local 9B Programa Sagas Reales: MCP, Contratos y Docs Vivas` *(66 chars)*

---

## 3. Descripción (Lista para copiar y pegar en YouTube)

```text
Cerramos la trilogía de gojig abriendo la caja negra del Agent Harness y poniendo a prueba EN VIVO (sin cortes maquillados ni código inventado) a Qwen 3.5 9B en local (12 GB VRAM) construyendo un orquestador de Sagas con OpenAPI, AsyncAPI/MQTT y SQL.

Verás lo bueno (bucles autónomos de 4 rondas hasta quedar en verde con go vet, ruleguard y -race), lo malo que nadie enseña en YouTube (alucinaciones de imports, 5.762 tokens quemados en 31 schemas, atajos de 9B con stubs vacíos y un deadlock real de sync.Mutex) y cómo convertimos esos fallos en mejoras v2 del harness verificadas en una prueba A/B en directo.

📦 Repositorio oficial de gojig (Apache-2.0): https://github.com/equilibristofgo/gojig
📡 Inspector HTML con TODAS las trazas reales del proxy y JSON-RPC MCP: https://github.com/equilibristofgo/gojig/blob/main/sandboxes/10_sagas/proxy_mcp_inspector.html
📝 Artículo completo en el blog: https://equilibristofgo.github.io/blog/posts/07-post/
◀️ Episodio anterior (Ep. 06 · Código Legacy 51k LOC): https://youtu.be/fkZylg2VsLQ

⏱️ CAPÍTULOS:
00:00 Episodio 07 · Transparencia Total, Documentación Viva y Parte 3
00:18 Apertura · La paradoja de automatizar demasiado bien
00:43 go_explain_harness · Introspección viva sin READMEs obsoletos
01:06 Dashboard HTML autocontenido (-explain-format=html)
01:27 Dogfooding · El Doble Candado anti-drift
01:54 Iteración real sobre sandboxes 01 a 04 (cobertura, AST y GitHub #L)
02:35 Mecanismo reverso MCP -> LLM (Living Docs en Antora + repo-map)
03:07 Punto de inflexión · De documentar a entregar en Parte 3
03:27 Portal Antora (10 componentes) · rules.adoc Executable ADRs + Lunr
03:55 El problema de las Sagas distribuidas (OpenAPI + AsyncAPI MQTT + SQL)
04:28 Paso 1 EN VIVO (sin guardarraíles) · Qwen 3.5 9B mete *sql.DB y alucina imports
05:00 Paso 1b EN VIVO · ruleguard caza openapiFirstRoutes y rollback automático
05:25 Paso 2 EN VIVO (Pregunta humana 1) · Qwen clava domain/saga.go puro
05:52 Paso 3 EN VIVO · Orquestador MQTT con 7 tópicos de asyncapi.yaml
06:19 Paso 4 EN VIVO · Lo bueno: 4 rondas autónomas hasta Clean: true
06:47 Paso 5 EN VIVO · Revisión humana (stubs + select) + go vet caza string(int64)
07:12 Paso 6a EN VIVO · Orquestador real de 89 líneas en verde
07:39 Paso 6c EN VIVO · Deadlock real de sync.Mutex resuelto -> go test -race PASS
08:08 Radiografía real: mensajes HTTP del proxy :8001 y JSON-RPC 2.0 MCP
08:40 Antora [glossary] + búsqueda unificada + modo -doc-module + -human
09:12 Entrega verificada · go_prepare_pr (4 gates a 0 tokens + firma humana)
09:42 Balance honesto en 12 GB VRAM: lo bueno, lo malo y mejoras v2 de gojig
10:37 Prueba A/B v2 EN VIVO (45.6s) · 4.139 vs 5.762 tok, 0 read_file -> PASS
11:23 Bonus: cómo replicar este Agent Harness en Java/Spring y React/TypeScript
12:03 Cierre de la trilogía · 21 Tools MCP, 11 Playbooks, 23 Guardarraíles

⚙️ Stack 100% real de este episodio:
• GPU: Intel Arc B580 (12 GB VRAM)
• Modelo: Qwen 3.5 9B (Q4_K_M) en llama.cpp Vulkan (-np 1, 16k ctx, 20–24 tok/s)
• IDE + MCP: VS Code Web + Continue.dev + gojig -serve-mcp (-mcp-phase build)
• Trazabilidad (opcional): ovms-tool-proxy -log-bodies + MCP_WIRE_LOG
• Documentación viva: Antora + Asciidoctor + Lunr offline

#AgentHarness #Qwen35 #MCP #Golang #LocalLLM #VibeCoding
```

---

## 4. Tags SEO (492 / 500 caracteres)

```text
agent harness,qwen 3.5,qwen 3.5 9b,mcp,model context protocol,vibe coding,llm local,12gb vram,intel arc b580,llama.cpp,continue dev,golang,go,ruleguard,go vet,go test race,documentacion viva,antora,openapi,asyncapi,mqtt,sagas microservicios,arquitectura hexagonal,guardarrailes ia,agentes ia programacion,codigo limpio ia,gojig,equilibristas de golang,programar con ia local,spec driven development
```

---

## 5. Comentario Fijado (para activar conversación en las primeras 2 horas)

```text
¡Cerramos la trilogía con 100% trazas reales sin maquillaje! 👇
• Repo gojig (Apache-2.0): https://github.com/equilibristofgo/gojig
• Inspector HTML con TODOS los mensajes HTTP y JSON-RPC reales de Qwen 3.5 9B: https://github.com/equilibristofgo/gojig/blob/main/sandboxes/10_sagas/proxy_mcp_inspector.html

Pregunta abierta para vosotros: cuando programáis con modelos locales (o en la nube con MCP), ¿cuántos tokens os están quemando solo los schemas de herramientas antes de empezar a hablar? ¿Habéis probado a dividir tools por fases o usar reglas deterministas anti-stubs? ¡Os leo! 👇
```

---

## 6. Propuesta de Miniatura (`1280 × 720`, Test de los 2 segundos)

- **Fondo:** Oscuro técnico `#08111e` con captura real difuminada de VS Code + Continue + trazas JSON detrás.
- **Izquierda (38%):** Retrato de Jose (o Jose + Gopher Equilibrista en el hombro/esquina) con perfilado cian/esmeralda.
- **Derecha (62%):**
  - Badge superior rojo/ámbar: `12 GB VRAM · SIN HUMO`
  - Titular gigante en 2 líneas (alto contraste blanco + verde neón):
    **`QWEN 3.5 9B`**
    **`EN VIVO + MCP`**
  - Pastilla inferior tipo diff/terminal: `5.7K → 4.1K TOK` · `✓ -race PASS`
- **Alternativa reacción (si eliges el Título #2):**
  - Badge superior rojo tachado: `~~VIBE CODING~~`
  - Titular gigante: **`AGENT HARNESS`** / **`EN 12 GB VRAM`**
  - Pastilla inferior: `QWEN 3.5 9B · MCP REAL ✓`
