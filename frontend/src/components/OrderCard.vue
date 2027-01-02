<script setup lang="ts">
import { ChevronRight } from '@lucide/vue'

import OrderInfo from '@/components/OrderInfo.vue'
import type { Order } from '@/types/orders'
import { formatCurrency } from '@/utils/format'

defineProps<{ order: Order }>()
</script>

<template>
  <li
    tabindex="0"
    class="flex cursor-pointer items-center gap-4 rounded-2xl bg-surface p-5 shadow-sm transition-shadow hover:shadow-md"
  >
    <div class="min-w-0 flex-1">
      <h2 class="text-base font-semibold tracking-tight">Commande {{ order.order_number }}</h2>
      <OrderInfo :order="order" />
    </div>
    <span v-if="order.online_order" class="text-lg font-semibold whitespace-nowrap">
      {{ formatCurrency(order.online_order.total_amount) }}
    </span>
    <span
      class="flex size-8 shrink-0 items-center justify-center rounded-full bg-button text-button-text"
    >
      <ChevronRight :size="18" />
    </span>
  </li>
</template>
