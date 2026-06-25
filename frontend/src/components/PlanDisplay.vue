<script setup lang="ts">
import { RefreshCw } from 'lucide-vue-next'
import MarkdownRenderer from './MarkdownRenderer.vue'

defineProps<{ content: string; isMobile?: boolean; loading?: boolean }>()
const emit = defineEmits<{ regenerate: [] }>()
</script>

<template>
  <div v-if="!content && !loading" class="text-center py-8 text-app-text-secondary text-sm">
    请先填写备考信息，然后生成学习规划
  </div>
  <div v-else-if="loading" class="text-center py-8 text-app-text-secondary text-sm">
    正在生成学习规划...
  </div>
  <div v-else class="bg-white rounded-app shadow-app" :class="isMobile ? 'p-4' : 'p-8'">
    <div class="flex items-center justify-between mb-6">
      <h2 class="font-bold text-app-text-primary" :class="isMobile ? 'text-base' : 'text-lg'">你的学习规划</h2>
      <button
        class="flex items-center gap-1 text-xs text-app-accent hover:underline min-touch"
        @click="emit('regenerate')"
      >
        <RefreshCw :size="14" /> 重新生成
      </button>
    </div>
    <div :class="isMobile ? '' : 'max-w-3xl'">
      <MarkdownRenderer :content="content" :is-mobile="isMobile" />
    </div>
  </div>
</template>
