// Configuración central
// PRUEBA LOCAL: backend en 8010.
// PRODUCCIÓN: cambia RENDER_API_URL por la URL real de Render.

const RENDER_API_URL = "https://TU-BACKEND.onrender.com";

const isLocal =
    location.protocol === "file:" ||
    location.hostname === "localhost" ||
    location.hostname === "127.0.0.1";

window.FORMACERO_API_BASE = isLocal
    ? "http://127.0.0.1:8010"
    : RENDER_API_URL;
