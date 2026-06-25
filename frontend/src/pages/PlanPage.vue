<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useProfileStore } from '@/stores/profile'
import PlanForm from '@/components/PlanForm.vue'
import PlanDisplay from '@/components/PlanDisplay.vue'
import { Clock, ChevronRight } from 'lucide-vue-next'

const props = defineProps<{ isMobile?: boolean }>()
const profileStore = useProfileStore()
const showForm = ref(false)
const generating = ref(false)
const viewingHistoryId = ref<string | null>(null)
const viewingContent = ref<string>('')

onMounted(async () => {
  // 先加载历史规划（已有数据，稳定不变）
  await profileStore.fetchPlans()
  // 如果有历史记录，直接展示最新一条，不显示表单
  if (profileStore.plans.length > 0 && !profileStore.currentPlan) {
    profileStore.currentPlan = profileStore.plans[0].content
  }
  // 后台加载画像（用于"重新生成"功能）
  profileStore.fetchProfile()
})

async function handleGenerate(data: Record<string, any>) {
  generating.value = true
  try {
    await profileStore.genPlan(data)
    showForm.value = false
  } finally {
    generating.value = false
  }
}

function viewPlan(plan: { id: string; content: string }) {
  viewingHistoryId.value = plan.id
  viewingContent.value = plan.content
}

function backToLatest() {
  viewingHistoryId.value = null
  viewingContent.value = ''
  if (profileStore.plans.length > 0) {
    profileStore.currentPlan = profileStore.plans[0].content
  }
}

function formatDate(iso: string | null) {
  if (!iso) return ''
  const d = new Date(iso)
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

const displayContent = () => {
  if (viewingHistoryId.value) return viewingContent.value
  return profileStore.currentPlan
}
</script>

<template>
  <div class="mx-auto px-4 py-6" :class="isMobile ? 'max-w-full' : 'max-w-6xl'">
    <div class="flex items-center justify-between mb-4">
      <h1 class="text-xl font-bold text-app-text-primary">学习规划</h1>
      <button
        v-if="viewingHistoryId"
        class="text-sm text-app-accent"
        @click="backToLatest"
      >
        返回最新规划
      </button>
    </div>

    <div class="flex gap-6" :class="isMobile ? 'flex-col' : 'flex-row'">
      <!-- 左侧：规划内容区 -->
      <div class="flex-1 min-w-0">
        <!-- 无历史规划且未在表单模式 → 提示创建 -->
        <template v-if="profileStore.plans.length === 0 && !showForm">
          <PlanForm
            :initial-data="profileStore.profile"
            :loading="generating"
            @submit="handleGenerate"
          />
        </template>
        <!-- 显示表单（重新生成时） -->
        <template v-else-if="showForm">
          <div class="mb-4">
            <button
              class="text-sm text-gray-500 hover:text-gray-700"
              @click="showForm = false"
            >
              ← 取消，查看已有规划
            </button>
          </div>
          <PlanForm
            :initial-data="profileStore.profile"
            :loading="generating"
            @submit="handleGenerate"
          />
        </template>
        <!-- 正常展示规划 -->
        <template v-else>
          <PlanDisplay
            :content="displayContent()"
            :is-mobile="isMobile"
            :loading="generating"
            @regenerate="showForm = true"
          />
        </template>
      </div>

      <!-- 右侧：历史记录面板 -->
      <div
        v-if="profileStore.plans.length > 0"
        class="flex-shrink-0"
        :class="isMobile ? 'w-full' : 'w-64'"
      >
        <div class="bg-white rounded-app shadow-app p-4 sticky top-20">
          <div class="flex items-center gap-2 text-sm font-medium text-app-text-primary mb-3">
            <Clock :size="16" />
            历史规划
            <span class="text-xs text-gray-400 ml-auto">{{ profileStore.plans.length }} 条</span>
          </div>
          <div class="space-y-1 max-h-[calc(100vh-12rem)] overflow-y-auto">
            <button
              v-for="plan in profileStore.plans"
              :key="plan.id"
              class="w-full text-left p-2 rounded-lg text-sm transition-colors flex items-center justify-between gap-2"
              :class="(viewingHistoryId === plan.id || (!viewingHistoryId && plan.id === profileStore.plans[0]?.id))
                ? 'bg-app-accent/10 text-app-accent'
                : 'hover:bg-gray-50 text-app-text-primary'"
              @click="viewPlan(plan)"
            >
              <span class="truncate">{{ formatDate(plan.created_at) || '最新规划' }}</span>
              <ChevronRight :size="14" class="flex-shrink-0 text-gray-400" />
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
