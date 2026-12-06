<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'

interface XrayStep {
  num: string
  actor: string
  title: string
  comic: string
  color: string
  inputLabel: string
  inputCode: string
  outputLabel: string
  outputCode: string
  magic: string
}

const steps: XrayStep[] = [
  {
    num: '01',
    actor: 'IDE -> API LLM #1',
    title: 'Continue llama a la API local con el catálogo MCP',
    comic: 'TOKENS · API #1',
    color: '#38bdf8',
    inputLabel: 'PROMPT HUMANO',
    inputCode: 'Usa gojig implement_go_feature\npara Duck con Strategy en duck.go',
    outputLabel: 'HTTP -> API :8001',
    outputCode: 'POST /v1/chat/completions\ntools: [28 tools incl. gojig_*]',
    magic: 'Al ir por API (local o remota), Continue le pasa al LLM el catálogo de herramientas MCP disponibles.',
  },
  {
    num: '02',
    actor: 'PROXY :8001 (CPU)',
    title: 'El LLM elige la tool y el proxy la valida',
    comic: '0 TOKENS · CPU',
    color: '#facc15',
    inputLabel: 'RESPUESTA QWEN 7B',
    inputCode: '{"name":"gojig_implement_go_feature",\n "arguments":{"goal":"Duck Strategy"}}',
    outputLabel: 'OVMS-TOOL-PROXY',
    outputCode: 'tool_calls: [{name: "gojig_..."}]\neval_ok: true (esquema válido)',
    magic: 'El proxy Go promociona el JSON crudo de Qwen a tool_call nativa y valida argumentos en 0 MB de VRAM.',
  },
  {
    num: '03',
    actor: 'MCP STDIO (gojig)',
    title: 'Continue lanza gojig por JSON-RPC 2.0',
    comic: '0 TOKENS · MCP',
    color: '#a78bfa',
    inputLabel: 'CONTINUE CLIENT',
    inputCode: 'method: "tools/call"\nname: "implement_go_feature"',
    outputLabel: 'BINARIO gojig',
    outputCode: 'Iniciando orquestador interno\nGit snapshot de seguridad listo',
    magic: 'El chat cede el control al arnés MCP en Go: a partir de aquí gojig decide cuándo llamar a la API.',
  },
  {
    num: '04',
    actor: 'FASE 1 · gopls + AST',
    title: 'Contexto quirúrgico sin volcar el repo',
    comic: '0 TOKENS · GO',
    color: '#22d3ee',
    inputLabel: 'duck.go (6 LÍNEAS)',
    inputCode: 'package simuduck\ntype Duck struct { Name string }',
    outputLabel: 'CONTRATO EXTRAÍDO',
    outputCode: 'gopls -> símbolo Duck en duck.go\n+ duck_test.go (4 subtests)',
    magic: 'Sin gastar un solo token, gopls localiza el símbolo exacto y extrae el contrato real de los tests.',
  },
  {
    num: '05',
    actor: 'API LLM #2 (INTERNA)',
    title: 'gojig llama por dentro a la API del LLM',
    comic: 'TOKENS · API #2',
    color: '#fb923c',
    inputLabel: 'HTTP DESDE gojig',
    inputCode: 'POST /v1/chat/completions\n[solo duck.go + duck_test.go]',
    outputLabel: 'PARCHE QWEN 7B',
    outputCode: 'FlyBehavior · QuackBehavior\nNewTurboDuck · Display · Set*',
    magic: 'Aquí SÍ actúa el LLM como generador de código: gojig le pide por API solo el parche necesario.',
  },
  {
    num: '06',
    actor: 'GUARDARRAÍLES GO',
    title: 'Compilador, vet, paredes .clef y tests',
    comic: '0 TOKENS · GO',
    color: '#e879f9',
    inputLabel: 'AUDITORÍA EN CASCADA',
    inputCode: 'goimports · gopls · go vet\nruleguard (.clef) · go test -race',
    outputLabel: 'VEREDICTO DETERMINISTA',
    outputCode: '¿Compila? ✓  ¿Sin switch? ✓\n¿4/4 tests en verde? ✓',
    magic: 'Las herramientas de Go verifican formato, arquitectura y tests a cero tokens y sin alucinaciones.',
  },
  {
    num: '07',
    actor: 'BUCLE SI FALLA',
    title: 'Cero tokens... ¡hasta que un guardarraíl falla!',
    comic: 'RETRY · BISTURÍ',
    color: '#f43f5e',
    inputLabel: 'SI SALTA UN ROJO',
    inputCode: 'ruleguard: avoid switch d.Kind\no go test: FAIL TestTurboDuck',
    outputLabel: 'VUELTA A API LLM',
    outputCode: 'POST /v1/chat/completions (Retry)\n"Corrige solo este error exacto"',
    magic: 'Si algo rompe, el error del compilador rebota a la API del LLM para corregir solo esa línea y re-validar.',
  },
  {
    num: '08',
    actor: 'RETORNO VERDE',
    title: 'Respuesta JSON-RPC y duck.go verificado',
    comic: '100% VERDE',
    color: '#4ade80',
    inputLabel: 'MCP RESULT',
    inputCode: 'isError: false\n"OK: verified (gopls + vet + tests)"',
    outputLabel: 'EDITOR EN VIVO',
    outputCode: 'duck.go: 6 -> 50 líneas Strategy\n$0.00 API · 100% local 7B',
    magic: 'Solo cuando todos los guardarraíles están en verde, gojig devuelve el control a Continue y al usuario.',
  },
]

