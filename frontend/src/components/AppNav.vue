<script setup lang="ts">
import { Inbox } from '@lucide/vue'
import Badge from 'openvue/badge'
import { RouterLink, useRoute } from 'vue-router'

import { useOrders } from '@/composables/useOrders'

const route = useRoute()
const { orders } = useOrders()

const links = [{ name: 'orders', label: 'Commandes', icon: Inbox }]
</script>

<template>
  <!-- Laptop: left menu -->
  <aside
    class="fixed inset-y-0 left-0 hidden w-56 border-r border-border-menu bg-surface px-4 py-6 md:block"
  >
    <div class="flex items-center gap-2 px-3 pb-6 text-base font-semibold">
      <span class="size-6 rounded-md bg-accent"></span>
      Hub
    </div>
    <nav>
      <RouterLink
        v-for="link in links"
        :key="link.name"
        :to="{ name: link.name }"
        class="flex items-center justify-between rounded-lg px-3 py-2 font-medium"
        :class="route.name === link.name ? 'bg-page text-text' : 'text-menu-text'"
      >
        {{ link.label }}
        <Badge v-if="link.name === 'orders' && orders.length > 0" :value="orders.length" />
      </RouterLink>
    </nav>
  </aside>

  <!-- Phones: bottom menu -->
  <nav
    class="fixed inset-x-0 bottom-0 z-20 flex border-t border-border-nav bg-surface py-3 md:hidden"
  >
    <RouterLink
      v-for="link in links"
      :key="link.name"
      :to="{ name: link.name }"
      class="flex flex-1 flex-col items-center gap-1 text-xs font-medium"
      :class="route.name === link.name ? 'text-accent' : 'text-menu-text'"
    >
      <component :is="link.icon" :size="22" />
      {{ link.label }}
    </RouterLink>
  </nav>
</template>
