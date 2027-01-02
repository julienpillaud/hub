import './assets/main.css'
import Aura from '@openvue/themes/aura'
import OpenVue from 'openvue/config'
import { createApp } from 'vue'

import App from './App.vue'

const app = createApp(App)

app.use(OpenVue, {
  theme: {
    preset: Aura,
    options: {
      darkModeSelector: false,
    },
  },
})

app.mount('#app')
