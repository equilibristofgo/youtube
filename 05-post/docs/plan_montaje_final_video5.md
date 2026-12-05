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

