<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import { apiFetch } from '../services/api'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const clientes = ref([])
const productos = ref([])
const sucursales = ref([])
const cargando = ref(false)
const error = ref('')
const formularioValido = ref(false)

const formulario = ref({
  cliente_id: null,
  sucursal_id: authStore.usuario?.sucursal_id || null,
  fecha_retiro: '',
  hora_retiro: '',
  modalidad: 'retiro en tienda',
  observaciones: '',
  productos: [],
})

const opcionesClientes = computed(() =>
  clientes.value.map((cliente) => ({
    titulo: cliente.nombre,
    valor: cliente.id,
  })),
)

const opcionesSucursales = computed(() =>
  sucursales.value.map((sucursal) => ({
    titulo: sucursal.nombre,
    valor: sucursal.id,
  })),
)

const opcionesProductos = computed(() =>
  productos.value.map((producto) => ({
    titulo: `${producto.nombre} - ${formatearDinero(producto.precio)}`,
    valor: producto.id,
    precio: producto.precio,
  })),
)

const total = computed(() =>
  formulario.value.productos.reduce((acumulado, detalle) => {
    const producto = productos.value.find(
      (item) => item.id === detalle.producto_id,
    )

    return acumulado +
      Number(producto?.precio || 0) *
      Number(detalle.cantidad || 0)
  }, 0),
)

function agregarProducto() {
  formulario.value.productos.push({
    producto_id: null,
    cantidad: 1,
  })
}

function quitarProducto(indice) {
  formulario.value.productos.splice(indice, 1)
}

function formatearDinero(valor) {
  return new Intl.NumberFormat('es-CL', {
    style: 'currency',
    currency: 'CLP',
    maximumFractionDigits: 0,
  }).format(valor || 0)
}

async function cargarDatos() {
  cargando.value = true
  error.value = ''

  try {
    const [
      respuestaClientes,
      respuestaProductos,
      respuestaSucursales,
    ] = await Promise.all([
      apiFetch('/clientes/'),
      apiFetch('/productos/'),
      apiFetch('/sucursales/'),
    ])

    clientes.value = respuestaClientes
    productos.value = respuestaProductos
    sucursales.value = respuestaSucursales

    if (formulario.value.productos.length === 0) {
      agregarProducto()
    }
  } catch (excepcion) {
    error.value = excepcion.message
  } finally {
    cargando.value = false
  }
}

async function crearEncargo() {
  if (
    !formularioValido.value ||
    formulario.value.productos.length === 0
  ) {
    return
  }

  cargando.value = true
  error.value = ''

  try {
    const cuerpo = {
      cliente_id: formulario.value.cliente_id,

      // Mantén esta línea solo si EncargoCreate todavía solicita usuario_id.
      usuario_id: authStore.usuario.id,

      sucursal_id: formulario.value.sucursal_id,
      fecha_retiro: formulario.value.fecha_retiro,
      hora_retiro: formulario.value.hora_retiro,
      modalidad: formulario.value.modalidad,
      observaciones: formulario.value.observaciones || null,
      productos: formulario.value.productos.map((detalle) => ({
        producto_id: detalle.producto_id,
        cantidad: Number(detalle.cantidad),
      })),
    }

    const encargo = await apiFetch('/encargos/', {
      method: 'POST',
      body: JSON.stringify(cuerpo),
    })

    await router.push(`/encargos/${encargo.id}`)
  } catch (excepcion) {
    error.value = excepcion.message
  } finally {
    cargando.value = false
  }
}

onMounted(cargarDatos)
</script>

<template>
  <v-container class="py-8">
    <div class="mb-6">
      <v-btn
        to="/encargos"
        variant="text"
        prepend-icon="mdi-arrow-left"
        class="mb-3"
      >
        Volver
      </v-btn>

      <h1 class="text-h4">
        Nuevo encargo
      </h1>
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
      <v-card-text class="pa-6">
        <v-form
          v-model="formularioValido"
          @submit.prevent="crearEncargo"
        >
          <v-row>
            <v-col cols="12" md="6">
              <v-select
                v-model="formulario.cliente_id"
                label="Cliente"
                :items="opcionesClientes"
                item-title="titulo"
                item-value="valor"
                variant="outlined"
                :rules="[
                  (valor) => Boolean(valor) || 'Selecciona un cliente',
                ]"
              />
            </v-col>

            <v-col cols="12" md="6">
              <v-select
                v-model="formulario.sucursal_id"
                label="Sucursal"
                :items="opcionesSucursales"
                item-title="titulo"
                item-value="valor"
                variant="outlined"
                :rules="[
                  (valor) => Boolean(valor) || 'Selecciona una sucursal',
                ]"
              />
            </v-col>

            <v-col cols="12" md="4">
              <v-text-field
                v-model="formulario.fecha_retiro"
                label="Fecha de retiro"
                type="date"
                variant="outlined"
                :rules="[
                  (valor) => Boolean(valor) || 'Ingresa una fecha',
                ]"
              />
            </v-col>

            <v-col cols="12" md="4">
              <v-text-field
                v-model="formulario.hora_retiro"
                label="Hora de retiro"
                type="time"
                variant="outlined"
                :rules="[
                  (valor) => Boolean(valor) || 'Ingresa una hora',
                ]"
              />
            </v-col>

            <v-col cols="12" md="4">
              <v-select
                v-model="formulario.modalidad"
                label="Modalidad"
                :items="[
                  'retiro en tienda',
                  'despacho',
                ]"
                variant="outlined"
              />
            </v-col>

            <v-col cols="12">
              <v-textarea
                v-model="formulario.observaciones"
                label="Observaciones"
                variant="outlined"
                rows="3"
              />
            </v-col>
          </v-row>

          <div class="d-flex justify-space-between align-center mb-3">
            <h2 class="text-h6">
              Productos
            </h2>

            <v-btn
              color="primary"
              variant="tonal"
              prepend-icon="mdi-plus"
              @click="agregarProducto"
            >
              Agregar producto
            </v-btn>
          </div>

          <v-row
            v-for="(detalle, indice) in formulario.productos"
            :key="indice"
            align="center"
          >
            <v-col cols="12" md="7">
              <v-select
                v-model="detalle.producto_id"
                label="Producto"
                :items="opcionesProductos"
                item-title="titulo"
                item-value="valor"
                variant="outlined"
                :rules="[
                  (valor) => Boolean(valor) || 'Selecciona un producto',
                ]"
              />
            </v-col>

            <v-col cols="9" md="3">
              <v-text-field
                v-model.number="detalle.cantidad"
                label="Cantidad"
                type="number"
                min="1"
                variant="outlined"
                :rules="[
                  (valor) =>
                    Number(valor) > 0 ||
                    'La cantidad debe ser mayor que cero',
                ]"
              />
            </v-col>

            <v-col cols="3" md="2">
              <v-btn
                icon="mdi-delete-outline"
                color="error"
                variant="text"
                :disabled="formulario.productos.length === 1"
                @click="quitarProducto(indice)"
              />
            </v-col>
          </v-row>

          <v-divider class="my-5" />

          <div class="d-flex justify-space-between align-center">
            <strong class="text-h6">
              Total: {{ formatearDinero(total) }}
            </strong>

            <v-btn
              type="submit"
              color="primary"
              size="large"
              :loading="cargando"
              :disabled="!formularioValido"
            >
              Registrar encargo
            </v-btn>
          </div>
        </v-form>
      </v-card-text>
    </v-card>
  </v-container>
</template>