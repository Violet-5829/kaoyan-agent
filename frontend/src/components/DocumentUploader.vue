<script setup lang="ts">
import { ref } from 'vue'
import { Upload, FileText } from 'lucide-vue-next'

const emit = defineEmits<{ upload: [file: File] }>()

const isDragging = ref(false)
const fileInput = ref<HTMLInputElement>()

function handleDrop(e: DragEvent) {
  e.preventDefault()
  isDragging.value = false
  const file = e.dataTransfer?.files?.[0]
  if (file) emit('upload', file)
}

function handleFileChange(e: Event) {
  const input = e.target as HTMLInputElement
  if (input.files?.length) {
    emit('upload', input.files[0])
    input.value = ''
  }
}
</script>

<template>
  <div
    class="border-2 border-dashed rounded-app-lg p-6 text-center cursor-pointer transition-colors"
    :class="isDragging ? 'border-app-accent bg-app-accent-light' : 'border-gray-200 hover:border-gray-300'"
    @click="fileInput?.click()"
    @dragenter.prevent="isDragging = true"
    @dragover.prevent="isDragging = true"
    @dragleave="isDragging = false"
    @drop="handleDrop"
  >
    <Upload :size="32" class="mx-auto mb-2 text-gray-400" />
    <p class="text-sm text-app-text-secondary">点击或拖拽文件到此处上传</p>
    <p class="text-xs text-gray-400 mt-1">支持 PDF、DOCX、TXT、Markdown，最大 10MB</p>
    <input
      ref="fileInput"
      type="file"
      accept=".pdf,.docx,.txt,.md"
      class="hidden"
      @change="handleFileChange"
    />
  </div>
</template>
