<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useProfileStore } from '@/stores/profile'
import ProfileDisplay from '@/components/ProfileDisplay.vue'
import ProfileForm from '@/components/ProfileForm.vue'
import StatCard from '@/components/StatCard.vue'
import { FileText, MessageSquare, Calendar } from 'lucide-vue-next'
import { useDocumentStore } from '@/stores/documents'

const props = defineProps<{ isMobile?: boolean }>()
const profileStore = useProfileStore()
const docStore = useDocumentStore()
const editing = ref(false)

onMounted(() => {
  profileStore.fetchProfile()
  docStore.fetchDocuments()
})

async function handleSave(data: Record<string, any>) {
  await profileStore.saveProfile(data)
  editing.value = false
}

async function handleClear() {
  if (confirm('确定清空所有个人数据和记忆吗？此操作不可恢复。')) {
    await profileStore.clear()
    editing.value = false
  }
}
</script>

<template>
  <div class="max-w-4xl mx-auto px-4 py-6">
    <h1 class="text-xl font-bold text-app-text-primary mb-4">个人中心</h1>

    <div class="grid gap-3 mb-4" :class="isMobile ? 'grid-cols-2' : 'grid-cols-3'">
      <StatCard title="已上传文档" :value="docStore.total">
        <template #icon><FileText :size="18" class="text-blue-600" /></template>
      </StatCard>
      <StatCard title="目标院校" :value="profileStore.profile?.target_school || '未设置'">
        <template #icon><MessageSquare :size="18" class="text-purple-600" /></template>
      </StatCard>
      <StatCard title="每日学习" :value="(profileStore.profile?.daily_hours || 0) + ' h'">
        <template #icon><Calendar :size="18" class="text-green-600" /></template>
      </StatCard>
    </div>

    <!-- 首次加载中 → 静默等待，不展示空表单 -->
    <div v-if="profileStore.loading && !profileStore.profile" class="text-center py-8 text-gray-400 text-sm">
      加载中...
    </div>

    <!-- 已有画像且不在编辑模式 → 展示 -->
    <template v-else-if="profileStore.profile && !editing">
      <ProfileDisplay
        :profile="profileStore.profile"
        :is-mobile="isMobile"
        @edit="editing = true"
        @clear="handleClear"
      />
    </template>

    <!-- 无画像或在编辑模式 → 表单 -->
    <template v-else>
      <ProfileForm
        :initial-data="profileStore.profile"
        :loading="false"
        @save="handleSave"
        @cancel="editing = false"
      />
    </template>
  </div>
</template>
