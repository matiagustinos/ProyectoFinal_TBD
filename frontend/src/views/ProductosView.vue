<script setup>
import { onMounted, ref } from 'vue'

import { apiFetch } from '../services/api'

const productos = ref([])
const cargando = ref(false)
const guardando = ref(false)
const error = ref('')
const dialogo = ref(false)
const formularioValido = ref(false)

const formulario = ref({
  nombre: '',
  tipo: '',
  descripcion: '',
  precio: null,
})

const encabezados = [
  { title: 'Nombre', key: 'nombre' },
  { title: 'Tipo', key: 'tipo' },
  { title: 'Descripción', key: 'descripcion' },
  { title: 'Precio', key: 'precio' },
]

async function cargarProductos() {
  cargando.value = true
  error.value = ''

  try {
    productos.value = await apiFetch('/productos/')
  } catch (excepcion) {
    error.value = excepcion.message
  } finally {
    cargando.value = false
  }
}

function abrirFormulario() {
  formulario.value = {
    nombre: '',
    tipo: '',
    descripcion: '',
    precio: null,
  }

  dialogo.value = true
}

async function crearProducto() {
  if (!formularioValido.value) {
    return
  }

  guardando.value = true
  error.value = ''

  try {
    await apiFetch('/productos/', {
      method: 'POST',
      body: JSON.stringify({
        nombre: formulario.value.nombre,
        tipo: formulario.value.tipo || null,
        descripcion: formulario.value.descripcion || null,
        precio: Number(formulario.value.precio),
      }),
    })

    dialogo.value = false
    await cargarProductos()
  } catch (excepcion) {
    error.value = excepcion.message
  } finally {
    guardando.value = false
  }
}

function formatearDinero(valor) {
  return new Intl.NumberFormat('es-CL', {
    style: 'currency',
    currency: 'CLP',
    maximumFractionDigits: 0,
  }).format(valor || 0)
}

onMounted(cargarProductos)
</script>

<template>
  <v-container class="py-8">
    <div class="d-flex align-center justify-space-between mb-6">
      <div>
        <h1 class="text-h4">
          Productos
        </h1>

        <p class="text-medium-emphasis">
          Consulta y registra productos.
        </p>
      </div>

      <v-btn
        color="primary"
        prepend-icon="mdi-plus"
        @click="abrirFormulario"
      >
        Nuevo producto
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
        :items="productos"
        :loading="cargando"
        loading-text="Cargando productos..."
        no-data-text="No hay productos registrados"
      >
        <template #item.precio="{ item }">
          {{ formatearDinero(item.precio) }}
        </template>
      </v-data-table>
    </v-card>

    <v-dialog v-model="dialogo" max-width="560">
      <v-card rounded="lg">
        <v-card-title>
          Registrar producto
        </v-card-title>

        <v-card-text>
          <v-form
            v-model="formularioValido"
            @submit.prevent="crearProducto"
          >
            <v-text-field
              v-model.trim="formulario.nombre"
              label="Nombre"
              variant="outlined"
              :rules="[
                (valor) => Boolean(valor) || 'El nombre es obligatorio',
              ]"
            />

            <v-text-field
              v-model.trim="formulario.tipo"
              label="Tipo"
              variant="outlined"
            />

            <v-textarea
              v-model.trim="formulario.descripcion"
              label="Descripción"
              variant="outlined"
              rows="3"
            />

            <v-text-field
              v-model.number="formulario.precio"
              label="Precio"
              type="number"
              min="1"
              variant="outlined"
              prefix="$"
              :rules="[
                (valor) =>
                  Number(valor) > 0 ||
                  'El precio debe ser mayor que cero',
              ]"
            />
          </v-form>
        </v-card-text>

        <v-card-actions>
          <v-spacer />

          <v-btn @click="dialogo = false">
            Cancelar
          </v-btn>

          <v-btn
            color="primary"
            :loading="guardando"
            :disabled="!formularioValido"
            @click="crearProducto"
          >
            Guardar
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>