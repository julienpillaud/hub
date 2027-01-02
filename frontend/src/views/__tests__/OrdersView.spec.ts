import { DOMWrapper, enableAutoUnmount, flushPromises, mount } from '@vue/test-utils'
import OpenVue from 'openvue/config'
import ToastService from 'openvue/toastservice'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'

import { ORDER } from '@/__tests__/fixtures'
import type { Order, OrderFailure } from '@/types/orders'

// Shared by every fresh copy of the modules (see mountApp)
const { api, toast } = vi.hoisted(() => ({
  api: { get: vi.fn(), post: vi.fn(), patch: vi.fn() },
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

  const wrapper = mount(App, {
    attachTo: document.body,
    global: {
      plugins: [router, OpenVue, ToastService],
      // The real one: the drawer listens to Escape once its animation starts
      stubs: { transition: false },
    },
  })
  await flushPromises()
  return wrapper
}

// Intl puts non-breaking spaces in the amounts
function getText(element: { text: () => string }) {
  return element.text().replace(/\s+/g, ' ')
}

// The drawer is moved to the end of the body, outside the app
const body = new DOMWrapper(document.body)

function findDrawer() {
  return body.find('[role="dialog"]')
}

function findButton(label: string) {
  return findDrawer()
    .findAll('button')
    .find((button) => button.text() === label)
}

function findSellButton() {
  return findButton('Envoyer en caisse')!
}

function findHandledButton() {
  return findButton('Marquer comme traitée')!
}
// =============================================================================
// Tests
// Sending it again is enough
const UNREACHABLE: Order = { ...ORDER, failure: 'pos_unavailable' }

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

  expect(api.get).toHaveBeenCalledWith('/orders', { params: { order_status: 'to_send' } })
  expect(wrapper.get('main').text()).toContain('Pas encore envoyées en caisse')
  const cards = wrapper.findAll('main li')
  expect(cards).toHaveLength(2)
  expect(getText(cards[0]!)).toContain('Commande 007200')
  expect(getText(cards[0]!)).toContain('02/01/2027 à 10h43')
  expect(getText(cards[0]!)).toContain('24,44 €')
  expect(getText(cards[1]!)).toContain('Commande 007215')
  expect(getText(wrapper.get('aside a'))).toBe('Commandes 2')
})

const failures: [OrderFailure, string, string][] = [
  ['unknown_products', 'Produits inconnus', 'bg-error'],
  ['wrong_total', 'Total incorrect', 'bg-error'],
  ['order_not_found', 'Commande introuvable', 'bg-error'],
  ['unexpected_error', 'Erreur imprévue', 'bg-error'],
  ['pos_unavailable', 'Caisse injoignable', 'bg-warning'],
  ['online_shop_unavailable', 'Boutique injoignable', 'bg-warning'],
]

it.each(failures)('shows the problem %s', async (failure, label, color) => {
  api.get.mockResolvedValue({ data: [{ ...ORDER, failure }] })

  const wrapper = await mountApp()

  const card = wrapper.get('main li')
  expect(getText(card)).toContain(label)
  expect(card.find(`.${color}`).exists()).toBe(true)
})

it('asks to report an unexpected error', async () => {
  api.get.mockResolvedValue({ data: [{ ...ORDER, failure: 'unexpected_error' }] })

  const wrapper = await mountApp()

  expect(getText(wrapper.get('main li'))).toContain('Erreur imprévue : à signaler')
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

  expect(wrapper.get('main').text()).toContain('Aucune commande à envoyer en caisse')
  expect(wrapper.get('main').text()).not.toContain('Pas encore envoyées en caisse')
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
  expect(wrapper.get('main').text()).not.toContain('Aucune commande à envoyer en caisse')
})

