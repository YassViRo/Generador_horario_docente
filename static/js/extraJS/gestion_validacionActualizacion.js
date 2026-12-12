if (typeof alertShown === 'undefined') {
    var alertShown = false;
}

function showAlert(containerId, message, type) {
    const alertContainer = document.getElementById(containerId);
    if (alertContainer.querySelector('.alert')) {
        return; // Salir de la función si ya hay una alerta
    }
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.role = 'alert';
    alertDiv.innerHTML = `
        ${message}
    `;
    alertContainer.appendChild(alertDiv);

    setTimeout(function () {
        alertDiv.classList.remove('show');
        alertDiv.classList.add('fade');
        alertDiv.remove();
    }, 2000);
}

function removeAllRedDivs() {
    const redDivs = document.querySelectorAll('.red-div');
    redDivs.forEach(function (redDiv) {
        redDiv.remove();
    });
}

document.getElementById('addButton').addEventListener('click', function () {
    // Eliminar todos los divs rojos existentes
    removeAllRedDivs();

    // Obtener valores seleccionados
    const dia = document.getElementById('dia_select').value;
    const horaInicio = document.getElementById('start-time').value;
    const horaFin = document.getElementById('end-time').value;
    const curso = document.getElementById('curso').value; // Obtener el valor del curso

    if (!dia || !horaInicio || !horaFin || !curso) {
        if (!alertShown) {
            showAlert('alert-container','Por favor, seleccione todos los campos.', 'warning');
            alertShown = true;
        }
        return;
    }

    // Selector para la celda donde se desea agregar el div
    const celdas = document.querySelectorAll(`.td-contenido-ambiente[data-dia="${dia}"]`);
    let ocupado = false;

    // Verificar si alguna celda está ocupada
    for (let i = 0; i < celdas.length; i++) {
        const celda = celdas[i];
        const horaCelda = celda.getAttribute('data-hora');
        if (horaCelda >= horaInicio && horaCelda < horaFin) {
            const disponibilidad = celda.querySelector('.disponibilidad-celda-ambiente');
            if (disponibilidad) {
                const spanNombreCurso = disponibilidad.querySelector('.nombreCurso');
                if (spanNombreCurso && spanNombreCurso.textContent === curso) {
                    ocupado = false; // Permitir agregar si el curso coincide
                    break;
                } else {
                    ocupado = true;
                    break; // Salir del bucle si se encuentra una celda ocupada con un curso diferente
                }
            }
        }
    }

    if (ocupado) {
        if (!alertShown) {
            showAlert('alert-container','El espacio ya está ocupado.', 'danger');
            document.getElementById('btnActualizar').disabled = true;
            alertShown = true;
        }
    } else {
        let divsAsignados = false;
        celdas.forEach(function (celda) {
            const horaCelda = celda.getAttribute('data-hora');
            document.getElementById('btnActualizar').disabled = false;
            if (horaCelda >= horaInicio && horaCelda < horaFin) {
                const redDiv = celda.querySelector('.red-div');
                if (!redDiv) {
                    const newRedDiv = document.createElement('div');
                    newRedDiv.className = 'red-div';
                    celda.appendChild(newRedDiv);
                    divsAsignados = true; // Marcar que se ha asignado al menos un div
                }
            } else {
                const redDiv = celda.querySelector('.red-div');
                if (redDiv) {
                    celda.removeChild(redDiv);
                }
            }
        });

        if (divsAsignados) {
            showAlert('alert-container','Horario asignado correctamente.', 'success'); // Mostrar alerta de éxito
        }
        alertShown = false; // Resetear la bandera si la operación fue exitosa
    }
});
