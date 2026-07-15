<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'

import { apiFetch } from '../services/api'
import { makeVDataTableGroupHeaderRowProps } from 'vuetify/lib/components/VDataTable/VDataTableGroupHeaderRow.mjs'

const route = useRoute()

const encargo = ref(null)
const cargando = ref(false)
const guardandoPago = ref(false)
const error = ref('')
const dialogoPago = ref(false)
const formularioPagoValido = ref(false)
const actualizandoEstado = ref(false)

const pago = ref({
  monto: null,
  metodo_pago: 'efectivo',
  fecha_pago: new Date().toISOString().slice(0, 10),
})

const total = computed(() =>
  (encargo.value?.detalles || []).reduce(
    (acumulado, detalle) =>
      acumulado + Number(detalle.subtotal || 0),
    0,
  ),
)

const totalPagado = computed(() =>
  (encargo.value?.pagos || []).reduce(
    (acumulado, item) =>
      acumulado + Number(item.monto || 0),
    0,
  ),
)

const saldo = computed(() =>
  Math.max(total.value - totalPagado.value, 0),
)

async function cargarEncargo() {
  cargando.value = true
  error.value = ''

  try {
    encargo.value = await apiFetch(
      `/encargos/${route.params.id}`,
    )
  } catch (excepcion) {
    error.value = excepcion.message
  } finally {
    cargando.value = false
  }
}

async function marcarComoEntregado(){
  actualizandoEstado.value = true
  error.value = ''

  try {
    await apiFetch(
      `/encargos/${encargo.value.id}/estado`,
      {
        method: 'PATCH',
        body: JSON.stringify({
          estado: 'entregado',
        }),
      },
    )

    await cargarEncargo()
  } catch (excepcion){
    error.value = excepcion.message
  } finally {
    actualizandoEstado.value = false
  }
}

function abrirPago() {
  pago.value = {
    monto: saldo.value,
    metodo_pago: 'efectivo',
    fecha_pago: new Date().toISOString().slice(0, 10),
  }

  dialogoPago.value = true
}

async function registrarPago() {
  if (!formularioPagoValido.value) {
    return
  }

  guardandoPago.value = true
  error.value = ''

  try {
    await apiFetch('/pagos/', {
      method: 'POST',
      body: JSON.stringify({
        encargo_id: encargo.value.id,
        monto: Number(pago.value.monto),
        metodo_pago: pago.value.metodo_pago,
        fecha_pago: pago.value.fecha_pago,
      }),
    })

    dialogoPago.value = false
    await cargarEncargo()
  } catch (excepcion) {
    error.value = excepcion.message
  } finally {
    guardandoPago.value = false
  }
}

function formatearDinero(valor) {
  return new Intl.NumberFormat('es-CL', {
    style: 'currency',
    currency: 'CLP',
    maximumFractionDigits: 0,
  }).format(valor || 0)
}

function formatearFecha(fecha) {
  if (!fecha) {
    return '-'
  }

  return new Intl.DateTimeFormat('es-CL', {
    dateStyle: 'medium',
  }).format(new Date(`${fecha}T00:00:00`))
}

onMounted(cargarEncargo)
</script>

