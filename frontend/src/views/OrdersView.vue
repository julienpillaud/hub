<script setup lang="ts">
import OrderCard from '@/components/OrderCard.vue'
import { useOrders } from '@/composables/useOrders'

const { orders, loaded, fetchOrders } = useOrders()

fetchOrders()
</script>

<template>
  <h1
    class="mx-1 mb-4 text-2xl/8.5 font-semibold tracking-[-0.022em] md:mx-0 md:mb-6 md:text-[26px]/8.5"
  >
    Commandes
  </h1>
  <p v-if="loaded && orders.length === 0" class="mx-1 text-muted md:mx-0">
    Aucune commande à vendre
  </p>
  <ul class="flex flex-col gap-3 md:gap-3.5">
    <OrderCard v-for="order in orders" :key="order.id" :order="order" />
  </ul>
</template>
