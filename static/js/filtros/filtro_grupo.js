function filtrarGrupos() {
    const input = document.getElementById('curso_input').value;
    const gruposBody = document.getElementById('grupos_body');

    fetch(`/filtrar_grupos?nombre=${input}`)
        .then(response => response.json())
        .then(data => {
            const { grupos, docentes } = data;
            gruposBody.innerHTML = grupos.map(grupo => `
                <tr>
                    <td class="w-1">${grupo.codigo_curso}</td>
                    <td>${grupo.ciclo}</td>
                    <td style="text-align: justify;">${grupo.nombre_curso}</td>
                    <td class="denominacion">${grupo.denominacion}</td> 
                    <td class="g" data-grupo-id="${grupo.grupo_id}">
                        <div class="select-container">
                            <input type="text" class="select-input" placeholder="Buscar docente" readonly>
                            <div id="${grupo.grupo_id}"class="select-dropdown">
                                <div class="filter-input-container">
                                    <input type="text" class="filter-input" placeholder="Filtrar docentes" oninput="filtrarDocentes('${grupo.grupo_id}')">
                                </div>
                                ${docentes.map(docente => `
                                    <label class="select-item">
                                        <input type="checkbox" id="${docente.dni_docente}" name="docente_${grupo.curso_id}" value="${docente.apellido_paterno} ${docente.apellido_materno} ${docente.nombre_docente}">
                                        ${docente.apellido_paterno} ${docente.apellido_materno} ${docente.nombre_docente}
                                    </label>
                                `).join('')}
                            </div>
                        </div>
                    </td>
                </tr>
            `).join('');

            inicializarSelects(); // Reinicializa los eventos de los selects después de cargar nuevos datos
        })
        .then(() => loadStatesFromLocalStorage())  // Asegura que esta función se llame después de que el DOM esté completamente construido
        .catch(error => console.error('Error fetching data: ', error));
}


function updateLocalStorage(dropdownList) {
    const groupId = dropdownList.closest('.select-dropdown').getAttribute('id');  // Usando id desde el contenedor
    const checkboxes = dropdownList.querySelectorAll('input[type="checkbox"]');
    const selectedDocentes = Array.from(checkboxes).filter(checkbox => checkbox.checked).map(checkbox => checkbox.id);

    let storedData = JSON.parse(localStorage.getItem('docentesAsignados')) || [];

    // Buscar el índice del grupo actual en el almacenamiento
    const index = storedData.findIndex(item => item && item[0] == groupId);

    if (selectedDocentes.length > 0) {
        const newData = [groupId, selectedDocentes];
        if (index === -1) {
            storedData.push(newData);  // Si no existe, agrega
        } else {
            storedData[index] = newData;  // Si existe, actualiza
        }
    } else {
        if (index !== -1) {
            storedData.splice(index, 1);  // Si no hay docentes seleccionados, elimina el grupo
        }
    }

    localStorage.setItem('docentesAsignados', JSON.stringify(storedData));
}



    function loadStatesFromLocalStorage() {
        const storedData = JSON.parse(localStorage.getItem('docentesAsignados'));
        if (storedData) {
            storedData.forEach(group => {
                const groupId = group[0];
                const docenteIds = group[1];
                const dropdown = document.getElementById(groupId);
                if (dropdown) {
                    docenteIds.forEach(docenteId => {
                        const checkbox = dropdown.querySelector(`input[type="checkbox"][id="${docenteId}"]`);
                        if (checkbox) {
                            checkbox.checked = true;
                        }
                    });
                    const searchInput = dropdown.closest('.select-container').querySelector('.select-input');
                    const checkboxes = dropdown.querySelectorAll('input[type="checkbox"]');
                    updateSearchInput(searchInput, checkboxes);
                }
            });
        }
    }


    function inicializarSelects() {
        const selectContainers = document.querySelectorAll('.select-container');
        
        selectContainers.forEach(container => {
            const searchInput = container.querySelector('.select-input');
            const filterInput = container.querySelector('.filter-input');
            const dropdownList = container.querySelector('.select-dropdown');
            const checkboxes = dropdownList.querySelectorAll('input[type="checkbox"]');

            searchInput.addEventListener('click', () => {
                dropdownList.classList.toggle('show');
            });

            filterInput.addEventListener('input', () => {
                const filterValue = filterInput.value.toLowerCase();
                checkboxes.forEach(checkbox => {
                    const label = checkbox.parentElement;
                    label.style.display = label.textContent.toLowerCase().includes(filterValue) ? '' : 'none';
                });
                updateSearchInput(searchInput, checkboxes);
            });

            checkboxes.forEach(checkbox => {
                checkbox.addEventListener('change', () => {
                    updateSearchInput(searchInput, checkboxes);
                    moveCheckedToTop(dropdownList);
                    updateLocalStorage(dropdownList);  // Confirma que esta función se está llamando
                });
            });

            updateSearchInput(searchInput, checkboxes);
        });
    }

    function updateSearchInput(searchInput, checkboxes) {
        const selectedValues = Array.from(checkboxes)
                                    .filter(checkbox => checkbox.checked)
                                    .map(checkbox => checkbox.value);
        searchInput.value = selectedValues.join(', ');
    }

    function moveCheckedToTop(dropdownList) {
        const checkboxes = dropdownList.querySelectorAll('input[type="checkbox"]');
        const checkedItems = Array.from(checkboxes).filter(checkbox => checkbox.checked).map(checkbox => checkbox.parentElement);
        const uncheckedItems = Array.from(checkboxes).filter(checkbox => !checkbox.checked).map(checkbox => checkbox.parentElement);

        // Append checked items first
        checkedItems.forEach(item => dropdownList.appendChild(item));
        // Then append unchecked items
        uncheckedItems.forEach(item => dropdownList.appendChild(item));
    }