it('opens the details of an order', async () => {
  const onlineOrder = ORDER.online_order!
  const knownLine = {
    online_product_id: '019b7e2c5a107c3e9f412d6b8a0c1e04',
    name: 'Chimay Bleue 33cL',
    quantity: 2,
    price: 2.35,
  }
  const order: Order = {
    ...ORDER,
    online_order: {
      ...onlineOrder,
      lines: [...onlineOrder.lines, knownLine],
      total_amount: 29.14,
    },
  }
  api.get.mockResolvedValue({ data: [order] })
  const wrapper = await mountApp()
  expect(findDrawer().exists()).toBe(false)

  await wrapper.get('main li').trigger('click')

  const drawer = findDrawer()
  expect(getText(drawer.get('h2'))).toBe('Commande 007200')
  expect(getText(drawer)).toContain('02/01/2027 à 10h43')
  expect(getText(drawer)).toContain('Produits inconnus')
  const lines = drawer.findAll('li')
  expect(lines).toHaveLength(3)
  expect(getText(lines[0]!)).toContain('Orval 33cL')
  expect(getText(lines[0]!)).toContain('Inconnu')
  expect(getText(lines[0]!)).toContain('6 × 3,24 €')
  expect(getText(lines[0]!)).toContain('19,44 €')
  expect(getText(lines[1]!)).toContain('Chimay Bleue 33cL')
  expect(getText(lines[1]!)).not.toContain('Inconnu')
  expect(getText(lines[1]!)).toContain('4,70 €')
  expect(getText(lines[2]!)).toContain("Frais d'envoi")
  expect(getText(lines[2]!)).toContain('5,00 €')
  expect(getText(drawer)).toContain('Total payé')
  expect(getText(drawer)).toContain('29,14 €')
})

it('shows the discount of an order', async () => {
  const onlineOrder = { ...ORDER.online_order!, discount_amount: 5, total_amount: 19.44 }
  api.get.mockResolvedValue({ data: [{ ...ORDER, online_order: onlineOrder }] })
  const wrapper = await mountApp()

  await wrapper.get('main li').trigger('click')

  const lines = findDrawer().findAll('li')
  expect(lines).toHaveLength(3)
  expect(getText(lines[1]!)).toContain("Frais d'envoi")
  expect(getText(lines[2]!)).toContain('Remise')
  expect(getText(lines[2]!)).toContain('-5,00 €')
})

it('opens an order without details when the online shop could not be read', async () => {
  const order: Order = { ...ORDER, failure: 'online_shop_unavailable', online_order: null }
  api.get.mockResolvedValue({ data: [order] })
  const wrapper = await mountApp()

  await wrapper.get('main li').trigger('click')

  const drawer = findDrawer()
  expect(getText(drawer)).toContain('Commande 007200')
  expect(getText(drawer)).toContain('Boutique injoignable')
  expect(getText(drawer)).not.toContain('Total payé')
})

it('opens an order with the keyboard', async () => {
  api.get.mockResolvedValue({ data: [ORDER] })
  const wrapper = await mountApp()

  await wrapper.get('main li').trigger('keydown', { key: 'Enter' })

  expect(findDrawer().exists()).toBe(true)
})

const closings: [string, () => Promise<void>][] = [
  ['the cross', () => body.get('.p-drawer-close-button').trigger('click')],
  ['a click outside', () => body.get('.p-drawer-mask').trigger('mousedown')],
  ['Escape', () => body.trigger('keydown', { code: 'Escape' })],
]

it.each(closings)('closes the drawer with %s', async (_, close) => {
  api.get.mockResolvedValue({ data: [ORDER] })
  const wrapper = await mountApp()
  await wrapper.get('main li').trigger('click')
  expect(findDrawer().exists()).toBe(true)

  await close()

  await vi.waitFor(() => expect(findDrawer().exists()).toBe(false))
})

it('sells an order', async () => {
  api.get.mockResolvedValueOnce({ data: [UNREACHABLE] }).mockResolvedValueOnce({ data: [] })
  const wrapper = await mountApp()
  await wrapper.get('main li').trigger('click')

  await findSellButton().trigger('click')
  await flushPromises()

  expect(api.post).toHaveBeenCalledExactlyOnceWith(`/orders/${ORDER.id}/sales`)
  expect(wrapper.findAll('main li')).toHaveLength(0)
  await vi.waitFor(() => expect(findDrawer().exists()).toBe(false))
  expect(toast.add).toHaveBeenCalledExactlyOnceWith(
    expect.objectContaining({ severity: 'success', summary: 'Commande envoyée en caisse' }),
  )
})

