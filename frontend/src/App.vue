<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

import BarraNavegacion from './components/BarraNavegacion.vue'

const route = useRoute()

const mostrarBarra = computed(() => {
  return route.name !== 'login'
})
</script>

<template>
  <v-app>
    <BarraNavegacion v-if="mostrarBarra" />

    <v-main>
      <RouterView />
    </v-main>
  </v-app>
</template>