# app/routes/venta_routes.py

from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required, current_user
from app.extensions import db

venta_bp = Blueprint('venta', __name__, url_prefix='/venta')

@venta_bp.route('/registrar', methods=['POST'])
@login_required
def registrar_venta():
    """
    Ruta para registrar una venta.
    Espera recibir datos en formato JSON con la siguiente estructura:
    {
        "productos": [
            {
                "producto_id": 1,
                "vendedor_id": 2,
                "precio": 150.00,
                "cantidad": 2
            },
            ...
        ]
    }
    """
    data = request.get_json()

    if not data or 'productos' not in data:
        current_app.logger.error("Datos de venta inválidos o faltantes.")
        return jsonify({'success': False, 'message': 'Datos de venta inválidos.'}), 400

    productos = data['productos']
    db = get_db()

    try:
        for producto in productos:
            producto_id = producto.get('producto_id')
            vendedor_id = producto.get('vendedor_id')
            precio = producto.get('precio')
            cantidad = producto.get('cantidad', 1)
            
            if not all([producto_id, vendedor_id, precio]):
                current_app.logger.error(f"Datos faltantes para el producto: {producto}")
                return jsonify({'success': False, 'message': 'Faltan datos del producto.'}), 400

            # Insertar la venta en la tabla ventas
            db.execute('''
                INSERT INTO ventas (producto_id, vendedor_id, comprador_id, precio, cantidad, estado)
                VALUES (?, ?, ?, ?, ?, 'procesando')
            ''', (producto_id, vendedor_id, current_user.id, precio, cantidad))

            # Opcional: Actualizar el stock del producto
            db.execute('''
                UPDATE productos
                SET stock = stock - ?
                WHERE id = ? AND stock >= ?
            ''', (cantidad, producto_id, cantidad))

        db.commit()
        return jsonify({'success': True, 'message': 'Venta registrada exitosamente. En espera de aprobación.'}), 200

    except Exception as e:
        db.rollback()
        current_app.logger.error(f"Error al registrar venta: {e}")
        return jsonify({'success': False, 'message': 'Error al registrar la venta.'}), 500