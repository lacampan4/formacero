// Backend de producción en Render.
// Reemplaza solo RENDER_API_URL cuando tengas la URL definitiva de Render.
const RENDER_API_URL = "https://TU-BACKEND.onrender.com";

const isLocal =
    location.protocol === "file:" ||
    location.hostname === "localhost" ||
    location.hostname === "127.0.0.1";

window.FORMACERO_API_BASE = isLocal
    ? "http://127.0.0.1:8010"
    : RENDER_API_URL;
