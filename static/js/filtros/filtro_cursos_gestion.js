function filtrarCursos(parametroId, inputId, resultadosId, url) {
    var terminoBusqueda = document.getElementById(inputId).value;
    var parEscuela = document.getElementById(parametroId).value;

    var solicitud = new XMLHttpRequest();
    var fullUrl = url + '?query=' + encodeURIComponent(terminoBusqueda) + '&escuela=' + encodeURIComponent(parEscuela);

    solicitud.open('GET', fullUrl, true);
    solicitud.onreadystatechange = function () {
        if (solicitud.readyState === 4 && solicitud.status === 200) {
            try {
                var listaCursos = JSON.parse(solicitud.responseText);
                var contenedorResultados = document.getElementById(resultadosId);
                contenedorResultados.innerHTML = '';
                listaCursos.forEach(function (curso) {
                    var resultado = document.createElement('div');
                    resultado.textContent = curso.nombre_curso;
                    resultado.onclick = function () {
                        document.getElementById(inputId).value = resultado.textContent;
                        if (banderaAccion == 1) { //nuevo
                            document.getElementById('curso_id_horario').value = curso.curso_id;
                            obtenerDenominacionesFaltantes();
                        } else if (banderaAccion == 2) { //Actualizar
                            document.getElementById('curso_id').value = curso.curso_id;
                            obtenerGruposHorarios();
                        }
                        contenedorResultados.innerHTML = '';
                    };
                    contenedorResultados.appendChild(resultado);
                });
            } catch (error) {
                console.log(error)
            }
            if (banderaAccion == 1) { //nuevo
                //limpiarFieldsets();
            } else if (banderaAccion == 2) { //Actualizar
                verificarCursoVacio();
                limpiarFieldsets();
            }
        }
    };
    solicitud.send();
}

function obtenerDenominacionesFaltantes() {
    var curso_id = document.getElementById('curso_id_horario').value;
    var solicitud = new XMLHttpRequest();
    var fullUrl = '/obtener_denominaciones_faltantes?curso_id=' + encodeURIComponent(curso_id);

    solicitud.open('GET', fullUrl, true);
    solicitud.onreadystatechange = function () {
        if (solicitud.readyState === 4 && solicitud.status === 200) {
            var respuesta = JSON.parse(solicitud.responseText);
            var select = document.getElementById('grupo_horario_select');
            select.innerHTML = '<option value="">-- Seleccione un grupo horario --</option>';

            if (respuesta.denominaciones.length === 0) {
                showAlert('alert-grupoHorario', 'Se han asignado todos los horarios posibles', 'warning');
                select.disabled = true;
                document.getElementById('addButton').disabled = true;
            } else {
                respuesta.denominaciones.forEach(function (denominacion) {
                    document.getElementById('addButton').disabled = false;
                    select.disabled = false;
                    var option = document.createElement('option');
                    option.value = denominacion.denominacion;
                    option.text = denominacion.denominacion;
                    option.setAttribute('data-grupo-id', denominacion.grupo); // Asigna el valor del grupo como data
                    select.appendChild(option);
                });

                // Mostrar los ciclos
                var ciclos = respuesta.ciclos.join(', ');
                document.getElementById('ciclo').value = ciclos;

                // Añadir el evento change al select
                select.addEventListener('change', buscarDisponibilidadGrupo);
            }
        }
    };
    solicitud.send();
}

