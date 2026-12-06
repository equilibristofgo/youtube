<script setup lang="ts">
const props = withDefaults(
  defineProps<{
    badge?: string
    title: string
    accent?: 'cyan' | 'emerald' | 'amber' | 'purple'
    delay?: number
    compact?: boolean
  }>(),
  {
    badge: '',
    accent: 'cyan',
    delay: 0,
    compact: false,
  }
)
</script>

<template>
  <div
    class="glow-card"
    :class="[`accent-${props.accent}`, { 'is-compact': props.compact }]"
    :style="{ animationDelay: `${props.delay}ms` }"
  >
    <div class="top-bar" />
    <div v-if="props.badge" class="card-badge">{{ props.badge }}</div>
    <h3 class="card-title">{{ props.title }}</h3>
    <div class="card-body">
      <slot />
    </div>
  </div>
</template>

<style scoped>
.glow-card {
  position: relative;
  background: linear-gradient(165deg, rgba(24, 31, 44, 0.86), rgba(15, 20, 29, 0.9));
  border: 1px solid rgba(148, 163, 184, 0.16);
  border-radius: 12px;
  padding: 13px 15px 12px 15px;
  backdrop-filter: blur(10px);
  display: flex;
  flex-direction: column;
  animation: floatUp 0.45s cubic-bezier(0.16, 1, 0.3, 1) both;
  transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
  overflow: hidden;
}

.glow-card.is-compact {
  padding: 9px 13px 8px 13px;
}

.glow-card:hover {
  transform: translateY(-2px);
  border-color: var(--card-color);
  box-shadow: 0 10px 26px -10px var(--card-glow);
}

.accent-cyan {
  --card-color: #00add8;
  --card-glow: rgba(0, 173, 216, 0.45);
}
.accent-emerald {
  --card-color: #10b981;
  --card-glow: rgba(16, 185, 129, 0.45);
}
.accent-amber {
  --card-color: #f59e0b;
  --card-glow: rgba(245, 158, 11, 0.45);
}
.accent-purple {
  --card-color: #a855f7;
  --card-glow: rgba(168, 85, 247, 0.45);
}

.top-bar {
  position: absolute;
  top: 0;
  left: 14px;
  right: 14px;
  height: 3px;
  border-radius: 0 0 3px 3px;
  background: var(--card-color);
  box-shadow: 0 0 12px var(--card-glow);
}

.card-badge {
  font-family: 'DejaVu Sans Mono', ui-monospace, monospace;
  font-size: 0.56rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--card-color);
  margin-bottom: 3px;
}

.card-title {
  font-size: 0.92rem;
  font-weight: 700;
  color: #f8fafc;
  margin: 0 0 7px 0;
  line-height: 1.22;
}

.is-compact .card-title {
  font-size: 0.84rem;
  margin-bottom: 4px;
}

.card-body {
  font-size: 0.72rem;
  line-height: 1.38;
  color: #cbd5e1;
}

.is-compact .card-body {
  font-size: 0.68rem;
  line-height: 1.32;
}

.card-body :deep(ul) {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.is-compact .card-body :deep(ul) {
  gap: 3px;
}

.card-body :deep(li) {
  position: relative;
  padding-left: 12px;
  margin: 0;
}

.card-body :deep(li::before) {
  content: '▸';
  position: absolute;
  left: 0;
  top: 0;
  color: var(--card-color);
  font-weight: 700;
}

.card-body :deep(strong) {
  color: #f8fafc;
  font-weight: 700;
}
</style>

