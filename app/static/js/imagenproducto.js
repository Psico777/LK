// imagenproducto.js

/**
 * Genera el nombre de la imagen basado en la lógica: primeras 4 letras + 'r'.
 * @param {string} nombreProducto - El nombre del producto.
 * @returns {string} - El nombre de la imagen.
 */
function generarNombreImagen(nombreProducto) {
    // Asegúrate de que el nombre tenga al menos 4 caracteres
    let base = nombreProducto.length >= 4 ? nombreProducto.substring(0, 4) : nombreProducto;
    return `${base}r.jpg`.toLowerCase(); // Convertir a minúsculas para consistencia
}

/**
 * Maneja los errores de carga de imágenes.
 * @param {HTMLImageElement} img - La imagen que falló al cargar.
 */
function handleImageError(img) {
    console.error(`Error al cargar la imagen: ${img.src}`);
    img.style.display = 'none'; // Oculta la imagen si no se puede cargar
    // Opcional: Puedes agregar un mensaje o ícono aquí para indicar que la imagen no está disponible
}

// Asignar funciones globalmente para usarlas en el HTML
window.imagenFunciones = {
    generarNombreImagen: generarNombreImagen,
    handleImageError: handleImageError
};

// Exportar funciones si estás usando módulos ES6
// export { generarNombreImagen, handleImageError };