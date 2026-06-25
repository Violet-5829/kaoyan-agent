<script setup lang="ts">
import { FileText, File, Trash2, RefreshCw } from 'lucide-vue-next'
import type { DocItem } from '@/stores/documents'

defineProps<{ doc: DocItem; isMobile?: boolean }>()
const emit = defineEmits<{ delete: [id: string]; reindex: [id: string] }>()

const typeIcons: Record<string, any> = { pdf: FileText, docx: FileText, txt: File, md: FileText }
const statusColors: Record<string, string> = {
  pending: 'bg-yellow-100 text-yellow-700',
  processing: 'bg-blue-100 text-blue-700',
  completed: 'bg-green-100 text-green-700',
  failed: 'bg-red-100 text-red-700',
}
const statusLabels: Record<string, string> = {
  pending: '等待中',
  processing: '解析中',
  completed: '已就绪',
  failed: '失败',
}
</script>

<template>
  <div class="bg-white rounded-app shadow-app p-4 hover:shadow-app-md transition-shadow">
    <div class="flex items-start gap-3">
      <div class="w-10 h-10 rounded-xl bg-app-accent-light flex items-center justify-center flex-shrink-0">
        <component :is="typeIcons[doc.file_type] || File" :size="18" class="text-app-accent" />
      </div>
      <div class="flex-1 min-w-0">
        <div class="flex items-start justify-between gap-2">
          <h3 class="font-medium text-sm text-app-text-primary truncate">{{ doc.title }}</h3>
          <span
            class="text-xs px-2 py-0.5 rounded-full flex-shrink-0"
            :class="statusColors[doc.parse_status] || 'bg-gray-100'"
          >
            {{ statusLabels[doc.parse_status] || doc.parse_status }}
          </span>
        </div>
        <div class="flex flex-wrap gap-1.5 mt-1.5">
          <span v-if="doc.doc_type && doc.doc_type !== '其他'" class="text-xs bg-app-tag-blue text-blue-700 px-2 py-0.5 rounded-full">
            {{ doc.doc_type }}
          </span>
          <span v-if="doc.subject" class="text-xs bg-app-tag-purple text-purple-700 px-2 py-0.5 rounded-full">
            {{ doc.subject }}
          </span>
          <span v-if="doc.year" class="text-xs bg-app-tag-green text-green-700 px-2 py-0.5 rounded-full">
            {{ doc.year }}
          </span>
        </div>
        <div class="flex items-center gap-3 mt-2 text-xs text-app-text-secondary">
          <span>{{ doc.file_type.toUpperCase() }}</span>
          <span v-if="doc.page_count">{{ doc.page_count }} 页</span>
          <span v-if="doc.chunk_count">{{ doc.chunk_count }} 片段</span>
          <span v-if="doc.upload_time">{{ new Date(doc.upload_time).toLocaleDateString('zh-CN') }}</span>
        </div>
      </div>
    </div>
    <div class="flex gap-2 mt-3 pt-3 border-t border-gray-50">
      <button
        class="flex items-center gap-1 text-xs text-gray-400 hover:text-red-500 transition-colors min-touch"
        @click="emit('delete', doc.doc_id)"
      >
        <Trash2 :size="14" /> 删除
      </button>
      <button
        v-if="doc.parse_status === 'failed' || doc.parse_status === 'pending'"
        class="flex items-center gap-1 text-xs text-gray-400 hover:text-app-accent transition-colors min-touch"
        :disabled="doc.parse_status === 'pending'"
        @click="emit('reindex', doc.doc_id)"
      >
        <RefreshCw :size="14" /> 重新解析
      </button>
    </div>
  </div>
</template>
