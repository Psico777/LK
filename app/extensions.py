# app/extensions.py

from flask_login import LoginManager, current_user
from flask_mail import Mail
from flask_sqlalchemy import SQLAlchemy
from flask_socketio import SocketIO
from flask import request
from flask_migrate import Migrate  # Importa Flask-Migrate

login_manager = LoginManager()
mail = Mail()
db = SQLAlchemy()
socketio = SocketIO()
migrate = Migrate()  # Inicializa Migrate
connected_users = {}  # Diccionario para almacenar los SIDs de los usuarios conectados

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@socketio.on('connect')
def handle_connect():
    if current_user.is_authenticated:
        connected_users[current_user.id] = request.sid
        print(f"Usuario conectado: {current_user.id} - SID: {request.sid}")
    else:
        print("Usuario no autenticado intentó conectarse.")
        return False  # Rechaza la conexión

@socketio.on('disconnect')
def handle_disconnect():
    if current_user.is_authenticated:
        connected_users.pop(current_user.id, None)
        print(f"Usuario desconectado: {current_user.id}")

def init_extensions(app):
    # Configurar Flask-Login
    login_manager.init_app(app)
    login_manager.login_view = 'usuarios.login'  
    login_manager.login_message_category = 'info'

    # Configurar Flask-Mail
    mail.init_app(app)

    # Configurar Flask-SQLAlchemy
    db.init_app(app)

    # Configurar Flask-Migrate
    migrate.init_app(app, db)

    # Configurar Flask-SocketIO
    socketio.init_app(app, manage_session=False)