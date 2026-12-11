---
theme: default
title: "gojig Parte 2 — Campo Minado Legacy + Taller de Precisión (12 GB VRAM)"
colorSchema: dark
aspectRatio: 16/9
canvasWidth: 980
transition: slide-left
mdc: false
---

<div class="slide-kicker">ACTO 1 · CARA A CARA EN INTEL ARC B580 (12 GB VRAM)</div>

# `llama.cpp` + Vulkan vs. OpenVINO `2026.5` con `Qwen3.5-9B`

<p class="slide-subtitle">
  Mismo modelo · Misma GPU de 12 GB · Resultado empírico sin proxy intermedio
</p>

<div class="grid grid-cols-2 gap-5 mt-4">
  <GlowCard badge="❌ OVMS 2026.5.0 (OpenCL)" title="OpenVINO/Qwen3.5-9B-int4-ov" accent="amber" :delay="40">
    <ul>
      <li>Incluye grafos del <strong>Visual Language Model</strong> (+450 MB IR).</li>
      <li>Incluso acotando <code>--cache_size 3</code> en 12 GB:</li>
      <li><code>[GPU] clFinish, error code: -5 CL_OUT_OF_RESOURCES</code></li>
      <li><strong>Exit 139</strong> antes de servir el primer token.</li>
    </ul>
  </GlowCard>

  <GlowCard badge="✅ LLAMA.CPP VULKAN (100% GPU)" title="Qwen3.5-9B-Q4_K_M (5,3 GB)" accent="emerald" :delay="90">
    <ul>
      <li>Arranque en <strong>14 s</strong> con <code>make up-qwen35-9b</code>.</li>
      <li><code>-ngl 99 -fa on -ctk q8_0 -ctv q8_0 --jinja</code></li>
      <li>Velocidad real: <strong>114 tok/s prompt · 23 tok/s gen</strong>.</li>
      <li><strong>XML <code>tool_calls</code> nativas</strong> → <strong>Adiós <code>ovms-tool-proxy</code></strong>.</li>
    </ul>
  </GlowCard>
</div>

<div class="mt-4 p-3 rounded-lg bg-slate-900/90 border border-emerald-500/40 font-mono text-xs text-emerald-300">
  "finish_reason": "tool_calls", "content": "", "tool_calls": [{"function": {"name": "implement_go_feature", ...}}]
</div>

---
transition: slide-left
---

<div class="slide-kicker">ACTO 2 · TWIN/GATUS (224 ARCHIVOS · 51.000 LOC · 0 TOKENS LLM)</div>

# Búsqueda Quirúrgica en 3 Niveles (Sin Desbordar los 12 GB)

<p class="slide-subtitle">
  Todo en Go puro (AST + BM25/trigramas) · 0 MB VRAM · 0 tokens antes de llamar al modelo
</p>

<div class="stage-grid-3 mt-4">
  <GlowCard badge="NIVEL 0 · WORKSPACE" title="go_search_relative_code" accent="cyan" :delay="40">
    <ul>
      <li>Escanea AST de <strong>224 archivos</strong> en milisegundos.</li>
      <li>Localiza los <strong>5 símbolos</strong> de <code>AlertProvider</code> sin leer 51k LOC.</li>
      <li>Fallback puro en Go: sin Docker ni GPU de embeddings.</li>
    </ul>
  </GlowCard>

  <GlowCard badge="NIVEL 1 · OPEN SOURCE" title="go_discover_package" accent="amber" :delay="90">
    <ul>
      <li>Busca en Stdlib → <code>go.mod</code> → Awesome-Go → GitHub/GitLab.</li>
      <li>Filtro estricto de licencias: <strong>MIT, Apache-2.0, BSD</strong>.</li>
      <li>Evita dependencias tóxicas o código reinventado.</li>
    </ul>
  </GlowCard>

  <GlowCard badge="NIVEL 2 · AST EXTERNO" title="go_inspect_package" accent="emerald" :delay="140">
    <ul>
      <li>Extrae firmas reales desde la caché de módulos Go.</li>
      <li><code>TwiN/logr v0.3.1</code>: <code>Error(string)</code>, <code>Log(...)</code>.</li>
      <li><code>gofiber/fiber/v2</code>: <code>(*Ctx).SendStatus</code>, <code>SendString</code>.</li>
    </ul>
  </GlowCard>
