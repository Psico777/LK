// carrito.js

// Inicializar el carrito desde localStorage o crear uno vacío
let carrito = JSON.parse(localStorage.getItem('carrito')) || [];

/**
 * Agrega un producto al carrito.
 * @param {string} nombreProducto - Nombre del producto.
 * @param {number} precioProducto - Precio del producto.
 * @param {number} cantidad - Cantidad a agregar.
 * @param {number} stockProducto - Stock disponible del producto.
 * @param {number} idProducto - ID del producto.
 * @param {number} vendedor_id - ID del vendedor.
 * @param {string} imagen - Nombre de la imagen del producto.
 */
function agregarAlCarrito(nombreProducto, precioProducto, cantidad, stockProducto, idProducto, vendedor_id, imagen) {
    const productoExistente = carrito.find(item => item.id === idProducto);

    if (productoExistente) {
        // Verificar que no se exceda el stock al sumar
        if (productoExistente.cantidad + cantidad > stockProducto) {
            cantidad = stockProducto - productoExistente.cantidad;
            if (cantidad > 0) {
                productoExistente.cantidad += cantidad;
                mostrarNotificacion(`Se ha agregado ${cantidad} unidad(es) más de ${nombreProducto} al carrito. 🎄⭐`, 'success');
            } else {
                mostrarNotificacion(`No puedes agregar más de ${stockProducto} unidad(es) de ${nombreProducto}. ❌`, 'error');
                return;
            }
        } else {
            productoExistente.cantidad += cantidad;
            mostrarNotificacion(`Se ha agregado ${cantidad} unidad(es) de ${nombreProducto} al carrito. 🎄⭐`, 'success');
        }
    } else {
        carrito.push({ 
            id: idProducto, 
            nombre: nombreProducto, 
            precio: parseFloat(precioProducto), 
            cantidad: cantidad, 
            stock: stockProducto,
            vendedor_id: vendedor_id,
            imagen: imagen
        });
        mostrarNotificacion(`${nombreProducto} ha sido agregado al carrito. 🎄⭐`, 'success');
    }

    localStorage.setItem('carrito', JSON.stringify(carrito));  // Guardar en localStorage
    console.log(`Producto agregado: ${nombreProducto} - S/.${precioProducto} x ${cantidad}`);
}

/**
 * Maneja los eventos de los botones "Agregar al Carrito".
 */
function agregarEventosBotones() {
    const botonesAgregar = document.querySelectorAll('.btn-agregar-carrito');
    botonesAgregar.forEach(boton => {
        boton.addEventListener('click', (e) => {
            e.preventDefault(); // Prevenir el comportamiento por defecto del enlace
            const nombreProducto = e.currentTarget.getAttribute('data-nombre');
            const precioProducto = e.currentTarget.getAttribute('data-precio');
            const stockProducto = parseInt(e.currentTarget.getAttribute('data-stock'), 10);
            const idProducto = parseInt(e.currentTarget.getAttribute('data-id'), 10);
            const vendedor_id = parseInt(e.currentTarget.getAttribute('data-vendedor_id'), 10);
            const imagen = e.currentTarget.getAttribute('data-imagen') || 'default.png'; // Añade este atributo si no está presente

            let cantidad = 1; // Valor por defecto

            agregarAlCarrito(nombreProducto, precioProducto, cantidad, stockProducto, idProducto, vendedor_id, imagen);
        });
    });
}

/**
 * Realiza el pago mediante Yape.
 */
function pagarConYape() {
    if (carrito.length === 0) {
        mostrarNotificacion("El carrito está vacío. 🎄⭐", 'error');
        return;
    }

    // Verificar que todos los productos tienen id y vendedor_id
    for (let producto of carrito) {
        if (!producto.id || !producto.vendedor_id) {
            mostrarNotificacion("Error: Uno o más productos en el carrito no tienen ID o Vendedor ID. ❌", 'error');
            return;
        }
    }

    let mensaje = "Hola, me interesan estos productos:%0A";
    let totalPrecio = 0;

    // Preparar los datos para la venta
    const ventaData = {
        productos: carrito.map(producto => ({
            producto_id: producto.id,
            vendedor_id: producto.vendedor_id,
            precio: producto.precio,
            cantidad: producto.cantidad,
            nombre: producto.nombre // Añadido para el mensaje de WhatsApp
        }))
    };

    console.log("Datos de venta a enviar:", ventaData); // Log para verificar

    // Enviar los datos de la venta al backend
    fetch('/venta/registrar', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(ventaData)
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Construir el mensaje para WhatsApp usando 'ventaData.productos'
            ventaData.productos.forEach(producto => {
                mensaje += `${producto.nombre} x ${producto.cantidad}%0A`;
                totalPrecio += producto.precio * producto.cantidad;
            });
            mensaje += `%0ATotal: S/.${totalPrecio.toFixed(2)}`;

            const telefono = '51995665397';

            // Actualizar puntos si es necesario
            actualizarPuntos(totalPrecio).then(success => {
                if (success) {
                    vaciarCarrito();
                    window.location.href = `https://api.whatsapp.com/send?phone=${telefono}&text=${mensaje}`;
                } else {
                    mostrarNotificacion('Debes iniciar sesión para acumular puntos. ❌', 'error');
                }
            });
        } else {
            mostrarNotificacion(data.message || "Hubo un error al registrar la venta. ❌", 'error');
        }
    })
    .catch(error => {
        console.error('Error al registrar la venta:', error);
        mostrarNotificacion("Hubo un error al registrar la venta. Por favor, inténtalo de nuevo. ❌", 'error');
    });
}

