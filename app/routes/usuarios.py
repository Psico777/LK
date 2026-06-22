# app/routes/usuarios.py

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from flask_login import login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app.models.modelos import User, db, CanjePendiente  # Importa CanjePendiente
from app.forms.formularios import LoginForm, RegistrationForm
from itsdangerous import URLSafeTimedSerializer, SignatureExpired
from flask_mail import Message
import os
import re

usuarios_bp = Blueprint('usuarios', __name__, url_prefix='/usuarios')


# Ruta existente para Registro
@usuarios_bp.route('/registro', methods=['GET', 'POST'])
def registro():
    form = RegistrationForm()
    
    if form.validate_on_submit():
        nombre = form.nombre.data
        apellidos = form.apellidos.data
        email = form.email.data
        contraseña = form.password.data
        contraseña_hash = generate_password_hash(contraseña)
        phone_number = form.phone_number.data
        sex = form.sex.data
        direccion = form.direccion.data
        referencia = form.referencia.data
        region = form.region.data
        provincia = form.provincia.data
        ciudad = form.ciudad.data

        # Construir la dirección completa
        address = f"{direccion}, {ciudad}, {provincia}, {region}, Perú. Referencia: {referencia}"

        # Verificar si el email ya está registrado (redundante si el formulario ya lo valida)
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('El email ya está registrado. Intenta con otro.', 'danger')
            return redirect(url_for('usuarios.registro'))

        # Crear un nuevo usuario
        nuevo_usuario = User(
            nombre=nombre,
            apellidos=apellidos,
            email=email,
            contraseña=contraseña_hash,
            phone_number=phone_number,
            sex=sex,
            address=address,
            role='user'
        )
        db.session.add(nuevo_usuario)
        db.session.commit()

        # Aquí puedes agregar la lógica para enviar el correo de confirmación

        flash('Registro exitoso. Se ha enviado un correo de confirmación a tu email.', 'success')
        return redirect(url_for('usuarios.login'))

    return render_template('registro.html', form=form)

# Ruta para obtener regiones
@usuarios_bp.route('/regiones')
def regiones():
    try:
        with open(os.path.join(current_app.root_path, 'static', 'data', 'peru_locations.json')) as f:
            data = json.load(f)
        regions = list(data.keys())
        return jsonify(regions)
    except Exception as e:
        current_app.logger.error(f'Error al cargar regiones: {e}')
        return jsonify([])

# Ruta para obtener provincias basadas en la región
@usuarios_bp.route('/provincias/<region>')
def provincias(region):
    try:
        with open(os.path.join(current_app.root_path, 'static', 'data', 'peru_locations.json')) as f:
            data = json.load(f)
        provincias = list(data.get(region, {}).keys())
        return jsonify(provincias)
    except Exception as e:
        current_app.logger.error(f'Error al cargar provincias: {e}')
        return jsonify([])

# Ruta para obtener ciudades basadas en la provincia
@usuarios_bp.route('/ciudades/<region>/<provincia>')
def ciudades(region, provincia):
    try:
        with open(os.path.join(current_app.root_path, 'static', 'data', 'peru_locations.json')) as f:
            data = json.load(f)
        ciudades = data.get(region, {}).get(provincia, [])
        return jsonify(ciudades)
    except Exception as e:
        current_app.logger.error(f'Error al cargar ciudades: {e}')
        return jsonify([])



# Ruta de Login
@usuarios_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.inicio'))

    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data
        contraseña = form.password.data
        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.contraseña, contraseña):
            login_user(user, remember=form.remember.data)
            flash('Inicio de sesión exitoso.', 'success')
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('main.inicio'))
        else:
            flash('Credenciales inválidas. Por favor, inténtalo de nuevo.', 'danger')

    return render_template('login.html', form=form)

# Ruta de Logout
@usuarios_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Has cerrado sesión.', 'success')
    return redirect(url_for('main.inicio'))


# Ruta de Dashboard

@usuarios_bp.route('/dashboard')
@login_required
def dashboard():
    # Obtener historial de canjes
    canjes_historial = CanjePendiente.query.filter_by(usuario_id=current_user.id).all()
    
    # Obtener actividades recientes en el chat
    # Esto dependerá de cómo almacenas las actividades del chat
    # Por ejemplo, podrías tener un modelo de ActividadChat
    # actividades_chat = ActividadChat.query.filter_by(usuario_id=current_user.id).order_by(ActividadChat.fecha.desc()).limit(5).all()
    actividades_chat = []  # Placeholder, ajusta según tu modelo
    
    # Obtener historial de compras
    # Esto dependerá de cómo almacenas las compras
    historial_compras = []  # Placeholder, ajusta según tu modelo
    
    return render_template(
        'dashboard.html',
        canjes_historial=canjes_historial,
        actividades_chat=actividades_chat,
        historial_compras=historial_compras
    )

