# Kit Declarativo de Presentaciones `.pptx` (`youtube/pptx`)

Herramienta en Python (`python-pptx` + `PyYAML`) para generar presentaciones nativas 16:9 (`.pptx`) 100% editables en **LibreOffice Impress**, PowerPoint o Google Slides a partir de un simple fichero **`.yaml` o `.json`**.

---

## Arquitectura (separación Motor vs. Datos)

| Ruta | Función |
| :--- | :--- |
| `render_deck.py` | **Compilador declarativo CLI:** lee cualquier `.yaml` o `.json` y genera el `.pptx` aplicando el tema elegido. |
| `themes/*.yaml` | **Temas y estilos extraídos:** paletas (`dark`, `light`, `corporate_navy`, `editorial_warm`), tipografías (`heading`, `sans`, `mono`), radios de esquina, bordes, viñetas y colores de ventana IDE. |
| `limits.yaml` + `deck_validator.py` | **Validación previa:** define límites de caracteres, rangos de `font_size` y estimación de ajuste geométrico por caja antes de renderizar (sobrescribible en `limits:` del propio YAML). |
| `slide_kit.py` | **Motor gráfico:** calcula tintes armónicos (`*_soft`) y contraste automáticamente, gestiona bloques opcionales, tablas, gráficas editables, código IDE, timelines e imágenes. |
| `examples/catalogo_completo_demo.yaml` | **Plantilla maestra autodocumentada y 100% anonimizada:** incluye arriba el manual completo de sintaxis YAML y demuestra los layouts visuales disponibles. |
| `examples/charla_tecnica_sin_bloques.yaml` | Ejemplo limpio **sin barra de bloques** (`cover_hero` + `code_and_cards`). |
| `specs/proximos_pasos_v2.yaml` | Tu hoja de ruta profundizada extraída a YAML para editar o anonimizar datos sin tocar Python. |
| `export_preview.sh` | Exporta cualquier `.pptx` a PDF y PNGs 1080p mediante LibreOffice headless. |

---

## Uso rápido desde YAML

```bash
cd /home/jose/workspace/equilibristofgo/youtube/pptx

# 1. Generar la demo completa anonimizada (crea versión oscura y clara)
uv run python render_deck.py examples/catalogo_completo_demo.yaml

# 2. Generar una charla técnica SIN bloques superiores
uv run python render_deck.py examples/charla_tecnica_sin_bloques.yaml

# 3. Regenerar tu hoja de ruta v2 desde su fichero YAML
uv run python render_deck.py specs/proximos_pasos_v2.yaml --theme both

# 4. Opciones adicionales (forzar tema claro, ruta de salida o marco PiP)
uv run python render_deck.py mi_presentacion.yaml --theme light -o salida.pptx
uv run python render_deck.py mi_presentacion.yaml --pip
```

---

## Catálogo de 13 `layout` disponibles en YAML

1. `cover_roadmap`: Portada con tarjetas del índice de bloques + barra transversal inferior.
2. `cover_hero`: Portada limpia sin bloques (con etiquetas y cajas KPI opcionales).
3. `section_divider`: Separador de capítulo con número gigante (`01`, `02`...).
4. `columns`: De 1 a 4 tarjetas en columnas automáticas.
5. `grid`: Cuadrícula `2×N` compacta.
6. `kpis_and_cards`: Fila superior de métricas numéricas (`stats`) + tarjetas inferiores.
7. `flow_steps`: Secuencia horizontal de tarjetas conectadas con flechas (`→`).
8. `hub_convergence`: 2 orígenes (`→`) + nodo central (`⇅`) + tarjeta destino.
9. `comparison_table`: Tabla nativa editable con cebreado y columna destacada (`highlight_col`).
10. `chart_and_cards`: Gráfica nativa editable (`column`, `bar`, `line`, `pie`, `doughnut`) + tarjetas.
11. `code_and_cards`: Ventana de código/terminal estilo IDE con líneas resaltadas + tarjetas.
12. `timeline`: Línea temporal horizontal con nodos de fecha y tarjetas conectadas.
13. `image_and_cards`: Imagen PNG/JPG ajustada sin deformación + tarjetas laterales.

> **Nota sobre anonimización:** Si quieres llevarte esta herramienta a un repositorio público o independiente, basta con copiar `slide_kit.py`, `render_deck.py`, `pyproject.toml`, `export_preview.sh`, `README.md` y la carpeta `examples/` (dejando fuera `specs/` y los `.pptx` personales).
