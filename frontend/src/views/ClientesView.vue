<script setup>
import { onMounted, ref } from 'vue'

import { apiFetch } from '../services/api'

const clientes = ref([])
const cargando = ref(false)
const guardando = ref(false)
const error = ref('')
const dialogo = ref(false)
const formularioValido = ref(false)

const formulario = ref({
  nombre: '',
  telefono: '',
  correo: '',
})

const encabezados = [
  { title: 'Nombre', key: 'nombre' },
  { title: 'Teléfono', key: 'telefono' },
  { title: 'Correo', key: 'correo' },
]

const reglasNombre = [
  (valor) => Boolean(valor) || 'El nombre es obligatorio',
]

async function cargarClientes() {
  cargando.value = true
  error.value = ''

  try {
    clientes.value = await apiFetch('/clientes/')
  } catch (excepcion) {
    error.value = excepcion.message
  } finally {
    cargando.value = false
  }
}

function abrirFormulario() {
  formulario.value = {
    nombre: '',
    telefono: '',
    correo: '',
  }

  dialogo.value = true
}

async function crearCliente() {
  if (!formularioValido.value) {
    return
  }

  guardando.value = true
  error.value = ''

  try {
    await apiFetch('/clientes/', {
      method: 'POST',
      body: JSON.stringify({
        nombre: formulario.value.nombre,
        telefono: formulario.value.telefono || null,
        correo: formulario.value.correo || null,
      }),
    })

    dialogo.value = false
    await cargarClientes()
  } catch (excepcion) {
    error.value = excepcion.message
  } finally {
    guardando.value = false
  }
}

onMounted(cargarClientes)
</script>

<template>
  <v-container class="py-8">
    <div class="d-flex align-center justify-space-between mb-6">
      <div>
        <h1 class="text-h4">
          Clientes
        </h1>

        <p class="text-medium-emphasis">
          Consulta y registra clientes.
        </p>
      </div>

      <v-btn
        color="primary"
        prepend-icon="mdi-account-plus"
        @click="abrirFormulario"
      >
        Nuevo cliente
      </v-btn>
    </div>

    <v-alert
      v-if="error"
      type="error"
      variant="tonal"
      class="mb-5"
    >
      {{ error }}
    </v-alert>

    <v-card rounded="lg" elevation="2">
      <v-data-table
        :headers="encabezados"
        :items="clientes"
        :loading="cargando"
        loading-text="Cargando clientes..."
        no-data-text="No hay clientes registrados"
      />
    </v-card>

    <v-dialog v-model="dialogo" max-width="520">
      <v-card rounded="lg">
        <v-card-title>
          Registrar cliente
        </v-card-title>

        <v-card-text>
          <v-form
            v-model="formularioValido"
            @submit.prevent="crearCliente"
          >
            <v-text-field
              v-model.trim="formulario.nombre"
              label="Nombre"
              variant="outlined"
              :rules="reglasNombre"
            />

            <v-text-field
              v-model.trim="formulario.telefono"
              label="Teléfono"
              variant="outlined"
            />

            <v-text-field
              v-model.trim="formulario.correo"
              label="Correo"
              type="email"
              variant="outlined"
            />
          </v-form>
        </v-card-text>

        <v-card-actions>
          <v-spacer />

          <v-btn
            variant="text"
            @click="dialogo = false"
          >
            Cancelar
          </v-btn>

          <v-btn
            color="primary"
            :loading="guardando"
            :disabled="!formularioValido"
            @click="crearCliente"
          >
            Guardar
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>