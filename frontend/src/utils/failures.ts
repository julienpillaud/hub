import type { OrderFailure } from '@/types/orders'

interface FailureDisplay {
  label: string
  color: string
  canSendAgain: boolean
}

// Warning: sending the order again is enough. Error: something to fix first
export const FAILURES: Record<OrderFailure, FailureDisplay> = {
  unknown_products: { label: 'Produits inconnus', color: 'bg-error', canSendAgain: false },
  wrong_total: { label: 'Total incorrect', color: 'bg-error', canSendAgain: false },
  order_not_found: { label: 'Commande introuvable', color: 'bg-error', canSendAgain: false },
  unexpected_error: { label: 'Erreur imprévue', color: 'bg-error', canSendAgain: false },
  pos_unavailable: { label: 'Caisse injoignable', color: 'bg-warning', canSendAgain: true },
  online_shop_unavailable: {
    label: 'Boutique injoignable',
    color: 'bg-warning',
    canSendAgain: true,
  },
}
