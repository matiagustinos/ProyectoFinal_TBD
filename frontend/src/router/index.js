import { createRouter, createWebHistory } from 'vue-router'

import ClientesView from '../views/ClientesView.vue'
import DetalleEncargoView from '../views/DetalleEncargoView.vue'
import EncargosView from '../views/EncargosView.vue'
import InicioView from '../views/InicioView.vue'
import LoginView from '../views/LoginView.vue'
import NuevoEncargoView from '../views/NuevoEncargoView.vue'
import ProductosView from '../views/ProductosView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),

  routes: [
    {
      path: '/login',
      name: 'login',
      component: LoginView,
      meta: {
        publica: true,
      },
    },
    {
      path: '/',
      name: 'inicio',
      component: InicioView,
    },
    {
      path: '/encargos',
      name: 'encargos',
      component: EncargosView,
    },
    {
      path: '/encargos/nuevo',
      name: 'nuevo-encargo',
      component: NuevoEncargoView,
    },
    {
      path: '/encargos/:id',
      name: 'detalle-encargo',
      component: DetalleEncargoView,
    },
    {
      path: '/clientes',
      name: 'clientes',
      component: ClientesView,
    },
    {
      path: '/productos',
      name: 'productos',
      component: ProductosView,
    },
    {
      path: '/:pathMatch(.*)*',
      redirect: '/',
    },
  ],
})

router.beforeEach((to) => {
  const token = localStorage.getItem('token')

  if (!to.meta.publica && !token) {
    return {
      name: 'login',
    }
  }

  if (to.name === 'login' && token) {
    return {
      name: 'inicio',
    }
  }

  return true
})

export default router