---
theme: default
title: "De la Idea a la Empresa: Hoja de Ruta y Valor"
info: |
  Presentación interactiva en Slidev + Vue 3 basada en el esquema anual de hoja de ruta,
  validación en hostelería, certificación, pacto de socios y ronda F&F.
colorSchema: dark
aspectRatio: 16/9
canvasWidth: 980
transition: slide-left
mdc: true
drawings:
  enabled: true
  persist: false
  presenterOnly: false
  syncAll: true
---

<div class="slide-kicker">PLANIFICACIÓN ANUAL · MAPA INTERACTIVO DE BLOQUES</div>

# De la Idea a la Empresa: Hoja de Ruta y Valor

<p class="slide-subtitle">
  Del prototipo validado en casa a la certificación, pacto de socios, ronda F&amp;F y escalado comercial
</p>

<ValueCurveHero />

<div class="deck-footer">
  <span>HOJA DE RUTA ESTRATÉGICA · DE PROTOTIPO A EMPRESA</span>
  <span>01 / 08</span>
</div>

<!--
Portada interactiva:
- Puedes hacer clic directamente en cualquiera de las 6 tarjetas superiores para saltar a ese bloque.
- Pulsa la tecla 'D' en cualquier momento para activar el lápiz y dibujar encima de la diapositiva o la curva de valor.
-->

---
transition: slide-left
---

<BlockNav :active="1" />

<div class="slide-kicker">BLOQUE 01 // QUÉ LLEVAMOS HOY</div>

# Punto de partida: del concepto al MVP validado en casa

<p class="slide-subtitle">
  Todo el riesgo técnico inicial ya se ha asumido y resuelto antes de salir a validar al mercado
</p>

<div class="stage-grid-3">
  <GlowCard badge="01 · PRODUCTO FÍSICO" title="Idea, Diseño y Prototipo" accent="emerald" :delay="40">
    <ul>
      <li><strong>Idea aterrizada:</strong> problema concreto definido y propuesta de solución clara.</li>
      <li><strong>Prototipo y diseño:</strong> iteración de formato físico, sensores y electrónica.</li>
      <li><strong>Construcción física:</strong> unidad funcional ensamblada y operativa.</li>
    </ul>
  </GlowCard>

  <GlowCard badge="02 · PLATAFORMA TÉCNICA" title="Infraestructura y MVP" accent="cyan" :delay="110">
    <ul>
      <li><strong>Infra y Stack:</strong> arquitectura técnica elegida de extremo a extremo.</li>
      <li><strong>Construcción de infra:</strong> backend, conectividad y recepción de datos listos.</li>
      <li><strong>Mínimo Viable (MVP):</strong> sistema completo funcionando de punta a punta.</li>
    </ul>
  </GlowCard>

  <GlowCard badge="03 · VALIDACIÓN Y COSTE" title="Testing en Casa e Inversión" accent="amber" :delay="180">
    <ul>
      <li><strong>Testing en casa:</strong> estabilidad comprobada en entorno controlado.</li>
      <li><strong>Coste directo:</strong> <code>600 € + ???</code> en componentes, pruebas e iteraciones.</li>
      <li><strong>Horas de ingeniería:</strong> capital intelectual clave aún sin traducir a euros.</li>
    </ul>
  </GlowCard>
</div>

<QuestionBanner tag="PRECIO Y VALOR ???" tone="amber">
  Coste directo acumulado: <strong>600 € + ???</strong> de desarrollo propio. ¿Qué valor base tiene hoy el activo tecnológico antes de validar ventas en calle?
</QuestionBanner>

<div class="deck-footer">
  <span>HOJA DE RUTA ESTRATÉGICA · BLOQUE 01</span>
  <span>02 / 08</span>
</div>

<!--
Aquí repasamos lo que ya existe hoy: diseño, prototipo construido, infraestructura funcionando y testing en casa superado.
La primera incógnita del papel: llevamos 600€ más nuestras horas... ¿cuánto vale la empresa hoy?
-->

---
transition: slide-left
---

<BlockNav :active="2" />

<div class="slide-kicker">BLOQUE 02 // DICIEMBRE – FEBRERO</div>

