<script setup lang="ts">
import Toast from 'openvue/toast'
import { RouterView } from 'vue-router'

import AppNav from '@/components/AppNav.vue'
</script>

<template>
  <AppNav />
  <main class="px-4 pt-6 pb-24 md:ml-56 md:pt-16">
    <div class="mx-auto max-w-190">
      <RouterView />
    </div>
  </main>
  <!-- 25rem wide by default: never wider than the screen minus its 20px offset on each side -->
  <Toast
    class="max-w-[calc(100vw-2.5rem)]"
    successIcon="oi oi-check-circle"
    warnIcon="oi oi-exclamation-circle"
    errorIcon="oi oi-times-circle"
    :pt="{ messageContent: 'items-center!' }"
  />
</template>
