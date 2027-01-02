<script setup lang="ts">
import Button from 'openvue/button'
import Drawer from 'openvue/drawer'
import Tag from 'openvue/tag'
import { computed } from 'vue'

import OrderInfo from '@/components/OrderInfo.vue'
import { useOrders } from '@/composables/useOrders'
import type { Order } from '@/types/orders'
import { FAILURES } from '@/utils/failures'
import { formatCurrency } from '@/utils/format'

const props = defineProps<{ order: Order | null }>()

const visible = defineModel<boolean>('visible', { required: true })

const { saving, sellOrder, markAsHandled } = useOrders()

const canSend = computed(() => {
  const failure = props.order?.failure
  return !failure || FAILURES[failure].canSendAgain
})
</script>

<template>
  <!-- Laptop: the content does not fill the height, so the button comes right after it -->
  <Drawer
    v-model:visible="visible"
    position="right"
    class="w-full! md:w-155!"
    :pt="{ header: 'items-start!', content: 'md:h-auto! md:grow-0!' }"
  >
    <template #header>
      <div v-if="order">
        <h2 class="text-xl font-semibold tracking-tight">Commande {{ order.order_number }}</h2>
        <OrderInfo :order="order" />
      </div>
    </template>

    <!-- Nothing to show when the online shop could not give the order -->
    <template v-if="order?.online_order">
      <ul>
        <li
          v-for="(line, index) in order.online_order.lines"
          :key="index"
          class="flex items-center gap-4 border-t border-border py-3"
        >
          <div class="min-w-0 flex-1">
            <span class="font-medium">{{ line.name }}</span>
            <Tag
              v-if="order.unknown_products.includes(line.online_product_id)"
              value="Inconnu"
              severity="danger"
              class="ml-2"
            />
            <p class="text-muted">{{ line.quantity }} × {{ formatCurrency(line.price) }}</p>
          </div>
          <span class="font-medium tabular-nums">
            {{ formatCurrency(line.quantity * line.price) }}
          </span>
        </li>
        <li class="flex items-center gap-4 border-t border-border py-3">
          <span class="flex-1 font-medium">Frais d'envoi</span>
          <span class="font-medium tabular-nums">
            {{ formatCurrency(order.online_order.shipping_amount) }}
          </span>
        </li>
        <li
          v-if="order.online_order.discount_amount > 0"
          class="flex items-center gap-4 border-t border-border py-3"
        >
          <span class="flex-1 font-medium">Remise</span>
          <span class="font-medium tabular-nums">
            {{ formatCurrency(-order.online_order.discount_amount) }}
          </span>
        </li>
      </ul>
      <div
        class="flex items-baseline justify-between border-t border-border-total pt-4 font-semibold"
      >
        <span>Total payé</span>
        <span class="text-lg">
          {{ formatCurrency(order.online_order.total_amount) }}
        </span>
      </div>
    </template>

    <!-- Nothing more to do on a handled order -->
    <template v-if="order?.status === 'to_send'" #footer>
      <Button
        v-if="canSend"
        label="Envoyer en caisse"
        icon="oi oi-send"
        class="w-full"
        :disabled="saving"
        @click="sellOrder(order)"
      />
      <Button
        v-else
        label="Marquer comme traitée"
        severity="secondary"
        class="w-full"
        :disabled="saving"
        @click="markAsHandled(order)"
      />
    </template>
  </Drawer>
</template>