it('shows the new problem of an order still to sell', async () => {
  api.get.mockResolvedValueOnce({ data: [UNREACHABLE] }).mockResolvedValueOnce({ data: [ORDER] })
  const wrapper = await mountApp()
  await wrapper.get('main li').trigger('click')

  await findSellButton().trigger('click')
  await flushPromises()

  expect(getText(wrapper.get('main li'))).toContain('Produits inconnus')
  expect(getText(findDrawer())).toContain('Produits inconnus')
  // The button follows the new problem
  expect(findButton('Envoyer en caisse')).toBeUndefined()
  expect(findHandledButton().exists()).toBe(true)
  expect(toast.add).toHaveBeenCalledExactlyOnceWith(
    expect.objectContaining({
      severity: 'warn',
      summary: 'Produits inconnus',
    }),
  )
})

it('disables the button during a sale', async () => {
  api.get.mockResolvedValue({ data: [UNREACHABLE] })
  let endSale = () => {}
  api.post.mockReturnValue(new Promise<void>((resolve) => (endSale = resolve)))
  const wrapper = await mountApp()
  await wrapper.get('main li').trigger('click')
  const button = findSellButton()

  await button.trigger('click')
  expect(button.attributes('disabled')).toBeDefined()

  endSale()
  await flushPromises()
  expect(button.attributes('disabled')).toBeUndefined()
})

it('tells the user when a sale fails', async () => {
  vi.spyOn(console, 'error').mockImplementation(() => {})
  api.get.mockResolvedValue({ data: [UNREACHABLE] })
  api.post.mockRejectedValue(new Error('Network Error'))
  const wrapper = await mountApp()
  await wrapper.get('main li').trigger('click')
  const button = findSellButton()

  await button.trigger('click')
  await flushPromises()

  expect(toast.add).toHaveBeenCalledExactlyOnceWith(
    expect.objectContaining({ severity: 'error', detail: "L'envoi en caisse a échoué" }),
  )
  expect(button.attributes('disabled')).toBeUndefined()
})

it('does not say that an order is sold when the list cannot be loaded', async () => {
  vi.spyOn(console, 'error').mockImplementation(() => {})
  api.get
    .mockResolvedValueOnce({ data: [UNREACHABLE] })
    .mockRejectedValueOnce(new Error('Network Error'))
  const wrapper = await mountApp()
  await wrapper.get('main li').trigger('click')

  await findSellButton().trigger('click')
  await flushPromises()

  expect(toast.add).toHaveBeenCalledExactlyOnceWith(
    expect.objectContaining({
      severity: 'error',
      detail: 'Le chargement des commandes a échoué',
    }),
  )
})

const buttons: [OrderFailure, string, string][] = [
  ['pos_unavailable', 'Envoyer en caisse', 'Marquer comme traitée'],
  ['online_shop_unavailable', 'Envoyer en caisse', 'Marquer comme traitée'],
  ['unknown_products', 'Marquer comme traitée', 'Envoyer en caisse'],
  ['wrong_total', 'Marquer comme traitée', 'Envoyer en caisse'],
  ['order_not_found', 'Marquer comme traitée', 'Envoyer en caisse'],
  ['unexpected_error', 'Marquer comme traitée', 'Envoyer en caisse'],
]

it.each(buttons)('shows the right button for %s', async (failure, label, otherLabel) => {
  api.get.mockResolvedValue({ data: [{ ...ORDER, failure }] })
  const wrapper = await mountApp()

  await wrapper.get('main li').trigger('click')

  expect(findButton(label)).toBeDefined()
  expect(findButton(otherLabel)).toBeUndefined()
})

it('marks an order as handled', async () => {
  api.get.mockResolvedValueOnce({ data: [ORDER] }).mockResolvedValueOnce({ data: [] })
  const wrapper = await mountApp()
  await wrapper.get('main li').trigger('click')

  await findHandledButton().trigger('click')
  await flushPromises()

  expect(api.patch).toHaveBeenCalledExactlyOnceWith(`/orders/${ORDER.id}`, { handled: true })
  expect(api.post).not.toHaveBeenCalled()
  expect(wrapper.findAll('main li')).toHaveLength(0)
  await vi.waitFor(() => expect(findDrawer().exists()).toBe(false))
  expect(toast.add).toHaveBeenCalledExactlyOnceWith(
    expect.objectContaining({ severity: 'success', summary: 'Commande traitée' }),
  )
})

