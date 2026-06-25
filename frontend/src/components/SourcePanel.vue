<script setup lang="ts">
import { FileText, ChevronDown, ChevronUp } from 'lucide-vue-next'
import { ref } from 'vue'

defineProps<{ sources: any[]; isMobile?: boolean }>()

const expanded = ref<Record<number, boolean>>({})

function toggle(idx: number) {
  expanded.value[idx] = !expanded.value[idx]
}
</script>

<template>
  <div v-if="sources.length > 0" class="border-t border-gray-100 pt-3 mt-3">
    <div class="flex items-center gap-1.5 text-xs font-medium text-app-text-secondary mb-2">
      <FileText :size="14" />
      引用来源 ({{ sources.length }})
    </div>
    <div class="space-y-2">
      <div
        v-for="(source, idx) in sources"
        :key="idx"
        class="bg-gray-50 rounded-lg p-2.5 text-xs"
      >
        <div
          class="flex items-center justify-between cursor-pointer min-touch"
          @click="toggle(idx)"
        >
          <div class="flex items-center gap-1.5 text-app-accent font-medium">
            <span>片段 {{ idx + 1 }}</span>
            <span v-if="source.section" class="text-gray-400">| {{ source.section }}</span>
            <span v-if="source.page" class="text-gray-400">第{{ source.page }}页</span>
          </div>
          <component :is="expanded[idx] ? ChevronUp : ChevronDown" :size="14" class="text-gray-400" />
        </div>
        <div v-if="expanded[idx]" class="mt-2 text-app-text-secondary leading-relaxed">
          {{ source.content }}
        </div>
      </div>
    </div>
  </div>
</template>
