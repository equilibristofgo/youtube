<script setup lang="ts">
import { ref } from 'vue'

interface BlockItem {
  code: string
  period: string
  title: string
  slide: number
}

const props = withDefaults(
  defineProps<{
    active: number
    blocks?: BlockItem[]
  }>(),
  {
    blocks: () => [
      { code: '01', period: 'QUÉ LLEVAMOS', title: 'MVP y Base', slide: 2 },
      { code: '02', period: 'DIC – FEB', title: 'Validación', slide: 3 },
      { code: '03', period: 'MAR – ABR', title: 'Pre-mercado', slide: 4 },
      { code: '04', period: 'MAY – JUN', title: 'Empresa y F&F', slide: 5 },
      { code: '05', period: 'JUL – 2027', title: 'Comercial', slide: 7 },
      { code: '06', period: 'FUTURO', title: 'Escenarios', slide: 8 },
    ],
  }
)

const showPip = ref(false)
</script>

<template>
  <div class="nav-wrapper">
    <div class="nav-grid">
      <button
        v-for="(blk, idx) in props.blocks"
        :key="blk.code"
        type="button"
        class="nav-pill"
        :class="{
          'is-active': idx + 1 === props.active,
          'is-past': idx + 1 < props.active,
          'is-future': idx + 1 > props.active,
        }"
        @click.stop="$slidev?.nav?.go(blk.slide)"
      >
        <div class="nav-top">
          <span v-if="idx + 1 < props.active" class="check-icon">✓</span>
          <span>{{ blk.code }} · {{ blk.period }}</span>
        </div>
        <div class="nav-title">{{ blk.title }}</div>
        <div v-if="idx + 1 === props.active" class="active-glow" />
      </button>

      <button
        type="button"
        class="pip-toggle"
        :class="{ 'pip-on': showPip }"
        title="Mostrar/ocultar guía de cámara PiP para grabación"
        @click.stop="showPip = !showPip"
      >
        PiP
      </button>
    </div>

    <div v-if="showPip" class="pip-frame-overlay" @click.stop="showPip = false">
      <div class="pip-header">LIVE CAM // HOST &amp; JARVIS</div>
      <div class="pip-hint">Zona reservada Blender VSE (clic para ocultar)</div>
    </div>
  </div>
</template>

<style scoped>
.nav-wrapper {
  margin-bottom: 8px;
}

.nav-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr)) auto;
  gap: 6px;
  align-items: stretch;
}

.nav-pill {
  position: relative;
  text-align: left;
  padding: 5px 8px 6px 8px;
  border-radius: 8px;
  background: rgba(20, 26, 36, 0.72);
  border: 1px solid rgba(148, 163, 184, 0.16);
  cursor: pointer;
  transition: all 0.22s ease;
  overflow: hidden;
}

.nav-pill:hover {
  transform: translateY(-1px);
  border-color: rgba(0, 173, 216, 0.55);
}

.nav-pill.is-active {
  background: linear-gradient(180deg, rgba(0, 173, 216, 0.22), rgba(14, 42, 56, 0.85));
  border-color: #00add8;
  box-shadow: 0 0 16px rgba(0, 173, 216, 0.22);
}

.nav-pill.is-past {
  border-color: rgba(16, 185, 129, 0.48);
  background: rgba(16, 185, 129, 0.07);
}

.nav-pill.is-future {
  opacity: 0.62;
}

.nav-top {
  font-family: 'DejaVu Sans Mono', ui-monospace, monospace;
  font-size: 0.52rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  display: flex;
  align-items: center;
  gap: 3px;
  color: #94a3b8;
}

.is-active .nav-top {
  color: #38bdf8;
}

.is-past .nav-top {
  color: #10b981;
}

.check-icon {
  font-weight: 900;
}

.nav-title {
  font-size: 0.68rem;
  font-weight: 700;
  color: #e2e8f0;
  margin-top: 1px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.active-glow {
  position: absolute;
  left: 8px;
  right: 8px;
  bottom: 0;
  height: 2.5px;
  border-radius: 2px;
  background: linear-gradient(90deg, #00add8, #38bdf8);
}

.pip-toggle {
  font-family: 'DejaVu Sans Mono', ui-monospace, monospace;
  font-size: 0.55rem;
  font-weight: 700;
  padding: 0 7px;
  border-radius: 7px;
  border: 1px dashed rgba(148, 163, 184, 0.28);
  background: rgba(15, 23, 42, 0.55);
  color: #64748b;
  cursor: pointer;
  transition: all 0.2s ease;
}

.pip-toggle:hover,
.pip-toggle.pip-on {
  border-color: #00add8;
  color: #00add8;
  background: rgba(0, 173, 216, 0.12);
}

.pip-frame-overlay {
  position: fixed;
  right: 28px;
  bottom: 28px;
  width: 180px;
  height: 180px;
  border-radius: 12px;
  border: 2px dashed rgba(0, 173, 216, 0.8);
  background: rgba(7, 11, 17, 0.88);
  backdrop-filter: blur(8px);
  z-index: 50;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 10px;
  cursor: pointer;
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.55);
}

.pip-header {
  font-family: 'DejaVu Sans Mono', ui-monospace, monospace;
  font-size: 0.55rem;
  font-weight: 700;
  color: #00add8;
  text-align: center;
}

.pip-hint {
  font-size: 0.55rem;
  color: #94a3b8;
  text-align: center;
}
</style>
