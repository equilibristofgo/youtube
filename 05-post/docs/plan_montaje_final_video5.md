# 🎬 Plan de Montaje Final — Episodio 05: `gojig` (Agente Neuro-Simbólico MCP en Go)

**Repo oficial del agente MCP:** `github.com/equilibristofgo/gojig` (`/home/jose/workspace/equilibristofgo/gojig`)  
**Repo de las 11 demos ejecutables:** `github.com/equilibristofgo/sandbox/15_golang_tools`  
**Guion maestro:** [guion_locucion_video5_mcp_vscode.md](./guion_locucion_video5_mcp_vscode.md)  
**Escena extendida del Embudo:** [escena_embudo_paredes_gof.md](./escena_embudo_paredes_gof.md)

---

## 📋 Escaleta de Montaje Bloque a Bloque (Activos + Paradas para Audio)

| Bloque | Recurso Visual Principal | Archivo / Script | Duración base | Cómo cuadrar con audio definitivo |
|---|---|---|---:|---|
| **0 · Prólogo Star Wars 3D** | Crawl amarillo 3D en espacio | `scripts/generar_crawl_star_wars.py` | ~55 s | Audio narrado o música épica sincronizada a la velocidad del crawl. |
| **1 · Intro + La Factoría `gojig` (Cómic 15 s)** | **Animación Vue cómic** cinta transportadora entrando a la fábrica MCP | `05-post/clips/clip_factoria_gojig_comic_15s_1080p.mp4` (`slidev/components/GojigFactoryComic.vue`) | **15,5 s** | Reproducir a `1.0x` bajo la presentación de `gojig`; si tu locución dura 20 s, congelar el sello `¡COMMIT VERDE 100%!` al final (`tpad`). |
| **2 · Slide Resumen de Arquitectura** | Tarjeta 1080p con el mapa de las 11 herramientas + Stack 12 GB | `05-post/tarjetas/slide_resumen_gojig_1080p.png` (`slidev/slides_video5_gojig.md` slide 2) | Estática | Mantener en pantalla todo el tiempo que dure tu explicación del mapa + transición a los clips. |
| **3 · Búsqueda en 3 Niveles (`gojig`)** | Clips de VS Code Web (`discover` / `inspect` / `relative`) | `record_vscode_clip.py --action discover/inspect/relative` | ~20–30 s c/u | Acelerar tecleo `1.2x` si sobra tiempo o `tpad=stop_mode=clone` en el resultado final. |
| **4 · Las 11 Herramientas Go (Escena 4)** | **11 clips 1080p limpios a 18px** (ya grabados, arrancan en `00:00.0`) | `05-post/clips/clip_tool_01..11_1080p.mp4` | ~15–25 s c/u | Usar el mini-guion de cada `15_golang_tools/XX/README.md`. Si tu voz dura más que el clip, **freeze-frame del último segundo** (donde se ve el resultado rojo/verde completo). |
| **5 · Demo en Vivo: Continue.dev + `gojig` MCP** | VS Code Web a pantalla partida (Continue ancho `~740px` + `duck.go` de 6 → 50 líneas) | `05-post/clips/clip_continue_gojig_live_1080p.mp4` | **68,8 s** | Acelerar `2x–3x` la espera de inferencia del 7B y volver a `1.0x` al ver cómo `duck.go` pasa de 6 a 50 líneas Strategy en verde. |
| **5B · Rayos X en Zoom: Qué Pasó Por Debajo en `duck.go`** | **Animación Vue paso a paso en zoom** (cinta transportadora en 7 estaciones `01→07` con frase *"✨ LA MAGIA"*) | `05-post/clips/clip_duck_xray_zoom_1080p.mp4` (`slidev/components/DuckXrayZoom.vue`) | **28,0 s** (4 s/paso) | Se reproduce justo tras el clip de Continue; si quieres extender un paso concreto para tu voz, haz freeze-frame en ese bloque de 4 s. |
| **6 · El Embudo, 12 GoF y Escalado (Pet Clinic vs Online Store + 12 GB)** | Tarjetas técnicas + `clip_mcp_embudo_live_1080p.mp4` | `05-post/clips/clip_mcp_embudo_live_1080p.mp4` + tarjetas | ~2–3 min | Insertar tarjeta de curva de contexto (`52.410 → 4.088 tok`, `-92,2%`) y tarjeta de presupuesto 12 GB (`7B solo` vs `14B` `CL_OUT_OF_RESOURCES`). |
| **7 · Debate Técnico Jose vs Jarvis** | Plano dual Jose + Orbe holográfico reactivo | `scripts/generar_avatar_jarvis_orb.py` + `scripts/generar_audio_duo.py` | ~3 min | Sincronizado automáticamente por `montar_video_blender.py` con el JSON de diálogo. |
| **8 · Cierre + Gancho a `06-post`** | Jose fullscreen + enlaces `equilibristofgo/gojig` y `15_golang_tools` | Tarjeta final | ~1 min | Enlace al blog y adelanto de Parte 2 (`llama.cpp` Vulkan + Ranger-Mini 0.6B CPU). |

