---
theme: default
title: "gojig MCP — La Factoría Determinista en Go"
colorSchema: dark
aspectRatio: 16/9
canvasWidth: 980
transition: slide-left
mdc: true
---

<GojigFactoryComic />

---
transition: slide-left
---

<div class="slide-kicker">RESUMEN DE ARQUITECTURA · REPO OFICIAL EQUILIBRISTOFGO/GOJIG</div>

# El Mapa de `gojig`: 11 Herramientas Go + 7B Local en 12 GB

<p class="slide-subtitle">
  Cero tokens de arquitectura en el prompt · Validación determinista en local · $0.00 de API
</p>

<div class="stage-grid-3">
  <GlowCard badge="1 · CONTEXTO (0 TOKENS)" title="Compilador y AST Nativo" accent="cyan" :delay="40">
    <ul>
      <li><strong>01 · gopls:</strong> referencias y <code>rename</code> AST.</li>
      <li><strong>02 · go/parser + types:</strong> esqueletos y <code>MissingMethod</code>.</li>
      <li><strong>03 · goimports:</strong> imports y <code>gofmt</code> automáticos.</li>
      <li><strong>04 · go vet:</strong> <code>copylocks</code> y <code>lostcancel</code>.</li>
    </ul>
  </GlowCard>

  <GlowCard badge="2 · MEMORIA Y RUNTIME" title="Bugs Ocultos antes de Prod" accent="amber" :delay="90">
    <ul>
      <li><strong>05 · SSA nilness:</strong> punteros <code>nil</code> estáticos.</li>
      <li><strong>06 · fieldalignment:</strong> padding 64-bit (<code>-33%</code> RAM).</li>
      <li><strong>07 · -race + leaks:</strong> colisiones y goroutines.</li>
      <li><strong>08 · Delve rpc2:</strong> snapshot de locales en fallo.</li>
    </ul>
  </GlowCard>

  <GlowCard badge="3 · EL EMBUDO Y PAREDES" title="Arquitectura y Calidad Real" accent="emerald" :delay="140">
    <ul>
      <li><strong>09 · ruleguard:</strong> paredes GoF dinámicas <code>.clef/</code>.</li>
      <li><strong>10 · gremlins:</strong> mutation testing (<code>100%</code> killed).</li>
      <li><strong>11 · fuzz + escape:</strong> 2,5M execs/2s y heap check.</li>
      <li><strong>Stack 12 GB:</strong> <code>Qwen 7B INT4</code> + <code>Continue</code> + <code>ovms-tool-proxy</code>.</li>
    </ul>
  </GlowCard>
</div>

<div class="deck-footer">
  <span>GITHUB: equilibristofgo/gojig · DEMOS: equilibristofgo/sandbox/15_golang_tools</span>
  <span>EPISODIO 05 · EL DESPERTAR DE LOS GUARDARRAÍLES</span>
</div>

---
transition: slide-left
---

<DuckXrayZoom />

---
transition: slide-left
---

<div class="slide-kicker">TRÁFICO REAL CAPTURADO 1 / 3 · CONTINUE.DEV ↔ OVMS-TOOL-PROXY (:8001)</div>

# De JSON Crudo de Qwen 7B a `tool_call` Validada (0 MB VRAM)

<div class="grid grid-cols-2 gap-5 mt-5">
  <div class="rounded-xl border border-amber-400/50 bg-slate-950/90 p-5">
    <div class="text-xs font-bold tracking-widest text-amber-400 mb-3">1. RESPUESTA CRUDA DE qwen2.5-coder:7b (OVMS :8000)</div>

```json
{
  "name": "gojig_implement_go_feature",
  "arguments": {
    "goal": "Implement Duck with Strategy pattern",
    "target": "duck.go -> duck_test.go",
    "symbols": [
      "FlyBehavior", "QuackBehavior",
      "Display", "SetFlyBehavior", "NewTurboDuck"
    ]
  }
}
```

  </div>
  <div class="rounded-xl border border-emerald-400/60 bg-slate-950/90 p-5">
    <div class="text-xs font-bold tracking-widest text-emerald-400 mb-3">2. PROMOCIÓN + EVALUACIÓN EN ovms-tool-proxy (:8001)</div>

```json
{
  "model": "qwen2.5-coder:7b",
  "tools_count": 28,
  "status": 200,
  "promoted_tool": "gojig_implement_go_feature",
  "eval_ok": true,
  "eval_reason": "ok"
}
```

  </div>
</div>

<div class="mt-5 rounded-xl border border-cyan-500/30 bg-slate-900/70 px-5 py-3 text-sm text-slate-200 flex items-center justify-between">
  <span><strong class="text-amber-300">Problema:</strong> los modelos locales 7B suelen devolver la tool como texto plano en <code>content</code>.</span>
  <span><strong class="text-emerald-300">Solución Go:</strong> el proxy la promociona a <code>tool_calls</code> y valida el schema en CPU.</span>
</div>

