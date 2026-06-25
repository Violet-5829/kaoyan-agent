<script setup lang="ts">
defineProps<{ title: string; value: string | number; color?: string }>()
</script>

<template>
  <div class="bg-white rounded-app shadow-app p-4 flex items-center gap-3">
    <div
      class="w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0"
      :class="color || 'bg-app-accent-light'"
    >
      <slot name="icon" />
    </div>
    <div>
      <div class="text-2xl font-bold text-app-text-primary">{{ value }}</div>
      <div class="text-sm text-app-text-secondary">{{ title }}</div>
    </div>
  </div>
</template>
