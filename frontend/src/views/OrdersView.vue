<script setup lang="ts">
import { ref } from 'vue'

import OrderCard from '@/components/OrderCard.vue'
import OrderDrawer from '@/components/OrderDrawer.vue'
import { useOrders } from '@/composables/useOrders'
import type { Order } from '@/types/orders'

const { orders, loaded, fetchOrders } = useOrders()

// Kept while the drawer closes, so it does not empty itself during the animation
const openedOrder = ref<Order | null>(null)
const drawerVisible = ref(false)

function openDrawer(order: Order) {
  openedOrder.value = order
  drawerVisible.value = true
}

fetchOrders()
</script>

<template>
  <h1 class="mb-6 text-2xl font-semibold tracking-tight">Commandes</h1>
  <p v-if="loaded && orders.length === 0" class="text-muted">Aucune commande à vendre</p>
  <ul class="flex flex-col gap-3">
    <OrderCard
      v-for="order in orders"
      :key="order.id"
      :order="order"
      @click="openDrawer(order)"
      @keydown.enter.prevent="openDrawer(order)"
    />
  </ul>
  <OrderDrawer v-model:visible="drawerVisible" :order="openedOrder" />
</template>
