# app/models/modelos.py

from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app.extensions import db  # Importa db desde extensions.py
from datetime import datetime
from slugify import slugify  # Asegúrate de tener instalado 'python-slugify'

class User(UserMixin, db.Model):
    __tablename__ = 'usuarios'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(80), unique=True, nullable=False)
    apellidos = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    contraseña = db.Column(db.String(128), nullable=False)
    puntos = db.Column(db.Integer, default=0)
    role = db.Column(db.String(20), default='user')

    # Campos adicionales
    phone_number = db.Column(db.String(20), nullable=True)
    sex = db.Column(db.String(10), nullable=True)
    address = db.Column(db.String(200), nullable=True)

    # Nueva columna
    telefono = db.Column(db.String(15), nullable=True)

    # Campo para verificación de correo electrónico
    is_email_confirmed = db.Column(db.Boolean, default=False)

    # Relaciones
    reseñas = db.relationship('Reseña', backref='usuario', lazy=True)
    canjes_pendientes = db.relationship('CanjePendiente', backref='usuario', lazy=True)
    historial_puntos = db.relationship('HistorialPuntos', backref='usuario', lazy=True)
    rooms = db.relationship('Room', backref='owner', lazy=True)

    # Campo de fecha de registro
    fecha_registro = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<User {self.nombre} {self.apellidos}>'

    def set_password(self, password):
        self.contraseña = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.contraseña, password)
        
# Modelo de Conversación Privada
class PrivateConversation(db.Model):
    __tablename__ = 'private_conversation'  # Define el nombre de la tabla

    id = db.Column(db.Integer, primary_key=True)
    user1_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    user2_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    messages = db.relationship('PrivateMessage', backref='conversation', lazy=True)

    # Relaciones adicionales para acceder directamente a los usuarios
    user1 = db.relationship('User', foreign_keys=[user1_id], backref=db.backref('private_conversations1', lazy=True))
    user2 = db.relationship('User', foreign_keys=[user2_id], backref=db.backref('private_conversations2', lazy=True))

    def __repr__(self):
        return f'<PrivateConversation {self.id} between User {self.user1_id} and User {self.user2_id}>'

# Modelo de Mensaje Privado
class PrivateMessage(db.Model):
    __tablename__ = 'private_message'  # Define el nombre de la tabla

    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(db.Integer, db.ForeignKey('private_conversation.id'), nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relación con User
    sender = db.relationship('User', backref=db.backref('sent_private_messages', lazy=True))

    def __repr__(self):
        return f'<PrivateMessage {self.id} from User {self.sender_id} in Conversation {self.conversation_id}>'

# Modelo de Producto
class Producto(db.Model):
    __tablename__ = 'productos'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    precio = db.Column(db.Float, nullable=False)
    categoria = db.Column(db.String(50), nullable=False, default='fisico')
    subcategoria = db.Column(db.String(50), nullable=True)
    stock = db.Column(db.Integer, default=0)
    imagen = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(150), unique=True, nullable=False)
    vendedor_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)

    # Relaciones
    reseñas = db.relationship('Reseña', backref='producto', lazy=True)
    messages = db.relationship('Message', backref='producto', lazy=True)  # Relación con Message

    def __repr__(self):
        return f'<Producto {self.nombre}>'

    def generate_slug(self):
        slug_base = slugify(self.nombre)
        slug = slug_base
        contador = 1
        while Producto.query.filter_by(slug=slug).first():
            slug = f"{slug_base}-{contador}"
            contador += 1
        self.slug = slug

