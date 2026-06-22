# test_app.py

from flask import Flask
from app.db import get_db, close_db, init_db_app
from app.extensions import init_extensions

def create_test_app():
    app = Flask(__name__)
    app.config.from_object('config.Config')

    # Inicializar extensiones
    init_extensions(app)

    # Inicializar la base de datos
    init_db_app(app)

    @app.route('/')
    def index():
        db = get_db()
        user = db.execute('SELECT * FROM usuarios LIMIT 1').fetchone()
        return f"Usuario: {user['nombre']}" if user else "No hay usuarios."

    return app

if __name__ == '__main__':
    test_app = create_test_app()
    test_app.run(debug=True)