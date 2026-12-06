# Kit Visual Interactivo con Slidev + Vue 3 (`youtube/slidev`)

Versión web animada e interactiva de la presentación **De la Idea a la Empresa: Hoja de Ruta y Valor**, pensada para **grabar vídeos de alto impacto visual**, presentar en directo, **dibujar encima con lápiz/ratón** e interactuar con simuladores en tiempo real.

---

## Qué aporta frente a la versión `.pptx`

1. **Animaciones CSS y SVG en vivo:** líneas de flujo animadas (`stroke-dashoffset`), ondas de baliza IoT, curva evolutiva de valor y transiciones suaves entre diapositivas.
2. **Simulador interactivo en la Slide 6 (`ValuationSimulator.vue`):** permite arrastrar sliders en directo para ver qué valoración *post-money* y *pre-money* implica pedir `10.000 €` a cambio de un `1%` (`1.000.000 €`), `5%` (`200.000 €`) o `10%` (`100.000 €`).
3. **Dibujo y anotación integrados (`drauu`):** pulsa la tecla **`D`** durante la presentación para dibujar flechas, subrayar números o usar el puntero láser en vivo mientras grabas.
4. **Índice de bloques clicable (`BlockNav.vue`) + Guía `PiP`:** haz clic en cualquier bloque superior para saltar de sección, o pulsa el botón **`PiP`** (arriba a la derecha) para previsualizar el hueco reservado de cámara (`LIVE CAM // HOST & JARVIS`).
5. **Modo Presentador con guion:** abre `http://localhost:3030/presenter` en una segunda pantalla para leer las notas de locución y controlar el cronómetro mientras grabas la ventana limpia `http://localhost:3030`.

---

## Comandos rápidos

```bash
cd /home/jose/workspace/equilibristofgo/youtube/slidev

# 1. Arrancar servidor interactivo en http://localhost:3030
npm run dev

# 2. Compilar como web estática autocontenida (carpeta dist/)
npm run build

# 3. Exportar a PDF / PPTX / PNGs (usa Chromium / Playwright)
npm run export-pdf
npm run export-pptx
npm run export-png
```

---

## Componentes Vue reutilizables (`components/`)

Puedes reutilizar estos bloques en cualquier nuevo archivo `.md` de vídeo:

* `<BlockNav :active="2" :blocks="[...]" />` — Barra superior de progreso con navegación directa y guía `PiP` conmutable.
* `<GlowCard badge="..." title="..." accent="cyan|emerald|amber|purple" :delay="100">` — Tarjetas *glassmorphism* con entrada escalonada.
* `<QuestionBanner tag="INCÓGNITA ???" tone="amber|cyan|purple|emerald">` — Llamada inferior con indicador pulsante.
* `<ValueCurveHero />` — Mapa anual interactivo + curva SVG animada de creación de valor.
* `<ValuationSimulator />` — Diagrama animado de flechas + calculadora interactiva de ronda y dilución.
* `<BeaconScenarios />` — Tarjetas con micro-animaciones SVG (radar de baliza IoT, termómetro certificado y red boca a boca).

