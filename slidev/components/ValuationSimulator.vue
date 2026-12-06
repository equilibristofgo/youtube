<script setup lang="ts">
import { computed, ref } from 'vue'

const ticketEur = ref(10000)
const equityPct = ref(5)
const presets = [1, 2.5, 5, 8, 10]

const postMoney = computed(() => Math.round(ticketEur.value / (equityPct.value / 100)))
const preMoney = computed(() => Math.max(0, postMoney.value - ticketEur.value))
const foundersPct = computed(() => +(100 - equityPct.value).toFixed(1))

const riskDiagnosis = computed(() => {
  if (equityPct.value <= 1.5) {
    return {
      label: 'Valoración muy exigente (1M€): difícil de defender en fase F&F sin facturación recurrente',
      color: '#f59e0b',
    }
  }
  if (equityPct.value <= 6) {
    return {
      label: 'Rango equilibrado con MVP + Certificación encaminada + Pacto de Socios cerrado',
      color: '#10b981',
    }
  }
  return {
    label: 'Valoración conservadora F&F: entrada muy atractiva para primeros apoyos cercanos',
    color: '#00add8',
  }
})

function fmtEur(n: number) {
  return new Intl.NumberFormat('es-ES').format(n) + ' €'
}
</script>

<template>
  <div class="sim-layout" @mousedown.stop @pointerdown.stop @click.stop>
    <!-- Izquierda: Diagrama HTML + SVG animado de las flechas del manuscrito -->
    <div class="arrows-stage">
      <div class="stage-label">CONEXIÓN DE FLECHAS DEL ESQUEMA MANUSCRITO</div>

      <div class="diagram-canvas">
        <!-- Capa SVG solo para las curvas animadas -->
        <svg viewBox="0 0 460 220" preserveAspectRatio="none" class="connectors-svg">
          <path
            d="M 176 52 C 206 52, 200 96, 228 102"
            fill="none"
            stroke="#a855f7"
            stroke-width="2.6"
            class="flow-line"
          />
          <path
            d="M 176 168 C 206 168, 200 124, 228 118"
            fill="none"
            stroke="#00add8"
            stroke-width="2.6"
            class="flow-line"
          />
          <path
            d="M 424 110 L 458 110"
            fill="none"
            stroke="#f59e0b"
            stroke-width="3"
            class="flow-line"
          />
        </svg>

        <!-- Columna origen -->
        <div class="origin-col">
          <div class="node-card purple">
            <div class="node-kicker">DIC–FEB · ACTIVO FÍSICO</div>
            <div class="node-title">Nueva Tirada Certif.</div>
            <div class="node-desc">Reduce riesgo técnico y tangibiliza el hardware homologable.</div>
          </div>

          <div class="node-card cyan">
            <div class="node-kicker">DIC–ABR · NÚMEROS</div>
            <div class="node-title">Plan Negocio + Precios</div>
            <div class="node-desc">Escandallo, márgenes y proyección económica defendible.</div>
          </div>
        </div>

        <!-- Hub central -->
        <div class="hub-card">
          <div class="hub-pill-amber">¿VALOR EMPRESA?</div>
          <div class="hub-cross">⇅ Negociación cruzada</div>
          <div class="hub-pill-outline">CONTRATO DE SOCIOS</div>
          <p class="hub-note">
            Fija reparto entre fundadores, <em>vesting</em> y valoración base justo antes de abrir capital.
          </p>
        </div>
      </div>
    </div>

    <!-- Derecha: Simulador interactivo en vivo de la Ronda F&F -->
    <div class="calc-card">
      <div class="calc-top">
        <span class="calc-badge">SIMULADOR EN VIVO · RONDA F&amp;F («10 MIL → 1% ??»)</span>
      </div>

      <div class="preset-row">
        <span class="preset-label">% cedido rápido:</span>
        <button
          v-for="p in presets"
          :key="p"
          type="button"
          class="preset-btn"
          :class="{ active: equityPct === p }"
          @click.stop="equityPct = p"
        >
          {{ p }}%
        </button>
      </div>

      <div class="sliders-grid">
        <div class="slider-group">
          <div class="slider-hdr">
            <span>Capital Ronda F&amp;F</span>
            <strong>{{ fmtEur(ticketEur) }}</strong>
          </div>
          <input
            v-model.number="ticketEur"
            type="range"
            min="5000"
            max="25000"
            step="1000"
            class="deck-slider"
          />
        </div>

        <div class="slider-group">
          <div class="slider-hdr">
            <span>Participación cedida</span>
            <strong>{{ equityPct }} %</strong>
          </div>
          <input
            v-model.number="equityPct"
            type="range"
            min="1"
            max="15"
            step="0.5"
            class="deck-slider"
          />
        </div>
      </div>

      <div class="metrics-row">
        <div class="metric-box highlight">
          <div class="m-label">Valoración Post-Money</div>
          <div class="m-val">{{ fmtEur(postMoney) }}</div>
        </div>
        <div class="metric-box">
          <div class="m-label">Valoración Pre-Money</div>
          <div class="m-val">{{ fmtEur(preMoney) }}</div>
        </div>
        <div class="metric-box">
          <div class="m-label">Retención Socios</div>
          <div class="m-val">{{ foundersPct }}%</div>
        </div>
      </div>

      <div class="diagnosis-box" :style="{ borderColor: riskDiagnosis.color }">
        <span class="diag-dot" :style="{ background: riskDiagnosis.color }" />
        <span>{{ riskDiagnosis.label }}</span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.sim-layout {
  display: grid;
  grid-template-columns: 1.08fr 1fr;
  gap: 12px;
  flex: 1;
  min-height: 0;
}

