<script setup>
import { computed, onMounted, ref } from 'vue'

import { apiFetch } from '../services/api'

const encargos = ref([])
const cargando = ref(false)
const mensajeError = ref('')
const filtroActivo = ref('hoy')

const filtros = [
  {
    texto: 'Hoy',
    valor: 'hoy',
    ruta: '/encargos/hoy',
    icono: 'mdi-calendar-today',
  },
  {
    texto: 'Mañana',
    valor: 'manana',
    ruta: '/encargos/manana',
    icono: 'mdi-calendar-arrow-right',
  },
  {
    texto: 'Pendientes',
    valor: 'pendientes',
    ruta: '/encargos/pendientes',
    icono: 'mdi-clock-outline',
  },
]

const encabezados = [
  { title: 'Fecha', key: 'fecha_retiro' },
  { title: 'Hora', key: 'hora_retiro' },
  { title: 'Modalidad', key: 'modalidad' },
  { title: 'Encargo', key: 'estado_encargo' },
  { title: 'Pago', key: 'estado_pago' },
  { title: 'Total', key: 'total', sortable: false },
  { title: 'Acciones', key: 'acciones', sortable: false },
]

const encargosConTotal = computed(() =>
  encargos.value.map((encargo) => ({
    ...encargo,

    total: (encargo.detalles || []).reduce(
      (total, detalle) =>
        total + Number(detalle.subtotal || 0),
      0,
    ),
  })),
)

async function cargarEncargos(filtro) {
  filtroActivo.value = filtro.valor
  cargando.value = true
  mensajeError.value = ''

  try {
    encargos.value = await apiFetch(filtro.ruta)
  } catch (error) {
    encargos.value = []
    mensajeError.value = error.message
  } finally {
    cargando.value = false
  }
}

function formatearFecha(fecha) {
  if (!fecha) {
    return '-'
  }

  return new Intl.DateTimeFormat('es-CL', {
    dateStyle: 'medium',
  }).format(new Date(`${fecha}T00:00:00`))
}

function formatearHora(hora) {
  return hora?.slice(0, 5) || '-'
}

function formatearDinero(valor) {
  return new Intl.NumberFormat('es-CL', {
    style: 'currency',
    currency: 'CLP',
    maximumFractionDigits: 0,
  }).format(valor || 0)
}

function colorEstado(estado) {
  const colores = {
    pendiente: 'warning',
    'en producción': 'info',
    listo: 'success',
    entregado: 'grey',
    anulado: 'error',
  }

  return colores[estado] || 'grey'
}

function colorPago(estado) {
  const colores = {
    pendiente: 'warning',
    abonado: 'info',
    pagado: 'success',
  }

  return colores[estado] || 'grey'
}

onMounted(() => {
  cargarEncargos(filtros[0])
})
</script>

<template>
  <v-container class="py-8">
    <div class="mb-6">
      <h1 class="text-h4">
        Encargos
      </h1>

      <p class="text-medium-emphasis">
        Consulta los pedidos según su fecha y estado.
      </p>
    </div>

    <v-btn
      to="/encargos/nuevo"
      color="primary"
      prepend-icon="mdi-plus"
    >
      Nuevo encargo
    </v-btn>

    <v-btn-toggle
      v-model="filtroActivo"
      color="primary"
      mandatory
      divided
      class="mb-6"
    >
      <v-btn
        v-for="filtro in filtros"
        :key="filtro.valor"
        :value="filtro.valor"
        :prepend-icon="filtro.icono"
        @click="cargarEncargos(filtro)"
      >
        {{ filtro.texto }}
      </v-btn>
    </v-btn-toggle>

    <v-alert
      v-if="mensajeError"
      type="error"
      variant="tonal"
      class="mb-5"
    >
      {{ mensajeError }}
    </v-alert>

    <v-card rounded="lg" elevation="2">
      <v-data-table
        :headers="encabezados"
        :items="encargosConTotal"
        :loading="cargando"
        loading-text="Cargando encargos..."
        no-data-text="No hay encargos para mostrar"
      >
        <template #item.fecha_retiro="{ item }">
          {{ formatearFecha(item.fecha_retiro) }}
        </template>

        <template #item.hora_retiro="{ item }">
          {{ formatearHora(item.hora_retiro) }}
        </template>

        <template #item.estado_encargo="{ item }">
          <v-chip
            :color="colorEstado(item.estado_encargo)"
            size="small"
            variant="tonal"
          >
            {{ item.estado_encargo }}
          </v-chip>
        </template>

        <template #item.estado_pago="{ item }">
          <v-chip
            :color="colorPago(item.estado_pago)"
            size="small"
            variant="tonal"
          >
            {{ item.estado_pago }}
          </v-chip>
        </template>

        <template #item.total="{ item }">
          {{ formatearDinero(item.total) }}
        </template>

        <template #item.acciones="{ item }">
          <v-btn
            :to="`/encargos/${item.id}`"
            icon="mdi-eye-outline"
            size="small"
            variant="text"
            color="primary"
          />
        </template>
      </v-data-table>
    </v-card>
  </v-container>
</template>