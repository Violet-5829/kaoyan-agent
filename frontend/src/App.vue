<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import MobileBottomTab from '@/components/MobileBottomTab.vue'
import { MessageSquare, BookOpen, Calendar, User } from 'lucide-vue-next'

const isMobile = ref(false)
const router = useRouter()
const route = useRoute()
const routeReady = ref(false)

router.isReady().then(() => {
  routeReady.value = true
})

function checkMobile() {
  isMobile.value = window.innerWidth < 768
}

const navItems = [
  { path: '/', label: '问答', icon: MessageSquare },
  { path: '/documents', label: '文档', icon: BookOpen },
  { path: '/plan', label: '规划', icon: Calendar },
  { path: '/profile', label: '我的', icon: User },
]

onMounted(() => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
  if (!localStorage.getItem('user_id')) {
    localStorage.setItem('user_id', crypto.randomUUID())
  }
})
</script>

<template>
  <div class="h-screen bg-app-bg flex flex-col overflow-hidden">
    <!-- 桌面端顶部导航条 -->
    <header v-if="!isMobile" class="flex-shrink-0 bg-white/80 backdrop-blur-md border-b border-gray-100 z-50">
      <div class="h-14 px-6 flex items-center justify-between">
        <div class="flex items-center gap-2.5">
          <div class="w-8 h-8 rounded-lg bg-app-accent flex items-center justify-center text-white text-sm font-bold">研</div>
          <span class="text-base font-bold text-app-text-primary">考研问答助手</span>
        </div>
        <nav class="flex items-center gap-1 bg-gray-100 rounded-full p-0.5">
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

    <main class="flex-1 overflow-hidden" :class="isMobile ? 'pb-16' : ''">
      <router-view :is-mobile="isMobile" v-slot="{ Component }">
        <keep-alive :max="10">
          <component :is="Component" :is-mobile="isMobile" />
        </keep-alive>
      </router-view>
    </main>
    <MobileBottomTab v-if="isMobile" />
  </div>
</template>
