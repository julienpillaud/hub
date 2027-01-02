import { definePreset } from '@openvue/themes'
import Aura from '@openvue/themes/aura'

// The colors come from assets/main.css: none is written here
export default definePreset(Aura, {
  semantic: {
    colorScheme: {
      light: {
        primary: {
          color: 'var(--color-accent)',
        },
        text: {
          color: 'var(--color-text)',
          mutedColor: 'var(--color-muted)',
        },
        content: {
          background: 'var(--color-surface)',
          borderColor: 'var(--color-border)',
        },
      },
    },
  },
  components: {
    button: {
      colorScheme: {
        light: {
          root: {
            primary: {
              background: 'var(--color-button)',
              hoverBackground: 'var(--color-button-hover)',
              activeBackground: 'var(--color-button-hover)',
              borderColor: 'transparent',
              hoverBorderColor: 'transparent',
              activeBorderColor: 'transparent',
              color: 'var(--color-button-text)',
              hoverColor: 'var(--color-button-text)',
              activeColor: 'var(--color-button-text)',
            },
          },
        },
      },
    },
  },
})
