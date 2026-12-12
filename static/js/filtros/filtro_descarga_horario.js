function filtrarDocentesbutton() {
    let input = document.getElementById('docente_input').value;
    let codigoSemestre = document.getElementById('id_semestre').value;
    let docentesBody = document.getElementById('docentes_body');

    let url = `/filtrar_docentes?codigo_semestre=${codigoSemestre}`;

    if (input) {
        url += `&nombre=${input}`;
    }

    fetch(url)
        .then(response => response.json())
        .then(data => {
            docentesBody.innerHTML = ''; // Limpiar resultados anteriores
            data.forEach((docente, index) => {
                let row = `<tr id="${docente.dni}">
                            <td>${index + 1}</td>
                            <td style="text-align: start">${docente.nombre}</td>
                            <td>${docente.estado}</td>
                            <td><input class="docentesselec" type="checkbox" ${docente.estado === "Sin carga" ? "disabled" : ""}></td>
                        </tr>`;
                docentesBody.insertAdjacentHTML('beforeend', row);
            });

            // Agregar eventos a los nuevos checkboxes
            addEventListenersToCheckboxes();
            // Cargar el estado de los checkboxes después de buscar
            cargarEstadoBusqueda();
        })
        .catch(error => console.error('Error:', error));

    if (input === '') {
        window.location.href = `/descargar_horario?id_semestre=${codigoSemestre}`;
    }
}

function cargarEstadoBusqueda() {
    const semestre = document.getElementById('id_semestre').value;
    const docentesSeleccionados = JSON.parse(localStorage.getItem(`docentesSeleccionados_${semestre}`)) || [];
    document.querySelectorAll('.docentesselec').forEach(checkbox => {
        const checkboxId = checkbox.parentNode.parentNode.id;
        checkbox.checked = docentesSeleccionados.includes(checkboxId);
    });
    updateToggleAllChecksState();
}