# Salir de casa: validación real, tirada y plan de negocio

<p class="slide-subtitle">
  Tres meses para contrastar el producto con hostelería y preparar la base técnica y financiera
</p>

<div class="stage-grid-2x2">
  <GlowCard badge="ENTORNO CERCANO" title="Familia y ¿Testing en Familia?" accent="emerald" :compact="true" :delay="40">
    <ul>
      <li><strong>Apoyo inicial:</strong> primer círculo de confianza para contrastar uso real.</li>
      <li><strong>Testing fuera de casa:</strong> detectar fallos de instalación o cobertura reales.</li>
    </ul>
  </GlowCard>

  <GlowCard badge="MERCADO REAL" title="Prospección en Restaurantes" accent="cyan" :compact="true" :delay="90">
    <ul>
      <li><strong>Escuchar al hostelero:</strong> validar dolor diario, rutina de cámaras y objeciones.</li>
      <li><strong>Disposición de pago:</strong> medir interés real antes de cerrar tarifas.</li>
    </ul>
  </GlowCard>

  <GlowCard badge="HARDWARE PRE-HOMOLOGACIÓN" title="Nueva Tirada para Certificación" accent="purple" :compact="true" :delay="140">
    <ul>
      <li><strong>Iteración industrializable:</strong> diseño electrónico pensado ya para ensayo oficial.</li>
      <li><strong>Flecha directa a Valor:</strong> desbloquea el salto de valoración en mayo.</li>
    </ul>
  </GlowCard>

  <GlowCard badge="ESTRATEGIA Y SOCIOS" title="Plan de Negocio Inicial" accent="amber" :compact="true" :delay="190">
    <ul>
      <li><strong>Aterrizar hipótesis:</strong> volumen objetivo, inversión requerida y retorno.</li>
      <li><strong>Pieza llave:</strong> base numérica para pactar el futuro Contrato de Socios.</li>
    </ul>
  </GlowCard>
</div>

<QuestionBanner tag="VALOR EN FEB ???" tone="amber">
  Con feedback real de restaurantes, una tirada lista para certificar y un <strong>Plan de Negocio</strong> escrito, el proyecto deja de ser un experimento casero.
</QuestionBanner>

<div class="deck-footer">
  <span>HOJA DE RUTA ESTRATÉGICA · BLOQUE 02</span>
  <span>03 / 08</span>
</div>

<!--
Entre diciembre y febrero salimos a la calle: pruebas en entorno familiar, prospección directa en restaurantes,
nueva tirada lista para certificar y redacción del plan de negocio.
-->

---
transition: slide-left
---

<BlockNav :active="3" />

<div class="slide-kicker">BLOQUE 03 // MARZO – ABRIL</div>

# Preparar la pista: legalidad, precios y distribución

<p class="slide-subtitle">
  Construir el envoltorio legal, económico y comercial antes de abrir ventas y constituir sociedad
</p>

<div class="stage-grid-3">
  <GlowCard badge="01 · BLINDAJE JURÍDICO" title="Legalidad y Contratos" accent="cyan" :delay="40">
    <ul>
      <li><strong>Marco regulatorio:</strong> requisitos legales de venta de hardware IoT y datos.</li>
      <li><strong>Contratos tipo:</strong> condiciones de servicio, garantías, SLA y privacidad.</li>
      <li><strong>Proveedores:</strong> asegurar fabricación y suministro sin riesgos ocultos.</li>
    </ul>
  </GlowCard>

  <GlowCard badge="02 · UNIT ECONOMICS" title="Estimar Precios y Gastos" accent="amber" :delay="110">
    <ul>
      <li><strong>Escandallo unitario:</strong> coste exacto por dispositivo fabricado en serie corta.</li>
      <li><strong>Gastos recurrentes:</strong> servidor, conectividad IoT, soporte y estructura.</li>
      <li><strong>Modelo de ingresos:</strong> venta de equipo vs suscripción recurrente de servicio.</li>
    </ul>
  </GlowCard>

  <GlowCard badge="03 · GO-TO-MARKET" title="Web, Distribución y Publi" accent="emerald" :delay="180">
    <ul>
      <li><strong>Web comercial:</strong> escaparate claro orientado a conversión y confianza B2B.</li>
      <li><strong>Distribución:</strong> logística de entrega, autoinstalación o canal técnico.</li>
      <li><strong>Publicidad:</strong> primeros impactos segmentados en restauración y frío.</li>
    </ul>
  </GlowCard>
