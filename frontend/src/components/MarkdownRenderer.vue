<script setup lang="ts">
import { computed } from 'vue'
import { marked } from 'marked'

const props = defineProps<{ content: string; isMobile?: boolean }>()

marked.setOptions({ breaks: true })

const html = computed(() => {
  if (!props.content) return ''
  return marked(props.content)
})
</script>

<template>
  <div
    class="markdown-body prose max-w-none"
    :class="isMobile ? 'text-sm' : 'text-base'"
    v-html="html"
  />
</template>

<style scoped>
.markdown-body :deep(table) {
  width: 100%;
  overflow-x: auto;
  display: block;
  border-collapse: collapse;
  margin: 0.5em 0;
}
.markdown-body :deep(th),
.markdown-body :deep(td) {
  border: 1px solid #e5e7eb;
  padding: 0.5em 0.75em;
  text-align: left;
  white-space: nowrap;
}
.markdown-body :deep(th) {
  background: #f9fafb;
  font-weight: 600;
}
.markdown-body :deep(h1) { font-size: 1.3em; margin: 0.8em 0 0.4em; }
.markdown-body :deep(h2) { font-size: 1.15em; margin: 0.7em 0 0.3em; }
.markdown-body :deep(h3) { font-size: 1.05em; margin: 0.6em 0 0.3em; }
.markdown-body :deep(p) { margin: 0.5em 0; line-height: 1.75; }
.markdown-body :deep(ul), .markdown-body :deep(ol) { padding-left: 1.5em; margin: 0.4em 0; }
.markdown-body :deep(li) { margin: 0.2em 0; line-height: 1.6; }
.markdown-body :deep(li) { margin: 0.15em 0; }
.markdown-body :deep(code) {
  background: #f3f4f6;
  padding: 0.15em 0.35em;
  border-radius: 3px;
  font-size: 0.9em;
}
.markdown-body :deep(pre) {
  background: #1e1e2e;
  color: #cdd6f4;
  padding: 0.8em;
  border-radius: 8px;
  overflow-x: auto;
  margin: 0.5em 0;
}
.markdown-body :deep(pre code) {
  background: transparent;
  padding: 0;
}
.markdown-body :deep(blockquote) {
  border-left: 3px solid #4f46e5;
  padding-left: 0.8em;
  margin: 0.5em 0;
  color: #6b7280;
}
</style>