function obtenerGruposHorarios() {
    var cursoNombre = document.getElementById('curso_input').value;
    var solicitud = new XMLHttpRequest();
    var fullUrl = '/gestion_de_horario?curso=' + encodeURIComponent(cursoNombre);

    solicitud.open('GET', fullUrl, true);
    solicitud.onreadystatechange = function () {
        if (solicitud.readyState === 4 && solicitud.status === 200) {
            var respuesta = JSON.parse(solicitud.responseText);
            var gruposHorarios = respuesta.grupos_horarios;
            var denominaciones = respuesta.denominaciones;

            var tabla = document.querySelector('table tbody');
            tabla.innerHTML = ''; // Limpiar la tabla antes de agregar nuevos datos

            if (gruposHorarios.length === 0) {
                showAlert('alert-grupos', 'No existen horarios del curso buscado.', 'warning');
                verificarCursoVacio(); // Verificar si no hay grupos horarios
                limpiarFieldsets(); // Limpiar los select
            } else {
                gruposHorarios.forEach(function (grupo, index) {
                    if (grupo[0] === null) {
                        grupo[0] = '';
                    }
                    var fila = document.createElement('tr');
                    fila.className = 'curso-row';
                    fila.setAttribute('data-grupo', grupo[0]);
                    fila.setAttribute('data-denominacion', grupo[3]);
                    fila.setAttribute('data-horario', grupo[9]);
                    fila.innerHTML = `
                        <td>${index + 1}</td>
                        <td class='nombre-curso'>${grupo[1]}</td>
                        <td class='ciclo-curso'>${grupo[2]}</td>
                        <td class='grupo-curso'>${grupo[3]}</td>
                        <td class='edificio-curso'>${grupo[4]}</td>
                        <td class='ambiente-curso'>${grupo[5]}</td>
                        <td class='dia-curso'>${grupo[6]}</td>
                        <td class='tipo-ambiente' style="display: none !important;">${grupo[7]}</td>
                    `;
                    tabla.appendChild(fila);
                });

                // Llenar el select con las denominaciones
                var selectDenominaciones = document.getElementById('grupo_horario_select');
                selectDenominaciones.innerHTML = '<option value="">-- Seleccione un grupo horario --</option>';
                denominaciones.forEach(function (denominacion) {
                    var option = document.createElement('option');
                    option.value = denominacion;
                    option.text = denominacion;
                    selectDenominaciones.appendChild(option);
                });
                asignarFuncionClick();
            }
        }
    };
    solicitud.send();
}

function asignarFuncionClick() {
    document.querySelectorAll('.curso-row').forEach(row => {
        row.addEventListener('click', function () {
            const grupoHorario = this.getAttribute('data-grupo');
            const denominacion = this.getAttribute('data-denominacion');
            const horario_id = this.getAttribute('data-horario');
            const cursoNombre = this.querySelector('.nombre-curso').textContent;
            const cicloCurso = this.querySelector('.ciclo-curso').textContent;
            const grupoCurso = this.querySelector('.grupo-curso').textContent;
            const edificioCurso = this.querySelector('.edificio-curso').textContent;
            const ambiente = this.querySelector('.ambiente-curso').textContent;
            const diaCurso = this.querySelector('.dia-curso').textContent;
            const tipoAmbiente = this.querySelector('.tipo-ambiente').textContent;

            document.getElementById('curso').value = cursoNombre;
            document.getElementById('ciclo').value = cicloCurso;
            document.getElementById('horario_id').value = horario_id;

            actualizarSeleccion('grupo_horario_select', denominacion);

            if (!grupoHorario) {
                limpiarFieldsets();
                document.getElementById('curso').value = cursoNombre;
                document.getElementById('ciclo').value = cicloCurso;
                document.getElementById('grupoHorario').value = grupoCurso;
                buscarDocentePorGrupo(grupoHorario, denominacion);
                return;
            }
            // Actualizar la selección de selects
            actualizarSeleccion('edificio_select', edificioCurso);
            actualizarSeleccion('tipo_ambiente_select', tipoAmbiente);
            actualizarSeleccion('ambiente_select', ambiente);
            actualizarSeleccion('dia_select', diaCurso);
            // Llamar a las funciones para obtener más información
            buscarTipoAmbientePorGrupo(grupoHorario, denominacion, diaCurso);
            buscarDocentePorGrupo(grupoHorario, denominacion);
            document.getElementById('addButton').disabled = false;

            document.querySelectorAll('.curso-row').forEach(otherRow => {
                otherRow.removeAttribute('data-selected');
            });
            this.setAttribute('data-selected', 'true');
        });
    });

    var ambienteSelect = document.getElementById('ambiente_select');
    ambienteSelect.removeEventListener('change', buscarDisponibilidadHandler); // Elimina cualquier listener previo
    ambienteSelect.addEventListener('change', buscarDisponibilidadHandler); // Añade el listener nuevo
}

