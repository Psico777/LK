# run.py

from app import create_app
from app.extensions import socketio  # Importa socketio desde extensions.py

app = create_app()

if __name__ == '__main__':
    # Crear el usuario administrador dentro de un contexto de aplicación
    with app.app_context():
        from app.models.modelos import crear_admin
        crear_admin()
    # Usa socketio.run en lugar de app.run para soportar SocketIO de
    socketio.run(app, host='0.0.0.0', port=8000, debug=True, allow_unsafe_werkzeug=True)