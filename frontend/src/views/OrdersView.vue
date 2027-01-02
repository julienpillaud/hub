<script setup lang="ts">
import { ref, watch } from 'vue'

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

// The list was reloaded: show the new problem of the opened order, or close if it is sold
watch(orders, () => {
  const order = orders.value.find((item) => item.id === openedOrder.value?.id)
  if (order) {
    openedOrder.value = order
  } else {
    drawerVisible.value = false
  }
})

fetchOrders()
</script>

<template>
  <h1 class="text-2xl font-semibold tracking-tight">Commandes web</h1>
  <p v-if="orders.length > 0" class="text-muted">Pas encore envoyées en caisse</p>
  <p v-else-if="loaded" class="text-muted">Aucune commande à envoyer en caisse</p>
  <ul class="mt-6 flex flex-col gap-3">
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
