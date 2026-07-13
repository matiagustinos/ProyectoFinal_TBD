import '@mdi/font/css/materialdesignicons.css'
import 'vuetify/styles'

import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'
import { aliases, mdi } from 'vuetify/iconsets/mdi'

const vuetify = createVuetify({
  components,
  directives,

  icons: {
    defaultSet: 'mdi',
    aliases,
    sets: {
      mdi,
    },
  },

  theme: {
    defaultTheme: 'tema1',

    themes: {
      tema1: {
        dark: false,

        colors: {
          primary: '#5D4037',
          secondary: '#D7CCC8',
          background: '#F7F4F2',
          surface: '#FFFFFF',
          success: '#2E7D32',
          warning: '#ED6C02',
          error: '#C62828',
          info: '#0277BD',
        },
      },
    },
  },
})

export default vuetify