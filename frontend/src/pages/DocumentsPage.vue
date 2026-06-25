<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useDocumentStore } from '@/stores/documents'
import DocumentUploader from '@/components/DocumentUploader.vue'
import DocumentList from '@/components/DocumentList.vue'
import TagFilter from '@/components/TagFilter.vue'
import { Upload } from 'lucide-vue-next'

const props = defineProps<{ isMobile?: boolean }>()
const docStore = useDocumentStore()
const uploading = ref(false)
const reindexing = ref<string | null>(null)
const reindexError = ref('')

onMounted(() => {
  docStore.fetchDocuments()
})

async function handleUpload(file: File) {
  uploading.value = true
  try {
    await docStore.upload(file)
  } finally {
    uploading.value = false
  }
}

async function handleDelete(docId: string) {
  if (confirm('确定删除这个文档吗？相关问答数据也将被删除。')) {
    await docStore.remove(docId)
  }
}

async function handleReindex(docId: string) {
  reindexing.value = docId
  reindexError.value = ''
  try {
    await docStore.reindex(docId)
  } catch (e: any) {
    reindexError.value = e?.response?.data?.detail || e?.message || '重新解析失败'
    setTimeout(() => { reindexError.value = '' }, 5000)
  } finally {
    reindexing.value = null
  }
}

const docTypeOptions = [
  { label: '全部', value: '' },
  { label: '招生简章', value: '招生简章' },
  { label: '专业目录', value: '专业目录' },
  { label: '考试大纲', value: '考试大纲' },
  { label: '复试办法', value: '复试办法' },
  { label: '讲义', value: '讲义' },
  { label: '笔记', value: '笔记' },
]

const subjectOptions = [
  { label: '全部科目', value: '' },
  { label: '数学', value: '数学' },
  { label: '英语', value: '英语' },
  { label: '政治', value: '政治' },
  { label: '专业课', value: '专业课' },
  { label: '院校信息', value: '院校信息' },
]
</script>

<template>
  <div class="max-w-4xl mx-auto px-4 py-6">
    <div class="flex items-center justify-between mb-4">
      <h1 class="text-xl font-bold text-app-text-primary">文档管理</h1>
      <span class="text-sm text-app-text-secondary">共 {{ docStore.total }} 份文档</span>
    </div>

    <DocumentUploader @upload="handleUpload" />

    <div v-if="uploading" class="mt-3 text-sm text-app-accent text-center">正在上传解析中...</div>
    <div v-if="reindexing" class="mt-3 text-sm text-app-accent text-center">正在重新解析...</div>
    <div v-if="reindexError" class="mt-3 text-sm text-red-500 text-center">{{ reindexError }}</div>

    <div class="mt-4 space-y-3">
      <div>
        <span class="text-xs text-app-text-secondary mr-2">类型：</span>
        <TagFilter :options="docTypeOptions" :model-value="docStore.filters.doc_type || ''" @update:model-value="docStore.setFilter('doc_type', $event || undefined), docStore.fetchDocuments()" />
      </div>
      <div>
        <span class="text-xs text-app-text-secondary mr-2">科目：</span>
        <TagFilter :options="subjectOptions" :model-value="docStore.filters.subject || ''" @update:model-value="docStore.setFilter('subject', $event || undefined), docStore.fetchDocuments()" />
      </div>
    </div>

    <div class="mt-4">
      <DocumentList
        :documents="docStore.documents"
        :is-mobile="isMobile"
        @delete="handleDelete"
        @reindex="handleReindex"
      />
    </div>
  </div>
</template>