function buscarDisponibilidadHandler() {
    var ambienteSelect = document.getElementById('ambiente_select');
    buscarDisponibilidadAmbiente(ambienteSelect.value);
}

function buscarDisponibilidadGrupo() {
    const select = document.getElementById('grupo_horario_select');
    const denominacion = select.value;
    const grupo_horario = select.options[select.selectedIndex].getAttribute('data-grupo-id');
    
    if (denominacion && grupo_horario) {
        buscarDocentePorGrupo(grupo_horario, denominacion);
        console.log("buscando dispo ")
    } else {
        console.error("Valores inválidos:", { denominacion, grupo_horario });
    }
}



function buscarTipoAmbientePorGrupo(grupoHorario, denominacion, dia) {
    var solicitud = new XMLHttpRequest();
    var fullUrl = '/buscar_informacion_horario?grupo_horario=' + encodeURIComponent(grupoHorario) + '&denominacion=' + encodeURIComponent(denominacion) + '&dia=' + encodeURIComponent(dia);

    solicitud.open('GET', fullUrl, true);
    solicitud.onreadystatechange = function () {
        if (solicitud.readyState === 4 && solicitud.status === 200) {
            var informacion_horario = JSON.parse(solicitud.responseText);
            if (informacion_horario) {
                actualizarSeleccion('tipo_ambiente_select', informacion_horario.nombre_tipo_ambiente);
                listarAmbientesFiltrados(informacion_horario.descripcion_ambiente);
                document.getElementById('start-time').value = informacion_horario.h_inicio;
                document.getElementById('end-time').value = informacion_horario.h_fin;
            }
            var ambienteSelect = document.getElementById('ambiente_select');
            ambienteSelect.addEventListener('change', function () {
                var ambienteNombre = ambienteSelect.options[ambienteSelect.selectedIndex].text;
                document.getElementById('nombre-horario-ambiente').value = ambienteNombre;
            });
        }
    };
    solicitud.send();
}

function listarAmbientesFiltrados(ambienteDescripcion) {
    var escuelaId = document.getElementById('id_escuela').value;
    var tipoAmbienteId = document.getElementById('tipo_ambiente_select').value;
    var edificioId = document.getElementById('edificio_select').value;
    var solicitud = new XMLHttpRequest();
    var url = '/obtener_ambientes?escuela_id=' + encodeURIComponent(escuelaId) + '&tipo_ambiente_id=' + encodeURIComponent(tipoAmbienteId) + '&edificio_id=' + encodeURIComponent(edificioId);

    solicitud.open('GET', url, true);
    solicitud.onreadystatechange = function () {
        if (solicitud.readyState === 4 && solicitud.status === 200) {
            try {
                var listaAmbientes = JSON.parse(solicitud.responseText);
                var selectAmbientes = document.getElementById('ambiente_select');
                selectAmbientes.innerHTML = ''; // Limpiar el select antes de agregar nuevos datos

                var optionSeleccione = document.createElement('option');
                optionSeleccione.value = '';
                optionSeleccione.textContent = '-- Seleccione un ambiente --';
                selectAmbientes.appendChild(optionSeleccione);

                listaAmbientes.forEach(function (ambiente) {
                    var option = document.createElement('option');
                    option.value = ambiente.ambiente_id;
                    option.textContent = ambiente.descripcion_ambiente;
                    selectAmbientes.appendChild(option);
                });

                var selectedRow = document.querySelector('.curso-row[data-selected="true"]');
                if (selectedRow && ambienteDescripcion) {
                    actualizarSeleccion('ambiente_select', ambienteDescripcion);
                }

            } catch (error) {
                console.log(error);
            }
        }
    };
    solicitud.send();
}

