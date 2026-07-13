const API_URL = import.meta.env.VITE_API_URL

export async function apiFetch(ruta, opciones = {}) {
  const token = localStorage.getItem('token')

  const headers = {
    ...opciones.headers,
  }

  if (opciones.body && !(opciones.body instanceof FormData)) {
    headers['Content-Type'] = 'application/json'
  }

  if (token) {
    headers.Authorization = `Bearer ${token}`
  }

  let respuesta

  try {
    respuesta = await fetch(`${API_URL}${ruta}`, {
      ...opciones,
      headers,
    })
  } catch {
    throw new Error(
      'No se pudo conectar con el servidor. Revisa que FastAPI esté ejecutándose.',
    )
  }

  if (respuesta.status === 401) {
    localStorage.removeItem('token')
    localStorage.removeItem('usuario')

    if (window.location.pathname !== '/login') {
      window.location.href = '/login'
    }

    throw new Error('La sesión no es válida o ha expirado')
  }

  if (!respuesta.ok) {
    let mensaje = 'Ocurrió un error al procesar la solicitud'

    try {
      const datosError = await respuesta.json()

      if (typeof datosError.detail === 'string') {
        mensaje = datosError.detail
      } else if (Array.isArray(datosError.detail)) {
        mensaje = datosError.detail
          .map((error) => error.msg)
          .join(', ')
      }
    } catch {
      // El servidor no devolvió un JSON.
    }

    throw new Error(mensaje)
  }

  if (respuesta.status === 204) {
    return null
  }

  return respuesta.json()
}