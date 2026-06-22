# app/routes/chat_routes.py

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    jsonify
)
from flask_login import login_required, current_user
from flask_socketio import emit, join_room, leave_room
from app.extensions import socketio, connected_users
from app.models.modelos import (
    Room,
    Message,
    User,
    PrivateConversation,
    PrivateMessage,
    db
)
from app.forms.formularios import JoinRoomForm

chat_bp = Blueprint('chat', __name__, url_prefix='/chat')


def get_user_sid(user_id):
    """
    Obtiene el Session ID (SID) de SocketIO para un usuario dado su ID.

    Args:
        user_id (int): ID del usuario.

    Returns:
        str or None: SID del usuario si está conectado, de lo contrario None.
    """
    return connected_users.get(user_id)


@chat_bp.route('/', methods=['GET', 'POST'])
@login_required
def chat():
    """
    Ruta principal del chat que permite a los usuarios unirse a salas públicas.

    Methods:
        GET: Renderiza la página de chat con las salas disponibles.
        POST: Procesa el formulario para unirse o crear una sala.
    """
    form = JoinRoomForm()
    if form.validate_on_submit():
        room_name = form.room_name.data.strip()
        is_private = form.is_private.data
        room = Room.query.filter_by(name=room_name).first()
        if not room:
            room = Room(name=room_name, is_private=is_private, owner_id=current_user.id)
            db.session.add(room)
            db.session.commit()
            flash(f'Sala "{room_name}" creada exitosamente.', 'success')
        session['room'] = room.name
        return redirect(url_for('chat.room', room_name=room.name))

    # Obtener todas las salas públicas
    public_rooms = Room.query.filter_by(is_private=False).all()

    # Obtener conversaciones privadas recientes
    recent_conversations = PrivateConversation.query.filter(
        (PrivateConversation.user1_id == current_user.id) |
        (PrivateConversation.user2_id == current_user.id)
    ).order_by(PrivateConversation.id.desc()).limit(5).all()

    # Extraer usuarios de las conversaciones recientes
    recent_contacts = [
        {
            'conversation_id': conversation.id,
            'user': conversation.user2 if conversation.user1_id == current_user.id else conversation.user1
        }
        for conversation in recent_conversations
    ]

    # Obtener todos los usuarios excepto el actual para el buscador
    users = User.query.filter(User.id != current_user.id).all()

    return render_template(
        'chat.html',
        form=form,
        public_rooms=public_rooms,
        recent_contacts=recent_contacts,
        users=users
    )


@chat_bp.route('/<room_name>')
@login_required
def room(room_name):
    """
    Ruta para acceder a una sala específica de chat público.

    Args:
        room_name (str): Nombre de la sala.

    Returns:
        Renderiza la plantilla 'room.html' con los mensajes de la sala.
    """
    room = Room.query.filter_by(name=room_name).first_or_404()
    messages = Message.query.filter_by(room_id=room.id).order_by(Message.timestamp.asc()).all()
    return render_template('room.html', room=room, messages=messages)


@chat_bp.route('/search_users', methods=['GET'])
@login_required
def search_users():
    """
    Ruta para buscar usuarios por nombre o apellido.

    Args:
        q (str): Término de búsqueda.

    Returns:
        JSON: Lista de usuarios que coinciden con el término de búsqueda.
    """
    query = request.args.get('q', '').strip()
    if query:
        users = User.query.filter(
            (User.nombre.ilike(f'%{query}%')) |
            (User.apellidos.ilike(f'%{query}%'))
        ).all()
        results = [
            {'label': f"{user.nombre} {user.apellidos}", 'value': f"{user.nombre} {user.apellidos}", 'id': user.id}
            for user in users
        ]
    else:
        results = []
    return jsonify(results)


@chat_bp.route('/private_chat', methods=['GET'])
@login_required
def private_chat_route():
    """
    Ruta para iniciar una conversación privada basada en el nombre del usuario o redirigir a una conversación específica.

    Args:
        user_name (str): Nombre del usuario con quien iniciar la conversación.
        conversation_id (int): ID de la conversación privada.

    Returns:
        Redirige a la conversación privada existente o crea una nueva.
    """
    conversation_id = request.args.get('conversation_id')
    if conversation_id:
        # Redirigir directamente a la conversación privada
        return redirect(url_for('chat.private_chat', conversation_id=conversation_id))

    user_name = request.args.get('user_name', '').strip()
    if user_name:
        # Buscar usuarios cuyo nombre contenga el término de búsqueda (case-insensitive)
        user = User.query.filter(User.nombre.ilike(f'%{user_name}%')).first()
        if user:
            if user.id == current_user.id:
                flash('No puedes iniciar un chat privado contigo mismo.', 'warning')
                return redirect(url_for('chat.chat'))
            # Verificar si ya existe una conversación
            conversation = PrivateConversation.query.filter(
                ((PrivateConversation.user1_id == current_user.id) & (PrivateConversation.user2_id == user.id)) |
                ((PrivateConversation.user1_id == user.id) & (PrivateConversation.user2_id == current_user.id))
            ).first()
            if not conversation:
                conversation = PrivateConversation(user1_id=current_user.id, user2_id=user.id)
                db.session.add(conversation)
                db.session.commit()
                flash(f'Conversación privada iniciada con {user.nombre} {user.apellidos}.', 'success')
            return redirect(url_for('chat.private_chat', conversation_id=conversation.id))
        else:
            flash('No se encontró ningún usuario con ese nombre.', 'danger')
            return redirect(url_for('chat.chat'))
    else:
        flash('Por favor, ingresa un nombre para buscar.', 'warning')
        return redirect(url_for('chat.chat'))


