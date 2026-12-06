<template>
  <div class="scenarios-grid">
    <!-- Escenario 1: Efecto Baliza IoT -->
    <div class="sc-card amber">
      <div class="sc-visual">
        <svg viewBox="0 0 120 64" class="sc-svg">
          <circle cx="60" cy="34" r="6" fill="#f59e0b" />
          <circle cx="60" cy="34" r="12" fill="none" stroke="#f59e0b" stroke-width="1.8" class="wave w1" />
          <circle cx="60" cy="34" r="20" fill="none" stroke="#f59e0b" stroke-width="1.4" class="wave w2" />
          <path d="M 44 50 L 76 50 L 68 38 L 52 38 Z" fill="rgba(245, 158, 11, 0.35)" stroke="#f59e0b" stroke-width="1.3" />
        </svg>
        <span class="sc-tag">CATALIZADOR 01 · REGULACIÓN</span>
      </div>
      <h3>Normativa: IoT → «Efecto Baliza»</h3>
      <ul>
        <li><strong>Endurecimiento legal:</strong> exigencia de registro conectado y trazable en tiempo real.</li>
        <li><strong>Analogía Baliza DGT:</strong> si pasa a ser obligatorio, la demanda se multiplica de golpe.</li>
        <li><strong>Ventaja del primero:</strong> estar ya homologados captura la ola desde el día 1.</li>
      </ul>
    </div>

    <!-- Escenario 2: Certificar Temperatura -->
    <div class="sc-card cyan">
      <div class="sc-visual">
        <svg viewBox="0 0 120 64" class="sc-svg">
          <rect x="53" y="8" width="14" height="36" rx="7" fill="#0f172a" stroke="#00add8" stroke-width="1.8" />
          <circle cx="60" cy="46" r="10" fill="#00add8" />
          <rect x="57" y="20" width="6" height="24" rx="3" fill="#38bdf8" class="thermo-bar" />
          <circle cx="84" cy="22" r="9" fill="rgba(16,185,129,0.2)" stroke="#10b981" stroke-width="1.5" />
          <path d="M 80 22 L 83 25 L 88.5 18.5" fill="none" stroke="#10b981" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
        <span class="sc-tag">CATALIZADOR 02 · DIFERENCIACIÓN</span>
      </div>
      <h3>Certificar Temperatura</h3>
      <ul>
        <li><strong>Salto metrológico:</strong> pasar de lectura informativa a medición oficial certificada.</li>
        <li><strong>Escudo ante inspección:</strong> validez en auditorías sanitarias y ahorro de mermas.</li>
        <li><strong>Foso defensivo:</strong> nos separa de sensores genéricos baratos sin respaldo.</li>
      </ul>
    </div>

    <!-- Escenario 3: Boca a Boca -->
    <div class="sc-card emerald">
      <div class="sc-visual">
        <svg viewBox="0 0 120 64" class="sc-svg">
          <line x1="32" y1="36" x2="60" y2="18" stroke="#10b981" stroke-width="1.6" class="flow-line" />
          <line x1="32" y1="36" x2="62" y2="48" stroke="#10b981" stroke-width="1.6" class="flow-line" />
          <line x1="60" y1="18" x2="90" y2="28" stroke="#10b981" stroke-width="1.6" class="flow-line" />
          <line x1="62" y1="48" x2="90" y2="28" stroke="#10b981" stroke-width="1.6" class="flow-line" />
          <circle cx="32" cy="36" r="6" fill="#10b981" />
          <circle cx="60" cy="18" r="5.5" fill="#34d399" />
          <circle cx="62" cy="48" r="5.5" fill="#34d399" />
          <circle cx="90" cy="28" r="6.5" fill="#00add8" />
        </svg>
        <span class="sc-tag">CATALIZADOR 03 · RED ORGÁNICA</span>
      </div>
      <h3>Crecimiento Boca a Boca</h3>
      <ul>
        <li><strong>Prescripción hostelera:</strong> un restaurante confía antes en otro local vecino que en anuncios.</li>
        <li><strong>CAC decreciente:</strong> cada instalación fiable trae nuevos clientes sin coste publicitario.</li>
        <li><strong>Requisito clave:</strong> cero falsas alarmas y puesta en marcha impecable.</li>
      </ul>
    </div>
  </div>
</template>

<style scoped>
.scenarios-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  flex: 1;
  min-height: 0;
}

.sc-card {
  background: linear-gradient(165deg, rgba(24, 31, 44, 0.88), rgba(14, 19, 28, 0.92));
  border: 1px solid rgba(148, 163, 184, 0.18);
  border-radius: 12px;
  padding: 11px 14px;
  display: flex;
  flex-direction: column;
  transition: transform 0.22s ease, border-color 0.22s ease;
}

.sc-card:hover {
  transform: translateY(-3px);
  border-color: var(--sc-c);
}

.sc-card.amber { --sc-c: #f59e0b; }
.sc-card.cyan { --sc-c: #00add8; }
.sc-card.emerald { --sc-c: #10b981; }

.sc-visual {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  margin-bottom: 4px;
}

.sc-svg {
  width: 100%;
  height: 58px;
  background: rgba(10, 15, 24, 0.65);
  border-radius: 8px;
  border: 1px solid rgba(148, 163, 184, 0.12);
  margin-bottom: 7px;
}

.wave {
  animation: beaconWave 2.2s ease-out infinite;
}
.wave.w2 {
  animation-delay: 1.1s;
}

.sc-tag {
  font-family: 'DejaVu Sans Mono', ui-monospace, monospace;
  font-size: 0.55rem;
  font-weight: 700;
  color: var(--sc-c);
  letter-spacing: 0.05em;
}

h3 {
  font-size: 0.9rem;
  font-weight: 800;
  color: #f8fafc;
  margin: 2px 0 7px 0;
}

ul {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 0.7rem;
  line-height: 1.35;
  color: #cbd5e1;
}

li {
  position: relative;
  padding-left: 12px;
}

li::before {
  content: '▸';
  position: absolute;
  left: 0;
  color: var(--sc-c);
  font-weight: 700;
}

strong {
  color: #f8fafc;
}
</style>

