import { definePreset } from '@openvue/themes'
import Aura from '@openvue/themes/aura'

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
  },
})
