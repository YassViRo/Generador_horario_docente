document.addEventListener('DOMContentLoaded', function() {
    const checkboxPrincipal = document.getElementById('todos-docentes');
    const botonBuscarHorarios = document.getElementById('buscar-horarios-docentes');
    const botonCancelar = document.getElementById('limpiar_local');
    const semestreSelector = document.getElementById('id_semestre');
    const botonBuscarDocentes = document.querySelector('.boton-mostrar');

    cargarEstado();
    addEventListenersToCheckboxes();

    checkboxPrincipal.addEventListener('change', () => toggleAllChecks(checkboxPrincipal));
    botonBuscarHorarios.addEventListener('click', buscarHorariosDocentes);
    botonCancelar.addEventListener('click', () => {
        const semestre = semestreSelector.value;
        localStorage.removeItem(`docentesSeleccionados_${semestre}`); // Eliminar el elemento del Local Storage
        cargarEstado(); // Volver a cargar el estado para reflejar los cambios
        updateButtonState(); // Actualizar el estado del botón
    });
    botonBuscarDocentes.addEventListener('click', filtrarDocentesbutton);

    updateButtonState();
});

function toggleAllChecks(source) {
    document.querySelectorAll('.docentesselec').forEach(checkbox => {
        if (!checkbox.disabled) {
            checkbox.checked = source.checked;
            guardarEstado(checkbox);
        }
    });
    updateButtonState();
}

function addEventListenersToCheckboxes() {
    document.querySelectorAll('.docentesselec').forEach(checkbox => {
        checkbox.addEventListener('change', () => {
            guardarEstado(checkbox);
            updateToggleAllChecksState();
        });
    });
}

function guardarEstado(checkbox) {
    const semestre = document.getElementById('id_semestre').value;
    const checkboxId = checkbox.parentNode.parentNode.id;
    let docentesSeleccionados = JSON.parse(localStorage.getItem(`docentesSeleccionados_${semestre}`)) || [];

    if (checkbox.checked) {
        if (!docentesSeleccionados.includes(checkboxId)) {
            docentesSeleccionados.push(checkboxId);
        }
    } else {
        docentesSeleccionados = docentesSeleccionados.filter(id => id !== checkboxId);
    }

    localStorage.setItem(`docentesSeleccionados_${semestre}`, JSON.stringify(docentesSeleccionados));
    updateButtonState();
}

function cargarEstado() {
    const semestre = document.getElementById('id_semestre').value;
    const docentesSeleccionados = JSON.parse(localStorage.getItem(`docentesSeleccionados_${semestre}`)) || [];
    document.querySelectorAll('.docentesselec').forEach(checkbox => {
        const checkboxId = checkbox.parentNode.parentNode.id;
        checkbox.checked = docentesSeleccionados.includes(checkboxId);
    });
    updateToggleAllChecksState();
}

function updateToggleAllChecksState() {
    document.getElementById('todos-docentes').checked = Array.from(document.querySelectorAll('.docentesselec')).every(chk => chk.checked);
}

function updateButtonState() {
    const semestre = document.getElementById('id_semestre').value;
    const botonBuscarHorarios = document.getElementById('buscar-horarios-docentes');
    const docentesSeleccionados = JSON.parse(localStorage.getItem(`docentesSeleccionados_${semestre}`)) || [];

    botonBuscarHorarios.disabled = docentesSeleccionados.length === 0;
}

function buscarHorariosDocentes() {
    const semestre = document.getElementById('id_semestre').value;
    const docentesSeleccionados = JSON.parse(localStorage.getItem(`docentesSeleccionados_${semestre}`)) || [];

    fetch('/visualizar_descarga', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ dnis: docentesSeleccionados, semestre : semestre }),
    })
    .then(response => response.text())
    .then(html => {
        document.open();
        document.write(html);
        document.close();
    })
    .catch((error) => {
        console.error('Error:', error);
    });
}

function limpiarSeleccion() {
    const semestre = document.getElementById('id_semestre').value;
    localStorage.removeItem(`docentesSeleccionados_${semestre}`);
    cargarEstado();
    updateButtonState();
}
