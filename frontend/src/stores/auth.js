import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import { apiFetch } from '../services/api'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token'))
  const usuario = ref(leerUsuarioGuardado())

  const estaAutenticado = computed(() => Boolean(token.value))

  function leerUsuarioGuardado() {
    const contenido = localStorage.getItem('usuario')

    if (!contenido) {
      return null
    }

    try {
      return JSON.parse(contenido)
    } catch {
      localStorage.removeItem('usuario')
      return null
    }
  }

  async function iniciarSesion(correo, contraseña) {
    const respuesta = await apiFetch('/auth/login', {
      method: 'POST',
      body: JSON.stringify({
        correo,
        contraseña,
      }),
    })

    token.value = respuesta.access_token
    usuario.value = respuesta.usuario

    localStorage.setItem('token', respuesta.access_token)
    localStorage.setItem(
      'usuario',
      JSON.stringify(respuesta.usuario),
    )

    return respuesta
  }

  function cerrarSesion() {
    token.value = null
    usuario.value = null

    localStorage.removeItem('token')
    localStorage.removeItem('usuario')
  }

  return { token, usuario, estaAutenticado, iniciarSesion, cerrarSesion }
})