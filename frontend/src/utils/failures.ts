import type { OnlineOrder, OrderFailure } from '@/types/orders'

interface FailureDisplay {
  label: string
  color: string
}

// Warning: sending the order again is enough. Error: something to fix first
export const FAILURES: Record<OrderFailure, FailureDisplay> = {
  unknown_products: { label: 'Produits inconnus', color: 'bg-error' },
  wrong_total: { label: 'Total incorrect', color: 'bg-error' },
  order_not_found: { label: 'Commande introuvable', color: 'bg-error' },
  unexpected_error: { label: 'Erreur imprévue', color: 'bg-error' },
  pos_unavailable: { label: 'Caisse injoignable', color: 'bg-warning' },
  online_shop_unavailable: { label: 'Boutique injoignable', color: 'bg-warning' },
}

// Between what the customer paid and the sum of the lines
export function getTotalGap(onlineOrder: OnlineOrder) {
  let amount = onlineOrder.shipping_amount
  for (const line of onlineOrder.lines) {
    amount += line.quantity * line.price
  }
  return Math.abs(onlineOrder.total_amount - amount)
}
