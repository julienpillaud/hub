import { definePreset } from '@openvue/themes'
import Aura from '@openvue/themes/aura'

// Toast filled with the color of its severity, white text (Aura default: pale tint)
function solidToast(color: string) {
  return {
    background: color,
    borderColor: color,
    color: '{surface.0}',
    detailColor: 'color-mix(in srgb, {surface.0}, transparent 15%)',
    shadow: `0 10px 20px -6px color-mix(in srgb, ${color}, transparent 50%)`,
    closeButton: {
      hoverBackground: 'color-mix(in srgb, {surface.0}, transparent 80%)',
      focusRing: { color: '{surface.0}', shadow: 'none' },
    },
  }
}

// The colors come from assets/main.css: none is written here
export default definePreset(Aura, {
  semantic: {
    colorScheme: {
      light: {
        // Buttons and badges
        primary: {
          color: 'var(--color-button)',
          contrastColor: 'var(--color-button-text)',
          hoverColor: 'var(--color-button-hover)',
          activeColor: 'var(--color-button-hover)',
        },
        text: { color: 'var(--color-text)' },
      },
    },
  },
  components: {
    button: {
      colorScheme: {
        // Otherwise the same pale color as the button
        light: { root: { primary: { focusRing: { color: 'var(--color-accent)' } } } },
      },
    },
    drawer: {
      root: { background: 'var(--color-surface)' },
    },
    tag: {
      colorScheme: {
        light: { warn: { background: 'var(--color-tag)', color: 'var(--color-tag-text)' } },
      },
    },
    toast: {
      // Larger to fill the height of the toast (Aura default: 1.125rem)
      icon: { size: '1.75rem' },
      colorScheme: {
        light: {
          success: solidToast('var(--color-success)'),
          warn: solidToast('var(--color-warning)'),
          error: solidToast('var(--color-error)'),
        },
      },
    },
  },
})
