// notificaciones.js

/**
 * Muestra una notificación en pantalla.
 * @param {string} mensaje - Mensaje a mostrar en la notificación.
 * @param {string} [tipo='success'] - Tipo de notificación ('success' o 'error'). Por defecto es 'success'.
 */
function mostrarNotificacion(mensaje, tipo = 'success') {
    // Crear el elemento de notificación
    const notificacion = document.createElement('div');
    notificacion.classList.add('notificacion', tipo);

    // Añadir el contenido del mensaje con emojis festivos
    // Manteniendo los emojis Unicode para evitar errores
    if (tipo === 'success') {
        notificacion.innerHTML = `\u{1F389}\u{2B50} ${mensaje} \u{1F389}\u{2B50}`; // 🎉⭐ Mensaje 🎉⭐
    } else if (tipo === 'error') {
        notificacion.innerHTML = `\u{274C} ${mensaje} \u{274C}`; // ❌ Mensaje ❌
    } else {
        notificacion.textContent = mensaje;
    }

    // Agregar la notificación al cuerpo del documento
    document.body.appendChild(notificacion);

    // Forzar reflow para reiniciar la animación
    void notificacion.offsetWidth;

    // Iniciar la animación agregando la clase 'show'
    notificacion.classList.add('show');

    // Eliminar la notificación después de 3 segundos
    setTimeout(() => {
        notificacion.classList.remove('show');
        // Esperar a que termine la animación antes de remover el elemento
        notificacion.addEventListener('transitionend', () => {
            notificacion.remove();
        });
    }, 3000);
}