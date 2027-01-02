const LOCALE = 'fr-FR'

export function formatCurrency(value: number) {
  return new Intl.NumberFormat(LOCALE, { style: 'currency', currency: 'EUR' }).format(value)
}

// "02/01/2027"
export function formatDate(value: string) {
  return new Intl.DateTimeFormat(LOCALE).format(new Date(value))
}

// "02/01/2027 à 10h43"
export function formatDateTime(value: string) {
  const date = new Date(value)
  const minutes = String(date.getMinutes()).padStart(2, '0')
  return `${formatDate(value)} à ${date.getHours()}h${minutes}`
}
