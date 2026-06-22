// app/static/js/chat_search_autocomplete.js

document.addEventListener('DOMContentLoaded', () => {
    const userSearchInput = document.getElementById('user-search');

    if (userSearchInput) {
        // Inicializar jQuery UI Autocomplete
        $(userSearchInput).autocomplete({
            source: function(request, response) {
                $.ajax({
                    url: "/chat/search_users",
                    dataType: "json",
                    data: {
                        q: request.term
                    },
                    success: function(data) {
                        response(data);
                    },
                    error: function(xhr, status, error) {
                        console.error('Error fetching autocomplete data:', error);
                        response([]);
                    }
                });
            },
            minLength: 2,
            select: function(event, ui) {
                // Redirigir a la conversación privada seleccionada
                if (ui.item && ui.item.id) {
                    window.location.href = `/chat/private_chat?conversation_id=${ui.item.id}`;
                }
            },
            focus: function(event, ui) {
                // Prevenir que el valor del input se actualice al navegar con el teclado
                event.preventDefault();
                $(this).val(ui.item.label);
            },
            response: function(event, ui) {
                if (!ui.content.length) {
                    // Mostrar un mensaje si no hay resultados
                    ui.content.push({
                        label: "No se encontraron usuarios.",
                        value: ""
                    });
                }
            }
        });
    } else {
        console.error('Elemento #user-search no encontrado en el DOM.');
    }
});