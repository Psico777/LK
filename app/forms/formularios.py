# app/forms/formularios.py

import re
from flask_wtf import FlaskForm
from wtforms import (
    StringField, PasswordField, SubmitField,
    BooleanField, SelectField, TextAreaField,
    IntegerField, DecimalField
)
from flask_wtf.file import FileField, FileAllowed, FileRequired
from wtforms.validators import (
    DataRequired, Email, EqualTo,
    Length, ValidationError, NumberRange
)
from app.models.modelos import User, Producto  # Asegúrate de tener el modelo Producto



class RegistrationForm(FlaskForm):
    nombre = StringField('Nombres', validators=[DataRequired(), Length(min=2, max=80)])
    apellidos = StringField('Apellidos', validators=[DataRequired(), Length(min=2, max=120)])
    email = StringField('Correo Electrónico', validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField('Contraseña', validators=[
        DataRequired(),
        Length(min=6, message='La contraseña debe tener al menos 6 caracteres.')
    ])
    confirm_password = PasswordField('Confirmar Contraseña', validators=[
        DataRequired(),
        EqualTo('password', message='Las contraseñas deben coincidir.')
    ])
    phone_number = StringField('Número de Teléfono', validators=[Length(max=20)])
    sex = SelectField('Sexo', choices=[('', 'Seleccione'), ('M', 'Masculino'), ('F', 'Femenino'), ('O', 'Otro')])
    
    # Campos de Dirección
    pais = SelectField('País', choices=[('Perú', 'Perú')], default='Perú')
    region = SelectField('Región', choices=[], validators=[DataRequired()])
    provincia = SelectField('Provincia', choices=[], validators=[DataRequired()])
    ciudad = SelectField('Ciudad', choices=[], validators=[DataRequired()])
    direccion = StringField('Dirección', validators=[DataRequired(), Length(max=200)])
    referencia = StringField('Referencia', validators=[Length(max=200)])

    submit = SubmitField('Registrarse')

    def validate_password(self, field):
        password = field.data
        # Verificar al menos 6 caracteres, 2 números y 1 carácter especial
        if len(password) < 6:
            raise ValidationError('La contraseña debe tener al menos 6 caracteres.')
        if len(re.findall(r'\d', password)) < 2:
            raise ValidationError('La contraseña debe contener al menos 2 números.')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            raise ValidationError('La contraseña debe contener al menos 1 carácter especial.')

    def validate_email(self, field):
        if User.query.filter_by(email=field.data).first():
            raise ValidationError('El correo electrónico ya está registrado.')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField('Contraseña', validators=[DataRequired()])
    remember = BooleanField('Recordarme')
    submit = SubmitField('Iniciar Sesión')

class ReseñaForm(FlaskForm):
    calificacion = IntegerField(
        'Calificación',
        validators=[
            DataRequired(),
            NumberRange(min=1, max=5, message="La calificación debe estar entre 1 y 5")
        ]
    )
    comentario = TextAreaField(
        'Comentario',
        validators=[
            DataRequired(),
            Length(min=10, max=500)
        ]
    )
    submit = SubmitField('Enviar Reseña')

class JoinRoomForm(FlaskForm):
    room_name = StringField('Nombre de la Sala', validators=[DataRequired(), Length(min=2, max=100)])
    is_private = BooleanField('Privada')
    submit = SubmitField('Unirse a la Sala')

class ProductoForm(FlaskForm):
    nombre = StringField('Nombre del Producto', validators=[DataRequired(), Length(min=2, max=100)])
    descripcion = TextAreaField('Descripción', validators=[DataRequired(), Length(min=10, max=1000)])
    precio = DecimalField('Precio', places=2, rounding=None, validators=[DataRequired(), NumberRange(min=0.01)])
    categoria = SelectField('Categoría', choices=[
        ('fisico', 'Físico'),
        ('digital', 'Digital')
    ], validators=[DataRequired()])
    subcategoria = SelectField('Subcategoría', choices=[], validators=[DataRequired()])
    stock = IntegerField('Stock', validators=[DataRequired(), NumberRange(min=0)])
    imagen = FileField('Imagen del Producto', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Solo se permiten imágenes (jpg, jpeg, png, gif).')
    ])
    submit = SubmitField('Guardar Producto')

    def validate_nombre(self, nombre):
        # Validar que el nombre del producto sea único
        producto = Producto.query.filter_by(nombre=nombre.data).first()  # Corregido: Producto.query en lugar de User.query
        if producto:
            raise ValidationError('Ya existe un producto con este nombre. Por favor, elige otro.')