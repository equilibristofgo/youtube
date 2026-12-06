<script setup lang="ts">
const blocks = [
  {
    code: '01',
    period: 'QUÉ LLEVAMOS',
    title: 'MVP y Base',
    color: '#10b981',
    slide: 2,
    items: ['Idea + diseño prototipo', 'Infra, stack y MVP listos', 'Testing casa (600€ + ???)'],
  },
  {
    code: '02',
    period: 'DIC – FEB',
    title: 'Validación',
    color: '#00add8',
    slide: 3,
    items: ['Familia y testing real', 'Prospección restaurantes', 'Tirada certif. + Plan'],
  },
  {
    code: '03',
    period: 'MAR – ABR',
    title: 'Pre-mercado',
    color: '#38bdf8',
    slide: 4,
    items: ['Legalidad y contratos', 'Estimar precios y gastos', 'Web, distribución y publi'],
  },
  {
    code: '04',
    period: 'MAY – JUN',
    title: 'Empresa y F&F',
    color: '#f59e0b',
    slide: 5,
    items: ['Certificación oficial', 'Empresa y pacto socios', 'Ronda F&F 10k€ (¿1%?)'],
  },
  {
    code: '05',
    period: 'JUL – 2027',
    title: 'Comercial',
    color: '#a855f7',
    slide: 7,
    items: ['Jul–Dic: Comercial ???', 'Primeras ventas B2B', '2027: Crecer ???'],
  },
  {
    code: '06',
    period: 'FUTURO',
    title: 'Escenarios',
    color: '#10b981',
    slide: 8,
    items: ['Normativa IoT → Baliza', 'Certificar temperatura', 'Efecto boca a boca'],
  },
]

const milestones = [
  { label: 'Hoy: 600€ + horas', sub: 'Riesgo técnico asumido', color: '#10b981' },
  { label: 'Validación + Plan', sub: 'Feedback hostelería', color: '#00add8' },
  { label: 'Escandallo + Legal', sub: 'Márgenes claros', color: '#38bdf8' },
  { label: 'Socios + Ronda 10k€', sub: '¿1% – 10%? Hito clave', color: '#f59e0b', highlight: true },
  { label: 'Escala 2027 / Baliza', sub: 'Multiplicador de valor', color: '#a855f7' },
]
</script>

<template>
  <div class="hero-wrap">
    <!-- Tarjetas clicables del Índice de Bloques -->
    <div class="blocks-row">
      <div
        v-for="(b, i) in blocks"
        :key="b.code"
        class="mini-block"
        :style="{ '--b-color': b.color, animationDelay: `${i * 65}ms` }"
        @click.stop="$slidev?.nav?.go(b.slide)"
      >
        <div class="mini-bar" />
        <div class="mini-code">{{ b.code }} · {{ b.period }}</div>
        <div class="mini-title">{{ b.title }}</div>
        <ul class="mini-list">
          <li v-for="it in b.items" :key="it">{{ it }}</li>
        </ul>
        <div class="jump-hint">Ir al bloque →</div>
      </div>
    </div>

    <!-- Curva SVG animada + Hitos HTML nítidos -->
    <div class="curve-panel">
      <div class="curve-header">
        <span class="curve-badge">HILO CONDUCTOR TRANSVERSAL // EVOLUCIÓN DEL VALOR (VALOR ???)</span>
        <span class="curve-sub">Haz clic en cualquier bloque para saltar · Pulsa «D» para dibujar encima</span>
      </div>

      <div class="curve-stage">
        <svg viewBox="0 0 900 54" preserveAspectRatio="none" class="curve-svg">
          <defs>
            <linearGradient id="valGrad" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stop-color="#10b981" />
              <stop offset="35%" stop-color="#00add8" />
              <stop offset="68%" stop-color="#f59e0b" />
              <stop offset="100%" stop-color="#a855f7" />
            </linearGradient>
            <linearGradient id="areaGrad" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stop-color="rgba(0, 173, 216, 0.24)" />
              <stop offset="100%" stop-color="rgba(0, 173, 216, 0.0)" />
            </linearGradient>
          </defs>

          <path
            d="M 40 46 C 200 44, 290 36, 450 28 C 610 20, 710 12, 860 6 L 860 52 L 40 52 Z"
            fill="url(#areaGrad)"
          />
          <path
            d="M 40 46 C 200 44, 290 36, 450 28 C 610 20, 710 12, 860 6"
            fill="none"
            stroke="url(#valGrad)"
            stroke-width="3"
          />
          <path
            d="M 40 46 C 200 44, 290 36, 450 28 C 610 20, 710 12, 860 6"
            fill="none"
            stroke="#ffffff"
            stroke-opacity="0.6"
            stroke-width="1.5"
            class="flow-line"
          />
        </svg>

        <div class="milestones-grid">
          <div
            v-for="m in milestones"
            :key="m.label"
            class="ms-pill"
            :class="{ 'is-hl': m.highlight }"
            :style="{ '--ms-c': m.color }"
          >
            <div class="ms-top">
              <span class="ms-dot" />
              <span class="ms-title">{{ m.label }}</span>
            </div>
            <div class="ms-sub">{{ m.sub }}</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.hero-wrap {
  display: flex;
  flex-direction: column;
  gap: 10px;
  flex: 1;
  min-height: 0;
}

