<script setup lang="ts">
import { Inbox } from '@lucide/vue'
import { RouterLink, useRoute } from 'vue-router'

import { useOrders } from '@/composables/useOrders'

const route = useRoute()
const { orders } = useOrders()

const links = [{ name: 'orders', label: 'Commandes', icon: Inbox }]
</script>

<template>
  <!-- Laptop: left menu -->
  <aside
    class="fixed inset-y-0 left-0 hidden w-54 border-r border-border-menu bg-surface px-4 py-7 md:block"
  >
    <div class="flex items-center gap-2.5 px-2.5 pb-6.5 text-base/5 font-semibold">
      <span class="size-5.5 rounded-[7px] bg-accent"></span>
      Hub
    </div>
    <nav>
      <RouterLink
        v-for="link in links"
        :key="link.name"
        :to="{ name: link.name }"
        class="flex justify-between rounded-lg px-2.5 py-2 font-medium"
        :class="route.name === link.name ? 'bg-page text-text' : 'text-menu-text'"
      >
        {{ link.label }}
        <span
          v-if="link.name === 'orders' && orders.length > 0"
          class="inline-flex h-5 min-w-5 items-center justify-center rounded-full bg-button px-1.5 text-xs/none font-semibold text-button-text"
        >
          {{ orders.length }}
        </span>
      </RouterLink>
    </nav>
  </aside>

  <!-- Phones: bottom menu -->
  <nav
    class="fixed inset-x-0 bottom-0 flex border-t border-border-nav bg-surface pt-2.5 pb-3.5 md:hidden"
  >
    <RouterLink
      v-for="link in links"
      :key="link.name"
      :to="{ name: link.name }"
      class="flex flex-1 flex-col items-center gap-0.75 text-xs font-medium"
      :class="route.name === link.name ? 'text-accent' : 'text-menu-text'"
    >
      <component :is="link.icon" :size="22" :stroke-width="1.7" />
      {{ link.label }}
    </RouterLink>
  </nav>
</template>