# Ruta para Canjear Puntos
@usuarios_bp.route('/canjear', methods=['GET', 'POST'])
@login_required
def canjear():
    if request.method == 'POST':
        puntos_a_canjear = int(request.form['puntos_canjear'])
        # Validar que los puntos a canjear sean múltiplos de 5 y mayores a 0
        if puntos_a_canjear <= 0 or puntos_a_canjear % 5 != 0:
            flash('Debes ingresar una cantidad de puntos válida (múltiplo de 5).', 'danger')
            return redirect(url_for('usuarios.canjear'))

        if current_user.puntos >= puntos_a_canjear:
            # Registrar el canje como pendiente
            canje_pendiente = CanjePendiente(
                usuario_id=current_user.id,
                puntos_canjear=puntos_a_canjear
            )
            db.session.add(canje_pendiente)
            db.session.commit()

            flash('Tu solicitud de canje está pendiente de aprobación.', 'success')
        else:
            flash('No tienes suficientes puntos para canjear.', 'danger')
        return redirect(url_for('usuarios.dashboard'))
    return render_template('canjear.html', puntos=current_user.puntos)

# Ruta para Recuperar Contraseña
@usuarios_bp.route('/recuperar_contrasena', methods=['GET', 'POST'])
def recuperar_contrasena():
    if request.method == 'POST':
        email = request.form.get('email')

        if not email:
            flash('Por favor, proporciona tu email.', 'danger')
            return redirect(url_for('usuarios.recuperar_contrasena'))

        # Validar formato de email usando regex
        regex = r'^(([^<>()\\.,;:\s@"]+(\.[^<>()\\.,;:\s@"]+)*)|(".+"))@(([^<>()[\\.,;:\s@"]+\.)+[^<>()[\\.,;:\s@"]{2,})$'
        if not re.match(regex, email.lower()):
            flash('Formato de correo electrónico inválido.', 'danger')
            return redirect(url_for('usuarios.recuperar_contrasena'))

        usuario = User.query.filter_by(email=email).first()

        if usuario:
            # Generar un token único que expire en 30 minutos
            serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
            token = serializer.dumps(email, salt='password-reset-salt')
            link = url_for('usuarios.reset_password', token=token, _external=True)

            # Enviar el correo electrónico
            msg = Message('Restablece tu contraseña',
                          sender=os.getenv('MAIL_USERNAME'),
                          recipients=[email])
            msg.body = f'''Hola {usuario.nombre},

Para restablecer tu contraseña, haz clic en el siguiente enlace:

{link}

Este enlace expirará en 30 minutos.

Si no solicitaste este cambio, por favor ignora este correo.

¡Felices Fiestas!
Equipo de LK Store
'''
            try:
                mail.send(msg)
                flash('Se ha enviado un enlace para restablecer tu contraseña a tu email.', 'success')
            except Exception as e:
                current_app.logger.error(f'Error al enviar correo de recuperación: {e}')
                flash('Hubo un error al enviar el correo. Intenta nuevamente.', 'danger')
        else:
            flash('No se encontró un usuario con ese email.', 'danger')

        return redirect(url_for('usuarios.login'))

    return render_template('recuperar_contrasena.html')

# Ruta para Restablecer Contraseña
@usuarios_bp.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    try:
        email = serializer.loads(token, salt='password-reset-salt', max_age=1800)  # 1800 segundos = 30 minutos
    except SignatureExpired:
        flash('El enlace para restablecer la contraseña ha expirado.', 'warning')
        return redirect(url_for('usuarios.recuperar_contrasena'))

    if request.method == 'POST':
        nueva_contrasena = request.form.get('nueva_contrasena')
        confirmar_contrasena = request.form.get('confirmar_contrasena')

        if not nueva_contrasena or not confirmar_contrasena:
            flash('Por favor, completa todos los campos.', 'danger')
            return redirect(url_for('usuarios.reset_password', token=token))

        if nueva_contrasena != confirmar_contrasena:
            flash('Las contraseñas no coinciden.', 'danger')
            return redirect(url_for('usuarios.reset_password', token=token))

        # Actualizar la contraseña en la base de datos
        nueva_contrasena_hash = generate_password_hash(nueva_contrasena)
        usuario = User.query.filter_by(email=email).first()
        if usuario:
            usuario.contraseña = nueva_contrasena_hash
            db.session.commit()
            flash('Tu contraseña ha sido restablecida exitosamente.', 'success')
            return redirect(url_for('usuarios.login'))
        else:
            flash('Usuario no encontrado.', 'danger')
            return redirect(url_for('usuarios.registro'))

    return render_template('reset_password.html', token=token)