<script setup lang="ts">
import { ref, watch, nextTick } from 'vue'
import MessageBubble from './MessageBubble.vue'
import type { Message } from '@/stores/chat'

const props = defineProps<{
  messages: Message[]
  isStreaming: boolean
  isMobile?: boolean
}>()

const scrollContainer = ref<HTMLElement>()

watch(
  () => props.messages.length,
  async () => {
    await nextTick()
    if (scrollContainer.value) {
      scrollContainer.value.scrollTop = scrollContainer.value.scrollHeight
    }
  },
)

watch(
  () => {
    const last = props.messages[props.messages.length - 1]
    return last?.role === 'assistant' ? last.content.length : 0
  },
  async () => {
    await nextTick()
    if (scrollContainer.value) {
      scrollContainer.value.scrollTop = scrollContainer.value.scrollHeight
    }
  },
)
</script>

<template>
  <div ref="scrollContainer" class="flex-1 overflow-y-auto px-4 py-3 space-y-1">
    <div
      v-for="msg in messages"
      :key="msg.id"
    >
      <MessageBubble
        :role="msg.role"
        :content="msg.content"
        :sources="msg.sources"
        :is-mobile="isMobile"
        :is-streaming="isStreaming && msg.role === 'assistant' && msg.id === messages[messages.length - 1]?.id"
      />
    </div>
    <div v-if="messages.length === 0" class="flex items-center justify-center h-full text-app-text-secondary text-sm">
      <div class="text-center">
        <div class="text-4xl mb-3">📚</div>
        <p>上传你的考研资料，开始提问吧</p>
        <p class="text-xs mt-1">支持 PDF、DOCX、TXT、Markdown</p>
      </div>
    </div>
  </div>
</template>
