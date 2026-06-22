# app/routes/admin_routes.py

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    request,
    abort
)
from flask_login import login_required, current_user
from app.models.modelos import (
    get_pending_redemptions,
    approve_redemption,
    reject_redemption,
    get_all_products
)
from app.forms.formularios import ProductoForm
from werkzeug.utils import secure_filename
import os
import uuid
import unicodedata
#from app.db.conexionesdb import get_db
from app.extensions import db

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# Decorador para verificar rol de administrador
def admin_required(f):
    from functools import wraps

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            abort(403)  # Forbidden
        return f(*args, **kwargs)
    return decorated_function

# Definir las subcategorías por categoría
subcategorias_dict = {
    'fisico': ['Electrónica', 'Ropa', 'Hogar', 'Juguetes'],
    'digital': ['Software', 'E-books', 'Música', 'Cursos']
}

def generate_slug(nombre):
    """
    Genera un slug a partir del nombre del producto.
    Asegura la unicidad del slug añadiendo un sufijo si es necesario.
    """
    # Normaliza el nombre para eliminar acentos
    slug = unicodedata.normalize('NFKD', nombre).encode('ascii', 'ignore').decode('utf-8')
    # Convierte a minúsculas y reemplaza espacios por guiones
    slug = slug.lower().replace(' ', '-')
    # Verificar unicidad del slug usando ORM
    existing = Producto.query.filter_by(slug=slug).first()
    if existing:
        slug += f"-{uuid.uuid4().hex[:6]}"
    return slug

def obtener_estadisticas():
    db = get_db()
    try:
        if current_user.role == 'admin':
            # Calcular el total de ventas completadas para todos los vendedores
            total_ventas_query = """
                SELECT COUNT(*) AS total_ventas, COALESCE(SUM(precio * cantidad), 0) AS ingresos_totales
                FROM ventas
                WHERE estado = 'completada'
            """
            stats = db.execute(total_ventas_query).fetchone()
        elif current_user.role == 'vendedor':
            # Calcular el total de ventas completadas para el vendedor actual
            total_ventas_query = """
                SELECT COUNT(*) AS total_ventas, COALESCE(SUM(precio * cantidad), 0) AS ingresos_totales
                FROM ventas
                WHERE estado = 'completada' AND vendedor_id = ?
            """
            stats = db.execute(total_ventas_query, (current_user.id,)).fetchone()
        else:
            return {
                'total_ventas': 0,
                'ingresos_totales': "0.00"
            }

        # Convertir stats a un diccionario
        if stats:
            return {
                'total_ventas': stats['total_ventas'],
                'ingresos_totales': f"{stats['ingresos_totales']:.2f}"
            }
        else:
            return {
                'total_ventas': 0,
                'ingresos_totales': "0.00"
            }
    except Exception as e:
        current_app.logger.error(f"Error al obtener estadísticas: {e}")
        return {
            'total_ventas': 0,
            'ingresos_totales': "0.00"
        }
        
    
@admin_bp.route('/pedidos')
@login_required
@admin_required
def listar_pedidos():
    db = get_db()
    try:
        pedidos = db.session.query(Pedido, Producto.nombre.label('nombre_producto'), User.nombre.label('comprador')) \
    .join(Producto, Pedido.producto_id == Producto.id) \
    .join(User, Pedido.comprador_id == User.id) \
    .filter(Pedido.estado == 'procesando') \
    .order_by(Pedido.fecha.desc()) \
    .all()

        return render_template('admin_pedidos.html', pedidos=pedidos)
    except Exception as e:
        current_app.logger.error(f"Error al listar pedidos: {e}")
        flash('Error al cargar los pedidos.', 'danger')
        return redirect(url_for('admin.estadisticas'))
        
@admin_bp.route('/rechazar_pedido/<int:pedido_id>', methods=['POST'])
@login_required
@admin_required
def rechazar_pedido(pedido_id):
    db = get_db()
    try:
        # Verificar si el pedido existe
        pedido = db.execute('SELECT * FROM pedidos WHERE id = ?', (pedido_id,)).fetchone()
        if not pedido:
            flash('Pedido no encontrado.', 'danger')
            return redirect(url_for('admin.listar_pedidos'))

        # Actualizar el estado del pedido a 'rechazado'
        db.execute('''
            UPDATE pedidos
            SET estado = 'rechazado'
            WHERE id = ?
        ''', (pedido_id,))

        # Revertir el stock si la venta no se completó
        db.execute('''
            UPDATE productos
            SET stock = stock + ?
            WHERE id = ?
        ''', (pedido['cantidad'], pedido['producto_id']))

        db.commit()
        flash('Pedido rechazado.', 'success')
    except Exception as e:
        db.rollback()
        current_app.logger.error(f"Error al rechazar pedido: {e}")
        flash('Error al rechazar el pedido.', 'danger')

    return redirect(url_for('admin.listar_pedidos'))
    