</div>

<div class="mt-4 p-3 rounded-lg bg-slate-900/90 border border-cyan-500/40 font-mono text-xs text-cyan-200">
  ✅ Contratos hermanos acotados a 6 KB (de 51,7 KB) · Guardrail de interfaces acotado al archivo editado
</div>

---
transition: slide-left
---

<div class="slide-kicker">ACTO 3 · CALIBRE DE PRECISIÓN (GO_MINE_CONVENTIONS · 0,22 s)</div>

# «Git Propone, el Humano Decide» en 1.712 Commits

<p class="slide-subtitle">
  AST (<code>go/parser</code>) + historia temporal (<code>git log --diff-filter=A</code>) → Reglas <code>.clef/</code> + <code>Canonical example</code>
</p>

<div class="grid grid-cols-2 gap-5 mt-4">
  <GlowCard badge="🎯 HALLAZGO ESTRELLA (CONFIANZA 0.90)" title="structured_logging: 210 vs. 1" accent="emerald" :delay="40">
    <ul>
      <li><strong>210 usos</strong> de <code>github.com/TwiN/logr</code> en todo el repo.</li>
      <li><strong>1 único rezagado:</strong> <code>watchdog/alerting.go:57</code> usando <code>log.Printf</code> (¡7 líneas debajo de <code>logr.Infof</code>!).</li>
      <li>Auto-elige <code>Canonical example: storage/store/sql/sql.go</code>.</li>
    </ul>
  </GlowCard>

  <GlowCard badge="📏 OTRAS CONVENCIONES MINADAS" title="Curva temporal 2019 → 2026" accent="cyan" :delay="90">
    <ul>
      <li><strong><code>error_wrapping</code> (0.61):</strong> 41 <code>%w</code> vs 67 <code>%v/%s</code> → ejemplar <code>alerting/provider/github/github.go</code>.</li>
      <li><strong><code>any_vs_interface</code> (0.52):</strong> sube de 5% a 9% → ejemplar <code>alerting/alert/alert.go</code>.</li>
      <li><strong>0 tokens upfront:</strong> el ejemplar solo se inyecta si salta la regla.</li>
    </ul>
  </GlowCard>
</div>

<div class="mt-4 p-3 rounded-lg bg-slate-900/90 border border-amber-500/40 font-mono text-xs text-amber-200">
  m.Match("log.$fn($*_)").Report("use github.com/TwiN/logr | Canonical example: storage/store/sql/sql.go")
</div>

---
transition: slide-left
---

<div class="slide-kicker">ACTO 4 · CAMPO MINADO LEGACY (SHRINKING BASELINE + 40× MÁS RÁPIDO)</div>

# Congelar 555 Minas → Desactivar a `0` → Promover Regla

<p class="slide-subtitle">
  Perfil comunitario <code>golangci-lint v2.16</code> sin <code>.golangci.yml</code> · Huellas AST inmunes a cambios de línea
</p>

<div class="stage-grid-3 mt-4">
  <GlowCard badge="1 · CONGELAR DEUDA" title="555 Minas en baseline.json" accent="amber" :delay="40">
    <ul>
      <li><code>errcheck</code>: 216 · <code>revive</code>: 183 · <code>gosec</code>: 66</li>
      <li><code>gocritic</code>: 30 · <code>errorlint</code>: 23 · <code>bodyclose</code>: 17</li>
      <li><code>staticcheck</code>: 15 · <strong><code>nilerr</code>: 5</strong></li>
    </ul>
  </GlowCard>

  <GlowCard badge="2 · LINT POR PAQUETE" title="628 ms vs. 25,6 s (40×)" accent="cyan" :delay="90">
    <ul>
      <li>Módulo completo (224 archivos): <strong>25.600 ms</strong>.</li>
      <li>Paquete tocado (<code>./watchdog</code>): <strong>628 ms</strong>.</li>
      <li>Violación nueva → <strong>bloqueada en &lt;1 s</strong>.</li>
    </ul>
  </GlowCard>

  <GlowCard badge="3 · DEUDA A CERO" title="555 → 550 · Reglas Promovidas" accent="emerald" :delay="140">
    <ul>
      <li><strong><code>structured_logging</code>: 1 → 0</strong> (<code>watchdog/alerting.go</code>).</li>
      <li><strong><code>nilerr</code>: 5 → 0</strong> (bug real <code>sql.ErrNoRows</code> en <code>sql.go</code>).</li>
      <li><code>.clef/baseline.json</code> <strong>solo puede encoger</strong>.</li>
    </ul>
  </GlowCard>
