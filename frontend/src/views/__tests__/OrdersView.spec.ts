import { enableAutoUnmount, flushPromises, mount } from '@vue/test-utils'
import OpenVue from 'openvue/config'
import ToastService from 'openvue/toastservice'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'

import { ORDER } from '@/__tests__/fixtures'
import type { Order, OrderFailure } from '@/types/orders'

// Shared by every fresh copy of the modules (see mountApp)
const { api, toast } = vi.hoisted(() => ({
  api: { get: vi.fn() },
  toast: { add: vi.fn() },
}))

vi.mock('@/services/api', () => ({ default: api }))
vi.mock('openvue/usetoast', () => ({ useToast: () => toast }))

enableAutoUnmount(afterEach)
// =============================================================================
// Helpers

// The whole app: the count of the menu comes from the list of the page
async function mountApp() {
  // The orders are shared by the whole app: fresh modules give each test its own
  vi.resetModules()
  const { default: App } = await import('@/App.vue')
  const { default: router } = await import('@/router')
  await router.push('/orders')

  const wrapper = mount(App, { global: { plugins: [router, OpenVue, ToastService] } })
  await flushPromises()
  return wrapper
}

// Intl puts non-breaking spaces in the amounts
function getText(element: { text: () => string }) {
  return element.text().replace(/\s+/g, ' ')
}
// =============================================================================
// Tests
beforeEach(() => {
  vi.resetAllMocks()
})

it('shows a card for each order to sell', async () => {
  const otherOrder: Order = {
    ...ORDER,
    id: '019b7e2c-5a10-7c3e-9f41-2d6b8a0c1e03',
    order_number: '007215',
  }
  api.get.mockResolvedValue({ data: [ORDER, otherOrder] })

  const wrapper = await mountApp()

  expect(api.get).toHaveBeenCalledWith('/orders', { params: { sold: false } })
  const cards = wrapper.findAll('main li')
  expect(cards).toHaveLength(2)
  expect(getText(cards[0]!)).toContain('Commande 007200')
  expect(getText(cards[0]!)).toContain('2 janvier à 10h43')
  expect(getText(cards[0]!)).toContain('24,44 €')
  expect(getText(cards[1]!)).toContain('Commande 007215')
  expect(getText(wrapper.get('aside a'))).toBe('Commandes 2')
})

const failures: [OrderFailure, string, string][] = [
  ['unknown_products', 'Produits inconnus', 'bg-warning'],
  ['wrong_total', 'Total incorrect', 'bg-warning'],
  ['order_not_found', 'Commande introuvable', 'bg-warning'],
  ['pos_unavailable', 'Caisse injoignable', 'bg-error'],
  ['online_shop_unavailable', 'Boutique injoignable', 'bg-error'],
]

it.each(failures)('shows the problem %s', async (failure, label, color) => {
  api.get.mockResolvedValue({ data: [{ ...ORDER, failure }] })

  const wrapper = await mountApp()

  const card = wrapper.get('main li')
  expect(getText(card)).toContain(label)
  expect(card.find(`.${color}`).exists()).toBe(true)
})

it('shows the gap of a wrong total', async () => {
  const onlineOrder = { ...ORDER.online_order!, total_amount: 19.44 }
  const order: Order = { ...ORDER, failure: 'wrong_total', online_order: onlineOrder }
  api.get.mockResolvedValue({ data: [order] })

  const wrapper = await mountApp()

  expect(getText(wrapper.get('main li'))).toContain('Total incorrect : écart de 5,00 €')
})

it('shows no amount when the online shop could not be read', async () => {
  const order: Order = { ...ORDER, failure: 'online_shop_unavailable', online_order: null }
  api.get.mockResolvedValue({ data: [order] })

  const wrapper = await mountApp()

  expect(getText(wrapper.get('main li'))).not.toContain('€')
})

it('says when there is no order to sell', async () => {
  api.get.mockResolvedValue({ data: [] })

  const wrapper = await mountApp()

  expect(wrapper.get('main').text()).toContain('Aucune commande à vendre')
  expect(getText(wrapper.get('aside a'))).toBe('Commandes')
})

it('tells the user when the orders cannot be loaded', async () => {
  vi.spyOn(console, 'error').mockImplementation(() => {})
  api.get.mockRejectedValue(new Error('Network Error'))

  const wrapper = await mountApp()

  expect(toast.add).toHaveBeenCalledWith(
    expect.objectContaining({
      severity: 'error',
      detail: 'Le chargement des commandes a échoué',
    }),
  )
  expect(wrapper.get('main').text()).not.toContain('Aucune commande à vendre')
})
