<script setup lang="ts">
import { computed } from 'vue'
import { BookOpen, MessageCircle, Calendar, Search, FileText } from 'lucide-vue-next'

const props = defineProps<{ modelValue: string; isMobile?: boolean }>()
const emit = defineEmits<{ 'update:modelValue': [value: string] }>()

const modes = [
  { value: 'auto', label: '智能问答', icon: MessageCircle, desc: '自动识别问题类型' },
  { value: 'doc_qa', label: '文档问答', icon: FileText, desc: '基于上传的资料回答' },
  { value: 'general', label: '科目问答', icon: BookOpen, desc: '数学/英语/政治/专业课' },
  { value: 'study_plan', label: '学习规划', icon: Calendar, desc: '生成备考计划' },
  { value: 'school_select', label: '择校分析', icon: Search, desc: '院校专业分析' },
]
</script>

<template>
  <div :class="isMobile ? 'flex gap-1 overflow-x-auto pb-1' : 'space-y-1'">
    <button
      v-for="mode in modes"
      :key="mode.value"
      class="flex items-center gap-2 px-3 py-2 rounded-lg text-left text-sm transition-colors min-touch"
      :class="[
        modelValue === mode.value
          ? 'bg-app-accent text-white'
          : 'text-app-text-secondary hover:bg-gray-100',
        isMobile ? 'flex-shrink-0 whitespace-nowrap' : 'w-full',
      ]"
      @click="emit('update:modelValue', mode.value)"
    >
      <component :is="mode.icon" :size="16" />
      <span v-if="!isMobile || true">
        <div class="font-medium text-xs">{{ mode.label }}</div>
        <div v-if="!isMobile" class="text-xs opacity-75">{{ mode.desc }}</div>
      </span>
    </button>
  </div>
</template>