<div class="deck-footer">
  <span>TRAZA REAL: /tmp/gojig_proxy_trace.jsonl · 0 MB VRAM EXTRA</span>
  <span>ORQUESTACIÓN TRANSPARENTE EN PUERTO :8001</span>
</div>

---
transition: slide-left
---

<div class="slide-kicker">TRÁFICO REAL CAPTURADO 2 / 3 · POR DENTRO DEL MCP gojig (API ↔ GUARDARRAÍLES)</div>

# Logs Internos: 0 Tokens... ¡Hasta Que un Guardarraíl Falla!

<div class="grid grid-cols-12 gap-4 mt-4">
  <div class="col-span-7 rounded-xl border border-cyan-400/60 bg-slate-950/90 p-4">
    <div class="text-xs font-bold tracking-widest text-cyan-400 mb-2">LOG INTERNO DE gojig -serve-mcp (ORDEN CRONOLÓGICO)</div>

```log
[0 TOKENS]  Fase 1: gopls ubica Duck en duck.go + duck_test.go
[API LLM#2] POST :8000/v1/chat/completions (solo contrato mínimo)
[0 TOKENS]  patch.go aplica parche + goimports + gofmt
[0 TOKENS]  Guardarraíl: gopls ✓  go vet ✓  ruleguard ✓
[0 TOKENS]  Guardarraíl: go test -race ./... -> FAIL / PASS
[SI FALLA]  POST :8000/v1/chat/completions (Retry con error exacto)
[0 TOKENS]  Re-validación completa -> 4/4 PASS (VERDE)
```

  </div>
  <div class="col-span-5 rounded-xl border border-amber-400/60 bg-slate-950/90 p-4 flex flex-col justify-between">
    <div>
      <div class="text-xs font-bold tracking-widest text-amber-400 mb-3">¿POR QUÉ VÍA API? (LOCAL O REMOTA)</div>
      <ul class="text-xs text-slate-200 space-y-2.5 leading-relaxed">
        <li><strong class="text-sky-300">Harnesses de pago</strong> (Antigravity, Cursor, Claude Code) ya hacen esta orquestación por dentro.</li>
        <li><strong class="text-emerald-300">Si vas por API</strong> (local con OVMS/Ollama o remota), el LLM solo genera texto: necesita un arnés.</li>
        <li><strong class="text-amber-300">Responsabilidad clara:</strong> el LLM genera/corrige código; los guardarraíles Go validan a 0 tokens y devuelven el error exacto si falla.</li>
      </ul>
    </div>
    <div class="mt-3 rounded-lg bg-slate-900/90 border border-emerald-500/40 px-3 py-2 text-xs text-emerald-300 font-mono">
      IDE → API #1 → MCP → [Go ↔ API #2] → IDE
    </div>
  </div>
</div>

<div class="deck-footer">
  <span>ARNÉS ABIERTO: github.com/equilibristofgo/gojig · COMPATIBLE CON CUALQUIER API OPENAI</span>
  <span>EL LLM GENERA · EL COMPILADOR GO VALIDA Y REBOTA ERRORES</span>
</div>

---
transition: slide-left
---

<div class="slide-kicker">TRÁFICO REAL CAPTURADO 3 / 3 · CONTINUE.DEV ↔ BINARIO gojig MCP (STDIO)</div>

# El Contrato MCP: 1 Línea Entra, 50 Líneas Verificadas Salen

<div class="grid grid-cols-2 gap-5 mt-5">
  <div class="rounded-xl border border-sky-400/60 bg-slate-950/90 p-5">
    <div class="text-xs font-bold tracking-widest text-sky-400 mb-3"><<< PETICIÓN JSON-RPC 2.0 (Continue → gojig)</div>

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {
    "name": "implement_go_feature",
    "arguments": {
      "goal": "Implement Duck Strategy (duck.go)"
    }
  }
}
```

  </div>
  <div class="rounded-xl border border-emerald-400/70 bg-slate-950/90 p-5">
    <div class="text-xs font-bold tracking-widest text-emerald-400 mb-3">>>> RESPUESTA JSON-RPC 2.0 (gojig → Continue)</div>

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "isError": false,
    "content": [{
      "type": "text",
      "text": "OK: verified (gopls + vet + tests)"
    }]
  }
}
```

  </div>
</div>

<div class="mt-5 rounded-xl border border-emerald-500/30 bg-slate-900/70 px-5 py-3 text-sm text-slate-200 flex items-center justify-between">
  <span><strong class="text-sky-300">Entrada:</strong> 1 petición JSON-RPC por stdio con la intención de negocio.</span>
  <span><strong class="text-emerald-300">Salida:</strong> 50 líneas de Go idiomático verificadas por el embudo determinista.</span>
</div>

<div class="deck-footer">
  <span>TRAZA REAL: /tmp/gojig_mcp_wire.log · BINARIO: equilibristofgo/gojig/bin/gojig</span>
  <span>EL LLM Y EL IDE SON INTERCAMBIABLES · EL EMBUDO ES PERMANENTE</span>
</div>

