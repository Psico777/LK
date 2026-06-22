# app/routes/vendedor_routes.py

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.models.modelos import get_vendor_products
from app.forms.formularios import ProductoForm
from werkzeug.utils import secure_filename
import os

vendedor_bp = Blueprint('vendedor', __name__, url_prefix='/vendedor')

# Decorador para verificar rol de vendedor
def vendedor_required(f):
    from functools import wraps
    from flask import abort
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'vendedor':
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


@vendedor_bp.route('/estadisticas')
@login_required
def estadisticas():
    if current_user.role != 'vendedor':
        abort(403)

    from app.db.conexionesdb import get_db
    conn = get_db()
    stats = conn.execute("""
        SELECT COUNT(*) AS total_ventas, SUM(precio) AS ingresos_totales
        FROM ventas
        WHERE vendedor_id = ?
    """, (current_user.id,)).fetchone()
    conn.close()

    return render_template('estadisticas.html', stats=stats)
    
# Ruta para gestionar productos del vendedor
@vendedor_bp.route('/productos', methods=['GET', 'POST'])
@login_required
@vendedor_required
def gestionar_productos_vendedor():
    form = ProductoForm()
    if form.validate_on_submit():
        nombre = form.nombre.data
        descripcion = form.descripcion.data
        precio = float(form.precio.data)
        categoria = form.categoria.data
        stock = int(form.stock.data)
        
        imagen = form.imagen.data
        if imagen:
            filename = secure_filename(imagen.filename)
            imagen.save(os.path.join(vendedor_bp.root_path, '..', 'static', 'img', 'productos', filename))
        else:
            filename = 'default.png'  # Imagen por defecto si no se sube ninguna

        # Insertar el nuevo producto en la base de datos
        from app.db.conexionesdb import get_db
        conn = get_db()
        conn.execute('''
            INSERT INTO productos (nombre, descripcion, precio, categoria, stock, imagen, vendedor_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (nombre, descripcion, precio, categoria, stock, filename, current_user.id))
        conn.commit()
        conn.close()
        flash('Producto añadido exitosamente.')
        return redirect(url_for('vendedor.gestionar_productos_vendedor'))
    
    # Obtener todos los productos del vendedor para mostrarlos en la tabla
    productos = get_vendor_products(current_user.id)
    return render_template('vendedor_productos.html', form=form, productos=productos)

# Ruta para editar un producto del vendedor
@vendedor_bp.route('/editar_producto/<int:producto_id>', methods=['GET', 'POST'])
@login_required
@vendedor_required
def editar_producto_vendedor(producto_id):
    from app.db.conexionesdb import get_db
    conn = get_db()
    producto = conn.execute('SELECT * FROM productos WHERE id = ? AND vendedor_id = ?', (producto_id, current_user.id)).fetchone()
    if not producto:
        flash('Producto no encontrado o no tienes permisos para editarlo.')
        conn.close()
        return redirect(url_for('vendedor.gestionar_productos_vendedor'))
    
    form = ProductoForm(obj=producto)
    
    if form.validate_on_submit():
        nombre = form.nombre.data
        descripcion = form.descripcion.data
        precio = float(form.precio.data)
        categoria = form.categoria.data
        stock = int(form.stock.data)
        
        imagen = form.imagen.data
        if imagen:
            filename = secure_filename(imagen.filename)
            imagen.save(os.path.join(vendedor_bp.root_path, '..', 'static', 'img', 'productos', filename))
        else:
            filename = producto['imagen']  # Mantener la imagen actual si no se sube una nueva

        conn.execute('''
            UPDATE productos
            SET nombre = ?, descripcion = ?, precio = ?, categoria = ?, stock = ?, imagen = ?
            WHERE id = ? AND vendedor_id = ?
        ''', (nombre, descripcion, precio, categoria, stock, filename, producto_id, current_user.id))
        conn.commit()
        conn.close()
        flash('Producto actualizado exitosamente.')
        return redirect(url_for('vendedor.gestionar_productos_vendedor'))
    
    conn.close()
    return render_template('editar_producto.html', form=form, producto=producto)

# Ruta para eliminar un producto del vendedor
@vendedor_bp.route('/eliminar_producto/<int:producto_id>', methods=['POST'])
@login_required
@vendedor_required
def eliminar_producto_vendedor(producto_id):
    from app.db.conexionesdb import get_db
    conn = get_db()
    producto = conn.execute('SELECT * FROM productos WHERE id = ? AND vendedor_id = ?', (producto_id, current_user.id)).fetchone()
    if producto:
        # Eliminar la imagen del servidor si no es la imagen por defecto
        if producto['imagen'] != 'default.png':
            try:
                os.remove(os.path.join(vendedor_bp.root_path, '..', 'static', 'img', 'productos', producto['imagen']))
            except OSError:
                pass
        conn.execute('DELETE FROM productos WHERE id = ? AND vendedor_id = ?', (producto_id, current_user.id))
        conn.commit()
        flash('Producto eliminado exitosamente.')
    else:
        flash('Producto no encontrado o no tienes permisos para eliminarlo.')
    conn.close()
    return redirect(url_for('vendedor.gestionar_productos_vendedor'))