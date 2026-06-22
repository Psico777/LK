# app/__init__.py

import logging
from logging.handlers import RotatingFileHandler
import os

from flask import Flask
from config import Config
from itsdangerous import URLSafeTimedSerializer
from .extensions import login_manager, mail, db, socketio, init_extensions  # Importa las extensiones
from flask_migrate import Migrate

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Define el serializador después de cargar la configuración
    serializer = URLSafeTimedSerializer(app.config['SECRET_KEY'])

    # Configurar logging
    if not app.debug:
        if not os.path.exists('logs'):
            os.mkdir('logs')
        file_handler = RotatingFileHandler('logs/error.log', maxBytes=10240, backupCount=10)
        file_handler.setLevel(logging.ERROR)
        formatter = logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        )
        file_handler.setFormatter(formatter)
        app.logger.addHandler(file_handler)

    # Inicializar extensiones
    init_extensions(app)  # Inicializa todas las extensiones (LoginManager, Mail, SQLAlchemy, SocketIO)

    # Inicializar Flask-Migrate
    migrate = Migrate(app, db)

    # Registrar Blueprints después de inicializar extensiones
    from .routes.main_routes import main_bp
    from .routes.usuarios import usuarios_bp  # Cambio aquí
    from .routes.productos import productos_bp
    from .routes.chat_routes import chat_bp
    from .routes.newsletter_routes import newsletter_bp
    from .routes.admin_routes import admin_bp
    from .routes.vendedor_routes import vendedor_bp
    from .routes.venta_routes import venta_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(usuarios_bp)
    app.register_blueprint(productos_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(vendedor_bp, url_prefix='/vendedor')
    app.register_blueprint(venta_bp, url_prefix='/venta')
    app.register_blueprint(newsletter_bp, url_prefix='/newsletter')
    # Asignar objetos al Blueprint si es necesario
    main_bp.mail = mail
    main_bp.serializer = serializer  # Asigna el serializador al Blueprint

    # Configurar Flask-Login user_loader aquí para evitar dependencias circulares
    from .models.modelos import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    return app