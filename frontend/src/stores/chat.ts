import { defineStore } from 'pinia'
import { ref } from 'vue'
import { sendChatMessageStream, getConversations, getConversation, deleteConversation } from '@/api/chat'

export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  sources: any[]
  createdAt: string
}

export interface Conversation {
  id: string
  title: string
  mode: string
  created_at: string | null
  updated_at: string | null
}

const MODE_LABELS: Record<string, string> = {
  auto: '智能问答',
  doc_qa: '文档问答',
  general: '科目问答',
  study_plan: '学习规划',
  school_select: '择校分析',
}

export const useChatStore = defineStore('chat', () => {
  const messages = ref<Message[]>([])
  const isStreaming = ref(false)
  const currentMode = ref<string>('auto')
  const selectedDocIds = ref<string[]>([])
  const error = ref<string>('')

  // 对话管理
  const conversations = ref<Conversation[]>([])
  const currentConversationId = ref<string | null>(null)
  const historyOpen = ref(true)

  // 按模式分组的历史对话
  const groupedConversations = () => {
    const groups: Record<string, Conversation[]> = {}
    for (const c of conversations.value) {
      const mode = c.mode || 'auto'
      if (!groups[mode]) groups[mode] = []
      groups[mode].push(c)
    }
    return groups
  }

  function modeLabel(mode: string): string {
    return MODE_LABELS[mode] || '通用对话'
  }

  async function loadConversations() {
    try {
      const res = await getConversations(1, 50)
      conversations.value = res.items || []
    } catch {
      conversations.value = []
    }
  }

  async function newConversation() {
    currentConversationId.value = null
    messages.value = []
    // 立即刷新列表会在下次加载时体现
  }

  async function switchConversation(id: string) {
    currentConversationId.value = id
    try {
      const res = await getConversation(id)
      messages.value = (res.messages || []).map((m: any) => ({
        id: m.id,
        role: m.role,
        content: m.content,
        sources: m.sources || [],
        createdAt: m.created_at || '',
      }))
      if (res.mode) currentMode.value = res.mode
    } catch {
      messages.value = []
    }
  }

  async function removeConversation(id: string) {
    try {
      await deleteConversation(id)
      conversations.value = conversations.value.filter(c => c.id !== id)
      if (currentConversationId.value === id) {
        currentConversationId.value = null
        messages.value = []
      }
    } catch {
      // ignore
    }
  }

  function addUserMessage(text: string) {
    messages.value.push({
      id: crypto.randomUUID(),
      role: 'user',
      content: text,
      sources: [],
      createdAt: new Date().toISOString(),
    })
  }

  function addAssistantPlaceholder(): string {
    const id = crypto.randomUUID()
    messages.value.push({
      id,
      role: 'assistant',
      content: '',
      sources: [],
      createdAt: new Date().toISOString(),
    })
    return id
  }

  function setAssistantSources(msgId: string, sources: any[]) {
    const msg = messages.value.find(m => m.id === msgId)
    if (msg) {
      msg.sources = sources
    }
  }

  async function sendMessage(query: string, mode?: string, docIds?: string[]) {
    error.value = ''
    isStreaming.value = true

    addUserMessage(query)
    const assistantId = addAssistantPlaceholder()
    const usedMode = mode || currentMode.value

    try {
      await sendChatMessageStream(
        {
          query,
          user_id: localStorage.getItem('user_id') || '',
          mode: usedMode,
          doc_ids: docIds || selectedDocIds.value,
          conversation_id: currentConversationId.value || undefined,
        },
        (delta) => {
          const msg = messages.value.find(m => m.id === assistantId)
          if (msg) msg.content += delta
        },
        (sources) => {
          setAssistantSources(assistantId, sources)
        },
        (meta) => {
          if (meta.mode_used) currentMode.value = meta.mode_used
          if (meta.conversation_id) currentConversationId.value = meta.conversation_id
        },
      )
    } catch (e: any) {
      error.value = e.message || '发送失败'
    } finally {
      isStreaming.value = false
      const msg = messages.value.find(m => m.id === assistantId)
      if (msg && !msg.content) {
        msg.content = '抱歉，请求失败，请确保后端服务已启动后重试。'
      }
      loadConversations()
    }
  }

  function clearMessages() {
    messages.value = []
  }

  return {
    messages,
    isStreaming,
    currentMode,
    selectedDocIds,
    error,
    conversations,
    currentConversationId,
    historyOpen,
    groupedConversations,
    modeLabel,
    loadConversations,
    newConversation,
    switchConversation,
    removeConversation,
    sendMessage,
    clearMessages,
    addUserMessage,
  }
})
