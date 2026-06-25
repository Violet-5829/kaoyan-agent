import client from './client'

export async function uploadDocument(
  file: File,
  options: { title?: string; doc_type?: string; subject?: string; school?: string; major?: string; year?: string } = {}
): Promise<any> {
  const formData = new FormData()
  formData.append('file', file)
  if (options.title) formData.append('title', options.title)
  if (options.doc_type) formData.append('doc_type', options.doc_type)
  if (options.subject) formData.append('subject', options.subject)
  if (options.school) formData.append('school', options.school)
  if (options.major) formData.append('major', options.major)
  if (options.year) formData.append('year', options.year)
  // user_id is added by interceptor

  const res = await client.post('/documents/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return res.data
}

export async function getDocuments(params: {
  subject?: string
  doc_type?: string
  page?: number
  page_size?: number
} = {}): Promise<any> {
  const res = await client.get('/documents', { params })
  return res.data
}

export async function getDocument(docId: string): Promise<any> {
  const res = await client.get(`/documents/${docId}`)
  return res.data
}

export async function updateDocument(docId: string, data: Record<string, string>): Promise<any> {
  const res = await client.patch(`/documents/${docId}`, data)
  return res.data
}

export async function deleteDocument(docId: string): Promise<any> {
  const res = await client.delete(`/documents/${docId}`)
  return res.data
}

export async function reindexDocument(docId: string): Promise<any> {
  const res = await client.post(`/documents/${docId}/reindex`)
  return res.data
}
