# FORM ACERO — PAQUETE LISTO PARA VERCEL + RENDER

## Arquitectura

- `frontend/` → Vercel
- `backend/` → Render
- Sin SAP
- Login protegido con JWT
- Datos de producción servidos por el backend

## 1. Subir BACKEND a Render

Crea un Web Service desde el repositorio.

Configuración:

- Root Directory: `backend`
- Runtime: Python
- Build Command: `pip install -r requirements.txt`
- Start Command: `uvicorn app:app --host 0.0.0.0 --port $PORT`

Variables de entorno:

- `JWT_SECRET`: una clave privada larga. Ejemplo: genera una contraseña aleatoria de 32+ caracteres.
- `ALLOWED_ORIGINS`: inicialmente puedes poner `*` para la primera prueba. Después de tener la URL de Vercel, cámbiala por la URL exacta de Vercel.
- `TOKEN_MINUTES`: `480`

Cuando Render termine, prueba:

`https://TU-URL-REAL-DE-RENDER/health`

Debe responder con JSON y `ok: true`.

## 2. Subir FRONTEND a Vercel

Crea un proyecto desde el mismo repositorio y selecciona:

- Root Directory: `frontend`
- Framework Preset: Other
- Build Command: vacío
- Output Directory: `.`

El frontend es HTML/CSS/JavaScript estático, por lo que no necesita un proceso de build.

## 3. Conectar Vercel con Render

Abre:

`frontend/config.js`

Busca:

`const RENDER_API_URL = "https://TU-BACKEND.onrender.com";`

Cámbialo por la URL real que te entregue Render.

Ejemplo:

`const RENDER_API_URL = "https://formacero-backend.onrender.com";`

No necesitas modificar los otros HTML.

## 4. Credenciales iniciales

Usuario:

`admin`

Contraseña:

`Formacero2026!`

Cámbiala antes de poner el sistema en producción.

## 5. Flujo final

Vercel
→ login
→ Render `/api/login`
→ JWT
→ menú
→ panorama
→ Render `/api/production`

Cerrar sesión:

menú
→ Render `/api/logout`
→ elimina token
→ login

## 6. Importante

Este paquete NO tiene conexión a SAP.

Los datos de producción que devuelve el backend son los incluidos en el proyecto para que el sistema pueda funcionar y verificarse.
