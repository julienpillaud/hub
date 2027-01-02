<script setup lang="ts">
import { RouterView } from 'vue-router'

import AppNav from '@/components/AppNav.vue'
</script>

<template>
  <AppNav />
  <main class="px-4 pt-6 pb-24 md:ml-54 md:px-10 md:py-16">
    <div class="mx-auto max-w-190">
      <RouterView />
    </div>
  </main>
</template>
