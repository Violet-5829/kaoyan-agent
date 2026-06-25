<script setup lang="ts">
import { ref } from 'vue'
import { Save, X } from 'lucide-vue-next'
import type { UserProfile } from '@/stores/profile'

const props = defineProps<{ initialData?: UserProfile | null; loading?: boolean }>()
const emit = defineEmits<{ save: [data: any]; cancel: [] }>()

const form = ref({
  exam_year: props.initialData?.exam_year || '2027',
  target_school: props.initialData?.target_school || '',
  target_major: props.initialData?.target_major || '',
  subjects: props.initialData?.subjects?.join(', ') || '',
  current_level: props.initialData?.current_level || '',
  daily_hours: props.initialData?.daily_hours || 4,
  weak_subjects: props.initialData?.weak_subjects?.join(', ') || '',
  status: props.initialData?.status || '',
})

function handleSave() {
  emit('save', {
    exam_year: form.value.exam_year,
    target_school: form.value.target_school,
    target_major: form.value.target_major,
    subjects: form.value.subjects.split(/[,，]/).map(s => s.trim()).filter(Boolean),
    current_level: form.value.current_level,
    daily_hours: form.value.daily_hours,
    weak_subjects: form.value.weak_subjects.split(/[,，]/).map(s => s.trim()).filter(Boolean),
    status: form.value.status,
  })
}
</script>

<template>
  <div class="bg-white rounded-app shadow-app p-6">
    <div class="flex items-center justify-between mb-4">
      <h2 class="text-lg font-bold text-app-text-primary">编辑备考画像</h2>
      <button class="min-touch text-gray-400 hover:text-gray-600" @click="emit('cancel')">
        <X :size="20" />
      </button>
    </div>
    <div class="grid gap-4 sm:grid-cols-2">
      <div>
        <label class="block text-xs font-medium text-app-text-secondary mb-1">目标考试年份</label>
        <input v-model="form.exam_year" class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm outline-none focus:border-app-accent" />
      </div>
      <div>
        <label class="block text-xs font-medium text-app-text-secondary mb-1">目标院校</label>
        <input v-model="form.target_school" class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm outline-none focus:border-app-accent" />
      </div>
      <div>
        <label class="block text-xs font-medium text-app-text-secondary mb-1">目标专业</label>
        <input v-model="form.target_major" class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm outline-none focus:border-app-accent" />
      </div>
      <div>
        <label class="block text-xs font-medium text-app-text-secondary mb-1">每日学习时长（小时）</label>
        <input v-model.number="form.daily_hours" type="number" min="1" max="16" class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm outline-none focus:border-app-accent" />
      </div>
      <div>
        <label class="block text-xs font-medium text-app-text-secondary mb-1">考试科目（逗号分隔）</label>
        <input v-model="form.subjects" class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm outline-none focus:border-app-accent" />
      </div>
      <div>
        <label class="block text-xs font-medium text-app-text-secondary mb-1">薄弱科目（逗号分隔）</label>
        <input v-model="form.weak_subjects" class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm outline-none focus:border-app-accent" />
      </div>
      <div class="sm:col-span-2">
        <label class="block text-xs font-medium text-app-text-secondary mb-1">当前基础</label>
        <textarea v-model="form.current_level" rows="2" class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm outline-none focus:border-app-accent resize-none" />
      </div>
    </div>
    <button
      class="mt-4 w-full flex items-center justify-center gap-2 bg-app-accent text-white rounded-full py-2.5 text-sm font-medium hover:bg-indigo-600 transition-colors min-touch disabled:opacity-50"
      :disabled="loading"
      @click="handleSave"
    >
      <Save :size="16" />
      {{ loading ? '保存中...' : '保存画像' }}
    </button>
  </div>
</template>