</div>

<QuestionBanner tag="MARGEN Y PVP ???" tone="amber">
  Objetivo crítico de abril: transformar el <strong>«600 € + ???»</strong> inicial en un escandallo unitario exacto y un precio comercial con margen sano.
</QuestionBanner>

<div class="deck-footer">
  <span>HOJA DE RUTA ESTRATÉGICA · BLOQUE 03</span>
  <span>04 / 08</span>
</div>

<!--
Marzo y abril preparan la maquinaria comercial: contratos, cálculo exacto de costes/precios y canales de web, distribución y publicidad.
-->

---
transition: slide-left
---

<BlockNav :active="4" />

<div class="slide-kicker">BLOQUE 04 (PARTE 1) // MAYO – JUNIO: HITOS ESTRUCTURALES</div>

# El punto de inflexión: Certificación oficial y Empresa

<p class="slide-subtitle">
  El proyecto supera la barrera regulatoria y adquiere entidad jurídica y reglas claras entre socios
</p>

<div class="stage-grid-2">
  <GlowCard badge="HITO TÉCNICO Y REGULATORIO" title="Certificación del Producto" accent="emerald" :delay="50">
    <ul>
      <li><strong>Homologación superada:</strong> culmina el trabajo de la nueva tirada iniciada en invierno.</li>
      <li><strong>Permiso para vender:</strong> desbloquea comercialización legal sin fricciones regulatorias.</li>
      <li><strong>Barrera competitiva:</strong> nos separa de prototipos caseros y multiplica el valor del activo.</li>
      <li><strong>Confianza hostelera:</strong> respaldo clave ante clientes e inspecciones técnicas.</li>
    </ul>
  </GlowCard>

  <GlowCard badge="HITO SOCIETARIO Y DE GOBIERNO" title="Empresa + Contrato de Socios" accent="cyan" :delay="130">
    <ul>
      <li><strong>Constitución societaria:</strong> vehículo jurídico listo para facturar y recibir inversión.</li>
      <li><strong>Contrato de socios:</strong> reparto de participaciones, roles, dedicación y gobernanza.</li>
      <li><strong>Cláusulas críticas:</strong> permanencia (<em>vesting</em>), salidas y valoración de lo aportado.</li>
      <li><strong>Orden correcto:</strong> blindar el pacto interno justo antes de dar entrada a capital F&amp;F.</li>
    </ul>
  </GlowCard>
</div>

<QuestionBanner tag="EL CRUCE CLAVE" tone="cyan">
  <strong>Certificación + Sociedad + Pacto de Socios</strong> convierten el prototipo en una empresa invertible. Siguiente pantalla: cómo calculamos la ronda F&amp;F.
</QuestionBanner>

<div class="deck-footer">
  <span>HOJA DE RUTA ESTRATÉGICA · BLOQUE 04A</span>
  <span>05 / 08</span>
</div>

<!--
Mayo y junio marcan el antes y el después: certificamos el dispositivo y constituimos la sociedad con su pacto de socios.
-->

---
transition: slide-left
---

<BlockNav :active="4" />

<div class="slide-kicker">BLOQUE 04 (PARTE 2) // MAYO – JUNIO: SIMULADOR DE VALORACIÓN Y RONDA F&amp;F</div>

# El cruce de tus flechas: Valor, Socios y Ronda F&amp;F (10k €)

<p class="slide-subtitle">
  Mueve los controles en directo para explorar qué implica ceder un 1%, un 5% o un 10% en la ronda Friends &amp; Family
</p>

<ValuationSimulator />

<QuestionBanner tag="RONDA 10K / ¿%?" tone="amber">
  En tu esquema apuntas <strong>«Ronda F&amp;F 10 mil → 1% ??»</strong>: prueba el simulador arriba para acordar una valoración defendible con familia y amigos.
