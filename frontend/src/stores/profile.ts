import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getProfile, updateProfile, clearMemory, generatePlan, getCurrentPlan, getPlans } from '@/api/users'

export interface UserProfile {
  user_id: string
  exam_year: string
  target_school: string
  target_major: string
  subjects: string[]
  current_level: string
  daily_hours: number
  weak_subjects: string[]
  status: string
}

export interface PlanRecord {
  id: string
  content: string
  created_at: string | null
}

export const useProfileStore = defineStore('profile', () => {
  const profile = ref<UserProfile | null>(null)
  const currentPlan = ref<string>('')
  const plans = ref<PlanRecord[]>([])
  const loading = ref(false)

  async function fetchProfile() {
    loading.value = true
    try {
      const data = await getProfile()
      if (data) {
        profile.value = data
      }
    } catch {
      profile.value = null
    } finally {
      loading.value = false
    }
  }

  async function saveProfile(data: Partial<UserProfile>) {
    const result = await updateProfile(data)
    if (result) {
      profile.value = result
    }
  }

  async function clear() {
    try {
      await clearMemory()
    } catch {
      // 即使请求失败也清空本地状态
    }
    profile.value = null
    currentPlan.value = ''
    plans.value = []
  }

  async function fetchPlan() {
    try {
      const res = await getCurrentPlan()
      currentPlan.value = res.content || ''
    } catch {
      currentPlan.value = ''
    }
  }

  async function fetchPlans() {
    try {
      const res = await getPlans()
      plans.value = res.items || []
    } catch {
      plans.value = []
    }
  }

  async function genPlan(data: Record<string, any>) {
    const res = await generatePlan(data)
    currentPlan.value = res.content
    await fetchProfile()
    await fetchPlans()
  }

  return {
    profile,
    currentPlan,
    plans,
    loading,
    fetchProfile,
    saveProfile,
    clear,
    fetchPlan,
    fetchPlans,
    genPlan,
  }
})