.blocks-row {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 8px;
}

.mini-block {
  position: relative;
  background: rgba(20, 26, 37, 0.84);
  border: 1px solid rgba(148, 163, 184, 0.17);
  border-radius: 11px;
  padding: 10px 10px 8px 10px;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  animation: floatUp 0.45s ease both;
  transition: all 0.22s ease;
  overflow: hidden;
}

.mini-block:hover {
  transform: translateY(-3px);
  border-color: var(--b-color);
  box-shadow: 0 10px 24px -10px var(--b-color);
}

.mini-bar {
  position: absolute;
  top: 0;
  left: 10px;
  right: 10px;
  height: 3px;
  background: var(--b-color);
  border-radius: 0 0 3px 3px;
}

.mini-code {
  font-family: 'DejaVu Sans Mono', ui-monospace, monospace;
  font-size: 0.52rem;
  font-weight: 700;
  color: var(--b-color);
  margin-bottom: 2px;
}

.mini-title {
  font-size: 0.78rem;
  font-weight: 800;
  color: #f8fafc;
  margin-bottom: 6px;
}

.mini-list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 3.5px;
  flex: 1;
}

.mini-list li {
  font-size: 0.6rem;
  line-height: 1.26;
  color: #cbd5e1;
  padding-left: 9px;
  position: relative;
}

.mini-list li::before {
  content: '›';
  position: absolute;
  left: 0;
  color: var(--b-color);
  font-weight: 800;
}

.jump-hint {
  margin-top: 6px;
  font-family: 'DejaVu Sans Mono', ui-monospace, monospace;
  font-size: 0.5rem;
  color: rgba(148, 163, 184, 0.65);
}

.mini-block:hover .jump-hint {
  color: var(--b-color);
}

.curve-panel {
  background: linear-gradient(180deg, rgba(22, 29, 42, 0.88), rgba(13, 18, 28, 0.94));
  border: 1px solid rgba(245, 158, 11, 0.42);
  border-radius: 12px;
  padding: 8px 13px 9px 13px;
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.curve-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}

.curve-badge {
  font-family: 'DejaVu Sans Mono', ui-monospace, monospace;
  font-size: 0.55rem;
  font-weight: 800;
  color: #f59e0b;
  letter-spacing: 0.04em;
}

.curve-sub {
  font-size: 0.57rem;
  color: #94a3b8;
}

.curve-stage {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.curve-svg {
  width: 100%;
  height: 40px;
}

.milestones-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 8px;
}

.ms-pill {
  background: rgba(15, 23, 42, 0.82);
  border: 1px solid rgba(148, 163, 184, 0.2);
  border-radius: 8px;
  padding: 5px 8px;
}

.ms-pill.is-hl {
  border-color: rgba(245, 158, 11, 0.7);
  background: rgba(245, 158, 11, 0.1);
}

.ms-top {
  display: flex;
  align-items: center;
  gap: 5px;
}

.ms-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--ms-c);
  flex-shrink: 0;
}

.ms-title {
  font-size: 0.62rem;
  font-weight: 700;
  color: #f8fafc;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.ms-sub {
  font-size: 0.54rem;
  color: #94a3b8;
  margin-top: 1px;
  padding-left: 12px;
}
</style>
