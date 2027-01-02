import { useToast } from 'openvue/usetoast'
import { ref } from 'vue'

import api from '@/services/api'
import type { Order } from '@/types/orders'

// Orders to sell, shared by the page and the count in the menu
const orders = ref<Order[]>([])
// True once the list has been received, so "no order" is never shown too early
const loaded = ref(false)

export function useOrders() {
  const toast = useToast()

  async function fetchOrders() {
    try {
      const response = await api.get('/orders', { params: { sold: false } })
      orders.value = response.data
      loaded.value = true
    } catch (e) {
      console.error(e)
      toast.add({
        severity: 'error',
        summary: 'Erreur',
        detail: 'Le chargement des commandes a échoué',
        life: 5000,
      })
    }
  }

  return { orders, loaded, fetchOrders }
}
