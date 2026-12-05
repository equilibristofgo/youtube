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