<template>
  <v-container class="py-8">
    <v-btn
      to="/encargos"
      variant="text"
      prepend-icon="mdi-arrow-left"
      class="mb-4"
    >
      Volver a encargos
    </v-btn>

    <v-alert
      v-if="error"
      type="error"
      variant="tonal"
      class="mb-5"
    >
      {{ error }}
    </v-alert>

    <v-skeleton-loader
      v-if="cargando"
      type="article, table"
    />

    <template v-else-if="encargo">
      <div class="d-flex justify-space-between align-center mb-6">
        <div>
          <h1 class="text-h4">
            Detalle del encargo
          </h1>

          <p class="text-medium-emphasis">
            Retiro: {{ formatearFecha(encargo.fecha_retiro) }}
            a las {{ encargo.hora_retiro?.slice(0, 5) }}
          </p>
        </div>

        <v-btn
          v-if="saldo > 0"
          color="primary"
          prepend-icon="mdi-cash-plus"
          @click="abrirPago"
        >
          Registrar pago
        </v-btn>

        <v-btn
          v-if = "encargo.estado_encargo !== 'entregado'"
          color = "success"
          prepend-icon="mdi-check-circle-outline"
          :loading="actualizandoEstado"
          :disabled="encargo.estado_pago !== 'pagado'"
          @click = "marcarComoEntregado"
        >
          Marcar como entregado
        </v-btn>

        <v-alert
          v-if="
            encargo.estado_encargo !== 'entregado' &&
            encargo.estado_pago !== 'pagado'
            "
          type="warning"
          variant="tonal"
          class="mb-5"
        >
          El encargo debe estar completamente pagado antes de marcarlo como entregado.
        </v-alert>
      </div>

      <v-row>
        <v-col cols="12" md="4">
          <v-card rounded="lg" elevation="2">
            <v-card-title>
              Información
            </v-card-title>

            <v-card-text>
              <p><strong>Modalidad:</strong> {{ encargo.modalidad }}</p>
              <p><strong>Estado:</strong> {{ encargo.estado_encargo }}</p>
              <p><strong>Pago:</strong> {{ encargo.estado_pago }}</p>
              <p>
                <strong>Observaciones:</strong>
                {{ encargo.observaciones || 'Sin observaciones' }}
              </p>
            </v-card-text>
          </v-card>
        </v-col>

        <v-col cols="12" md="8">
          <v-card rounded="lg" elevation="2">
            <v-card-title>
              Resumen de pago
            </v-card-title>

            <v-card-text>
              <v-row>
                <v-col cols="4">
                  <div class="text-caption">Total</div>
                  <strong>{{ formatearDinero(total) }}</strong>
                </v-col>

                <v-col cols="4">
                  <div class="text-caption">Pagado</div>
                  <strong>{{ formatearDinero(totalPagado) }}</strong>
                </v-col>

                <v-col cols="4">
                  <div class="text-caption">Saldo</div>
                  <strong>{{ formatearDinero(saldo) }}</strong>
                </v-col>
              </v-row>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>

      <v-card rounded="lg" elevation="2" class="mt-6">
        <v-card-title>
          Productos
        </v-card-title>

        <v-table>
          <thead>
            <tr>
              <th>Producto</th>
              <th>Cantidad</th>
              <th>Precio unitario</th>
              <th>Subtotal</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="detalle in encargo.detalles"
              :key="detalle.id"
            >
              <td>{{ detalle.producto_id }}</td>
              <td>{{ detalle.cantidad }}</td>
              <td>{{ formatearDinero(detalle.precio_unitario) }}</td>
              <td>{{ formatearDinero(detalle.subtotal) }}</td>
            </tr>
          </tbody>
        </v-table>
      </v-card>

      <v-card rounded="lg" elevation="2" class="mt-6">
        <v-card-title>
          Pagos
        </v-card-title>

        <v-table>
          <thead>
            <tr>
              <th>Fecha</th>
              <th>Método</th>
              <th>Monto</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="item in encargo.pagos"
              :key="item.id"
            >
              <td>{{ formatearFecha(item.fecha_pago) }}</td>
              <td>{{ item.metodo_pago }}</td>
              <td>{{ formatearDinero(item.monto) }}</td>
            </tr>

            <tr v-if="encargo.pagos.length === 0">
              <td colspan="3">
                No hay pagos registrados.
              </td>
            </tr>
          </tbody>
        </v-table>
      </v-card>
    </template>

    <v-dialog v-model="dialogoPago" max-width="500">
      <v-card rounded="lg">
        <v-card-title>
          Registrar pago
        </v-card-title>

        <v-card-text>
          <v-form v-model="formularioPagoValido">
            <v-text-field
              v-model.number="pago.monto"
              label="Monto"
              type="number"
              min="1"
              :max="saldo"
              prefix="$"
              variant="outlined"
              :rules="[
                (valor) =>
                  Number(valor) > 0 ||
                  'El monto debe ser mayor que cero',
                (valor) =>
                  Number(valor) <= saldo ||
                  'El monto supera el saldo pendiente',
              ]"
            />

            <v-select
              v-model="pago.metodo_pago"
              label="Método de pago"
              :items="[
                'efectivo',
                'débito',
                'crédito',
                'transferencia',
              ]"
              variant="outlined"
            />

            <v-text-field
              v-model="pago.fecha_pago"
              label="Fecha del pago"
              type="date"
              variant="outlined"
            />
          </v-form>
        </v-card-text>

        <v-card-actions>
          <v-spacer />

          <v-btn @click="dialogoPago = false">
            Cancelar
          </v-btn>

          <v-btn
            color="primary"
            :loading="guardandoPago"
            :disabled="!formularioPagoValido"
            @click="registrarPago"
          >
            Registrar
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>