document.addEventListener('DOMContentLoaded', function() {
    const selectContainers = document.querySelectorAll('.select-container');
    const form = document.getElementById('formCargaLectiva');
    const hiddenInput = document.getElementById('docentesAsignados');

    // Cargar los valores guardados en localStorage al iniciar
    if (!localStorage.getItem('docentesAsignados')) {
        fetchCursosFromDB();
    } else {
        selectContainers.forEach(function(container) {
            loadSelectedValues(container);
        });
    }

    selectContainers.forEach(function(container) {
        const grupoId = container.parentElement.id;
        const checkboxes = container.querySelectorAll('input[type="checkbox"]');

        // Guardar los valores seleccionados en localStorage al cambiar el estado de un checkbox
        checkboxes.forEach(function(checkbox) {
            checkbox.addEventListener('change', function() {
                saveSelectedValues(container, grupoId, checkboxes);
            });
        });
    });

    function saveSelectedValues(container, grupoId, checkboxes) {
        const selectedDni = Array.from(checkboxes).filter(checkbox => checkbox.checked).map(checkbox => checkbox.id);
        updateLocalStorage(grupoId, selectedDni);
        updateSearchInput(container, checkboxes);
    }

    function loadSelectedValues(container) {
        const grupoId = container.parentElement.id;
        const checkboxes = container.querySelectorAll('input[type="checkbox"]');
        const docentesAsignados = JSON.parse(localStorage.getItem('docentesAsignados')) || [];
        const grupoIndex = docentesAsignados.findIndex(g => g[0] == grupoId);

        if (grupoIndex > -1) {
            const selectedDnis = docentesAsignados[grupoIndex][1];
            checkboxes.forEach(checkbox => {
                checkbox.checked = selectedDnis.includes(checkbox.id);
            });
        }
        updateSearchInput(container, checkboxes);
    }

    function updateSearchInput(container, checkboxes) {
        const searchInput = container.querySelector('.select-input');
        const selectedValues = Array.from(checkboxes).filter(checkbox => checkbox.checked).map(checkbox => checkbox.value);
        searchInput.value = selectedValues.join(', ');
    }

    function updateLocalStorage(grupoId, selectedDni) {
        let docentesAsignados = JSON.parse(localStorage.getItem('docentesAsignados')) || [];
        const grupoIndex = docentesAsignados.findIndex(item => item[0] == grupoId);

        if (grupoIndex > -1) {
            docentesAsignados[grupoIndex][1] = selectedDni;
        } else {
            docentesAsignados.push([grupoId, selectedDni]);
        }

        localStorage.setItem('docentesAsignados', JSON.stringify(docentesAsignados));
    }

    form.addEventListener('submit', function(event) {
        const docentesAsignados = localStorage.getItem('docentesAsignados');
        hiddenInput.value = docentesAsignados;
    });

    document.querySelectorAll('.eliminarLocalStorageDocentesAsignados').forEach(button => {
        button.addEventListener('click', function() {
            setTimeout(function() {
                localStorage.removeItem('docentesAsignados');
            }, 5); // 2000 milisegundos = 2 segundos
        });
    });
    

    function fetchCursosFromDB() {
        fetch('/api/docente_grupo?semestre=2024&escuela=1')
            .then(response => response.json())
            .then(data => {
                const docentesGrupo = {};
                data.forEach(item => {
                    const [grupoId, dni_docente] = item;
                    if (!docentesGrupo[grupoId]) {
                        docentesGrupo[grupoId] = [dni_docente];
                    } else {
                        docentesGrupo[grupoId].push(dni_docente);
                    }
                });
                const formattedData = Object.entries(docentesGrupo).map(([grupoId, dni_docentes]) => [parseInt(grupoId), dni_docentes]);
                localStorage.setItem('docentesAsignados', JSON.stringify(formattedData));
                selectContainers.forEach(function(container) {
                    loadSelectedValues(container);
                });
            })
            .catch(error => console.error('Error fetching docentesGrupo:', error));
    }
    
});
