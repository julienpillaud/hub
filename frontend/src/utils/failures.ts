import type { OnlineOrder, OrderFailure } from '@/types/orders'

interface FailureDisplay {
  label: string
  color: string
}

// Warning: something to fix. Error: a service is down
export const FAILURES: Record<OrderFailure, FailureDisplay> = {
  unknown_products: { label: 'Produits inconnus', color: 'bg-warning' },
  wrong_total: { label: 'Total incorrect', color: 'bg-warning' },
  order_not_found: { label: 'Commande introuvable', color: 'bg-warning' },
  pos_unavailable: { label: 'Caisse injoignable', color: 'bg-error' },
  online_shop_unavailable: { label: 'Boutique injoignable', color: 'bg-error' },
}

// Between what the customer paid and the sum of the lines
export function getTotalGap(onlineOrder: OnlineOrder) {
  let amount = onlineOrder.shipping_amount
  for (const line of onlineOrder.lines) {
    amount += line.quantity * line.price
  }
  return Math.abs(onlineOrder.total_amount - amount)
}
