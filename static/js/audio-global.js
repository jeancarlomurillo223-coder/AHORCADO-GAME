
(() => {
    "use strict";

    if (window.ahorcadoAudioInicializado) return;
    window.ahorcadoAudioInicializado = true;

    const obtener = (id) => document.getElementById(id);

    let musica = null;
    let botonMusica = null;
    let botonSilencio = null;
    let volumen = null;
    let estado = null;
    let pistaActual = "";
    let audioIniciado = false;

    const leer = (clave) => {
        try {
            return localStorage.getItem(clave);
        } catch (error) {
            return null;
        }
    };

    const guardar = (clave, valor) => {
        try {
            localStorage.setItem(clave, valor);
        } catch (error) {
            console.info("No se pudo guardar la preferencia de audio.");
        }
    };

    function actualizarControles() {
        if (!musica) return;

        if (botonMusica) {
            botonMusica.textContent = musica.paused ? "▶" : "Ⅱ";
            botonMusica.setAttribute(
                "aria-label",
                musica.paused ? "Reproducir música" : "Pausar música"
            );
        }

        if (botonSilencio) {
            botonSilencio.textContent = musica.muted ? "×" : "♪";
            botonSilencio.setAttribute(
                "aria-label",
                musica.muted ? "Activar sonido" : "Silenciar música"
            );
        }

        if (volumen) {
            volumen.value = musica.volume;
        }

        if (estado) {
            estado.textContent = musica.muted
                ? "Música silenciada"
                : musica.paused
                    ? "Música pausada"
                    : "Música activada";
        }
    }

    async function reproducirMusica() {
        if (!musica) return;

        try {
            await musica.play();
            audioIniciado = true;
        } catch (error) {
            console.info(
                "El navegador necesita una interacción para reproducir música."
            );
        }

        actualizarControles();
    }

    function cambiarPista() {
        if (!musica) return;

        const nuevaPista = document.body.dataset.musicSrc;

        if (!nuevaPista || nuevaPista === pistaActual) return;

        const estabaReproduciendo = !musica.paused;

        pistaActual = nuevaPista;
        musica.src = nuevaPista;
        musica.load();

        if (estabaReproduciendo) {
            reproducirMusica();
        } else {
            actualizarControles();
        }
    }

    function inicializarMusica() {
        musica = obtener("musica-fondo");
        botonMusica = obtener("btn-musica");
        botonSilencio = obtener("btn-silencio");
        volumen = obtener("volumen-musica");
        estado = obtener("estado-musica");

        if (!musica) return;

        if (!musica.dataset.eventosRegistrados) {
            musica.dataset.eventosRegistrados = "true";

            musica.addEventListener("play", actualizarControles);
            musica.addEventListener("pause", actualizarControles);
            musica.addEventListener("volumechange", actualizarControles);
        }

        const volumenGuardado = leer("ahorcado_volumen");
        const silencioGuardado = leer("ahorcado_silencio");

        if (volumenGuardado !== null) {
            const valor = Number(volumenGuardado);

            musica.volume = Number.isFinite(valor)
                ? Math.min(1, Math.max(0, valor))
                : 0.35;
        } else {
            musica.volume = 0.35;
        }

        musica.muted = silencioGuardado === "true";

        if (botonMusica && !botonMusica.dataset.eventoRegistrado) {
            botonMusica.dataset.eventoRegistrado = "true";

            botonMusica.addEventListener("click", () => {
                if (musica.paused) {
                    reproducirMusica();
                } else {
                    musica.pause();
                    actualizarControles();
                }
            });
        }

        if (botonSilencio && !botonSilencio.dataset.eventoRegistrado) {
            botonSilencio.dataset.eventoRegistrado = "true";

            botonSilencio.addEventListener("click", () => {
                musica.muted = !musica.muted;

                guardar("ahorcado_silencio", musica.muted);
                actualizarControles();
            });
        }

        if (volumen && !volumen.dataset.eventoRegistrado) {
            volumen.dataset.eventoRegistrado = "true";

            volumen.addEventListener("input", () => {
                musica.volume = Number(volumen.value);

                guardar("ahorcado_volumen", musica.volume);

                if (musica.volume > 0 && musica.muted) {
                    musica.muted = false;
                    guardar("ahorcado_silencio", false);
                }

                actualizarControles();
            });
        }

        actualizarControles();
        cambiarPista();

        // Solo intenta iniciar automáticamente en la primera carga.
        // No reinicia la música en cada navegación.
        if (!audioIniciado && musica.paused) {
            reproducirMusica();
        }
    }

    function inicializarSonidos() {
        if (document.documentElement.dataset.sonidosGlobales) return;

        document.documentElement.dataset.sonidosGlobales = "true";

        document.addEventListener("click", (evento) => {
            const objetivo = evento.target;

            if (!(objetivo instanceof Element)) return;

            const elemento = objetivo.closest("button, a");

            if (!elemento) return;

            // Los controles de audio no producen sonido de botón.
            if (elemento.closest("#reproductor-global")) return;

            const sonido = obtener("sonido-boton");

            if (!sonido) return;

            sonido.currentTime = 0;
            sonido.play().catch(() => {});
        });
    }

    function habilitarReproduccion() {
        const iniciar = () => {
            if (musica && musica.paused) {
                reproducirMusica();
            }

            document.removeEventListener("pointerdown", iniciar);
            document.removeEventListener("keydown", iniciar);
        };

        document.addEventListener("pointerdown", iniciar);
        document.addEventListener("keydown", iniciar);
    }

    function iniciarSistema() {
        inicializarMusica();
        inicializarSonidos();
    }

    document.addEventListener("DOMContentLoaded", iniciarSistema);
    document.addEventListener("turbo:load", iniciarSistema);

    iniciarSistema();
    habilitarReproduccion();
})();
