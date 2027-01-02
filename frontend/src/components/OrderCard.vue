<script setup lang="ts">
import { ChevronRight } from '@lucide/vue'
import Tag from 'openvue/tag'

import OrderInfo from '@/components/OrderInfo.vue'
import type { Order } from '@/types/orders'
import { formatCurrency, formatDate } from '@/utils/format'

defineProps<{ order: Order }>()
</script>

<template>
  <li
    tabindex="0"
    class="relative flex cursor-pointer items-center gap-4 rounded-2xl bg-surface p-5 shadow-sm transition-shadow hover:shadow-md"
  >
    <Tag
      v-if="order.handled_at"
      :value="`Traitée le ${formatDate(order.handled_at)}`"
      severity="success"
      class="absolute top-5 right-5 text-xs!"
    />
    <div class="min-w-0 flex-1">
      <h2 class="text-base font-semibold tracking-tight">Commande {{ order.order_number }}</h2>
      <OrderInfo :order="order" />
    </div>
    <!-- Lower on a handled order, to leave room for the tag -->
    <div class="flex items-center gap-4" :class="{ 'mt-6': order.handled_at }">
      <span v-if="order.online_order" class="text-lg font-semibold whitespace-nowrap">
        {{ formatCurrency(order.online_order.total_amount) }}
      </span>
      <span
        class="flex size-8 shrink-0 items-center justify-center rounded-full bg-button text-button-text"
      >
        <ChevronRight :size="18" />
      </span>
    </div>
  </li>
</template>