@admin_bp.route('/aprobar_pedido/<int:pedido_id>', methods=['POST'])
@login_required
@admin_required
def aprobar_pedido(pedido_id):
    db = get_db()
    try:
        # Obtener el pedido
        pedido = db.execute('SELECT * FROM pedidos WHERE id = ?', (pedido_id,)).fetchone()
        if not pedido:
            flash('Pedido no encontrado.', 'danger')
            return redirect(url_for('admin.listar_pedidos'))

        # Insertar en ventas
        db.execute('''
            INSERT INTO ventas (producto_id, vendedor_id, comprador_id, precio, cantidad, estado)
            VALUES (?, ?, ?, ?, ?, 'completada')
        ''', (
            pedido['producto_id'],
            pedido['vendedor_id'],
            pedido['comprador_id'],
            pedido['precio'],
            pedido['cantidad']
        ))

        # Actualizar el estado del pedido
        db.execute('''
            UPDATE pedidos
            SET estado = 'completado'
            WHERE id = ?
        ''', (pedido_id,))

        db.commit()
        flash('Pedido aprobado y venta registrada.', 'success')
    except Exception as e:
        db.rollback()
        current_app.logger.error(f"Error al aprobar pedido: {e}")
        flash('Error al aprobar el pedido.', 'danger')

    return redirect(url_for('admin.listar_pedidos'))
        
# Ruta para gestionar canjes
@admin_bp.route('/canjes')
@login_required
@admin_required
def admin_canjes():
    canjes_pendientes = get_pending_redemptions()
    return render_template('admin_canjes.html', canjes=canjes_pendientes)

# Ruta para aprobar un canje
@admin_bp.route('/aprobar_canje/<int:canje_id>')
@login_required
@admin_required
def aprobar_canje(canje_id):
    if approve_redemption(canje_id):
        flash('Canje aprobado exitosamente.', 'success')
    else:
        flash('Canje no encontrado o ya ha sido aprobado.', 'danger')
    return redirect(url_for('admin.admin_canjes'))

# Ruta para rechazar un canje
@admin_bp.route('/rechazar_canje/<int:canje_id>')
@login_required
@admin_required
def rechazar_canje(canje_id):
    if reject_redemption(canje_id):
        flash('Canje rechazado exitosamente.', 'success')
    else:
        flash('Canje no encontrado o ya ha sido aprobado/rechazado.', 'danger')
    return redirect(url_for('admin.admin_canjes'))

