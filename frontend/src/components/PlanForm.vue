<script setup lang="ts">
import { ref } from 'vue'
import { Sparkles } from 'lucide-vue-next'

const props = defineProps<{ initialData?: any; loading?: boolean }>()
const emit = defineEmits<{ submit: [data: Record<string, any>] }>()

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

function handleSubmit() {
  emit('submit', {
    exam_year: form.value.exam_year,
    target_school: form.value.target_school,
    target_major: form.value.target_major,
    subjects: form.value.subjects.split(/[,，]/).map((s: string) => s.trim()).filter(Boolean),
    current_level: form.value.current_level,
    daily_hours: form.value.daily_hours,
    weak_subjects: form.value.weak_subjects.split(/[,，]/).map((s: string) => s.trim()).filter(Boolean),
    status: form.value.status,
  })
}

const statuses = ['应届', '往届', '在职考研', '跨考']
</script>

<template>
  <div class="bg-white rounded-app shadow-app p-6">
    <h2 class="text-lg font-bold text-app-text-primary mb-4">完善备考信息</h2>
    <div class="grid gap-4" :class="'grid-cols-1 sm:grid-cols-2'">
      <div>
        <label class="block text-xs font-medium text-app-text-secondary mb-1">目标考试年份</label>
        <input v-model="form.exam_year" class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm outline-none focus:border-app-accent" />
      </div>
      <div>
        <label class="block text-xs font-medium text-app-text-secondary mb-1">目标院校</label>
        <input v-model="form.target_school" class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm outline-none focus:border-app-accent" placeholder="如：XX大学" />
      </div>
      <div>
        <label class="block text-xs font-medium text-app-text-secondary mb-1">目标专业</label>
        <input v-model="form.target_major" class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm outline-none focus:border-app-accent" placeholder="如：计算机技术" />
      </div>
      <div>
        <label class="block text-xs font-medium text-app-text-secondary mb-1">考试科目（逗号分隔）</label>
        <input v-model="form.subjects" class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm outline-none focus:border-app-accent" placeholder="如：政治, 英语二, 数学二, 408" />
      </div>
      <div>
        <label class="block text-xs font-medium text-app-text-secondary mb-1">每日学习时长（小时）</label>
        <input v-model.number="form.daily_hours" type="number" min="1" max="16" class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm outline-none focus:border-app-accent" />
      </div>
      <div>
        <label class="block text-xs font-medium text-app-text-secondary mb-1">考生状态</label>
        <select v-model="form.status" class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm outline-none focus:border-app-accent bg-white">
          <option value="">请选择</option>
          <option v-for="s in statuses" :key="s" :value="s">{{ s }}</option>
        </select>
      </div>
      <div class="sm:col-span-2">
        <label class="block text-xs font-medium text-app-text-secondary mb-1">当前基础</label>
        <textarea v-model="form.current_level" rows="2" class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm outline-none focus:border-app-accent resize-none" placeholder="如：数学基础一般，英语四级已过..." />
      </div>
      <div class="sm:col-span-2">
        <label class="block text-xs font-medium text-app-text-secondary mb-1">薄弱科目（逗号分隔）</label>
        <input v-model="form.weak_subjects" class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm outline-none focus:border-app-accent" placeholder="如：数学, 专业课" />
      </div>
    </div>
    <button
      class="mt-4 w-full flex items-center justify-center gap-2 bg-app-accent text-white rounded-full py-2.5 text-sm font-medium hover:bg-indigo-600 transition-colors min-touch disabled:opacity-50"
      :disabled="loading"
      @click="handleSubmit"
    >
      <Sparkles :size="16" />
      {{ loading ? '生成中...' : '生成学习规划' }}
    </button>
  </div>
</template>