/**
 * Actualiza los puntos en el backend.
 * @param {number} total - Total de la compra.
 * @returns {Promise<boolean>} - Indica si la actualización fue exitosa.
 */
async function actualizarPuntos(total) {
    try {
        const response = await fetch('/actualizar_puntos', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ total: total })
        });

        const data = await response.json();
        return data.success;
    } catch (error) {
        console.error('Error al actualizar puntos:', error);
        return false;
    }
}

/**
 * Vacía el carrito de compras.
 */
function vaciarCarrito() {
    carrito = [];
    localStorage.removeItem('carrito');
    mostrarCarrito();
}

/**
 * Muestra el contenido del carrito en la página correspondiente.
 */
function mostrarCarrito() {
    const carritoContenido = document.getElementById('carrito-contenido');
    const botonPago = document.getElementById('boton-pago');

    if (!carritoContenido) return;

    carritoContenido.innerHTML = '';

    if (carrito.length === 0) {
        carritoContenido.innerHTML = '<p>El carrito está vacío. 🎄⭐</p>';
        if (botonPago) botonPago.style.display = 'none';  // Ocultar el botón de pago si el carrito está vacío
    } else {
        if (botonPago) botonPago.style.display = 'block';  // Mostrar el botón de pago si el carrito tiene productos

        const tabla = document.createElement('table');
        tabla.classList.add('tabla-carrito');
        tabla.innerHTML = `
            <thead>
                <tr>
                    <th>Producto</th>
                    <th>Precio Unitario</th>
                    <th>Cantidad</th>
                    <th>Subtotal</th>
                    <th>Acciones</th>
                </tr>
            </thead>
            <tbody></tbody>
        `;

        let totalPrecio = 0;
        const tbody = tabla.querySelector('tbody');

        carrito.forEach((producto, index) => {
            const subtotal = producto.precio * producto.cantidad;
            totalPrecio += subtotal;

            // Generar la ruta completa de la imagen
            const imagenRuta = `/static/img/productos/${producto.imagen}`;

            const fila = document.createElement('tr');
            fila.innerHTML = `
                <td class="producto-carrito">
                    <img src="${imagenRuta}" alt="Imagen de ${producto.nombre}" class="carrito-img" onerror="imagenFunciones.handleImageError(this)">
                    <span>${producto.nombre}</span>
                </td>
                <td>S/.${producto.precio.toFixed(2)}</td>
                <td>
                    <button onclick="carritoFunciones.disminuirCantidad(${index})" class="btn-cantidad-carrito">-</button>
                    <span>${producto.cantidad}</span>
                    <button onclick="carritoFunciones.aumentarCantidad(${index})" class="btn-cantidad-carrito">+</button>
                </td>
                <td>S/.${subtotal.toFixed(2)}</td>
                <td>
                    <button onclick="carritoFunciones.eliminarProducto(${index})" class="btn-eliminar">Eliminar</button>
                </td>
            `;
            tbody.appendChild(fila);
        });

        const filaTotal = document.createElement('tr');
        filaTotal.classList.add('fila-total');
        filaTotal.innerHTML = `
            <td colspan="3"><strong>Total</strong></td>
            <td colspan="2">S/.${totalPrecio.toFixed(2)}</td>
        `;
        tbody.appendChild(filaTotal);

        carritoContenido.appendChild(tabla);
    }
}

/**
 * Aumenta la cantidad de un producto en el carrito.
 * @param {number} index - Índice del producto en el carrito.
 */
function aumentarCantidad(index) {
    if (carrito[index].cantidad < carrito[index].stock) {
        carrito[index].cantidad += 1;
        mostrarNotificacion(`Se ha incrementado la cantidad de ${carrito[index].nombre} a ${carrito[index].cantidad}. 🎄⭐`, 'success');
        localStorage.setItem('carrito', JSON.stringify(carrito));
        mostrarCarrito();
    } else {
        mostrarNotificacion(`No puedes exceder el stock disponible para ${carrito[index].nombre}. ❌`, 'error');
    }
}

/**
 * Disminuye la cantidad de un producto en el carrito.
 * @param {number} index - Índice del producto en el carrito.
 */
function disminuirCantidad(index) {
    if (carrito[index].cantidad > 1) {
        carrito[index].cantidad -= 1;
        mostrarNotificacion(`Se ha disminuido la cantidad de ${carrito[index].nombre} a ${carrito[index].cantidad}. 🎄⭐`, 'success');
        localStorage.setItem('carrito', JSON.stringify(carrito));
        mostrarCarrito();
    } else {
        eliminarProducto(index);
    }
}

/**
 * Elimina un producto del carrito.
 * @param {number} index - Índice del producto en el carrito.
 */
function eliminarProducto(index) {
    const nombre = carrito[index].nombre;
    carrito.splice(index, 1);
    mostrarNotificacion(`${nombre} ha sido eliminado del carrito. 🎄⭐`, 'success');
    localStorage.setItem('carrito', JSON.stringify(carrito));
    mostrarCarrito();
}

// Asignar funciones globalmente para usarlas en el HTML
window.carritoFunciones = {
    aumentarCantidad: aumentarCantidad,
    disminuirCantidad: disminuirCantidad,
    eliminarProducto: eliminarProducto,
    pagarConYape: pagarConYape
};

/**
 * Inicializa las funcionalidades del carrito al cargar el DOM.
 */
function inicializarCarrito() {
    agregarEventosBotones();
    mostrarCarrito();
}

// Inicializar el carrito al cargar la página
document.addEventListener('DOMContentLoaded', () => {
    inicializarCarrito();
});