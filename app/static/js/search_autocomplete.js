// app/static/js/search_autocomplete.js

// app/static/js/search_autocomplete.js

document.addEventListener('DOMContentLoaded', () => {
    const searchInput = document.getElementById('search-input');
    const autocompleteList = document.getElementById('autocomplete-list');

    if (searchInput && autocompleteList) {
        searchInput.addEventListener('input', function () {
            const query = this.value;
            console.log(`Input changed: ${query}`); // Depuración

            if (!query) {
                autocompleteList.innerHTML = '';
                return;
            }

            fetch(`/productos/autocomplete?q=${encodeURIComponent(query)}`)
                .then(response => {
                    if (!response.ok) {
                        throw new Error(`HTTP error! status: ${response.status}`);
                    }
                    return response.json();
                })
                .then(data => {
                    console.log('Autocomplete data:', data); // Depuración
                    autocompleteList.innerHTML = '';
                    data.forEach(item => {
                        const div = document.createElement('div');
                        div.classList.add('autocomplete-item');
                        div.textContent = item;
                        div.addEventListener('click', () => {
                            searchInput.value = item;
                            autocompleteList.innerHTML = '';
                        });
                        autocompleteList.appendChild(div);
                    });
                })
                .catch(error => {
                    console.error('Error fetching autocomplete data:', error);
                });
        });

        document.addEventListener('click', function (e) {
            if (e.target !== searchInput) {
                autocompleteList.innerHTML = '';
            }
        });
    } else {
        console.error('Elementos de autocompletado no encontrados en el DOM.');
    }
});