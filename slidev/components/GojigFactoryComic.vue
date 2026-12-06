<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'

interface Station {
  id: number
  label: string
  sub: string
  comic: string
  color: string
  x: number
  triggerSec: number
}

const params = typeof window !== 'undefined' ? new URLSearchParams(window.location.search) : null
const totalDur = Math.max(12, Number(params?.get('dur') || 16))
const scale = totalDur / 16.0

const stations: Station[] = [
  { id: 1, label: 'gopls + AST', sub: 'LSP · Types', comic: '¡ZAS! 0 TOKENS', color: '#38bdf8', x: 245, triggerSec: 2.4 * scale },
  { id: 2, label: 'goimports + vet', sub: 'Formato · Locks', comic: '¡CLEAN! IMPORTS', color: '#22d3ee', x: 395, triggerSec: 4.8 * scale },
  { id: 3, label: 'nilness + -race', sub: 'SSA · Concurrencia', comic: '¡ZAP! RACE CAZADA', color: '#fb923c', x: 545, triggerSec: 7.2 * scale },
  { id: 4, label: 'ruleguard', sub: 'Paredes .clef', comic: '¡WALL! STRATEGY', color: '#e879f9', x: 695, triggerSec: 9.6 * scale },
  { id: 5, label: 'gremlins', sub: 'Mutation Test', comic: '¡POW! 100% KILLED', color: '#4ade80', x: 845, triggerSec: 12.0 * scale },
]

const elapsed = ref(0)
let rafId = 0
let startTs = 0

function tick(ts: number) {
  if (!startTs) startTs = ts
  const sec = ((ts - startTs) / 1000) % totalDur
  elapsed.value = sec
  rafId = requestAnimationFrame(tick)
}

onMounted(() => {
  rafId = requestAnimationFrame(tick)
})

onUnmounted(() => {
  cancelAnimationFrame(rafId)
})

function boxX() {
  const travel = totalDur * 0.90
  const t = Math.min(elapsed.value, travel)
  return 68 + (t / travel) * 860
}

function isPassed(st: Station) {
  return elapsed.value >= st.triggerSec
}

function isActive(st: Station) {
  return elapsed.value >= st.triggerSec && elapsed.value < st.triggerSec + (2.3 * scale)
}

function isFinished() {
  return elapsed.value >= totalDur * 0.84
}
</script>

