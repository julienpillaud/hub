<script setup lang="ts">
import SelectButton from 'openvue/selectbutton'
import { computed, ref, watch } from 'vue'

import OrderCard from '@/components/OrderCard.vue'
import OrderDrawer from '@/components/OrderDrawer.vue'
import { useOrders } from '@/composables/useOrders'
import type { Order } from '@/types/orders'

const { orders, loaded, handledOrders, handledLoaded, fetchOrders, fetchHandledOrders } =
  useOrders()

const LISTS = [
  { label: 'À envoyer', value: 'to_send' },
  { label: 'Traitées', value: 'handled' },
]
const list = ref('to_send')
const displayedOrders = computed(() =>
  list.value === 'handled' ? handledOrders.value : orders.value,
)

const subtitle = computed(() => {
  if (list.value === 'handled') {
    if (!handledLoaded.value) return ''
    return handledOrders.value.length > 0
      ? 'Marquées comme traitées à la main'
      : 'Aucune commande traitée'
  }
  if (!loaded.value) return ''
  return orders.value.length > 0
    ? 'Pas encore envoyées en caisse'
    : 'Aucune commande à envoyer en caisse'
})

// Kept while the drawer closes, so it does not empty itself during the animation
const openedOrder = ref<Order | null>(null)
const drawerVisible = ref(false)

function openDrawer(order: Order) {
  openedOrder.value = order
  drawerVisible.value = true
}

// The list was reloaded: show the new problem of the opened order, or close if it is gone
watch(displayedOrders, () => {
  const order = displayedOrders.value.find((item) => item.id === openedOrder.value?.id)
  if (order) {
    openedOrder.value = order
  } else {
    drawerVisible.value = false
  }
})

watch(list, () => {
  if (list.value === 'handled') {
    fetchHandledOrders()
  } else {
    fetchOrders()
  }
})

fetchOrders()
</script>

<template>
  <h1 class="text-2xl font-semibold tracking-tight">Commandes web</h1>
  <p class="min-h-5 text-muted">{{ subtitle }}</p>
  <!-- Phones: bar behind the bottom menu, its padding leaves room for the menu -->
  <div
    class="fixed inset-x-0 bottom-0 z-10 border-t border-border-nav bg-surface px-4 pt-3 pb-20 md:static md:mt-4 md:w-64 md:border-0 md:bg-transparent md:p-0"
  >
    <SelectButton
      v-model="list"
      :options="LISTS"
      optionLabel="label"
      optionValue="value"
      :allowEmpty="false"
      fluid
    />
  </div>
  <ul class="mt-6 flex flex-col gap-3 pb-12 md:pb-0">
    <OrderCard
      v-for="order in displayedOrders"
      :key="order.id"
      :order="order"
      @click="openDrawer(order)"
      @keydown.enter.prevent="openDrawer(order)"
    />
  </ul>
  <OrderDrawer v-model:visible="drawerVisible" :order="openedOrder" />
</template>
