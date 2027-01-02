const LOCALE = 'fr-FR'

export function formatCurrency(value: number) {
  return new Intl.NumberFormat(LOCALE, { style: 'currency', currency: 'EUR' }).format(value)
}

// "2 janvier à 10h43"
export function formatDateTime(value: string) {
  const date = new Date(value)
  const day = new Intl.DateTimeFormat(LOCALE, { day: 'numeric', month: 'long' }).format(date)
  const minutes = String(date.getMinutes()).padStart(2, '0')
  return `${day} à ${date.getHours()}h${minutes}`
}
