# newsletter_routes.py

from flask import Blueprint, request, jsonify, current_app
from app.models.modelos import NewsletterSubscriber, db
from flask_mail import Message
from app.extensions import mail
import re

newsletter_bp = Blueprint('newsletter', __name__, url_prefix='/newsletter')

@newsletter_bp.route('/suscribirse', methods=['POST'])
def suscribirse():
    data = request.get_json()
    current_app.logger.info(f'Recibido email: {data}')
    email = data.get('email', '').strip().lower()
    if not email:
        current_app.logger.warning('Correo no proporcionado')
        return jsonify({'success': False, 'message': 'Correo electrónico no proporcionado.'}), 400

    # Validar formato de email
    regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    if not re.match(regex, email):
        current_app.logger.warning(f'Formato inválido: {email}')
        return jsonify({'success': False, 'message': 'Formato de correo electrónico inválido.'}), 400

    # Verificar si el correo ya está registrado
    existing_subscriber = NewsletterSubscriber.query.filter_by(email=email).first()
    if existing_subscriber:
        current_app.logger.info(f'Correo ya registrado: {email}')
        return jsonify({'success': False, 'message': 'Este correo electrónico ya está suscrito.'}), 409

    # Añadir nuevo suscriptor
    new_subscriber = NewsletterSubscriber(email=email)
    db.session.add(new_subscriber)
    db.session.commit()
    current_app.logger.info(f'Suscriptor añadido: {email}')

    # Enviar correo
    try:
        msg = Message(
            '¡Gracias por suscribirte!',
            sender=current_app.config['MAIL_USERNAME'],
            recipients=[email]
        )
        msg.body = (
            "Hola,\n\n"
            "¡Gracias por suscribirte a nuestro boletín! Estaremos enviando las mejores ofertas y novedades directamente a tu correo.\n\n"
            "Equipo de LK Store"
        )
        mail.send(msg)
        current_app.logger.info(f'Correo enviado a: {email}')
    except Exception as e:
        current_app.logger.error(f'Error enviando correo a {email}: {e}')
        return jsonify({
            'success': True,
            'message': '¡Suscripción exitosa! Sin embargo, no pudimos enviar el correo de bienvenida.'
        }), 200

    return jsonify({'success': True, 'message': '¡Suscripción exitosa!'}), 200