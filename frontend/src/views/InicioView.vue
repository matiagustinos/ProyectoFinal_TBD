<script setup>
import { useAuthStore } from '../stores/auth'

const authStore = useAuthStore()

const opciones = [
  {
    titulo: 'Encargos',
    descripcion: 'Consultar y registrar encargos.',
    icono: 'mdi-clipboard-list-outline',
    ruta: '/encargos',
  },
  {
    titulo: 'Clientes',
    descripcion: 'Consultar y registrar clientes.',
    icono: 'mdi-account-group-outline',
    ruta: '/clientes',
  },
  {
    titulo: 'Productos',
    descripcion: 'Consultar el catálogo de productos.',
    icono: 'mdi-cake-variant-outline',
    ruta: '/productos',
  },
]
</script>

<template>
  <v-container class="py-8">
    <h1 class="text-h4 mb-2">
      Panel principal
    </h1>

    <p class="text-medium-emphasis mb-8">
      Bienvenido, {{ authStore.usuario?.nombre || 'usuario' }}.
    </p>

    <v-row>
      <v-col
        v-for="opcion in opciones"
        :key="opcion.titulo"
        cols="12"
        sm="6"
        md="4"
      >
        <v-card
          :to="opcion.ruta"
          hover
          rounded="lg"
          elevation="2"
          height="100%"
        >
          <v-card-item>
            <template #prepend>
              <v-avatar color="primary" variant="tonal">
                <v-icon :icon="opcion.icono" />
              </v-avatar>
            </template>

            <v-card-title>
              {{ opcion.titulo }}
            </v-card-title>
          </v-card-item>

          <v-card-text>
            {{ opcion.descripcion }}
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>