const params = typeof window !== 'undefined' ? new URLSearchParams(window.location.search) : null
const TOTAL_DURATION = Math.max(21, Number(params?.get('dur') || 28))
const STEP_DURATION = TOTAL_DURATION / steps.length

const elapsed = ref(0)
let rafId = 0
let startTs = 0

function tick(ts: number) {
  if (!startTs) startTs = ts
  elapsed.value = ((ts - startTs) / 1000) % TOTAL_DURATION
  rafId = requestAnimationFrame(tick)
}

onMounted(() => {
  rafId = requestAnimationFrame(tick)
})

onUnmounted(() => {
  cancelAnimationFrame(rafId)
})

const activeIdx = computed(() => Math.min(steps.length - 1, Math.floor(elapsed.value / STEP_DURATION)))
const current = computed(() => steps[activeIdx.value])
const stepProgress = computed(() => (elapsed.value % STEP_DURATION) / STEP_DURATION)
</script>

<template>
  <div class="xray-root">
    <!-- Top mini-map of the 7 conveyor steps -->
    <div class="mini-track">
      <div
        v-for="(s, idx) in steps"
        :key="s.num"
        class="mini-node"
        :class="{ active: idx === activeIdx, done: idx < activeIdx }"
        :style="{ borderColor: idx <= activeIdx ? s.color : '#334155', color: idx === activeIdx ? '#020617' : (idx < activeIdx ? s.color : '#94a3b8'), background: idx === activeIdx ? s.color : 'rgba(15,23,42,0.85)' }"
      >
        <span class="mini-num">{{ s.num }}</span>
        <span class="mini-lbl">{{ s.actor.split(' ')[0] }}</span>
      </div>
    </div>

    <!-- Zoomed active station card -->
    <div class="zoom-card" :style="{ borderColor: current.color }">
      <div class="zoom-top">
        <div>
          <span class="step-pill" :style="{ background: current.color }">
            PASO {{ current.num }} / 08 · {{ current.actor }}
          </span>
          <h2 class="zoom-title">{{ current.title }}</h2>
        </div>
        <div class="comic-burst" :style="{ background: current.color }">
          {{ current.comic }}
        </div>
      </div>

      <!-- Zoomed Conveyor Visual (Input -> Moving Belt -> Output) -->
      <div class="zoom-flow">
        <div class="code-box input-box">
          <div class="box-tag">{{ current.inputLabel }}</div>
          <pre class="box-pre">{{ current.inputCode }}</pre>
        </div>

        <div class="belt-zoom">
          <svg viewBox="0 0 220 110" class="belt-svg" xmlns="http://www.w3.org/2000/svg">
            <!-- Animated moving arrow & crate -->
            <rect x="6" y="74" width="208" height="24" rx="12" fill="#1e293b" stroke="#64748b" stroke-width="2.5" />
            <g v-for="i in 6" :key="i">
              <circle
                :cx="22 + ((i * 34 + elapsed * 45) % 180)"
                cy="86"
                r="5.5"
                fill="#0f172a"
                :stroke="current.color"
                stroke-width="2"
              />
            </g>
            <!-- Moving crate across zoomed station -->
            <g :transform="`translate(${18 + stepProgress * 124}, 24)`">
              <rect x="0" y="0" width="60" height="44" rx="8" :fill="current.color" stroke="#020617" stroke-width="3" />
              <text x="30" y="20" text-anchor="middle" fill="#020617" style="font-size: 10px; font-weight: 900;">duck.go</text>
              <text x="30" y="34" text-anchor="middle" fill="#020617" style="font-size: 9px; font-weight: 800;">#{{ current.num }}</text>
            </g>
          </svg>
        </div>

        <div class="code-box output-box" :style="{ borderColor: current.color }">
          <div class="box-tag" :style="{ color: current.color }">{{ current.outputLabel }}</div>
          <pre class="box-pre">{{ current.outputCode }}</pre>
        </div>
      </div>

      <!-- Bottom 1-sentence Magic Explanation -->
      <div class="magic-banner" :style="{ borderLeftColor: current.color }">
        <span class="magic-icon">✨ LA MAGIA:</span>
        <span class="magic-text">{{ current.magic }}</span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.xray-root {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 14px;
}
.mini-track {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 8px;
}
.mini-node {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  padding: 5px 6px;
  border-radius: 8px;
  border: 2px solid #334155;
  font-size: 11px;
  font-weight: 800;
  transition: all 0.25s ease;
}
.mini-num {
  font-family: monospace;
  font-size: 12px;
}
.mini-lbl {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.zoom-card {
  background: rgba(11, 18, 36, 0.96);
  border: 3px solid #38bdf8;
  border-radius: 16px;
  padding: 20px 24px;
  box-shadow: 6px 6px 0 #020617;
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.zoom-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}
.step-pill {
  display: inline-block;
  padding: 3px 12px;
  border-radius: 999px;
  color: #020617;
  font-size: 11px;
  font-weight: 900;
  letter-spacing: 0.1em;
}
.zoom-title {
  margin: 6px 0 0;
  font-size: 1.55rem;
  font-weight: 900;
  color: #f8fafc;
}
.comic-burst {
  padding: 8px 16px;
  border-radius: 10px;
  border: 3px solid #020617;
  box-shadow: 4px 4px 0 #020617;
  color: #020617;
  font-size: 13px;
  font-weight: 900;
  letter-spacing: 0.05em;
  transform: rotate(-2deg);
  white-space: nowrap;
}
.zoom-flow {
  display: grid;
  grid-template-columns: 1fr 220px 1fr;
  align-items: center;
  gap: 14px;
}
.code-box {
  background: #0f172a;
  border: 2px solid #334155;
  border-radius: 12px;
  padding: 12px 14px;
  min-height: 104px;
}
.box-tag {
  font-size: 10px;
  font-weight: 900;
  letter-spacing: 0.12em;
  color: #94a3b8;
  margin-bottom: 6px;
}
.box-pre {
  margin: 0;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 12.5px;
  line-height: 1.45;
  color: #e2e8f0;
  white-space: pre-wrap;
}
.belt-zoom {
  display: flex;
  align-items: center;
  justify-content: center;
}
.belt-svg {
  width: 220px;
  height: 110px;
}
.magic-banner {
  background: rgba(15, 23, 42, 0.95);
  border-left: 5px solid #38bdf8;
  border-radius: 8px;
  padding: 12px 16px;
  font-size: 14.5px;
  line-height: 1.4;
  color: #f1f5f9;
}
.magic-icon {
  font-weight: 900;
  color: #facc15;
  margin-right: 8px;
}
.magic-text {
  font-weight: 600;
}
</style>