# Ruta para gestionar productos
@admin_bp.route('/productos', methods=['GET', 'POST'])
@login_required
@admin_required
def gestionar_productos():
    form = ProductoForm()

    # Determinar la categoría seleccionada
    if request.method == 'POST':
        selected_categoria = form.categoria.data
    else:
        selected_categoria = form.categoria.data or 'fisico'  # Categoría por defecto

    # Asignar las opciones de subcategoría basadas en la categoría seleccionada
    form.subcategoria.choices = [
        (sub.lower().replace(' ', '_'), sub) for sub in subcategorias_dict.get(selected_categoria, [])
    ]

    if form.validate_on_submit():
        nombre = form.nombre.data
        descripcion = form.descripcion.data
        precio = float(form.precio.data)
        categoria = form.categoria.data
        subcategoria = form.subcategoria.data
        stock = int(form.stock.data)

        imagen = form.imagen.data
        if imagen:
            # Generar un nombre de archivo único para la imagen
            filename = secure_filename(imagen.filename)
            unique_filename = f"{uuid.uuid4().hex}_{filename}"
            imagen_path = os.path.join(
                admin_bp.root_path,
                '..',
                'static',
                'img',
                'productos',
                unique_filename
            )
            imagen.save(imagen_path)
        else:
            # Este bloque es redundante si 'imagen' es siempre requerida
            filename = 'default.png'

        # Generar el slug a partir del nombre
        slug = generate_slug(nombre)

        # Asignar vendedor_id basado en el usuario actual
        vendedor_id = current_user.id  # Asegúrate de que el modelo de usuario tiene este atributo

        # Insertar el nuevo producto en la base de datos
        from app.db.conexionesdb import get_db
        conn = get_db()
        try:
            conn.execute('''
                INSERT INTO productos (
                    nombre, descripcion, precio, categoria,
                    subcategoria, stock, imagen, vendedor_id, slug
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                nombre, descripcion, precio, categoria,
                subcategoria, stock, unique_filename, vendedor_id, slug
            ))
            conn.commit()
            flash('Producto añadido exitosamente.', 'success')
        except Exception as e:
            flash(f'Error al añadir el producto: {str(e)}', 'danger')
        finally:
            conn.close()

        return redirect(url_for('admin.gestionar_productos'))

    # Obtener todos los productos para mostrarlos en la tabla
    productos = get_all_products()
    return render_template(
        'admin_productos.html',
        form=form,
        productos=productos,
        subcategorias=subcategorias_dict  # Pasar subcategorias al contexto
    )
    
@admin_bp.route('/estadisticas')
@login_required
def estadisticas():
    # Verificar roles permitidos (admin o vendedor)
    if current_user.role not in ['admin', 'vendedor']:
        flash('No tienes permisos para acceder a esta página.', 'danger')
        return redirect(url_for('main.inicio'))

    # Obtener las estadísticas
    stats = obtener_estadisticas()

    return render_template('estadisticas.html', stats=stats)
    
# Ruta para editar un producto
@admin_bp.route('/editar_producto/<int:producto_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def editar_producto(producto_id):
    from app.db.conexionesdb import get_db
    conn = get_db()
    producto = conn.execute(
        'SELECT * FROM productos WHERE id = ?', (producto_id,)
    ).fetchone()
    if not producto:
        flash('Producto no encontrado.', 'danger')
        conn.close()
        return redirect(url_for('admin.gestionar_productos'))

    form = ProductoForm(obj=producto)  # Prellenar los campos con el producto existente

    # Asignar las opciones de subcategoría basadas en la categoría actual del producto
    form.subcategoria.choices = [
        (sub.lower().replace(' ', '_'), sub) for sub in subcategorias_dict.get(producto['categoria'], [])
    ]

    if form.validate_on_submit():
        nombre = form.nombre.data
        descripcion = form.descripcion.data
        precio = float(form.precio.data)
        categoria = form.categoria.data
        subcategoria = form.subcategoria.data
        stock = int(form.stock.data)

        imagen = form.imagen.data
        if imagen:
            # Generar un nombre de archivo único para la nueva imagen
            filename = secure_filename(imagen.filename)
            unique_filename = f"{uuid.uuid4().hex}_{filename}"
            imagen_path = os.path.join(
                admin_bp.root_path,
                '..',
                'static',
                'img',
                'productos',
                unique_filename
            )
            imagen.save(imagen_path)
            # Eliminar la imagen anterior si no es la por defecto
            if producto['imagen'] != 'default.png':
                try:
                    os.remove(os.path.join(
                        admin_bp.root_path,
                        '..',
                        'static',
                        'img',
                        'productos',
                        producto['imagen']
                    ))
                except OSError:
                    flash('Error al eliminar la imagen anterior.', 'warning')
        else:
            filename = producto['imagen']  # Mantener la imagen actual si no se sube una nueva imagen

        # Generar el slug a partir del nombre
        slug = generate_slug(nombre)

        # Actualizar el producto en la base de datos
        try:
            conn.execute('''
                UPDATE productos
                SET nombre = ?, descripcion = ?, precio = ?, categoria = ?,
                    subcategoria = ?, stock = ?, imagen = ?, slug = ?
                WHERE id = ?
            ''', (
                nombre, descripcion, precio, categoria,
                subcategoria, stock, filename, slug, producto_id
            ))
            conn.commit()
            flash('Producto actualizado exitosamente.', 'success')
        except Exception as e:
            flash(f'Error al actualizar el producto: {str(e)}', 'danger')
        finally:
            conn.close()

        return redirect(url_for('admin.gestionar_productos'))

    conn.close()
    return render_template(
        'editar_producto.html',
        form=form,
        producto=producto,
        subcategorias=subcategorias_dict  # Pasar subcategorias al contexto
    )

# Ruta para eliminar un producto
@admin_bp.route('/eliminar_producto/<int:producto_id>', methods=['POST'])
@login_required
@admin_required
def eliminar_producto(producto_id):
    from app.db.conexionesdb import get_db
    conn = get_db()
    producto = conn.execute(
        'SELECT * FROM productos WHERE id = ?', (producto_id,)
    ).fetchone()
    if producto:
        # Eliminar la imagen del servidor si no es la imagen por defecto
        if producto['imagen'] != 'default.png':
            try:
                os.remove(os.path.join(
                    admin_bp.root_path,
                    '..',
                    'static',
                    'img',
                    'productos',
                    producto['imagen']
                ))
            except OSError:
                flash('Error al eliminar la imagen del producto.', 'warning')
        try:
            conn.execute('DELETE FROM productos WHERE id = ?', (producto_id,))
            conn.commit()
            flash('Producto eliminado exitosamente.', 'success')
        except Exception as e:
            flash(f'Error al eliminar el producto: {str(e)}', 'danger')
    else:
        flash('Producto no encontrado.', 'danger')
    conn.close()
    return redirect(url_for('admin.gestionar_productos'))