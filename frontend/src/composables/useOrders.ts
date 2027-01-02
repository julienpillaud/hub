import { useToast } from 'openvue/usetoast'
import { ref } from 'vue'

import api from '@/services/api'
import type { Order, OrderStatus } from '@/types/orders'
import { FAILURES } from '@/utils/failures'

// Orders to sell, shared by the page and the count in the menu
const orders = ref<Order[]>([])
// True once the list has been received, so "no order" is never shown too early
const loaded = ref(false)
// Same for the orders marked as handled
const handledOrders = ref<Order[]>([])
const handledLoaded = ref(false)
// True while an order is updated: two sales at the same time could sell it twice
const saving = ref(false)

export function useOrders() {
  const toast = useToast()

  // Null when the list could not be loaded
  async function loadOrders(status: OrderStatus) {
    try {
      const response = await api.get<Order[]>('/orders', { params: { order_status: status } })
      return response.data
    } catch (e) {
      console.error(e)
      toast.add({
        severity: 'error',
        summary: 'Erreur',
        detail: 'Le chargement des commandes a échoué',
        life: 5000,
      })
      return null
    }
  }

  // False when the list could not be loaded
  async function fetchOrders() {
    const data = await loadOrders('to_send')
    if (!data) return false

    orders.value = data
    loaded.value = true
    return true
  }

  async function fetchHandledOrders() {
    const data = await loadOrders('handled')
    if (!data) return

    handledOrders.value = data
    handledLoaded.value = true
  }

  async function sellOrder(order: Order) {
    saving.value = true
    try {
      await api.post(`/orders/${order.id}/sales`)
    } catch (e) {
      console.error(e)
      toast.add({
        severity: 'error',
        summary: 'Erreur',
        detail: "L'envoi en caisse a échoué",
        life: 5000,
      })
      saving.value = false
      return
    }

    // The API does not say if the order was sold: a sold order is no longer in the list
    const reloaded = await fetchOrders()
    saving.value = false
    if (!reloaded) return

    const orderToSell = orders.value.find((item) => item.id === order.id)
    if (!orderToSell) {
      toast.add({
        severity: 'success',
        summary: 'Commande envoyée en caisse',
        life: 5000,
      })
      return
    }

    if (orderToSell.failure) {
      toast.add({
        severity: 'warn',
        summary: FAILURES[orderToSell.failure].label,
        life: 5000,
      })
    }
  }

  async function markAsHandled(order: Order) {
    saving.value = true
    try {
      await api.patch(`/orders/${order.id}`, { handled: true })
    } catch (e) {
      console.error(e)
      toast.add({
        severity: 'error',
        summary: 'Erreur',
        detail: "La commande n'a pas été marquée comme traitée",
        life: 5000,
      })
      saving.value = false
      return
    }

    const reloaded = await fetchOrders()
    saving.value = false
    if (!reloaded) return

    toast.add({ severity: 'success', summary: 'Commande traitée', life: 5000 })
  }

  return {
    orders,
    loaded,
    handledOrders,
    handledLoaded,
    saving,
    fetchOrders,
    fetchHandledOrders,
    sellOrder,
    markAsHandled,
  }
}
