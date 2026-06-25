<script setup lang="ts">
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { MessageSquare, BookOpen, Calendar, User } from 'lucide-vue-next'

const router = useRouter()
const route = useRoute()
const routeReady = ref(false)

router.isReady().then(() => {
  routeReady.value = true
})

const tabs = [
  { path: '/', label: '问答', icon: MessageSquare },
  { path: '/documents', label: '文档', icon: BookOpen },
  { path: '/plan', label: '规划', icon: Calendar },
  { path: '/profile', label: '我的', icon: User },
]
</script>

<template>
  <nav class="fixed bottom-0 left-0 right-0 z-50 bg-white border-t border-gray-100 safe-area-bottom">
    <div class="flex items-center justify-around h-14">
      <router-link
        v-for="tab in tabs"
        :key="tab.path"
        :to="tab.path"
        class="flex flex-col items-center gap-0.5 no-underline min-touch"
        :class="routeReady && route.path === tab.path ? 'text-app-accent' : 'text-gray-400'"
      >
        <component :is="tab.icon" :size="20" />
        <span class="text-xs">{{ tab.label }}</span>
      </router-link>
    </div>
  </nav>
</template>
