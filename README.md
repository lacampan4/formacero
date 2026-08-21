# FORMACERO - Despliegue

## 1. Backend en Render
Sube la carpeta `backend` a un repositorio GitHub y crea un Web Service en Render.
Variables de entorno:
- ADMIN_USER: usuario de acceso
- ADMIN_PASSWORD: contraseña de acceso
- JWT_SECRET: texto secreto largo
- FRONTEND_URL: URL final de Vercel, por ejemplo https://mi-proyecto.vercel.app

## 2. Frontend en Vercel
Sube la carpeta `frontend` a Vercel.

Después de que Render te entregue una URL como:
https://formacero-backend.onrender.com

abre `frontend/login.html` y cambia:
const API_BASE = "https://TU-BACKEND.onrender.com";
por la URL real de Render.

Luego vuelve a desplegar Vercel.
