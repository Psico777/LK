# app/routes/productos.py

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from flask_login import login_required, current_user
from app.forms.formularios import ReseñaForm
from datetime import datetime
from app.extensions import db
from app.models.modelos import obtener_subcategorias
from app.models.modelos import Producto, Message  # Asegúrate de importar Message si lo usas

productos_bp = Blueprint('productos', __name__, url_prefix='/productos')

# Ruta para Productos Físicos
@productos_bp.route('/fisicos')
def productos_fisicos():
    productos = Producto.query.filter_by(categoria='fisico').all()
    subcategorias = db.session.query(Producto.subcategoria).filter(Producto.categoria=='fisico').distinct().all()
    subcategorias = [row.subcategoria for row in subcategorias if row.subcategoria]
    return render_template('productos/productos_fisicos.html', productos=productos, subcategorias=subcategorias)

# Ruta para Productos Digitales
@productos_bp.route('/digitales')
def productos_digitales():
    productos = Producto.query.filter_by(categoria='digital').all()
    subcategorias = db.session.query(Producto.subcategoria).filter(Producto.categoria=='digital').distinct().all()
    subcategorias = [row.subcategoria for row in subcategorias if row.subcategoria]
    return render_template('productos/productos_digitales.html', productos=productos, subcategorias=subcategorias)

# Ruta de Detalle de Producto
@productos_bp.route('/<string:slug>', methods=['GET', 'POST'])
def detalle_producto(slug):
    producto = Producto.query.filter_by(slug=slug).first()
    if not producto:
        flash('Producto no encontrado.', 'danger')
        return redirect(url_for('main.inicio'))

    reseñas = producto.messages  # Asegúrate de que 'messages' es la relación correcta
    productos_relacionados = Producto.query.filter(
        Producto.categoria == producto.categoria,
        Producto.id != producto.id
    ).limit(5).all()

    form = ReseñaForm()

    if form.validate_on_submit():
        if not current_user.is_authenticated:
            flash('Debes iniciar sesión para dejar una reseña.', 'warning')
            return redirect(url_for('usuarios.login'))

        calificacion = form.calificacion.data
        comentario = form.comentario.data

        # Crear un nuevo mensaje (reseña)
        mensaje = Message(content=comentario, user_id=current_user.id, room_id=producto.id)  # Asegúrate de que 'room_id' es correcto
        db.session.add(mensaje)
        db.session.commit()

        flash('Tu reseña ha sido añadida.', 'success')
        return redirect(url_for('productos.detalle_producto', slug=slug))

    return render_template(
        'detalle_producto.html',
        producto=producto,
        reseñas=reseñas,
        form=form,
        productos_relacionados=productos_relacionados
    )

# Ruta de Búsqueda
@productos_bp.route('/buscar')
def buscar():
    search_query = request.args.get('search', '').strip()
    categoria = request.args.get('categoria', '').strip().lower()
    subcategoria = request.args.get('subcategoria', '').strip().lower()
    sort_option = request.args.get('ordenar', '').strip()
    pagina_actual = request.args.get('pagina', 1, type=int)  # Número de página actual
    per_page = 10  # Número de productos por página

    query = Producto.query  # Usar el modelo Producto

    if search_query:
        query = query.filter(Producto.nombre.ilike(f'%{search_query}%'))

    if categoria:
        query = query.filter(Producto.categoria.ilike(categoria))

    if subcategoria:
        query = query.filter(Producto.subcategoria.ilike(subcategoria))

    # Manejo de opciones de ordenación
    sort_mappings = {
        'precio_asc': Producto.precio.asc(),
        'precio_desc': Producto.precio.desc(),
        'nombre_asc': Producto.nombre.asc(),
        'nombre_desc': Producto.nombre.desc()
    }

    if sort_option in sort_mappings:
        query = query.order_by(sort_mappings[sort_option])
    else:
        query = query.order_by(Producto.nombre.asc())  # Orden por defecto si no se especifica

    # Paginación
    productos_paginados = query.paginate(page=pagina_actual, per_page=per_page, error_out=False)
    productos = productos_paginados.items
    total_paginas = productos_paginados.pages
    paginas = range(1, total_paginas + 1)

    # Obtener subcategorías y categorías
    if categoria:
        subcategorias = db.session.query(Producto.subcategoria).filter(Producto.categoria.ilike(categoria)).distinct().all()
    else:
        subcategorias = db.session.query(Producto.subcategoria).distinct().all()

    subcategorias = [row.subcategoria for row in subcategorias if row.subcategoria]

    categorias = db.session.query(Producto.categoria).distinct().all()
    categorias = [row.categoria for row in categorias if row.categoria]

    return render_template(
        'buscar.html',
        productos=productos,
        subcategorias=subcategorias,
        categorias=categorias,
        search_query=search_query,
        categoria=categoria,
        sort_option=sort_option,
        pagina_actual=pagina_actual,
        total_paginas=total_paginas,
        paginas=paginas
    )

# Ruta de Autocomplete
@productos_bp.route('/autocomplete')
def autocomplete():
    search = request.args.get('q', '').strip().lower()
    if not search:
        return jsonify([])

    productos = Producto.query.filter(Producto.nombre.ilike(f'{search}%')).limit(5).all()
    suggestions = [producto.nombre for producto in productos]
    return jsonify(suggestions)
    
# Ruta de subcategorías
@productos_bp.route('/subcategorias/<categoria>')
def subcategorias(categoria):
    subcategorias = obtener_subcategorias(categoria)
    return jsonify(subcategorias)