# app/routes/main_routes.py

from flask import Blueprint, render_template, url_for, request, flash, redirect, jsonify, current_app
from datetime import datetime
from app.forms.formularios import ReseñaForm
from app.models.modelos import User, Room, Message, db
from flask_login import login_required, current_user

main_bp = Blueprint('main', __name__)

# Ruta de Inicio
@main_bp.route('/')
def inicio():
    # Asegúrate de que estás consultando la tabla correcta
    productos_destacados = User.query.filter_by(role='user').limit(10).all()  # Ajusta según tu modelo
    return render_template('index.html', productos_destacados=productos_destacados)

# Ruta de Sitemap
@main_bp.route('/sitemap.xml')
def sitemap():
    productos = User.query.filter_by(role='user').all()  # Ajusta según tu modelo
    url_base = request.host_url
    sitemap_xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
    sitemap_xml += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    
    # Agregar la página de inicio
    sitemap_xml += '  <url>\n'
    sitemap_xml += f'    <loc>{url_base}</loc>\n'
    sitemap_xml += '  </url>\n'
    
    # Agregar páginas de productos
    for producto in productos:
        url = url_for('productos.detalle_producto', slug=producto.slug, _external=True)
        sitemap_xml += '  <url>\n'
        sitemap_xml += f'    <loc>{url}</loc>\n'
        sitemap_xml += '  </url>\n'
    
    sitemap_xml += '</urlset>'
    return sitemap_xml, 200, {'Content-Type': 'application/xml'}

# Ruta de Test de DB (Opcional)
@main_bp.route('/test_db')
def test_db():
    try:
        result = db.session.execute('SELECT 1').fetchone()
        if result[0] == 1:
            return "La conexión a la base de datos está funcionando correctamente."
        else:
            return "La conexión a la base de datos no está funcionando como se esperaba.", 500
    except Exception as e:
        current_app.logger.error(f"Error en test_db: {e}")
        return f"Error en la base de datos: {e}", 500
        
@main_bp.route('/pagar-ahora', methods=['GET', 'POST'])
@login_required  # Si deseas que solo usuarios autenticados puedan acceder
def pagar_ahora():
    if request.method == 'POST':
        # Lógica para procesar el pago
        # Por ejemplo, procesar el carrito y crear una venta
        flash('Pago procesado exitosamente.', 'success')
        return redirect(url_for('main.inicio'))
    return render_template('pagar-ahora.html')
    
@main_bp.route('/listar-rutas')
@login_required  # Opcional: Puedes removerlo para acceder sin autenticación
def listar_rutas():
    output = []
    for rule in current_app.url_map.iter_rules():
        methods = ','.join(rule.methods)
        line = f"Endpoint: {rule.endpoint}, URL: {rule.rule}, Methods: {methods}"
        output.append(line)
    return "<br>".join(output)