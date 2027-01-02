<script setup lang="ts">
import { Calendar } from '@lucide/vue'

import type { Order } from '@/types/orders'
import { FAILURES, getTotalGap } from '@/utils/failures'
import { formatCurrency, formatDateTime } from '@/utils/format'

defineProps<{ order: Order }>()
</script>

<template>
  <li
    class="flex items-center gap-3 rounded-2xl bg-surface p-4.5 shadow-card md:gap-7 md:px-6 md:py-5.5"
  >
    <div class="min-w-0 flex-1">
      <h2 class="text-base/5.5 font-semibold tracking-[-0.01em]">
        Commande {{ order.order_number }}
      </h2>
      <p class="mt-0.75 flex items-center gap-1.5 text-[13px]/[19px] text-muted">
        <!-- Raised by half a pixel to look aligned with the text -->
        <Calendar :size="14" :stroke-width="1.8" class="relative -top-[0.5px] shrink-0" />
        {{ formatDateTime(order.received_at) }}
      </p>
      <div v-if="order.failure" class="mt-3 flex gap-2 font-medium text-text-soft">
        <span
          class="mt-1.5 size-2.25 shrink-0 rounded-full"
          :class="FAILURES[order.failure].color"
        ></span>
        <span>
          {{ FAILURES[order.failure].label }}
          <!-- Phones: on its own line -->
          <span
            v-if="order.failure === 'wrong_total' && order.online_order"
            class="block font-normal text-muted md:inline"
          >
            <span class="hidden md:inline">: </span>écart de
            {{ formatCurrency(getTotalGap(order.online_order)) }}
          </span>
        </span>
      </div>
    </div>
    <span
      v-if="order.online_order"
      class="text-base font-semibold tracking-[-0.015em] whitespace-nowrap tabular-nums md:text-lg"
    >
      {{ formatCurrency(order.online_order.total_amount) }}
    </span>
  </li>
</template>
