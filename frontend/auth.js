// Protección común para todas las páginas que requieren una sesión iniciada.
// También se ejecuta al restaurar una página desde el historial del navegador.
(function () {
    const LOGIN_URL = new URL("login.html", window.location.href).href;

    function tieneSesionActiva() {
        return Boolean(sessionStorage.getItem("formacero_token"));
    }

    function enviarALoginSiNoHaySesion() {
        if (tieneSesionActiva()) {
            return false;
        }

        // replace impide que la página protegida quede como destino al volver.
        window.location.replace(LOGIN_URL);
        return true;
    }

    function cerrarSesion() {
        sessionStorage.removeItem("formacero_usuario");
        sessionStorage.removeItem("formacero_token");
        window.location.replace(LOGIN_URL);
    }

    window.FORMACERO_AUTH = Object.freeze({
        cerrarSesion,
        verificarSesion: enviarALoginSiNoHaySesion,
    });
    window.cerrarSesion = cerrarSesion;

    if (!enviarALoginSiNoHaySesion()) {
        // pageshow cubre la restauración desde la caché al usar Atrás/Adelante.
        window.addEventListener("pageshow", enviarALoginSiNoHaySesion);
        window.addEventListener("popstate", enviarALoginSiNoHaySesion);
    }
})();
