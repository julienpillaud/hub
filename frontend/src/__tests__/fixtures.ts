import type { Order } from '@/types/orders'

export const ORDER: Order = {
  id: '019b7e2c-5a10-7c3e-9f41-2d6b8a0c1e01',
  external_id: 7200,
  order_number: '007200',
  status: 'to_send',
  received_at: '2027-01-02T09:43:00Z', // 10h43 in Paris
  online_order: {
    external_id: 7200,
    order_number: '007200',
    lines: [
      {
        online_product_id: '019b7e2c5a107c3e9f412d6b8a0c1e02',
        name: 'Orval 33cL',
        quantity: 6,
        price: 3.24,
      },
    ],
    shipping_amount: 5,
    discount_amount: 0,
    total_amount: 24.44,
  },
  failure: 'unknown_products',
  unknown_products: ['019b7e2c5a107c3e9f412d6b8a0c1e02'],
  handled_at: null,
}
