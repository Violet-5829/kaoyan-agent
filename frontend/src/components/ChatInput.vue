<script setup lang="ts">
import { ref } from 'vue'
import { Send, Paperclip, X } from 'lucide-vue-next'

const props = defineProps<{
  isStreaming: boolean
  isMobile?: boolean
  attachedFile?: File | null
}>()

const emit = defineEmits<{
  send: [text: string]
  'update:attachedFile': [file: File | null]
}>()

const inputText = ref('')
const fileInput = ref<HTMLInputElement>()

function handleSend() {
  const text = inputText.value.trim()
  if (!text || props.isStreaming) return
  emit('send', text)
  inputText.value = ''
}

function handleKeydown(e: KeyboardEvent) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    handleSend()
  }
}

function handleFileChange(e: Event) {
  const input = e.target as HTMLInputElement
  if (input.files?.length) {
    emit('update:attachedFile', input.files[0])
  }
}

function removeFile() {
  emit('update:attachedFile', null)
  if (fileInput.value) fileInput.value.value = ''
}
</script>

<template>
  <div class="border-t border-gray-100 bg-white p-3">
    <div v-if="attachedFile" class="flex items-center gap-2 mb-2 bg-gray-50 rounded-lg px-3 py-1.5 text-sm">
      <Paperclip :size="14" class="text-app-accent" />
      <span class="text-app-text-secondary flex-1 truncate">{{ attachedFile.name }}</span>
      <button class="min-touch text-gray-400 hover:text-red-500" @click="removeFile">
        <X :size="16" />
      </button>
    </div>
    <div class="flex items-end gap-2">
      <button
        class="min-touch w-9 h-9 flex items-center justify-center rounded-full text-gray-400 hover:text-app-accent hover:bg-gray-100 transition-colors flex-shrink-0"
        @click="fileInput?.click()"
      >
        <Paperclip :size="20" />
      </button>
      <input
        ref="fileInput"
        type="file"
        accept=".pdf,.docx,.txt,.md"
        class="hidden"
        @change="handleFileChange"
      />
      <textarea
        v-model="inputText"
        class="flex-1 resize-none rounded-xl border border-gray-200 px-3 py-2 text-sm outline-none focus:border-app-accent transition-colors max-h-32"
        :class="isMobile ? 'text-base' : ''"
        rows="1"
        placeholder="输入你的问题..."
        :disabled="isStreaming"
        @keydown="handleKeydown"
        @input="$el.style.height = 'auto'; $el.style.height = Math.min($el.scrollHeight, 128) + 'px'"
      />
      <button
        class="min-touch w-9 h-9 flex items-center justify-center rounded-full text-white transition-colors flex-shrink-0"
        :class="isStreaming || !inputText.trim() ? 'bg-gray-300 cursor-not-allowed' : 'bg-app-accent hover:bg-indigo-600'"
        :disabled="isStreaming || !inputText.trim()"
        @click="handleSend"
      >
        <Send :size="18" />
      </button>
    </div>
  </div>
</template>
