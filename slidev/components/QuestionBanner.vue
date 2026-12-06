<script setup lang="ts">
const props = withDefaults(
  defineProps<{
    tag: string
    tone?: 'amber' | 'cyan' | 'purple' | 'emerald'
  }>(),
  {
    tone: 'amber',
  }
)
</script>

<template>
  <div class="question-banner" :class="`tone-${props.tone}`">
    <div class="tag-pill">
      <span class="pulse-dot" />
      <span>{{ props.tag }}</span>
    </div>
    <div class="banner-text">
      <slot />
    </div>
  </div>
</template>

<style scoped>
.question-banner {
  margin-top: 9px;
  padding: 8px 12px;
  border-radius: 10px;
  border: 1px solid var(--q-color);
  background: var(--q-bg);
  display: flex;
  align-items: center;
  gap: 12px;
  animation: floatUp 0.5s ease both;
  animation-delay: 180ms;
}

.tone-amber {
  --q-color: rgba(245, 158, 11, 0.72);
  --q-solid: #f59e0b;
  --q-bg: linear-gradient(90deg, rgba(45, 33, 14, 0.88), rgba(24, 20, 14, 0.78));
  --q-text-on: #0f172a;
}

.tone-cyan {
  --q-color: rgba(0, 173, 216, 0.72);
  --q-solid: #00add8;
  --q-bg: linear-gradient(90deg, rgba(14, 42, 56, 0.88), rgba(13, 24, 36, 0.78));
  --q-text-on: #061018;
}

.tone-purple {
  --q-color: rgba(168, 85, 247, 0.72);
  --q-solid: #a855f7;
  --q-bg: linear-gradient(90deg, rgba(38, 22, 56, 0.88), rgba(20, 16, 34, 0.78));
  --q-text-on: #ffffff;
}

.tone-emerald {
  --q-color: rgba(16, 185, 129, 0.72);
  --q-solid: #10b981;
  --q-bg: linear-gradient(90deg, rgba(13, 43, 36, 0.88), rgba(12, 27, 24, 0.78));
  --q-text-on: #04130f;
}

.tag-pill {
  flex-shrink: 0;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 10px;
  border-radius: 7px;
  background: var(--q-solid);
  color: var(--q-text-on);
  font-family: 'DejaVu Sans Mono', ui-monospace, monospace;
  font-size: 0.6rem;
  font-weight: 800;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.pulse-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: currentColor;
  animation: pulseDot 1.8s ease-in-out infinite;
}

.banner-text {
  font-size: 0.72rem;
  line-height: 1.32;
  color: #f1f5f9;
}
</style>

