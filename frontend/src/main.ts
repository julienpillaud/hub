import './assets/main.css'
import '@openvue/openicons/openicons.css'
import OpenVue from 'openvue/config'
import ToastService from 'openvue/toastservice'
import { createApp } from 'vue'

import App from './App.vue'
import router from './router'
import theme from './theme'

const app = createApp(App)

app.use(router)
app.use(ToastService)
app.use(OpenVue, {
  theme: {
    preset: theme,
    options: {
      darkModeSelector: false,
    },
  },
})

app.mount('#app')
