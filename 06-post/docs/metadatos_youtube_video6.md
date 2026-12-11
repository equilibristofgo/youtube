# Metadatos YouTube — Episodio 06 (`gojig` Parte 2)

- **URL publicada:** https://youtu.be/fkZylg2VsLQ
- **Estado:** Público (`public`) · Categoría `28` (Ciencia y tecnología) · Idioma `es`
- **Miniatura:** `06-post/tarjetas/miniatura_video6_1280x720.jpg`

## Título publicado
**Cómo Meter un Agente IA Local en Código Legacy (555 Errores → 0 Deuda)**

## Descripción
En el Episodio 05 demostramos que un modelo local pequeño en 12 GB de VRAM puede escribir Go sin alucinar en proyectos pequeños. Hoy llevamos **gojig** (nuestro servidor MCP determinista en Go puro) al mundo real: **TwiN/gatus** (224 archivos, 51k LOC, 1.712 commits y 555 incidencias heredadas).

📦 **Código oficial de `gojig` (Apache-2.0):** https://github.com/equilibristofgo/gojig
📝 **Artículo completo en el blog:** https://equilibristofgo.github.io/blog/posts/06-post/
🎯 **Repo real auditado:** https://github.com/TwiN/gatus

### Qué verás en este episodio
- **12 GB VRAM sin proxy:** cara a cara real en Intel Arc B580 entre `OVMS 2026.5.0` (`CL_OUT_OF_RESOURCES` con el VLM de Qwen3.5) vs. **`llama.cpp` + Vulkan (`Qwen3.5-9B Q4_K_M`, 114/23 tok/s, `tool_calls` XML nativas)**.
- **Búsqueda Quirúrgica en 3 Niveles (0 tokens, 0 VRAM):** BM25/trigramas + AST sobre `AlertProvider`, `TwiN/logr` y `gofiber/fiber/v2`.
- **Los 5 golpes de realidad en 51k LOC** y cómo endurecimos el harness.
- **Minería Git + AST (`go_mine_conventions`, 0,22 s):** 210 usos de `TwiN/logr` vs. 1 único `log.Printf` olvidado en `watchdog/alerting.go:57`.
- ***Shrinking Baseline* (`.clef/baseline.json`):** congelar 555 incidencias, lint por paquete **40× más rápido** (628 ms vs. 25,6 s), bajar **`nilerr: 5 → 0`** y **`structured_logging: 1 → 0`** (`555 → 550`) y promover ambas reglas a deuda cero.
- **Clímax en vivo:** nueva feature real `GET /api/v1/summary` verificada en `Gatus` arrancado (`HTTP 200`).
- **Experimento A/B (`traces.jsonl`):** `zero-token` vs. `one-liner` vs. `full-dsl` (+23% tokens).
- **Próximo episodio:** Generador automático de Pull Requests Open-Source verificados (`go_prepare_pr`) + Parte 3 (OpenAPI, `sqlc`, `llms.txt`).

## Capítulos YouTube (exactos del máster 1080p — 08:16)
```text
00:00 Intro — Radar Campo Minado Legacy + Taller de Precisión (gojig)
00:25 De sandboxes de 3 archivos a TwiN/gatus (51k LOC)
00:53 Acto 1 — 12 GB VRAM: llama.cpp Vulkan vs. OVMS 2026.5 (adiós proxy)
02:22 Acto 2 — Búsqueda Quirúrgica en 3 Niveles (0 tokens, 0 VRAM)
03:04 Demo real en VS Code Web sobre TwiN/gatus (224 archivos)
03:27 Los 5 golpes de realidad al escalar a 51.000 líneas
04:05 Acto 3 — Calibre Git + AST (go_mine_conventions en 0,22 s)
04:41 Acto 4 — Shrinking Baseline (555 minas, 628 ms por paquete = 40x)
05:22 Cerrando el círculo: structured_logging (1→0) y nilerr (5→0)
06:05 Acto 5 — Corte limpio en vivo: GET /api/v1/summary (HTTP 200) + HUD
06:51 Acto 6 — Experimento A/B real (Zero-Token vs One-Liner vs Full DSL)
07:24 Próximo episodio: Generador Automático de PRs Open-Source + Parte 3
07:52 Despedida y enlaces
```

## Capítulos (Timestamps exactos del máster `video6_gojig_legacy_1080p.mp4`)
```text
00:00 Intro — Radar de Campo Minado Legacy + Taller gojig
00:24 Bienvenida: de sandboxes de 3 archivos a TwiN/gatus (51k LOC)
00:52 Acto 1 — 12 GB VRAM: llama.cpp Vulkan vs. OVMS 2026.5 (adiós proxy)
02:21 Acto 2 — Búsqueda Quirúrgica en 3 Niveles (0 tokens, 0 VRAM)
03:04 Demo en vivo sobre TwiN/gatus en VS Code Web
03:27 Los 5 golpes de realidad al pasar de 3 a 224 archivos
04:03 Acto 3 — Calibre Git + AST: 1.712 commits en 0,22 s (210 vs 1 log.Printf)
04:40 Acto 4 — Shrinking Baseline (555 → 550) y reglas promovidas a deuda 0
06:03 Acto 5 — Corte limpio en vivo: GET /api/v1/summary (HTTP 200) + HUD
06:50 Acto 6 — Experimento A/B real (Zero-Token vs One-Liner vs Full DSL)
07:24 Próximo episodio — Generador automático de PRs Open-Source + Parte 3
07:52 Cierre y enlaces
```

## Tags
`golang, go, mcp, llm local, llama.cpp, vulkan, qwen3.5, intel arc b580, golangci-lint, ruleguard, legacy code, agent harness, gojig`