function buscarDocentePorGrupo(grupoHorario, denominacion) {
    // Limpiar las pestañas y el contenido anterior
    var navTabs = document.getElementById('nav-tabs-docentes');
    while (navTabs.firstChild) {
        navTabs.removeChild(navTabs.firstChild);
    }

    var contenedorDocentes = document.getElementById('contenedor-docentes');
    while (contenedorDocentes.firstChild) {
        contenedorDocentes.removeChild(contenedorDocentes.firstChild);
    }

    var solicitud = new XMLHttpRequest();
    var fullUrl = '/buscar_docente_por_grupo?grupo_horario=' + encodeURIComponent(grupoHorario) + '&denominacion=' + encodeURIComponent(denominacion);

    solicitud.open('GET', fullUrl, true);
    solicitud.onreadystatechange = function () {
        if (solicitud.readyState === 4 && solicitud.status === 200) {
            try {
                var docentes = JSON.parse(solicitud.responseText);
                if (Array.isArray(docentes)) {
                    var todasDisponibilidades = {};
                    var totalDocentes = docentes.length;
                    var docentesProcesados = 0;

                    docentes.forEach(function (docente, index) {
                        crearPestanaDocente(docente, index);
                        obtenerDisponibilidad(docente, function(disponibilidades) {
                            todasDisponibilidades[docente.dni_docente] = disponibilidades;
                            docentesProcesados++;
                            if (docentesProcesados === totalDocentes) {
                                mostrarDisponibilidad(docentes[0].dni_docente, todasDisponibilidades);
                            }
                        });
                    });
                    window.todasDisponibilidades = todasDisponibilidades;
                } else {
                    console.error('La respuesta no es un arreglo:', docentes);
                }
            } catch (error) {
                console.error('Error al parsear la respuesta JSON:', error);
            }
        }
    };
    solicitud.send();
}


