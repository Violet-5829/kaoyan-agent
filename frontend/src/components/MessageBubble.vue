<script setup lang="ts">
import { User, Bot } from 'lucide-vue-next'
import MarkdownRenderer from './MarkdownRenderer.vue'
import SourcePanel from './SourcePanel.vue'

defineProps<{
  role: 'user' | 'assistant'
  content: string
  sources?: any[]
  isMobile?: boolean
  isStreaming?: boolean
}>()
</script>

<template>
  <div class="flex gap-3 py-3" :class="role === 'user' ? 'flex-row-reverse' : ''">
    <div
      class="w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0"
      :class="role === 'user' ? 'bg-app-accent text-white' : 'bg-gray-100 text-app-accent'"
    >
      <component :is="role === 'user' ? User : Bot" :size="16" />
    </div>
    <div
      class="max-w-[80%] rounded-app-sm px-4 py-2.5"
      :class="role === 'user'
        ? 'bg-app-accent text-white'
        : 'bg-white border border-gray-100 shadow-sm'"
    >
      <template v-if="role === 'user'">
        <div class="text-sm whitespace-pre-wrap">{{ content }}</div>
      </template>
      <template v-else>
        <!-- 流式生成中：显示状态指示 -->
        <div v-if="isStreaming" class="mb-2 flex items-center gap-2">
          <span class="text-xs text-gray-400">
            {{ content ? '正在生成...' : '思考中' }}
          </span>
          <span class="flex gap-1">
            <span class="w-1.5 h-1.5 rounded-full bg-app-accent animate-bounce" style="animation-delay: 0ms" />
            <span class="w-1.5 h-1.5 rounded-full bg-app-accent animate-bounce" style="animation-delay: 150ms" />
            <span class="w-1.5 h-1.5 rounded-full bg-app-accent animate-bounce" style="animation-delay: 300ms" />
          </span>
        </div>
        <!-- 流式结束但无内容 → 异常兜底 -->
        <div v-if="!isStreaming && !content" class="text-sm text-gray-400">
          未能获取回复，请检查后端服务是否正常运行
        </div>
        <!-- 内容 -->
        <MarkdownRenderer v-if="content" :content="content" :is-mobile="isMobile" />
        <!-- 来源 -->
        <SourcePanel v-if="!isStreaming && sources && sources.length > 0" :sources="sources" :is-mobile="isMobile" />
      </template>
    </div>
  </div>
</template>
