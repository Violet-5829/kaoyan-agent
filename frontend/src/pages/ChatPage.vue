<script setup lang="ts">
import { onMounted, computed } from 'vue'
import { useChatStore } from '@/stores/chat'
import { useDocumentStore } from '@/stores/documents'
import ChatWindow from '@/components/ChatWindow.vue'
import ChatInput from '@/components/ChatInput.vue'
import {
  MessageCircle, FileText, BookOpen, Calendar, Search,
  Plus, PanelLeftClose, PanelLeft, Trash2
} from 'lucide-vue-next'

const props = defineProps<{ isMobile?: boolean }>()

const chatStore = useChatStore()
const docStore = useDocumentStore()

const modes = [
  { value: 'auto', label: '智能问答', icon: MessageCircle },
  { value: 'doc_qa', label: '文档问答', icon: FileText },
  { value: 'general', label: '科目问答', icon: BookOpen },
  { value: 'study_plan', label: '学习规划', icon: Calendar },
  { value: 'school_select', label: '择校分析', icon: Search },
]

// 当前模式对应的历史对话
const filteredConversations = computed(() => {
  return chatStore.conversations.filter(c => (c.mode || 'auto') === chatStore.currentMode)
})

onMounted(() => {
  docStore.fetchDocuments()
  chatStore.loadConversations()
})

async function handleSend(text: string) {
  await chatStore.sendMessage(text)
}

function handleModeChange(mode: string) {
  chatStore.currentMode = mode
}

function handleNewChat() {
  chatStore.newConversation()
}

function handleSwitchConversation(id: string) {
  chatStore.switchConversation(id)
}

function formatTitle(title: string) {
  return title.length > 24 ? title.slice(0, 24) + '...' : title
}
</script>

<template>
  <!-- 移动端：保持原有布局 -->
  <div v-if="isMobile" class="h-full flex flex-col">
    <div class="bg-white border-b border-gray-100 px-3 py-2 flex-shrink-0">
      <div class="flex items-center gap-2 mb-2">
        <div class="w-6 h-6 rounded-md bg-app-accent flex items-center justify-center text-white text-xs font-bold flex-shrink-0">研</div>
        <span class="text-sm font-bold text-app-text-primary">考研问答助手</span>
      </div>
      <div class="flex gap-1 overflow-x-auto pb-1">
        <button
          v-for="m in modes" :key="m.value"
          class="flex-shrink-0 flex items-center gap-1 px-2.5 py-1 rounded-full text-xs whitespace-nowrap"
          :class="chatStore.currentMode === m.value ? 'bg-app-accent text-white' : 'bg-gray-100 text-gray-600'"
          @click="handleModeChange(m.value)"
        >
          <component :is="m.icon" :size="12" />
          {{ m.label }}
        </button>
      </div>
    </div>
    <ChatWindow
      :messages="chatStore.messages"
      :is-streaming="chatStore.isStreaming"
      :is-mobile="true"
    />
    <ChatInput
      :is-streaming="chatStore.isStreaming"
      :is-mobile="true"
      @send="handleSend"
    />
  </div>

  <!-- 桌面端：全新三栏布局 -->
  <div v-else class="h-full flex" style="height: calc(100vh - 3.5rem)">
    <!-- 左侧：模式选择 -->
    <div class="w-48 flex-shrink-0 bg-white border-r border-gray-100 flex flex-col">
      <div class="px-2 py-3 space-y-0.5 flex-1">
        <button
          v-for="m in modes" :key="m.value"
          class="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-left text-sm transition-colors"
          :class="chatStore.currentMode === m.value
            ? 'bg-app-accent/10 text-app-accent font-medium'
            : 'text-gray-600 hover:bg-gray-50'"
          @click="handleModeChange(m.value)"
        >
          <component :is="m.icon" :size="16" />
          <span>{{ m.label }}</span>
          <span v-if="chatStore.currentMode === m.value && filteredConversations.length > 0"
            class="ml-auto text-xs text-gray-400">
            {{ filteredConversations.length }}
          </span>
        </button>
      </div>

      <div class="px-3 py-2 border-t border-gray-100">
        <div class="text-xs text-gray-400">
          {{ docStore.total }} 份文档
        </div>
      </div>
    </div>

    <!-- 中间：历史对话面板（可收缩） -->
    <div
      class="border-r border-gray-100 bg-gray-50/50 flex flex-col transition-all duration-200 overflow-hidden"
      :class="chatStore.historyOpen ? 'w-64' : 'w-0'"
    >
      <div class="px-3 py-2 border-b border-gray-100 flex items-center justify-between bg-white">
        <span class="text-xs font-medium text-gray-500">
          {{ chatStore.modeLabel(chatStore.currentMode) }}
        </span>
        <div class="flex items-center gap-1">
          <button
            class="p-1 rounded hover:bg-gray-100 text-gray-400 hover:text-gray-600"
            @click="handleNewChat"
            title="新对话"
          >
            <Plus :size="16" />
          </button>
          <button
            class="p-1 rounded hover:bg-gray-100 text-gray-400 hover:text-gray-600"
            @click="chatStore.historyOpen = false"
            title="收起"
          >
            <PanelLeftClose :size="16" />
          </button>
        </div>
      </div>

      <div class="flex-1 overflow-y-auto p-2 space-y-0.5">
        <div v-if="filteredConversations.length === 0" class="text-xs text-gray-400 text-center py-8">
          暂无对话记录
        </div>
        <div
          v-for="conv in filteredConversations" :key="conv.id"
          class="group flex items-center gap-1"
        >
          <button
            class="flex-1 text-left px-3 py-2 rounded-lg text-sm transition-colors truncate"
            :class="chatStore.currentConversationId === conv.id
              ? 'bg-app-accent/10 text-app-accent'
              : 'text-gray-700 hover:bg-white'"
            @click="handleSwitchConversation(conv.id)"
          >
            {{ formatTitle(conv.title) }}
          </button>
          <button
            class="p-1 rounded text-gray-400 hover:text-red-500 opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0"
            @click="chatStore.removeConversation(conv.id)"
          >
            <Trash2 :size="14" />
          </button>
        </div>
      </div>
    </div>

    <!-- 展开历史面板按钮（面板收起时显示） -->
    <div
      v-if="!chatStore.historyOpen"
      class="border-r border-gray-100 bg-white flex flex-col items-center pt-3 w-10 flex-shrink-0"
    >
      <button
        class="p-1 rounded hover:bg-gray-100 text-gray-400 hover:text-gray-600"
        @click="chatStore.historyOpen = true"
        title="展开历史"
      >
        <PanelLeft :size="16" />
      </button>
      <button
        class="p-1 rounded hover:bg-gray-100 text-gray-400 hover:text-gray-600 mt-2"
        @click="handleNewChat"
        title="新对话"
      >
        <Plus :size="16" />
      </button>
      <div class="mt-auto mb-3 text-xs text-gray-300" style="writing-mode: vertical-rl;">
        {{ filteredConversations.length }}
      </div>
    </div>

    <!-- 右侧：问答区域 -->
    <div class="flex-1 flex flex-col min-w-0">
      <ChatWindow
        :messages="chatStore.messages"
        :is-streaming="chatStore.isStreaming"
        :is-mobile="false"
      />
      <ChatInput
        :is-streaming="chatStore.isStreaming"
        :is-mobile="false"
        @send="handleSend"
      />
    </div>
  </div>
</template>