---

## 🛠️ Regla de Oro para Paradas y Sincronización con Audio (`ffmpeg` / Blender)

No grabes tiempos muertos largos "a ojo". Todos los clips de `15_golang_tools` están recortados para empezar en `00:00.0` con la ventana limpia. Al montar con tu audio definitivo (`audio_XX.wav`):

```bash
# Si tu audio dura 28.0 s y el clip dura 22.0 s, congela el último fotograma 6.0 s automáticamente:
ffmpeg -y -i clip_tool_09_ruleguard_1080p.mp4 \
  -vf "tpad=stop_mode=clone:stop_duration=6.0" \
  -c:v libx264 -pix_fmt yuv420p clip_tool_09_synced.mp4
```

*(En Blender VSE basta con añadir un **Speed Control** o extender el último fotograma del strip hasta el final del strip de audio.)*

---

## 🎙️ Mejoras de Producción para el Repaso Final y Próximos Capítulos (`06-post+`)

- **Voz clonada real de Jose (`f5-tts`) y ritmo más calmado (`speed: 0.88–0.92`):** en lugar de `kokoro-tts` (`em_alex` a `1.0`), parar `kokoro-tts` y levantar `f5-tts` en el puerto `8880` (`"model": "f5-tts", "voice": "jose", "speed": 0.90`), dejando a **Jarvis** en `kokoro-tts` (`em_santa`, `"speed": 0.92`) o `lobato`.
- **Velocidad del Prólogo Star Wars sincronizada a la lectura:** reducir el recorrido vertical del texto en `render_star_wars_ep5()` (alineando 1 a 1 las líneas del crawl con el texto hablado en `s00_prologo` y bajando la velocidad de scroll a ~50–60% de la actual) para que las letras suban despacio al ritmo exacto de la narración.
- **Ritmo de las 2 animaciones de la factoría sincronizado a la locución definitiva:**
  - `GojigFactoryComic.vue`: alargar el ciclo de la cinta de `15,5 s` a la duración exacta de `s01_intro_factoria.wav` (~`29–30 s` con `speed: 0.90`) para que cada estación se ilumine justo cuando Jose la nombra en lugar de acabar antes y congelar.
  - `DuckXrayZoom.vue`: subir `STEP_DURATION` de `4,0 s` a **`~5,5 s` por paso** (~`38–40 s` totales, igualando `s15_duck_xray_zoom.wav`) para dar tiempo cómodo a leer entrada, salida y la frase *"✨ LA MAGIA"*.
- **Avatar animado con lip-sync real (`SadTalker` / `EchoMimic`):** en lugar de imagen estática en los bloques de Jose (`s18_jose_a1`, `s20_jose_a2`, micro-reflexiones, intro/outro), animar `presentador_podcast_avatar.jpg` sincronizado a cada `.wav` con `scripts/generar_avatar_sadtalker.py` (o `generar_avatar_echomimic.py`) sobre GPU Intel Arc XPU (`./start-services.sh avatar`).
- **Transiciones visuales de respiro (~1,5 s):** añadir micro-transiciones limpias (fade corto + pastilla de título `0X / 11 · <herramienta>`) entre los 11 clips, Continue y el debate para dar aire al espectador entre conceptos.
- **Micro-reflexiones en dúo Jose + Jarvis tras cada herramienta (`01..11`, ~8–10 s c/u):** al terminar cada demo rojo → verde, corte breve a Jarvis (Orbe reactivo, 1 pregunta/apunte punzante de 3–4 s) + Jose (`SadTalker` + voz clonada `jose`, 4–6 s explicando el impacto real en producción) para romper la monotonía del terminal continuo.
- **2 Tarjetas 1080p con los JSON reales formateados del tráfico MCP (justo tras `DuckXrayZoom`):**
  - *Tarjeta JSON 1 (IDE ↔ `ovms-tool-proxy` `:8001`):* JSON crudo emitido por `qwen2.5-coder:7b` → promocionado a `tool_calls` nativa + `"eval_ok": true` (tomado de `gojig_proxy_trace.jsonl`).
  - *Tarjeta JSON 2 (`Continue` ↔ `gojig` MCP `stdio`):* petición real `tools/call implement_go_feature` y respuesta real `isError: false` (tomado de `gojig_mcp_wire.log`).
- **Macro-reflexión en dúo Jose + Jarvis tras las 2 tarjetas JSON (~25–30 s):** diálogo de cierre del bloque de orquestación subrayando la clave arquitectónica de esos JSON: *el IDE solo envía un `goal` en una línea y recibe `isError: false`; todo el Embudo de 11 herramientas queda desacoplado detrás del estándar MCP, de modo que el LLM y el IDE son intercambiables mientras `gojig` es tu activo permanente.*