<template>
  <div class="factory-stage">
    <div class="comic-header">
      <div class="comic-badge">MCP STDIO · ARNÉS ABIERTO PARA APIS LOCALES O REMOTAS</div>
      <h1 class="comic-title">
        DENTRO DE LA FÁBRICA <span class="gojig-word">gojig</span>
      </h1>
      <p class="comic-sub">
        Cómo un parche generado vía <strong>API (Qwen 7B INT4)</strong> atraviesa las 11 herramientas de Go hasta salir verificado
      </p>
    </div>

    <svg viewBox="0 0 1000 390" class="factory-svg" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <pattern id="halftone" width="12" height="12" patternUnits="userSpaceOnUse">
          <circle cx="3" cy="3" r="1.2" fill="rgba(56,189,248,0.14)" />
        </pattern>
        <pattern id="stripes" width="24" height="24" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <rect width="12" height="24" fill="#facc15" />
          <rect x="12" width="12" height="24" fill="#0f172a" />
        </pattern>
        <filter id="comicShadow" x="-15%" y="-15%" width="130%" height="130%">
          <feDropShadow dx="4" dy="4" stdDeviation="0" flood-color="#020617" flood-opacity="0.95" />
        </filter>
      </defs>

      <!-- Comic halftone backdrop -->
      <rect x="12" y="12" width="976" height="366" rx="18" fill="#0b1224" stroke="#38bdf8" stroke-width="3" />
      <rect x="16" y="16" width="968" height="358" rx="14" fill="url(#halftone)" />

      <!-- Factory interior housing (arches zone) -->
      <rect x="175" y="42" width="745" height="275" rx="14" fill="rgba(15,23,42,0.88)" stroke="#facc15" stroke-width="3" stroke-dasharray="10 6" />
      <rect x="175" y="42" width="745" height="10" fill="url(#stripes)" />
      <text x="548" y="76" text-anchor="middle" fill="#facc15" style="font-size: 13px; font-weight: 900; letter-spacing: 2px;">
        EL EMBUDO · GUARDARRAÍLES DETERMINISTAS (0 TOKENS)
      </text>

      <!-- Entrance gate (left) -->
      <g filter="url(#comicShadow)">
        <rect x="24" y="155" width="128" height="78" rx="10" fill="#1e293b" stroke="#f43f5e" stroke-width="3" />
        <text x="88" y="179" text-anchor="middle" fill="#fda4af" style="font-size: 10.5px; font-weight: 900;">ENTRADA IDE</text>
        <text x="88" y="199" text-anchor="middle" fill="#ffffff" style="font-size: 12.5px; font-weight: 900;">Continue + 7B</text>
        <text x="88" y="218" text-anchor="middle" fill="#94a3b8" style="font-size: 9.5px; font-weight: 700;">ovms-tool-proxy</text>
      </g>

      <!-- Conveyor belt -->
      <g>
        <rect x="36" y="274" width="928" height="28" rx="14" fill="#1e293b" stroke="#64748b" stroke-width="3" />
        <g v-for="i in 22" :key="i">
          <circle
            :cx="56 + ((i * 42 + elapsed * 42) % 888)"
            cy="288"
            r="6"
            fill="#0f172a"
            stroke="#38bdf8"
            stroke-width="2"
          />
        </g>
      </g>

      <!-- 5 Factory stations -->
      <g v-for="st in stations" :key="st.id">
        <!-- Vertical pillar / scanner gate -->
        <rect
          :x="st.x - 58"
          y="96"
          width="116"
          height="168"
          rx="10"
          :fill="isPassed(st) ? 'rgba(30,41,59,0.95)' : 'rgba(15,23,42,0.75)'"
          :stroke="isPassed(st) ? st.color : '#334155'"
          :stroke-width="isActive(st) ? 4 : 2.5"
          filter="url(#comicShadow)"
        />
        <!-- Scanner beam when active -->
        <rect
          v-if="isActive(st)"
          :x="st.x - 42"
          y="150"
          width="84"
          height="112"
          :fill="st.color"
          opacity="0.18"
        />
        <!-- Check badge (top-center, never overlapping label) -->
        <circle
          :cx="st.x"
          cy="112"
          r="9"
          :fill="isPassed(st) ? st.color : '#1e293b'"
          stroke="#020617"
          stroke-width="2"
        />
        <text v-if="isPassed(st)" :x="st.x" y="116" text-anchor="middle" fill="#020617" style="font-size: 11px; font-weight: 900;">✓</text>

        <!-- Station header -->
        <text :x="st.x" y="138" text-anchor="middle" :fill="isPassed(st) ? st.color : '#cbd5e1'" style="font-size: 12px; font-weight: 900;">
          {{ st.label }}
        </text>
        <text :x="st.x" y="154" text-anchor="middle" fill="#94a3b8" style="font-size: 9.5px; font-weight: 700;">
          {{ st.sub }}
        </text>

        <!-- Comic pop bubble when active/passed -->
        <g v-if="isActive(st)" filter="url(#comicShadow)">
          <polygon
            :points="`${st.x - 62},162 ${st.x + 62},162 ${st.x + 68},194 ${st.x + 12},194 ${st.x},208 ${st.x - 10},194 ${st.x - 68},194`"
            :fill="st.color"
            stroke="#020617"
            stroke-width="3"
          />
          <text :x="st.x" y="183" text-anchor="middle" fill="#020617" style="font-size: 10.5px; font-weight: 900;">
            {{ st.comic }}
          </text>
        </g>
      </g>

      <!-- Moving code crate on the conveyor -->
      <g :transform="`translate(${boxX() - 42}, 220)`" filter="url(#comicShadow)">
        <rect
          x="0"
          y="0"
          width="84"
          height="52"
          rx="8"
          :fill="isFinished() ? '#16a34a' : '#f59e0b'"
          stroke="#020617"
          stroke-width="3.5"
        />
        <text x="42" y="21" text-anchor="middle" fill="#020617" style="font-size: 10.5px; font-weight: 900;">
          {{ isFinished() ? '✅ GO CODE' : '📦 PARCHE' }}
        </text>
        <text x="42" y="39" text-anchor="middle" fill="#020617" style="font-size: 9.5px; font-weight: 800;">
          {{ isFinished() ? 'VERIFICADO' : 'switch+race' }}
        </text>
      </g>

      <!-- Final Green Stamp -->
      <g v-if="isFinished()" filter="url(#comicShadow)">
        <rect x="740" y="18" width="232" height="54" rx="10" fill="#22c55e" stroke="#020617" stroke-width="3.5" />
        <text x="856" y="42" text-anchor="middle" fill="#020617" style="font-size: 14px; font-weight: 900;">
          ¡COMMIT VERDE 100%!
        </text>
        <text x="856" y="60" text-anchor="middle" fill="#052e16" style="font-size: 10.5px; font-weight: 800;">
          git commit · 0 bugs · $0.00 API
        </text>
      </g>

      <!-- Footer strip inside SVG -->
      <text x="500" y="346" text-anchor="middle" fill="#cbd5e1" style="font-size: 13px; font-weight: 800; letter-spacing: 1.5px;">
        EQUILIBRISTAS DE GOLANG · gojig MCP · QWEN 7B INT4 EN 12 GB VRAM · 11 HERRAMIENTAS GO
      </text>
    </svg>
  </div>
</template>

<style scoped>
.factory-stage {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 10px;
}
.comic-header {
  text-align: center;
}
.comic-badge {
  display: inline-block;
  padding: 3px 12px;
  border-radius: 999px;
  background: #facc15;
  color: #020617;
  font-size: 11px;
  font-weight: 900;
  letter-spacing: 0.14em;
  border: 2px solid #020617;
}
.comic-title {
  margin: 6px 0 2px;
  font-size: 2rem;
  font-weight: 900;
  letter-spacing: 0.03em;
  color: #f8fafc;
}
.gojig-word {
  color: #38bdf8;
  text-shadow: 3px 3px 0 #020617;
}
.comic-sub {
  margin: 0;
  font-size: 0.95rem;
  color: #cbd5e1;
}
.factory-svg {
  width: 100%;
  max-height: 410px;
}
</style>

