<script setup lang="ts">
import DocumentCard from './DocumentCard.vue'
import type { DocItem } from '@/stores/documents'

defineProps<{ documents: DocItem[]; isMobile?: boolean }>()
const emit = defineEmits<{ delete: [id: string]; reindex: [id: string] }>()
</script>

<template>
  <div v-if="documents.length === 0" class="text-center py-12 text-app-text-secondary text-sm">
    还没有上传任何文档
  </div>
  <div
    v-else
    class="grid gap-3"
    :class="isMobile ? 'grid-cols-1' : 'grid-cols-2'"
  >
    <DocumentCard
      v-for="doc in documents"
      :key="doc.doc_id"
      :doc="doc"
      :is-mobile="isMobile"
      @delete="emit('delete', $event)"
      @reindex="emit('reindex', $event)"
    />
  </div>
</template>