function buscarDisponibilidadAmbiente(ambienteId) {
    var celdas = document.querySelectorAll('.td-contenido-ambiente');
    if (ambienteId === null || ambienteId.trim() === '') {
        celdas.forEach(function (celda) {
            celda.innerHTML = '';
            celda.style.display = '';
            celda.rowSpan = 1;
        });
        return;
    }
    var solicitud = new XMLHttpRequest();
    var fullUrl = '/obtener_horario_por_ambiente?ambiente_id=' + encodeURIComponent(ambienteId);

    solicitud.open('GET', fullUrl, true);
    solicitud.onreadystatechange = function () {
        if (solicitud.readyState === 4 && solicitud.status === 200) {
            var horarioAmbiente = JSON.parse(solicitud.responseText);

            celdas.forEach(function (celda) {
                celda.innerHTML = '';
                celda.style.display = '';
                celda.rowSpan = 1;
            });

            // Procesar y rellenar las celdas con las disponibilidades
            horarioAmbiente.forEach(function (disponibilidad) {
                var dia = disponibilidad[0];
                var horaInicio = disponibilidad[1];
                var horaFin = disponibilidad[2];
                var denominacion = disponibilidad[3];
                var ciclo = disponibilidad[5];
                var nombreCurso = disponibilidad[6];
                var nombre_modalidad = disponibilidad[7];
                var abreviatura = disponibilidad[8];
                var numHoras = disponibilidad[9];

                // Encuentra las celdas correspondientes
                var celdasCorrespondientes = document.querySelectorAll('.td-contenido-ambiente[data-dia="' + dia + '"]');
                celdasCorrespondientes.forEach(function (celda) {
                    var horaCelda = celda.getAttribute('data-hora');
                    if (horaCelda >= horaInicio && horaCelda < horaFin) {
                        var divDisponibilidad = document.createElement('div');
                        divDisponibilidad.classList.add('disponibilidad-celda-ambiente');

                        // Crear los span para nombre del curso y denominación
                        var divDatosCurso = document.createElement('div');
                        divDatosCurso.classList.add('datos-curso');
                        divDatosCurso.classList.add('p-2');
                        divDatosCurso.innerHTML = nombreCurso + '<br>' + '(' + ciclo + ' ciclo -- Grupo ' + denominacion + ')' + '<br>' + abreviatura;


                        var divModalidad = document.createElement('div');
                        if (nombre_modalidad == 'Presencial') {
                            divModalidad.classList.add('modalidad-P');
                        } else {
                            divModalidad.classList.add('modalidad-V');
                        }
                        divModalidad.textContent = nombre_modalidad;

                        var divHoras = document.createElement('div');
                        divHoras.classList.add('p-2');
                        let tipos = {
                            3: "Práctico",
                            2: "Teórico",
                            4: "Teórico-Práctico",
                            5: "Teórico-Práctico"
                        };

                        let tipo = tipos[numHoras] || "Desconocido";
                        divHoras.textContent = 'Tipo: ' + tipo;

                        // Añadir al div principal
                        divDisponibilidad.appendChild(divDatosCurso);
                        divDisponibilidad.appendChild(divModalidad);
                        divDisponibilidad.appendChild(divHoras);

                        // Añadir el div a la celda
                        celda.appendChild(divDisponibilidad);
                    }
                });
            });

            // Fusionar las celdas después de llenar la tabla con los nuevos datos
            mergeTableCellsByContent('tabla-horario-ambiente');
            asignarFuncionClickCeldas();
        }
    };
    solicitud.send();
}

function asignarFuncionClickCeldas() {
    var celdas = document.querySelectorAll('.td-contenido-ambiente');
    var confirmModal = new bootstrap.Modal(document.getElementById('confirmModal'));
    var confirmDeleteBtn = document.getElementById('confirmDeleteBtn');
    var currentCursoData = {};

    celdas.forEach(function (celda) {
        celda.addEventListener('click', function () {
            var divs = celda.querySelectorAll('.disponibilidad-celda-ambiente');
            if (divs.length > 0) {
                var divDatosCurso = divs[0].querySelector('.datos-curso').innerHTML;
                var spanNombreCurso = divDatosCurso.split('<br>')[0];
                var spanDenominacion = divDatosCurso.match(/\(.*?Grupo (.*?)\)/)[1];
                var dia = celda.getAttribute('data-dia');
                // Guarda los datos actuales para usarlos después de la confirmación
                currentCursoData = {
                    nombreCurso: spanNombreCurso,
                    denominacion: spanDenominacion,
                    dia: dia
                };
                // Muestra el modal
                confirmModal.show();

                // Elimina cualquier evento click anterior para evitar múltiples anexos
                confirmDeleteBtn.replaceWith(confirmDeleteBtn.cloneNode(true));
                confirmDeleteBtn = document.getElementById('confirmDeleteBtn');

                // Maneja la confirmación de eliminación
                confirmDeleteBtn.addEventListener('click', function () {
                    deshacerUnionCeldasYEliminarDivs(currentCursoData.nombreCurso, currentCursoData.denominacion, currentCursoData.dia);
                    eliminarHorario(currentCursoData.nombreCurso, currentCursoData.denominacion, currentCursoData.dia);
                    confirmModal.hide(); // Cierra el modal después de la confirmación
                });
            }
        });
    });
}


