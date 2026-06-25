import client from './client'

export interface ChatRequest {
  query: string
  user_id: string
  mode: string
  doc_ids?: string[]
  conversation_id?: string
}

export async function sendChatMessage(data: ChatRequest): Promise<any> {
  const res = await client.post('/chat', data)
  return res.data
}

export async function sendChatMessageStream(
  data: ChatRequest,
  onDelta: (text: string) => void,
  onSources: (sources: any[]) => void,
  onDone: (meta: any) => void,
): Promise<void> {
  const controller = new AbortController()
  const timeoutId = setTimeout(() => controller.abort(), 120000)

  try {
    const response = await fetch('/api/chat/stream', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
      signal: controller.signal,
    })

    const reader = response.body!.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const payload = JSON.parse(line.slice(6))
            if (payload.type === 'delta') {
              onDelta(payload.content)
            } else if (payload.type === 'sources') {
              onSources(payload.sources || [])
            } else if (payload.type === 'done') {
              onDone(payload)
            }
          } catch {
            // 忽略解析失败的行
          }
        }
      }
    }
  } catch (e: any) {
    if (e.name !== 'AbortError') {
      console.error('SSE stream error:', e)
    }
  } finally {
    clearTimeout(timeoutId)
    onDone({})
  }
}

export async function getConversations(page = 1, pageSize = 50): Promise<any> {
  const res = await client.get('/conversations', { params: { page, page_size: pageSize } })
  return res.data
}

export async function getConversation(id: string): Promise<any> {
  const res = await client.get(`/conversations/${id}`)
  return res.data
}

export async function deleteConversation(id: string): Promise<any> {
  const res = await client.delete(`/conversations/${id}`)
  return res.data
}
