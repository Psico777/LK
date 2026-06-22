import sqlite3
from flask import current_app, g
import os

def get_db():
    """
    Conecta con la base de datos SQLite especificada en la configuración de la app.
    Usa un pool de conexiones a través de `g` para evitar múltiples conexiones por solicitud.
    """
    if 'db' not in g:
        db_path = '/storage/emulated/0/LK/app/db/clientes.db'  # Ruta absoluta a clientes.db
        if not os.path.exists(db_path):
            raise RuntimeError(f"El archivo de base de datos no existe: {db_path}")
        g.db = sqlite3.connect(db_path, detect_types=sqlite3.PARSE_DECLTYPES)
        g.db.row_factory = sqlite3.Row  # Permite acceso a columnas por nombre

    return g.db


def close_db(e=None):
    """
    Cierra la conexión a la base de datos si existe.
    """
    db = g.pop('db', None)

    if db is not None:
        db.close()