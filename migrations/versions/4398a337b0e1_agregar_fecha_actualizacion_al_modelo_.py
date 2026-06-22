"""Agregar fecha_actualizacion al modelo User

Revision ID: 4398a337b0e1
Revises:
Create Date: 2024-12-06 11:44:12.917186

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '4398a337b0e1'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # 1. Añadir la columna 'fecha_actualizacion' sin valor por defecto, nullable=True
    op.add_column('usuarios', sa.Column('fecha_actualizacion', sa.DateTime(), nullable=True))
    
    # 2. Actualizar filas existentes para que 'fecha_actualizacion' no sea NULL
    op.execute("UPDATE usuarios SET fecha_actualizacion = CURRENT_TIMESTAMP WHERE fecha_actualizacion IS NULL")
    
    # 3. (Eliminado) Cambiar la columna para que no permita NULLs
    # op.alter_column('usuarios', 'fecha_actualizacion', nullable=False)


def downgrade():
    # Eliminar la columna 'fecha_actualizacion'
    op.drop_column('usuarios', 'fecha_actualizacion')