function eliminarHorario(spanNombreCurso, spanDenominacion, dia) {
    var solicitud = new XMLHttpRequest();
    var fullUrl = '/eliminar_horario?nombre_curso=' + encodeURIComponent(spanNombreCurso)
        + '&denominacion=' + encodeURIComponent(spanDenominacion)
        + '&dia=' + encodeURIComponent(dia);

    solicitud.open('GET', fullUrl, true);
    solicitud.onreadystatechange = function () {
        if (solicitud.readyState === 4 && solicitud.status === 200) {
            obtenerGruposHorarios();
        }
    };
    solicitud.send();
}

function deshacerUnionCeldasYEliminarDivs(nombreCurso, denominacion, dia) {
    var celdas = document.querySelectorAll('.td-contenido-ambiente[data-dia="' + dia + '"]');
    celdas.forEach(function (celda) {
        // Restablecer rowSpan y mostrar celdas
        celda.style.display = '';
        celda.rowSpan = 1;

        // Eliminar los divs correspondientes
        var divs = celda.querySelectorAll('.disponibilidad-celda-ambiente');
        divs.forEach(function (div) {
            var divDatosCurso = div.querySelector('.datos-curso').innerHTML;
            var spanNombreCurso = divDatosCurso.split('<br>')[0];
            var spanDenominacion = divDatosCurso.match(/\(.*?Grupo (.*?)\)/)[1];

            if (spanNombreCurso === nombreCurso && spanDenominacion === denominacion) {
                celda.removeChild(div);
            }
        });
    });
    mergeTableCellsByContent('tabla-horario-ambiente');
}


function actualizarSeleccion(idSelect, valor) {
    var select = document.getElementById(idSelect);
    var seleccionado = false;

    for (var i = 0; i < select.options.length; i++) {
        if (select.options[i].textContent.trim() === valor.trim()) {
            select.selectedIndex = i;
            seleccionado = true;
            select.dispatchEvent(new Event('change')); // Disparar evento 'change'
            break;
        }
    }

    // Si no se encontró una coincidencia y el valor es "No asignado", seleccionar la primera opción
    if (!seleccionado && valor.trim() === 'No asignado') {
        select.selectedIndex = 0;
        select.dispatchEvent(new Event('change')); // Disparar evento 'change'
    }
}

function listarEdificios() {
    var nombreEscuela = document.getElementById('id_escuela').value;
    var solicitud = new XMLHttpRequest();
    var url = '/obtener_edificios?escuela_id=' + encodeURIComponent(nombreEscuela);

    solicitud.open('GET', url, true);
    solicitud.onreadystatechange = function () {
        if (solicitud.readyState === 4 && solicitud.status === 200) {
            try {
                var listaEdificios = JSON.parse(solicitud.responseText);
                var selectEdificios = document.getElementById('edificio_select');
                selectEdificios.innerHTML = ''; // Limpiar el select antes de agregar nuevos datos

                var optionSeleccione = document.createElement('option');
                optionSeleccione.value = '';
                optionSeleccione.textContent = '-- Seleccione un edificio --';
                selectEdificios.appendChild(optionSeleccione);

                listaEdificios.forEach(function (edificio) {
                    var option = document.createElement('option');
                    option.value = edificio.edificio_id;
                    option.textContent = edificio.nombre_edificio;
                    selectEdificios.appendChild(option);
                });

            } catch (error) {
                console.log(error);
            }
        }
    };
    solicitud.send();
}

function listarTipoAmbiente() {
    var nombreEscuela = document.getElementById('edificio_select').value;
    var solicitud = new XMLHttpRequest();
    var url = '/obtener_tipos_ambiente?edificio_id=' + encodeURIComponent(nombreEscuela);

    solicitud.open('GET', url, true);
    solicitud.onreadystatechange = function () {
        if (solicitud.readyState === 4 && solicitud.status === 200) {
            try {
                var listaTipoAmbiente = JSON.parse(solicitud.responseText);
                var selectTipoAmbiente = document.getElementById('tipo_ambiente_select');
                selectTipoAmbiente.innerHTML = ''; // Limpiar el select antes de agregar nuevos datos

                var optionSeleccione = document.createElement('option');
                optionSeleccione.value = '';
                optionSeleccione.textContent = '-- Seleccione un tipo de ambiente --';
                selectTipoAmbiente.appendChild(optionSeleccione);

                listaTipoAmbiente.forEach(function (tipo) {
                    var option = document.createElement('option');
                    option.value = tipo.tipo_ambiente_id;
                    option.textContent = tipo.nombre_tipo_ambiente;
                    selectTipoAmbiente.appendChild(option);
                });

            } catch (error) {
                console.log(error);
            }
        }
    };
    solicitud.send();
}

