export type OrderFailure =
  | 'online_shop_unavailable'
  | 'order_not_found'
  | 'wrong_total'
  | 'unknown_products'
  | 'pos_unavailable'

export interface OnlineOrderLine {
  online_product_id: string
  name: string
  quantity: number
  price: number
}

export interface OnlineOrder {
  external_id: number
  order_number: string
  lines: OnlineOrderLine[]
  shipping_amount: number
  total_amount: number // Paid by the customer
}

export interface Order {
  id: string
  external_id: number
  order_number: string
  sold: boolean
  received_at: string
  online_order: OnlineOrder | null // null: the online shop could not be read
  failure: OrderFailure | null // Why the order is still to sell
  unknown_products: string[] // Online ids of the products missing in the hub
}
