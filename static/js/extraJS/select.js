document.addEventListener('DOMContentLoaded', function() {
    const selectContainers = document.querySelectorAll('.select-container');

    selectContainers.forEach(function(container, index) {
        const searchInput = container.querySelector('.select-input');
        const filterInput = container.querySelector('.filter-input');
        const dropdownList = container.querySelector('.select-dropdown');
        const checkboxes = dropdownList.querySelectorAll('input[type="checkbox"]');
        
        // Mostrar/Ocultar la lista desplegable al hacer clic en el input principal
        searchInput.addEventListener('click', function() {
            dropdownList.classList.toggle('show');
        });

        // Filtrar los checkboxes según el texto ingresado en el input de filtro
        filterInput.addEventListener('input', function() {
            const filterValue = filterInput.value.toLowerCase();
            checkboxes.forEach(function(checkbox) {
                const label = checkbox.parentElement;
                if (label.textContent.toLowerCase().includes(filterValue)) {
                    label.style.display = '';
                } else {
                    label.style.display = 'none';
                }
            });
        });

        // Actualizar el input principal con los valores seleccionados
        checkboxes.forEach(function(checkbox) {
            checkbox.addEventListener('change', function() {
                updateSearchInput();
                moveCheckedToTop();
            });
        });

        // Función para actualizar el input principal con los valores seleccionados
        function updateSearchInput() {
            const selectedValues = [];
            checkboxes.forEach(function(checkbox) {
                if (checkbox.checked) {
                    selectedValues.push(checkbox.value);
                }
            });
            searchInput.value = selectedValues.join(', ');
        }

        // Función para mover los elementos seleccionados al inicio de la lista
        function moveCheckedToTop() {
            const checkedItems = [];
            const uncheckedItems = [];
            checkboxes.forEach(function(checkbox) {
                const label = checkbox.parentElement;
                if (checkbox.checked) {
                    checkedItems.push(label);
                } else {
                    uncheckedItems.push(label);
                }
            });
            // Append checked items first
            checkedItems.forEach(function(item) {
                dropdownList.appendChild(item);
            });
            // Then append unchecked items
            uncheckedItems.forEach(function(item) {
                dropdownList.appendChild(item);
            });
        }
        
        // Cerrar el dropdown si se hace clic fuera de él
        document.addEventListener('click', function(event) {
            if (!dropdownList.contains(event.target) && event.target !== searchInput) {
                dropdownList.classList.remove('show');
            }
        });
    });
});
