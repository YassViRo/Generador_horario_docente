function filtrarDocentes(inputId, resultadosId, url) {
    var terminoBusqueda = document.getElementById(inputId).value;
    var solicitud = new XMLHttpRequest();
    var fullUrl = url + '?query=' + encodeURIComponent(terminoBusqueda) + '&tipo=docentes';

    solicitud.open('GET', fullUrl, true);
    solicitud.onreadystatechange = function () {
        if (solicitud.readyState === 4 && solicitud.status === 200) {
            try {
                var listaDocentes = JSON.parse(solicitud.responseText);
                console.log(listaDocentes)
                var contenedorResultados = document.getElementById(resultadosId);
                contenedorResultados.innerHTML = '';

                listaDocentes.forEach(function (docente) {
                    var resultado = document.createElement('div');
                    resultado.textContent = docente.apellido_paterno + ' ' + docente.apellido_materno + ' ' + docente.nombre_docente;
                    resultado.onclick = function () {
                        document.getElementById(inputId).value = resultado.textContent;
                        document.getElementById('docente_id').value = docente.dni_docente;
                        contenedorResultados.innerHTML = '';
                        enviarDisponibilidad();
                    };
                    contenedorResultados.appendChild(resultado);
                });

            } catch (error) {
                console.log(error);
            }
        }
    };

    // Enviar la solicitud
    solicitud.send();
}

function enviarDisponibilidad() {
    var dniDocente = document.getElementById('docente_id').value;
    var formData = new FormData();
    formData.append('id_docente', dniDocente);

    var solicitud = new XMLHttpRequest();
    solicitud.open('POST', '/gestion_de_horario', true);
    solicitud.onreadystatechange = function () {
        if (solicitud.readyState === 4 && solicitud.status === 200) {
            var disponibilidades = JSON.parse(solicitud.responseText);
            var celdas = document.querySelectorAll('.td-contenido');
            celdas.forEach(function (celda) {
                celda.innerHTML = '';  // O cualquier contenido de limpieza
            });

            // Luego, rellena las celdas con las disponibilidades
            disponibilidades.forEach(function (disponibilidad) {
                var dia = disponibilidad[0];
                var horaInicio = disponibilidad[1];
                var horaFin = disponibilidad[2];

                // Encuentra las celdas correspondientes
                var celdasCorrespondientes = document.querySelectorAll('.td-contenido[data-dia="' + dia + '"]');
                celdasCorrespondientes.forEach(function (celda) {
                    var horaCelda = celda.getAttribute('data-hora');
                    if (horaCelda >= horaInicio && horaCelda < horaFin) {
                        var divDisponibilidad = document.createElement('div');
                        divDisponibilidad.classList.add('disponibilidad-celda');
                        celda.appendChild(divDisponibilidad);
                    }
                });
            });
            console.log(disponibilidades);
        }
    };
    solicitud.send(formData);
}

function verificarDocente() {
    const docenteInput = document.getElementById('docente_input').value.trim();
    const celdas = document.querySelectorAll('.td-contenido');

    if (docenteInput === '') {
        celdas.forEach(function (celda) {
            celda.classList.remove('disponibilidad-celda');
        });
    }
}