it('tells the user when an order cannot be marked as handled', async () => {
  vi.spyOn(console, 'error').mockImplementation(() => {})
  api.get.mockResolvedValue({ data: [ORDER] })
  api.patch.mockRejectedValue(new Error('Network Error'))
  const wrapper = await mountApp()
  await wrapper.get('main li').trigger('click')
  const button = findHandledButton()

  await button.trigger('click')
  await flushPromises()

  expect(toast.add).toHaveBeenCalledExactlyOnceWith(
    expect.objectContaining({
      severity: 'error',
      detail: "La commande n'a pas été marquée comme traitée",
    }),
  )
  expect(wrapper.findAll('main li')).toHaveLength(1)
  expect(button.attributes('disabled')).toBeUndefined()
})

const HANDLED: Order = {
  ...ORDER,
  id: '019b7e2c-5a10-7c3e-9f41-2d6b8a0c1e05',
  order_number: '007190',
  status: 'handled',
  handled_at: '2027-01-03T08:05:00Z',
}

function findListButton(wrapper: Awaited<ReturnType<typeof mountApp>>, label: string) {
  return wrapper.findAll('main button').find((button) => button.text() === label)!
}

it('shows the handled orders', async () => {
  api.get.mockResolvedValueOnce({ data: [ORDER] }).mockResolvedValueOnce({ data: [HANDLED] })
  const wrapper = await mountApp()

  await findListButton(wrapper, 'Traitées').trigger('click')
  await flushPromises()

  expect(api.get).toHaveBeenLastCalledWith('/orders', { params: { order_status: 'handled' } })
  expect(wrapper.get('main').text()).toContain('Marquées comme traitées à la main')
  const cards = wrapper.findAll('main li')
  expect(cards).toHaveLength(1)
  expect(getText(cards[0]!)).toContain('Commande 007190')
  expect(getText(cards[0]!)).toContain('Produits inconnus')
  // The date of the order, then the date it was handled
  expect(getText(cards[0]!)).toContain('02/01/2027 à')
  expect(getText(cards[0]!)).toContain('Traitée le 03/01/2027')
  // The menu only counts the orders to send
  expect(getText(wrapper.get('aside a'))).toBe('Commandes 1')
})

it('opens a handled order without any button', async () => {
  api.get.mockResolvedValueOnce({ data: [] }).mockResolvedValueOnce({ data: [HANDLED] })
  const wrapper = await mountApp()
  await findListButton(wrapper, 'Traitées').trigger('click')
  await flushPromises()

  await wrapper.get('main li').trigger('click')

  expect(getText(findDrawer())).toContain('Orval 33cL')
  // Only the date of the order
  expect(getText(findDrawer())).toContain('02/01/2027 à')
  expect(getText(findDrawer())).not.toContain('Traitée le')
  expect(findButton('Envoyer en caisse')).toBeUndefined()
  expect(findButton('Marquer comme traitée')).toBeUndefined()
})

it('says when there is no handled order', async () => {
  api.get.mockResolvedValue({ data: [] })
  const wrapper = await mountApp()

  await findListButton(wrapper, 'Traitées').trigger('click')
  await flushPromises()

  expect(wrapper.get('main').text()).toContain('Aucune commande traitée')
})

it('reloads the orders to send when coming back to them', async () => {
  api.get
    .mockResolvedValueOnce({ data: [] })
    .mockResolvedValueOnce({ data: [HANDLED] })
    .mockResolvedValueOnce({ data: [ORDER] })
  const wrapper = await mountApp()
  await findListButton(wrapper, 'Traitées').trigger('click')
  await flushPromises()

  await findListButton(wrapper, 'À envoyer').trigger('click')
  await flushPromises()

  expect(getText(wrapper.get('main li'))).toContain('Commande 007200')
})

it('does not ask to report a handled order', async () => {
  api.get
    .mockResolvedValueOnce({ data: [] })
    .mockResolvedValueOnce({ data: [{ ...HANDLED, failure: 'unexpected_error' }] })
  const wrapper = await mountApp()

  await findListButton(wrapper, 'Traitées').trigger('click')
  await flushPromises()

  const card = getText(wrapper.get('main li'))
  expect(card).toContain('Erreur imprévue')
  expect(card).not.toContain('à signaler')
})