</QuestionBanner>

<div class="deck-footer">
  <span>HOJA DE RUTA ESTRATÉGICA · BLOQUE 04B (INTERACTIVO)</span>
  <span>06 / 08</span>
</div>

<!--
Diapositiva estrella interactiva:
A la izquierda vemos animadas las flechas exactas de tu papel (Nueva tirada + Plan de negocio -> Valor <-> Contrato de socios).
A la derecha puedes mover en vivo el capital de la ronda y el porcentaje cedido para ver al instante la valoración post-money y pre-money.
-->

---
transition: slide-left
---

<BlockNav :active="5" />

<div class="slide-kicker">BLOQUE 05 // JULIO – DICIEMBRE Y SALTO A 2027</div>

# Tracción comercial en el 2º semestre y horizonte 2027

<p class="slide-subtitle">
  Con producto certificado, empresa activa y caja inicial, el foco pasa al 100% a ventas y aprendizaje en mercado
</p>

<div class="stage-grid-2">
  <GlowCard badge="JULIO – DICIEMBRE · FASE DE MERCADO" title="Despliegue Comercial (???)" accent="cyan" :delay="50">
    <ul>
      <li><strong>Canal a validar:</strong> venta directa a restaurantes, instaladores de frío industrial o canal online.</li>
      <li><strong>Primeros clientes de pago:</strong> convertir la prospección previa en ingresos recurrentes reales.</li>
      <li><strong>Métricas en calle:</strong> coste de captación, tiempos de soporte post-venta y retención.</li>
      <li><strong>Iteración comercial:</strong> ajustar propuesta según qué argumento cierre más locales.</li>
    </ul>
  </GlowCard>

  <GlowCard badge="HORIZONTE 2027 · ESCALADO" title="2027: ¿Cómo Crecer? (???)" accent="purple" :delay="130">
    <ul>
      <li><strong>Industrialización:</strong> saltar de tiradas cortas a volumen para reducir coste unitario.</li>
      <li><strong>Expansión territorial:</strong> acuerdos con distribuidores regionales o equipo comercial propio.</li>
      <li><strong>Vía financiera:</strong> crecer reinvirtiendo ventas propias vs levantar ronda semilla.</li>
      <li><strong>Nuevas verticales:</strong> farmacias, laboratorios, logística alimentaria o supermercados.</li>
    </ul>
  </GlowCard>
</div>

<QuestionBanner tag="DECISIONES ABIERTAS" tone="purple">
  Las interrogaciones de <strong>Comercial ???</strong> y <strong>Crecer ???</strong> están abiertas a propósito: las responderán las métricas reales de los primeros clientes.
</QuestionBanner>

<div class="deck-footer">
  <span>HOJA DE RUTA ESTRATÉGICA · BLOQUE 05</span>
  <span>07 / 08</span>
</div>

<!--
Segundo semestre y 2027: el foco pasa a tracción comercial y decidir con métricas en la mano cómo escalar en 2027.
-->

---
transition: fade
---

<BlockNav :active="6" />

<div class="slide-kicker">BLOQUE 06 // POSIBLES ESCENARIOS FUTUROS</div>

# Palancas de futuro y vientos de cola estratégicos

<p class="slide-subtitle">
  Tres catalizadores que pueden disparar la adopción o blindar el valor de la compañía a medio plazo
</p>

<BeaconScenarios />

<QuestionBanner tag="VISIÓN ESTRATÉGICA" tone="emerald">
  Ejecutar los bloques <strong>01–04</strong> este año nos posiciona con empresa constituida y producto certificado cuando cualquiera de estos tres vientos de cola acelere.
</QuestionBanner>

<div class="deck-footer">
  <span>HOJA DE RUTA ESTRATÉGICA · BLOQUE 06</span>
  <span>08 / 08</span>
</div>

<!--
Cierre con visión de futuro:
1. Endurecimiento normativo estilo baliza DGT (IoT obligatorio).
2. Certificar temperatura para blindar márgenes y barrera técnica.
3. Crecimiento orgánico boca a boca entre hosteleros.
-->

