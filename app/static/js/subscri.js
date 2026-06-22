document.addEventListener("DOMContentLoaded", function () {
    const newsletterForm = document.getElementById("newsletter-form");
    const notificacionContainer = document.getElementById("notificacion-container");

    if (newsletterForm) {
        newsletterForm.addEventListener("submit", function (e) {
            e.preventDefault();
            const emailInput = document.getElementById("newsletter-email");
            const email = emailInput.value.trim();

            if (validateEmail(email)) {
                enviarSuscripcion(email, newsletterForm);
            } else {
                mostrarNotificacion("Por favor, ingresa un correo electrónico válido.", "error");
            }
        });
    }

    /**
     * Envía la solicitud de suscripción al servidor.
     * @param {string} email - El correo electrónico a suscribir.
     * @param {HTMLFormElement} form - El formulario de suscripción.
     */
    async function enviarSuscripcion(email, form) {
        try {
            const response = await fetch("/newsletter/suscribirse", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ email: email }),
            });

            if (response.status === 409) {
                throw new Error("Este correo ya está registrado.");
            }

            if (!response.ok) {
                throw new Error("Hubo un error al procesar la solicitud.");
            }

            const data = await response.json();

            if (data.success) {
                mostrarNotificacion(data.message || "¡Gracias por suscribirte a nuestro boletín!", "success");
                form.reset();
            } else {
                mostrarNotificacion(data.message || "Hubo un error inesperado. Por favor, inténtalo de nuevo.", "error");
            }
        } catch (error) {
            mostrarNotificacion(error.message, "error");
            console.error("Error al suscribirse:", error);
        }
    }

    /**
     * Valida si una cadena es un correo electrónico válido.
     * @param {string} email - Correo electrónico a validar.
     * @returns {boolean} - Verdadero si es válido, falso en caso contrario.
     */
    function validateEmail(email) {
        const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return re.test(String(email).toLowerCase());
    }

    /**
     * Muestra una notificación en la pantalla.
     * @param {string} mensaje - Mensaje de la notificación.
     * @param {string} [tipo="success"] - Tipo de notificación (success o error).
     */
    function mostrarNotificacion(mensaje, tipo = "success") {
        if (!notificacionContainer) {
            console.error("Contenedor de notificaciones no encontrado.");
            return;
        }

        const notificacion = document.createElement("div");
        notificacion.classList.add("notificacion", tipo);
        notificacion.textContent = mensaje;

        notificacionContainer.appendChild(notificacion);

        // Eliminar la notificación después de 3 segundos
        setTimeout(() => {
            notificacion.classList.add("hide");
            notificacion.addEventListener("animationend", () => {
                notificacion.remove();
            });
        }, 3000);
    }
});