function verificarCursoVacio() {
    const cursoInput = document.getElementById('curso_input').value.trim();
    const tablaBody = document.querySelector('table tbody');
    tablaBody.innerHTML = ''; // Limpiar las filas existentes

    if (cursoInput === '' || tablaBody.children.length === 0) {
        const numFilas = 2;
        for (let i = 1; i <= numFilas; i++) {
            const fila = document.createElement('tr');
            fila.innerHTML = `
                <td>${i}</td>
                <td></td>
                <td></td>
                <td></td>
                <td></td>
                <td></td>
                <td></td>
            `;
            tablaBody.appendChild(fila);
        }
    }
}

function limpiarFieldsets() {
    // Limpiar los inputs de texto
    document.getElementById('curso').value = '';
    document.getElementById('ciclo').value = '';
    document.getElementById('nombre-horario-ambiente').value = '';

    // Seleccionar el primer elemento de los selectores
    document.getElementById('tipo_ambiente_select').selectedIndex = 0;
    document.getElementById('edificio_select').selectedIndex = 0;
    document.getElementById('dia_select').selectedIndex = 0;

    // Limpiar el select de ambientes
    var selectAmbientes = document.getElementById('ambiente_select');
    selectAmbientes.innerHTML = ''; // Limpiar el select
    var optionSeleccione = document.createElement('option');
    optionSeleccione.value = '';
    optionSeleccione.textContent = '-- Seleccione un ambiente --';
    selectAmbientes.appendChild(optionSeleccione);

    // Limpiar el select de gruposHorarios
    var selectGrupo = document.getElementById('grupo_horario_select');
    selectGrupo.innerHTML = ''; // Limpiar el select
    var optionSeleccioneGrupo = document.createElement('option');
    optionSeleccioneGrupo.value = '';
    optionSeleccioneGrupo.textContent = '-- Seleccione un grupo horario --';
    selectGrupo.appendChild(optionSeleccioneGrupo);
    document.getElementById('grupo_horario_select').disabled = true;

    // Limpiar los inputs de tipo time
    document.getElementById('start-time').value = '';
    document.getElementById('end-time').value = '';

    // Limpiar las celdas de contenido
    var celdas = document.querySelectorAll('.td-contenido');
    celdas.forEach(function (celda) {
        celda.innerHTML = '';
    });

    // Limpiar las celdas de contenido de ambiente
    var celdasAmbiente = document.querySelectorAll('.td-contenido-ambiente');
    celdasAmbiente.forEach(function (celda) {
        celda.style.display = '';
        celda.rowSpan = 1;
        celda.innerHTML = '';
    });

    // Limpiar las filas de curso
    var filasCurso = document.querySelectorAll('.curso-row');
    filasCurso.forEach(function (fila) {
        fila.innerHTML = '';
    });

    // Limpiar las pestañas de los docentes
    var navTabs = document.getElementById('nav-tabs-docentes');
    while (navTabs.firstChild) {
        navTabs.removeChild(navTabs.firstChild);
    }

    // Limpiar el contenedor de docentes
    var contenedorDocentes = document.getElementById('contenedor-docentes');
    while (contenedorDocentes.firstChild) {
        contenedorDocentes.removeChild(contenedorDocentes.firstChild);
    }
}
