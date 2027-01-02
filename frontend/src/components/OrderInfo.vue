<script setup lang="ts">
import { Calendar } from '@lucide/vue'

import type { Order } from '@/types/orders'
import { FAILURES, getTotalGap } from '@/utils/failures'
import { formatCurrency, formatDateTime } from '@/utils/format'

// Date and problem of an order, under its number: same in the card and in the drawer
defineProps<{ order: Order }>()
</script>

<template>
  <p class="mt-1 flex items-center gap-2 text-muted">
    <Calendar :size="14" class="shrink-0" />
    {{ formatDateTime(order.received_at) }}
  </p>
  <div v-if="order.failure" class="mt-3 flex gap-2 font-medium text-text-soft">
    <span class="mt-1.5 size-2 shrink-0 rounded-full" :class="FAILURES[order.failure].color"></span>
    <span>
      {{ FAILURES[order.failure].label }}
      <span
        v-if="order.failure === 'wrong_total' && order.online_order"
        class="font-normal text-muted"
      >
        : écart de {{ formatCurrency(getTotalGap(order.online_order)) }}
      </span>
      <span v-if="order.failure === 'unexpected_error'" class="font-normal text-muted">
        : à signaler
      </span>
    </span>
  </div>
</template>