</div>

---
transition: slide-left
---

<div class="slide-kicker">ACTO 5 · CORTE LIMPIO EN VIVO + HUD DE CONSTANTES</div>

# Feature Real en `TwiN/gatus`: `GET /api/v1/summary`

<p class="slide-subtitle">
  Implementada bajo las reglas promovidas a deuda 0 · Verificada con <code>-race</code> y servidor HTTP vivo
</p>

<div class="grid grid-cols-2 gap-5 mt-4">
  <GlowCard badge="✂️ CORTE LIMPIO EN api/" title="api/summary.go + api/api.go" accent="cyan" :delay="40">
    <ul>
      <li>Ruta registrada: <code>GET /api/v1/summary</code> (<code>fiber/v2</code>).</li>
      <li>Usa <code>store.Get().GetAllEndpointStatuses(...)</code> y <code>logr.Errorf</code>.</li>
      <li><code>TestEndpointSummary</code> valida <code>UP</code> y <code>DEGRADED</code>.</li>
      <li><code>go test -race ./api</code>: <strong>100% PASS (1,28 s)</strong>.</li>
    </ul>
  </GlowCard>

  <GlowCard badge="📡 RESPUESTA HTTP REAL (:8089)" title="Gatus arrancado en vivo" accent="emerald" :delay="90">
    <ul>
      <li><code>GET http://127.0.0.1:8089/api/v1/summary</code></li>
      <li>Estado: <strong><code>HTTP/1.1 200 OK</code></strong></li>
      <li>Payload: <code>{"total":1,"healthy":1,"unhealthy":0,"status":"UP"}</code></li>
      <li>Reglas promovidas: <strong><code>nilerr: 0</code> · <code>log.Print*: 0</code></strong></li>
    </ul>
  </GlowCard>
</div>

<div class="mt-4 p-3 rounded-lg bg-slate-950 border border-emerald-400/60 font-mono text-xs flex justify-between text-slate-200">
  <span>🟢 [0 TOKENS] Nivel 0+2 AST</span>
  <span>🔵 [5,3/12 GB] Qwen3.5-9B Vulkan</span>
  <span>🟢 [0 TOKENS · 628 ms] Lint + Baseline (550)</span>
  <span>✅ HTTP 200 UP</span>
</div>

---
transition: slide-left
---

<div class="slide-kicker">ACTO 6 · EXPERIMENTO A/B (TRACES.JSONL) Y PRÓXIMO EPISODIO</div>

# ¿Conviene Meter `ruleguard` en el Prompt Inicial?

<p class="slide-subtitle">
  Telemetría real medida sobre <code>Qwen3.5-9B</code> (Vulkan 12 GB) con <code>gojig -ab-summary</code>
</p>

<div class="mt-3 p-4 rounded-xl bg-slate-900/90 border border-slate-700 font-mono text-sm">

| Modo de Reglas | Prompt Tok | Output Tok | Total Tok | Latencia |
|---|---:|---:|---:|---:|
| **`zero-token`** *(baseline)* | **2.327** | 967 | **3.294** | 46,7 s |
| **`one-liner`** *(preventivo)* | **2.572** *(+245)* | 967 | **3.539** | **45,8 s** |
| **`full-dsl`** *(DSL completo)* | **3.021** *(+694)* | 1.031 | **4.052 (+23%)** | 51,2 s |

</div>

<div class="mt-4 p-4 rounded-xl bg-emerald-950/50 border border-emerald-500/50 text-sm text-emerald-200">
  <strong>🚀 Episodio 07 — Generador Automático de PRs Open-Source (<code>go_prepare_pr</code>) + Parte 3:</strong><br/>
  Convertir arreglos verificados (<code>sql.ErrNoRows</code>, <code>log.Printf</code>) en Pull Requests limpios con confirmación humana (0 AI slop) + OpenAPI Contract-First, <code>sqlc</code> y <code>llms.txt</code>.
</div>
