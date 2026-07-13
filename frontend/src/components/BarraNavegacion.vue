<script setup>
import { useRouter } from 'vue-router'

import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

async function salir() {
  authStore.cerrarSesion()
  await router.push('/login')
}
</script>

<template>
  <v-app-bar color="primary">
    <v-app-bar-title>
      <v-icon icon="mdi-cake-variant-outline" class="mr-2" />
      Nanuc Patagonia
    </v-app-bar-title>

    <v-btn to="/" variant="text">
      Inicio
    </v-btn>

    <v-btn to="/encargos" variant="text">
      Encargos
    </v-btn>

    <v-btn to="/clientes" variant="text">
      Clientes
    </v-btn>

    <v-btn to="/productos" variant="text">
      Productos
    </v-btn>

    <v-spacer />

    <span class="mr-4 d-none d-md-inline">
      {{ authStore.usuario?.nombre }}
    </span>

    <v-btn
      prepend-icon="mdi-logout"
      variant="text"
      @click="salir"
    >
      Salir
    </v-btn>
  </v-app-bar>
</template>