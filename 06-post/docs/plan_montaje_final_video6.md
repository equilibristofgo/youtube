# Plan de Montaje Final — Episodio 06 (`gojig` Parte 2: Campo Minado Legacy + Jig de Precisión)

**Estética elegida:** Opción 3 (**Campo Minado Legacy / Radar de Desactivación**) + Opción 4 (**Taller de Precisión `gojig`**) — sin prólogo Star Wars ni metáfora de factoría.  
**Voces (3):** Narrador (`kokoro` `em_alex`), Jose (`f5-tts` `jose` + SadTalker XPU), Jarvis (`kokoro` `em_santa` + Orbe holográfico).  
**Resolución / FPS:** `1920x1080 @ 25fps`, audio `48 kHz stereo AAC 192k`.

| # | Escena ID | Locutor | Recurso Visual | Tema / Datos Reales |
|---|---|---|---|---|
| 1 | `s00_radar_intro` | Narrador | Animación 1080p **Radar Campo Minado + Jig** | 224 archivos, 51k LOC, 555 minas ocultas |
| 2 | `s01_jose_bienvenida` | Jose (Avatar) | SadTalker FullHD + lower-third | Puente Episodio 05 → `TwiN/gatus` en 12 GB |
| 3 | `s02_jarvis_reto_12gb` | Jarvis (Orbe) | Orbe holográfico FullHD | ¿Quitar `ovms-tool-proxy` con `llama.cpp` Vulkan + `Qwen3.5-9B`? |
| 4 | `s03_slide_vulkan_vs_ovms` | Narrador | Slidev `slide_01_vulkan_vs_ovms_1080p.png` | `OVMS 2026.5.0` (`CL_OUT_OF_RESOURCES`) vs `llama.cpp` Vulkan (`114/23 tok/s`, 0 proxy) |
| 5 | `s04_jose_sin_proxy` | Jose (Avatar) | SadTalker FullHD | `make up-qwen35-9b`, `docker-compose.yml` unificado |
| 6 | `s05_slide_busqueda_3_niveles` | Narrador | Slidev `slide_02_busqueda_3_niveles_1080p.png` | Nivel 0 (`AlertProvider`), Nivel 1 (`discover`), Nivel 2 (`TwiN/logr`, `fiber/v2`) |
| 7 | `s06_clip_gatus_cli` | Narrador | Clip real VS Code Web (`clip_gatus_phase2_1080p.mp4`) | Ejecución real sobre `gatus_demo` en 1080p |
| 8 | `s07_slide_5_golpes` | Jarvis (Orbe) | Orbe holográfico FullHD | Los 5 golpes de realidad en 51k LOC (51 KB → 6 KB, 231 interfaces, etc.) |
| 9 | `s08_slide_mineria_git` | Narrador | Slidev `slide_03_mineria_git_1080p.png` | `go_mine_conventions` (0,22 s, 1.712 commits, 210 vs 1 `log.Printf`) |
| 10 | `s09_slide_shrinking_baseline` | Narrador | Slidev `slide_04_shrinking_baseline_1080p.png` | `555` minas congeladas, **628 ms vs 25,6 s (40×)**, *only shrinks* |
| 11 | `s10_jose_deuda_cero` | Jose (Avatar) | SadTalker FullHD | `structured_logging 1→0` + `nilerr 5→0` (`555→550`, reglas promovidas) |
| 12 | `s11_slide_acto5_summary` | Narrador | Slidev `slide_05_acto5_summary_hud_1080p.png` | `GET /api/v1/summary` + `HTTP 200 {"total":1,"healthy":1,"unhealthy":0,"status":"UP"}` + HUD |
| 13 | `s12_slide_ab_benchmark` | Narrador | Slidev `slide_06_ab_benchmark_1080p.png` | A/B real: `zero-token` (3.294) vs `one-liner` (3.539) vs `full-dsl` (4.052, +23%) |
| 14 | `s13_jarvis_pr_generator` | Jarvis (Orbe) | Orbe holográfico FullHD | Gancho Ep. 07: Generador de PRs Open-Source verificados + Parte 3 |
| 15 | `s14_jose_despedida` | Jose (Avatar) | SadTalker FullHD | Enlaces `gojig`, blog y despedida |
