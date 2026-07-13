<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const correo = ref('')
const contraseña = ref('')
const mostrarContraseña = ref(false)
const formularioValido = ref(false)
const cargando = ref(false)
const mensajeError = ref('')

const reglasCorreo = [
  (valor) => Boolean(valor) || 'El correo es obligatorio',
  (valor) =>
    /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(valor) ||
    'Ingresa un correo válido',
]

const reglasContraseña = [
  (valor) => Boolean(valor) || 'La contraseña es obligatoria',
]

async function enviarFormulario() {
  if (!formularioValido.value) {
    return
  }

  cargando.value = true
  mensajeError.value = ''

  try {
    await authStore.iniciarSesion(
      correo.value,
      contraseña.value,
    )

    await router.push('/')
  } catch (error) {
    mensajeError.value = error.message
  } finally {
    cargando.value = false
  }
}
</script>

<template>
  <v-container
    fluid
    class="d-flex align-center justify-center fill-height bg-background"
  >
    <v-card width="420" elevation="6" rounded="lg">
      <v-card-item class="text-center pt-8">
        <v-icon
          icon="mdi-cake-variant-outline"
          color="primary"
          size="52"
          class="mb-3"
        />

        <v-card-title class="text-h5">
          Nanuc Patagonia
        </v-card-title>

        <v-card-subtitle>
          Sistema de gestión de encargos
        </v-card-subtitle>
      </v-card-item>

      <v-card-text class="pa-8">
        <v-alert
          v-if="mensajeError"
          type="error"
          variant="tonal"
          class="mb-5"
          closable
          @click:close="mensajeError = ''"
        >
          {{ mensajeError }}
        </v-alert>

        <v-form
          v-model="formularioValido"
          @submit.prevent="enviarFormulario"
        >
          <v-text-field
            v-model.trim="correo"
            label="Correo"
            type="email"
            variant="outlined"
            prepend-inner-icon="mdi-email-outline"
            :rules="reglasCorreo"
            class="mb-2"
          />

          <v-text-field
            v-model="contraseña"
            label="Contraseña"
            :type="mostrarContraseña ? 'text' : 'password'"
            variant="outlined"
            prepend-inner-icon="mdi-lock-outline"
            :append-inner-icon="
              mostrarContraseña
                ? 'mdi-eye-off-outline'
                : 'mdi-eye-outline'
            "
            :rules="reglasContraseña"
            @click:append-inner="
              mostrarContraseña = !mostrarContraseña
            "
          />

          <v-btn
            type="submit"
            color="primary"
            size="large"
            block
            class="mt-4"
            :loading="cargando"
            :disabled="!formularioValido"
          >
            Iniciar sesión
          </v-btn>
        </v-form>
      </v-card-text>
    </v-card>
  </v-container>
</template>