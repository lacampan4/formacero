# FORMACERO | Despliegue Vercel + Render

Este proyecto está separado en dos servicios:

- `frontend/`: sitio estático para Vercel.
- `backend/`: API Node/Express para Render.

## 1. Render

1. Sube el repositorio a GitHub.
2. En Render crea un **Web Service** apuntando al repositorio.
3. En **Root Directory** coloca `backend`.
4. Build Command: `npm install`.
5. Start Command: `npm start`.
6. Configura estas variables de entorno:
   - `ADMIN_USER`
   - `ADMIN_PASSWORD`
   - `JWT_SECRET`
   - `FRONTEND_URL` = la URL final de Vercel, por ejemplo `https://tu-proyecto.vercel.app`

Render también puede leer `render.yaml` si usas Blueprint.

Comprueba el backend abriendo:
`https://TU-BACKEND.onrender.com/api/health`

Debe responder con JSON indicando `status: online`.

## 2. Vercel

1. Importa el mismo repositorio en Vercel.
2. En **Root Directory** selecciona `frontend`.
3. No necesitas un build command para estos archivos HTML/CSS/JS.
4. Despliega.

## 3. Conectar frontend y backend

Después de conocer la URL real de Render, abre `frontend/config.js` y coloca esa URL en `window.FORMACERO_API_BASE`.

Ejemplo:

```js
window.FORMACERO_API_BASE = "https://formacero-backend.onrender.com";
```

Si Render te asigna otra URL, usa la URL que aparece en el panel de Render.

## 4. Orden recomendado

1. Desplegar Render.
2. Probar `/api/health`.
3. Poner la URL real de Render en `frontend/config.js`.
4. Desplegar Vercel.
5. Poner la URL de Vercel en `FRONTEND_URL` en Render.
6. Probar el login.

## Importante

El mensaje `Failed to fetch` del login normalmente indica que el navegador no pudo llegar al backend, no que el usuario o la contraseña sean incorrectos. En esta versión la URL queda centralizada en `config.js` y el mensaje de error es más claro.