# Modelo de Reseña
class Reseña(db.Model):
    __tablename__ = 'reseñas'

    id = db.Column(db.Integer, primary_key=True)
    producto_id = db.Column(db.Integer, db.ForeignKey('productos.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    calificacion = db.Column(db.Integer, nullable=False)
    comentario = db.Column(db.Text, nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Reseña {self.id} - Producto {self.producto_id}>'

# Modelo de Canje Pendiente
class CanjePendiente(db.Model):
    __tablename__ = 'canjes_pendientes'

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    puntos_canjear = db.Column(db.Integer, nullable=False)
    aprobado = db.Column(db.Integer, default=0)  # 0: pendiente, 1: aprobado, -1: rechazado

    def __repr__(self):
        return f'<CanjePendiente {self.id} - Usuario {self.usuario_id}>'

# Modelo de Historial de Puntos
class HistorialPuntos(db.Model):
    __tablename__ = 'historial_puntos'

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)  # 'ganado' o 'canjeado'
    cantidad = db.Column(db.Integer, nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<HistorialPuntos {self.id} - Usuario {self.usuario_id}>'

# Modelo de Suscriptor al Boletín
class NewsletterSubscriber(db.Model):
    __tablename__ = 'newsletter_subscribers'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    fecha_subcripcion = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<NewsletterSubscriber {self.email}>'

# Modelo de Room (Sala de Chat)
class Room(db.Model):
    __tablename__ = 'rooms'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    is_private = db.Column(db.Boolean, default=False)
    owner_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)

    messages = db.relationship('Message', backref='room', lazy=True)

    def __repr__(self):
        return f'<Room {self.name}>'

# Modelo de Message (Mensaje en el Chat)
class Message(db.Model):
    __tablename__ = 'messages'

    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey('productos.id'), nullable=True)  # Relación opcional con Producto
    user_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    # Relación con User
    user = db.relationship('User', backref=db.backref('messages', lazy=True))

    def __repr__(self):
        return f'<Message {self.id} - Room {self.room_id} - User {self.user_id}>'

# Función para Crear un Usuario
def create_user(nombre, apellidos, email, contraseña, role='user', phone_number=None, sex=None, address=None):
    usuario = User(
        nombre=nombre,
        apellidos=apellidos,
        email=email,
        role=role,
        phone_number=phone_number,
        sex=sex,
        address=address
    )
    usuario.set_password(contraseña)
    db.session.add(usuario)
    db.session.commit()
    return usuario

# Función para Crear el Administrador
def crear_admin():
    admin_email = 'admin@lk.com'
    admin = User.query.filter_by(email=admin_email).first()
    if not admin:
        nombre = 'Admin'
        email = admin_email
        contraseña = 'admin123'  # **Cambia esto por una contraseña segura en producción**
        admin = User(
            nombre=nombre,
            email=email,
            role='admin'
        )
        admin.set_password(contraseña)
        db.session.add(admin)
        db.session.commit()
        print('Usuario administrador creado.')
    else:
        print('El administrador ya existe.')

# Funciones de Producto

def get_product_by_slug(slug):
    return Producto.query.filter_by(slug=slug).first()

def get_reseñas_por_producto(producto_id):
    return Reseña.query.filter_by(producto_id=producto_id).order_by(Reseña.fecha.desc()).all()

def get_productos_relacionados(categoria, producto_id):
    return Producto.query.filter(
        Producto.categoria == categoria,
        Producto.id != producto_id
    ).order_by(db.func.random()).limit(4).all()

def create_product(nombre, descripcion, precio, categoria, subcategoria, stock, imagen, vendedor_id):
    producto = Producto(
        nombre=nombre,
        descripcion=descripcion,
        precio=precio,
        categoria=categoria,
        subcategoria=subcategoria,
        stock=stock,
        imagen=imagen,
        vendedor_id=vendedor_id
    )
    producto.generate_slug()
    db.session.add(producto)
    db.session.commit()
    return producto

def add_reseña(producto_id, usuario_id, calificacion, comentario):
    nueva_reseña = Reseña(
        producto_id=producto_id,
        usuario_id=usuario_id,
        calificacion=calificacion,
        comentario=comentario
    )
    db.session.add(nueva_reseña)
    db.session.commit()
    return nueva_reseña

def obtener_productos_destacados():
    return Producto.query.order_by(db.func.random()).limit(5).all()

def obtener_productos_por_categoria(categoria):
    return Producto.query.filter_by(categoria=categoria).all()

def obtener_subcategorias(categoria):
    subcategorias = Producto.query.with_entities(Producto.subcategoria).filter_by(categoria=categoria).distinct().all()
    return [row.subcategoria for row in subcategorias if row.subcategoria]

def get_all_products():
    return Producto.query.all()

def get_product_by_id(producto_id):
    return Producto.query.get(producto_id)

def get_vendor_products(vendedor_id):
    return Producto.query.filter_by(vendedor_id=vendedor_id).all()

# Funciones de Canje de Puntos

def get_pending_redemptions():
    return CanjePendiente.query.filter_by(aprobado=0).join(User).all()

def approve_redemption(canje_id):
    canje = CanjePendiente.query.get(canje_id)
    if canje and canje.aprobado == 0:
        usuario = canje.usuario
        if usuario.puntos >= canje.puntos_canjear:
            usuario.puntos -= canje.puntos_canjear
            historial = HistorialPuntos(
                usuario_id=canje.usuario_id,
                tipo='canjeado',
                cantidad=canje.puntos_canjear
            )
            canje.aprobado = 1
            db.session.add(historial)
            db.session.commit()
            return True
    return False

def reject_redemption(canje_id):
    canje = CanjePendiente.query.get(canje_id)
    if canje and canje.aprobado == 0:
        canje.aprobado = -1
        db.session.commit()
        return True
    return False