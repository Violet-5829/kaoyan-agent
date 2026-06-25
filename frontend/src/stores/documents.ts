import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getDocuments, uploadDocument, deleteDocument, updateDocument, reindexDocument } from '@/api/documents'

export interface DocItem {
  doc_id: string
  title: string
  file_name: string
  file_type: string
  doc_type: string
  subject: string
  school: string
  major: string
  year: string
  upload_time: string | null
  parse_status: string
  chunk_count: number
  page_count: number
}

export const useDocumentStore = defineStore('documents', () => {
  const documents = ref<DocItem[]>([])
  const total = ref(0)
  const loading = ref(false)
  const filters = ref<{ subject?: string; doc_type?: string }>({})
  const selectedDocIds = ref<string[]>([])

  async function fetchDocuments() {
    loading.value = true
    try {
      const res = await getDocuments({
        subject: filters.value.subject,
        doc_type: filters.value.doc_type,
      })
      documents.value = res.items
      total.value = res.total
    } finally {
      loading.value = false
    }
  }

  async function upload(file: File, options: Record<string, string> = {}) {
    const result = await uploadDocument(file, options)
    await fetchDocuments()
    return result
  }

  async function remove(docId: string) {
    await deleteDocument(docId)
    selectedDocIds.value = selectedDocIds.value.filter(id => id !== docId)
    await fetchDocuments()
  }

  async function update(docId: string, data: Record<string, string>) {
    await updateDocument(docId, data)
    await fetchDocuments()
  }

  async function reindex(docId: string) {
    await reindexDocument(docId)
    await fetchDocuments()
  }

  function setFilter(key: string, value: string | undefined) {
    filters.value[key as 'subject' | 'doc_type'] = value
  }

  function toggleSelectDoc(docId: string) {
    const idx = selectedDocIds.value.indexOf(docId)
    if (idx >= 0) {
      selectedDocIds.value.splice(idx, 1)
    } else {
      selectedDocIds.value.push(docId)
    }
  }

  return {
    documents,
    total,
    loading,
    filters,
    selectedDocIds,
    fetchDocuments,
    upload,
    remove,
    update,
    reindex,
    setFilter,
    toggleSelectDoc,
  }
})
