function obtenerDisponibilidad(docente, callback) {
    var formData = new FormData();
    formData.append('id_docente', docente.dni_docente);

    var solicitud = new XMLHttpRequest();
    solicitud.open('POST', '/gestion_de_horario', true);
    solicitud.onreadystatechange = function () {
        if (solicitud.readyState === 4 && solicitud.status === 200) {
            try {
                var disponibilidades = JSON.parse(solicitud.responseText);
                callback(disponibilidades);
            } catch (error) {
                console.error('Error al parsear la disponibilidad del docente:', error);
            }
        }
    };
    solicitud.send(formData);
}

function crearPestanaDocente(docente, index) {
    var navTabs = document.getElementById('nav-tabs-docentes');
    var li = document.createElement('li');
    li.classList.add('nav-item');
    var a = document.createElement('a');
    a.classList.add('nav-link');
    if (index === 0) a.classList.add('active');
    a.setAttribute('data-dni', docente.dni_docente);
    a.style.cursor = 'pointer'; // Cambia el cursor para indicar que es clicable
    a.textContent = `${docente.apellido_paterno} ${docente.apellido_materno} ${docente.nombre_docente}`;
    li.appendChild(a);
    navTabs.appendChild(li);

    a.addEventListener('click', function () {
        var dniDocente = this.getAttribute('data-dni');
        // Cambia la pestaña activa
        document.querySelectorAll('.nav-link').forEach(function (navLink) {
            navLink.classList.remove('active');
        });
        this.classList.add('active');
        mostrarDisponibilidad(dniDocente, window.todasDisponibilidades);
    });
}

function limpiarDisponibilidad() {
    var celdas = document.querySelectorAll('.td-contenido');
    celdas.forEach(function (celda) {
        celda.innerHTML = ''; // Limpiar las celdas de disponibilidad
    });
}

function llenarDisponibilidad(disponibilidades) {
    disponibilidades.forEach(function (disponibilidad) {
        var dia = disponibilidad[0];
        var horaInicio = disponibilidad[1];
        var horaFin = disponibilidad[2];

        var celdasCorrespondientes = document.querySelectorAll(`.td-contenido[data-dia="${dia}"]`);
        celdasCorrespondientes.forEach(function (celda) {
            var horaCelda = celda.getAttribute('data-hora');
            if (horaCelda >= horaInicio && horaCelda < horaFin) {
                var divDisponibilidad = document.createElement('div');
                divDisponibilidad.classList.add('disponibilidad-celda');
                celda.appendChild(divDisponibilidad);
            }
        });
    });
}

function mostrarDisponibilidad(dniDocente, todasDisponibilidades) {
    limpiarDisponibilidad();
    var disponibilidades = todasDisponibilidades[dniDocente];
    llenarDisponibilidad(disponibilidades);
}