@chat_bp.route('/private/<int:conversation_id>')
@login_required
def private_chat(conversation_id):
    """
    Ruta para acceder a una conversación privada específica.

    Args:
        conversation_id (int): ID de la conversación privada.

    Returns:
        Renderiza la plantilla 'private_chat.html' con los mensajes de la conversación.
    """
    conversation = PrivateConversation.query.get_or_404(conversation_id)
    if current_user.id not in [conversation.user1_id, conversation.user2_id]:
        flash('No tienes permiso para acceder a esta conversación.', 'danger')
        return redirect(url_for('chat.chat'))

    messages = PrivateMessage.query.filter_by(conversation_id=conversation.id).order_by(PrivateMessage.timestamp.asc()).all()

    # Obtener el otro usuario en la conversación
    other_user = conversation.user2 if conversation.user1_id == current_user.id else conversation.user1

    return render_template(
        'private_chat.html',
        conversation=conversation,
        messages=messages,
        other_user=other_user
    )


@socketio.on('join')
def handle_join(data):
    """
    Evento SocketIO para que un usuario se una a una sala pública.

    Args:
        data (dict): Contiene el nombre de la sala.
    """
    room = data.get('room')
    if room:
        join_room(room)
        emit('status', {'msg': f"{current_user.nombre} ha entrado a la sala."}, room=room)
    else:
        emit('error', {'msg': 'Nombre de sala no proporcionado.'})


@socketio.on('leave')
def handle_leave(data):
    """
    Evento SocketIO para que un usuario abandone una sala pública.

    Args:
        data (dict): Contiene el nombre de la sala.
    """
    room = data.get('room')
    if room:
        leave_room(room)
        emit('status', {'msg': f"{current_user.nombre} ha salido de la sala."}, room=room)
    else:
        emit('error', {'msg': 'Nombre de sala no proporcionado.'})


@socketio.on('message')
def handle_message(data):
    """
    Evento SocketIO para manejar el envío de mensajes en una sala pública.

    Args:
        data (dict): Contiene el nombre de la sala y el mensaje.
    """
    room = data.get('room')
    msg = data.get('msg')
    if room and msg:
        room_obj = Room.query.filter_by(name=room).first()
        if room_obj:
            new_message = Message(
                room_id=room_obj.id,
                user_id=current_user.id,
                content=msg.strip()
            )
            db.session.add(new_message)
            db.session.commit()
            emit('message', {'msg': f"{current_user.nombre}: {msg}"}, room=room)
        else:
            emit('error', {'msg': 'Sala no encontrada.'})
    else:
        emit('error', {'msg': 'Datos de mensaje o sala incompletos.'})


@socketio.on('join_private')
def handle_join_private(data):
    """
    Evento SocketIO para que un usuario se una a una conversación privada.

    Args:
        data (dict): Contiene el ID de la conversación.
    """
    conversation_id = data.get('conversation_id')
    if conversation_id:
        conversation = PrivateConversation.query.get(conversation_id)
        if conversation and current_user.id in [conversation.user1_id, conversation.user2_id]:
            room = f'private_{conversation_id}'
            join_room(room)
            emit('status', {'msg': f"{current_user.nombre} ha entrado al chat privado."}, room=room)
        else:
            emit('error', {'msg': 'Conversación no válida o sin permiso.'})
    else:
        emit('error', {'msg': 'ID de conversación no proporcionado.'})


@socketio.on('private_message')
def handle_private_message(data):
    """
    Evento SocketIO para manejar el envío de mensajes en una conversación privada.

    Args:
        data (dict): Contiene el ID del destinatario, el mensaje y el ID de la conversación.
    """
    recipient_id = data.get('recipient_id')
    message_text = data.get('message')
    conversation_id = data.get('conversation_id')

    if not all([recipient_id, message_text, conversation_id]):
        emit('error', {'msg': 'Datos incompletos para enviar el mensaje privado.'})
        return

    # Verificar que la conversación exista y que el usuario tenga acceso
    conversation = PrivateConversation.query.get(conversation_id)
    if not conversation or (current_user.id not in [conversation.user1_id, conversation.user2_id]):
        emit('error', {'msg': 'Conversación no válida o sin permiso.'})
        return

    # Guardar el mensaje en la base de datos
    new_message = PrivateMessage(
        conversation_id=conversation_id,
        sender_id=current_user.id,
        content=message_text.strip()
    )
    db.session.add(new_message)
    db.session.commit()

    # Emitir el mensaje al destinatario
    recipient_sid = get_user_sid(recipient_id)
    if recipient_sid:
        room = f'private_{conversation_id}'
        emit('new_private_message', {
            'sender_id': current_user.id,
            'message': message_text,
            'conversation_id': conversation_id
        }, room=room)
    else:
        emit('status', {'msg': 'El destinatario no está conectado.'})