.arrows-stage,
.calc-card {
  background: linear-gradient(165deg, rgba(22, 29, 42, 0.88), rgba(13, 18, 27, 0.94));
  border: 1px solid rgba(148, 163, 184, 0.18);
  border-radius: 12px;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.stage-label,
.calc-badge {
  font-family: 'DejaVu Sans Mono', ui-monospace, monospace;
  font-size: 0.56rem;
  font-weight: 700;
  letter-spacing: 0.05em;
  color: #38bdf8;
}

.calc-badge {
  color: #10b981;
}

.diagram-canvas {
  position: relative;
  display: grid;
  grid-template-columns: 1fr 1.08fr;
  gap: 28px;
  align-items: center;
  flex: 1;
  margin-top: 6px;
}

.connectors-svg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
}

.origin-col {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.node-card {
  background: rgba(17, 24, 39, 0.94);
  border-radius: 10px;
  padding: 8px 10px;
  border: 1px solid;
}

.node-card.purple {
  border-color: rgba(168, 85, 247, 0.7);
}

.node-card.cyan {
  border-color: rgba(0, 173, 216, 0.7);
}

.node-kicker {
  font-family: 'DejaVu Sans Mono', ui-monospace, monospace;
  font-size: 0.5rem;
  font-weight: 700;
  color: #c084fc;
}

.node-card.cyan .node-kicker {
  color: #38bdf8;
}

.node-title {
  font-size: 0.74rem;
  font-weight: 800;
  color: #f8fafc;
  margin: 2px 0 3px 0;
}

.node-desc {
  font-size: 0.6rem;
  line-height: 1.28;
  color: #94a3b8;
}

.hub-card {
  position: relative;
  z-index: 1;
  background: rgba(24, 32, 48, 0.96);
  border: 1.5px solid #f59e0b;
  border-radius: 12px;
  padding: 11px 10px;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 7px;
  box-shadow: 0 0 20px rgba(245, 158, 11, 0.14);
}

.hub-pill-amber {
  width: 100%;
  padding: 5px 6px;
  border-radius: 7px;
  background: #f59e0b;
  color: #0f172a;
  font-family: 'DejaVu Sans Mono', ui-monospace, monospace;
  font-size: 0.6rem;
  font-weight: 800;
}

.hub-cross {
  font-size: 0.64rem;
  font-weight: 700;
  color: #fbbf24;
}

.hub-pill-outline {
  width: 100%;
  padding: 5px 6px;
  border-radius: 7px;
  background: rgba(15, 23, 42, 0.9);
  border: 1px solid #00add8;
  color: #f8fafc;
  font-family: 'DejaVu Sans Mono', ui-monospace, monospace;
  font-size: 0.58rem;
  font-weight: 700;
}

.hub-note {
  font-size: 0.58rem;
  line-height: 1.3;
  color: #94a3b8;
  margin: 0 !important;
}

.preset-row {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 4px;
}

.preset-label {
  font-size: 0.64rem;
  color: #94a3b8;
  margin-right: 2px;
}

.preset-btn {
  padding: 3px 8px;
  border-radius: 6px;
  border: 1px solid rgba(148, 163, 184, 0.25);
  background: rgba(15, 23, 42, 0.75);
  color: #cbd5e1;
  font-family: 'DejaVu Sans Mono', ui-monospace, monospace;
  font-size: 0.6rem;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.18s ease;
}

.preset-btn.active,
.preset-btn:hover {
  background: #10b981;
  border-color: #10b981;
  color: #051812;
}

.sliders-grid {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin: 6px 0;
}

.slider-group {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.slider-hdr {
  display: flex;
  justify-content: space-between;
  font-size: 0.68rem;
  color: #cbd5e1;
}

.slider-hdr strong {
  font-family: 'DejaVu Sans Mono', ui-monospace, monospace;
  color: #f8fafc;
}

.metrics-row {
  display: grid;
  grid-template-columns: 1.25fr 1.15fr 0.85fr;
  gap: 7px;
}

.metric-box {
  background: rgba(15, 23, 42, 0.82);
  border: 1px solid rgba(148, 163, 184, 0.18);
  border-radius: 8px;
  padding: 6px 8px;
}

.metric-box.highlight {
  border-color: rgba(16, 185, 129, 0.65);
  background: rgba(16, 185, 129, 0.1);
}

.m-label {
  font-size: 0.55rem;
  color: #94a3b8;
  text-transform: uppercase;
  letter-spacing: 0.03em;
}

.m-val {
  font-family: 'DejaVu Sans Mono', ui-monospace, monospace;
  font-size: 0.82rem;
  font-weight: 800;
  color: #f8fafc;
  margin-top: 2px;
}

.metric-box.highlight .m-val {
  color: #34d399;
}

.diagnosis-box {
  margin-top: 6px;
  padding: 6px 9px;
  border-radius: 8px;
  border: 1px solid;
  background: rgba(15, 23, 42, 0.72);
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 0.63rem;
  line-height: 1.28;
  color: #e2e8f0;
}

.diag-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  flex-shrink: 0;
}
</style>
