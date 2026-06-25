<script setup lang="ts">
import { Pencil, Trash2 } from 'lucide-vue-next'
import type { UserProfile } from '@/stores/profile'

defineProps<{ profile: UserProfile; isMobile?: boolean }>()
const emit = defineEmits<{ edit: []; clear: [] }>()
</script>

<template>
  <div class="bg-white rounded-app shadow-app p-6">
    <div class="flex items-center justify-between mb-4">
      <h2 class="text-lg font-bold text-app-text-primary">备考画像</h2>
      <div class="flex gap-2">
        <button class="flex items-center gap-1 text-xs text-app-accent hover:underline min-touch" @click="emit('edit')">
          <Pencil :size="14" /> 编辑
        </button>
        <button class="flex items-center gap-1 text-xs text-red-400 hover:text-red-500 min-touch" @click="emit('clear')">
          <Trash2 :size="14" /> 清空
        </button>
      </div>
    </div>
    <div class="grid gap-3" :class="isMobile ? 'grid-cols-2' : 'grid-cols-3'">
      <div class="bg-gray-50 rounded-lg p-3">
        <div class="text-xs text-app-text-secondary">目标年份</div>
        <div class="font-semibold text-sm">{{ profile.exam_year || '未设置' }}</div>
      </div>
      <div class="bg-gray-50 rounded-lg p-3">
        <div class="text-xs text-app-text-secondary">目标院校</div>
        <div class="font-semibold text-sm truncate">{{ profile.target_school || '未设置' }}</div>
      </div>
      <div class="bg-gray-50 rounded-lg p-3">
        <div class="text-xs text-app-text-secondary">目标专业</div>
        <div class="font-semibold text-sm">{{ profile.target_major || '未设置' }}</div>
      </div>
      <div class="bg-gray-50 rounded-lg p-3">
        <div class="text-xs text-app-text-secondary">每日学习</div>
        <div class="font-semibold text-sm">{{ profile.daily_hours || 0 }} 小时</div>
      </div>
      <div class="bg-gray-50 rounded-lg p-3">
        <div class="text-xs text-app-text-secondary">考生状态</div>
        <div class="font-semibold text-sm">{{ profile.status || '未设置' }}</div>
      </div>
      <div class="bg-gray-50 rounded-lg p-3">
        <div class="text-xs text-app-text-secondary">考试科目</div>
        <div class="font-semibold text-sm">{{ profile.subjects?.join(', ') || '未设置' }}</div>
      </div>
    </div>
    <div v-if="profile.current_level" class="mt-3 bg-gray-50 rounded-lg p-3">
      <div class="text-xs text-app-text-secondary">当前基础</div>
      <div class="text-sm mt-0.5">{{ profile.current_level }}</div>
    </div>
    <div v-if="profile.weak_subjects?.length" class="mt-3 bg-gray-50 rounded-lg p-3">
      <div class="text-xs text-app-text-secondary">薄弱科目</div>
      <div class="text-sm mt-0.5">{{ profile.weak_subjects.join(', ') }}</div>
    </div>
  </div>
</template>
