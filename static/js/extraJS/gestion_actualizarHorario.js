function obtenerValores() {
    var startTime = document.getElementById("start-time").value;
    var endTime = document.getElementById("end-time").value;

    var diaSelect = document.getElementById("dia_select");
    var diaSeleccionado = diaSelect.options[diaSelect.selectedIndex].text;

    var escuela = document.getElementById("id_escuela").value;

    var ambienteSelect = document.getElementById("ambiente_select");
    var ambienteSeleccionado = ambienteSelect.options[ambienteSelect.selectedIndex].value;

    const elemento = document.querySelector('.curso-row[data-selected="true"]');

    if (elemento) {
        valorDataHorario = document.getElementById("horario_id").value;
        console.log(valorDataHorario);
    }

    if (banderaAccion == 1) { //nuevo
        
        var denominacion = document.getElementById("grupo_horario_select").value;
        var curso = document.getElementById("curso_id_horario").value;
        var solicitud = new XMLHttpRequest();
        var fullUrl = '/insertar_horario?h_inicio=' + encodeURIComponent(startTime) +
            '&h_fin=' + encodeURIComponent(endTime) +
            '&dia=' + encodeURIComponent(diaSeleccionado) +
            '&ambiente_id=' + encodeURIComponent(ambienteSeleccionado) +
            '&escuela_id=' + encodeURIComponent(escuela)+
            '&curso_id=' + encodeURIComponent(curso)+
            '&denominacion=' + encodeURIComponent(denominacion);
        //console.log(startTime + ' ' + endTime + ' ' + diaSeleccionado + ' ' + ambienteSeleccionado+ ' ' + escuela + ' '+ curso + ' ' + denominacion)

        solicitud.open('GET', fullUrl, true);

        solicitud.onreadystatechange = function () {
            if (solicitud.readyState === 4) {
                var respuesta = JSON.parse(solicitud.responseText);
                if (solicitud.status === 200) {
                    mostrarAlerta(respuesta.codigo);
                    var ambienteSelect = document.getElementById('ambiente_select');
                    obtenerGruposHorarios();
                    buscarDisponibilidadAmbiente(ambienteSelect.value);
                    limpiarFieldsets();
                } else {
                    mostrarAlerta(); // -1 para indicar un error genérico
                }
            }
        };
        
        solicitud.send();
    } else if (banderaAccion == 2) { //Actualizar
        var solicitud = new XMLHttpRequest();
        var fullUrl = '/actualizar_horario?h_inicio=' + encodeURIComponent(startTime) +
            '&h_fin=' + encodeURIComponent(endTime) +
            '&dia=' + encodeURIComponent(diaSeleccionado) +
            '&ambiente_id=' + encodeURIComponent(ambienteSeleccionado) +
            '&escuela_id=' + encodeURIComponent(escuela) +
            '&horario_id=' + encodeURIComponent(valorDataHorario);

        solicitud.open('GET', fullUrl, true);

        solicitud.onreadystatechange = function () {
            if (solicitud.readyState === 4) {
                var respuesta = JSON.parse(solicitud.responseText);
                if (solicitud.status === 200) {
                    mostrarAlerta(respuesta.codigo);
                    var ambienteSelect = document.getElementById('ambiente_select');
                    obtenerGruposHorarios();
                    buscarDisponibilidadAmbiente(ambienteSelect.value);
                } else {
                    mostrarAlerta(); // -1 para indicar un error genérico
                }
            }
        };
        
    solicitud.send();
    }

    
}

function mostrarAlerta(codigo) {
    var mensajes = {
        0: "",
        3: "El grupo ya tiene horario asignado.",
        5: "El docente no puede enseñar más de 7 horas.",
        6: "No se pueden asignar más de 5 horas de una misma clase.",
        7: "El docente ya está asignado a otro grupo en ese horario.",
        8: "El docente ya está asignado a otro grupo en ese mismo horario.",
        9: "El curso tiene todas sus horas asignadas en la semana.",
        12: "Se quiere ingresar más horas a un curso."
    };

    if (banderaAccion == 1) {
        mensajes[0] = "Horario insertado correctamente.";
    } else if (banderaAccion == 2) {
        mensajes[0] = "Horario actualizado correctamente.";
    }

    var mensaje = mensajes[codigo] || "Error desconocido al actualizar el horario.";
    var tipoAlerta = codigo === 0 ? 'success' : 'danger';
    showAlert('alert-actualizacion', mensaje, tipoAlerta);
}

// Asegúrate de que el event listener se agregue solo una vez
/* var btnActualizar = document.getElementById("btnActualizar");
if (btnActualizar) {
    btnActualizar.addEventListener("click", obtenerValores, { once: true });
} */
