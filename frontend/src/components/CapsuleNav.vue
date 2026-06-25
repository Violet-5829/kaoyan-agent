<script setup lang="ts">
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { BookOpen, MessageSquare, Calendar, User } from 'lucide-vue-next'

const router = useRouter()
const route = useRoute()
const routeReady = ref(false)

router.isReady().then(() => {
  routeReady.value = true
})

const navItems = [
  { path: '/', label: '问答', icon: MessageSquare },
  { path: '/documents', label: '文档', icon: BookOpen },
  { path: '/plan', label: '规划', icon: Calendar },
  { path: '/profile', label: '我的', icon: User },
]
</script>

<template>
  <header class="sticky top-0 z-50 bg-white/80 backdrop-blur-md border-b border-gray-100">
    <div class="max-w-6xl mx-auto px-4 h-14 flex items-center justify-between">
      <a href="/" class="flex items-center gap-2 text-lg font-bold text-app-text-primary no-underline">
        <div class="w-7 h-7 rounded-lg bg-app-accent flex items-center justify-center text-white text-xs font-bold">研</div>
        考研问答助手
      </a>
      <nav class="hidden sm:flex items-center gap-1 bg-gray-100 rounded-full p-1">
        <router-link
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="flex items-center gap-1.5 px-4 py-1.5 rounded-full text-sm transition-colors no-underline"
          :class="routeReady && route.path === item.path
            ? 'bg-gray-800 text-white'
            : 'text-gray-600 hover:text-gray-800'"
        >
          <component :is="item.icon" :size="16" />
          {{ item.label }}
        </router-link>
      </nav>
    </div>
  </header>
</template>
