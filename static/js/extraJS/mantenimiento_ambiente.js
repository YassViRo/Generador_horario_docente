$(document).ready(function () {
    // Desactivar tooltips de Bootstrap existentes
    $('[data-toggle="tooltip"]').tooltip('dispose');

    function formatDescription(description) {
        if (description.startsWith("Laboratorio")) {
            let parts = description.split(" ");
            let hasNumber = parts.some(part => /\d/.test(part));
            if (hasNumber) {
                let numberIndex = parts.findIndex(part => /\d/.test(part));
                let numberPart = parts[numberIndex];
                let wordPart = parts[numberIndex - 1].substring(0, 3).toUpperCase();
                return "Lab " + wordPart + " " + numberPart;
            } else {
                let initials = "Lab. ";
                let remainingWords = parts.slice(1).filter(word => word.toLowerCase() !== "y" && word.toLowerCase() !== "de" && word.toLowerCase() !== "e");

                remainingWords.forEach(word => {
                    initials += word.charAt(0).toUpperCase() + ". ";
                });
                return initials.trim();
            }
        } else if (description.startsWith("Aula")) {
            let parts = description.split(" ");
            if (parts.length === 2 && /\d/.test(parts[1])) {
                return parts[1];
            } else {
                let filteredParts = parts.slice(1).filter(word => word.toLowerCase() !== "y" && word.toLowerCase() !== "de" && word.toLowerCase() !== "e");
                if (filteredParts.length > 1) {
                    let numberPart = filteredParts.find(part => /\d/.test(part));
                    let wordPart = filteredParts.find(part => !/\d/.test(part)).charAt(0).toUpperCase() + filteredParts.find(part => !/\d/.test(part)).slice(1);
                    return numberPart ? `${wordPart} ${numberPart}` : wordPart;
                } else {
                    let wordPart = filteredParts[0].charAt(0).toUpperCase() + filteredParts[0].slice(1);
                    return wordPart;
                }
            }
        } else if (description.startsWith("Taller")) {
            let parts = description.split(" ");
            let filteredParts = parts.filter(word => word.toLowerCase() !== "aula" && word.toLowerCase() !== "sala" && word.toLowerCase() !== "de" && word.toLowerCase() !== "y" && word.toLowerCase() !== "e");

            if (filteredParts.length > 4) {
                let initials = "Taller - ";
                filteredParts.slice(1).forEach(word => {
                    if (word.match(/^[a-zA-Zñ]+$/)) {
                        initials += word.charAt(0).toUpperCase() + ". ";
                    }
                });
                return initials.trim();
            }

            return "Taller " + filteredParts.slice(1).join(" ");
        }
        return description;
    }

    function loadContent(edificio_id) {
        console.log("Cargando contenido para edificio ID:", edificio_id);
        $.getJSON('/get_data/' + edificio_id, function (data) {
            console.log("Datos recibidos:", data);

            let pisos = {};
            data.forEach(function (item) {
                const [floor, ambienteId, description, capacidad, estadoAmbiente] = item;
                if (!pisos[floor]) {
                    pisos[floor] = [];
                }
                pisos[floor].push({ ambienteId: ambienteId, description: formatDescription(description), capacidad: capacidad, estadoAmbiente: estadoAmbiente });
            });

            for (let piso in pisos) {
                pisos[piso].sort((a, b) => a.description.localeCompare(b.description));
            }

            let pisoKeys = Object.keys(pisos).map(Number).sort((a, b) => a - b);
            let totalPisos = pisoKeys.length;
            let mitad = Math.ceil(totalPisos / 2);
            let columnas = [pisoKeys.slice(0, mitad), pisoKeys.slice(mitad)];

            let content = '<div class="row">';
            columnas.forEach(function (columna, index) {
                content += '<div class="col-6">';
                columna.forEach(function (piso) {
                    content += `<div class="row mb-3 celda-piso">
                                    <div class="col-2 text-center d-flex justify-content-center align-items-center piso">
                                        <h4>PISO ${piso}</h4>
                                    </div>
                                    <div class="col-10">`;
                    let ambientes = pisos[piso];
                    let filas = Math.ceil(ambientes.length / 5);
                    for (let i = 0; i < filas; i++) {
                        content += `<div class="row">`;
                        for (let j = 0; j < 5; j++) {
                            let index = i * 5 + j;
                            if (index < ambientes.length) {
                                let ambiente = ambientes[index];
                                let ambienteClass = ambiente.estadoAmbiente ? 'activo' : 'inactivo';
                                content += `<div class="col-2 border p-2 d-flex justify-content-center align-items-center celda-ambiente ${ambienteClass}" data-toggle="tooltip" data-placement="top" id="${ambiente.ambienteId}" title="Aforo: ${ambiente.capacidad}">${ambiente.description}</div>`;
                            }
                        }
                        content += `</div>`;
                    }
                    content += `    </div>
                                </div>`;
                });
                content += '</div>';
            });
            content += '</div>';

            $('#content').html(content);

            $('[data-toggle="tooltip"]').tooltip('dispose');

            setTimeout(function () {
                $('[data-toggle="tooltip"]').tooltip();
            }, 1000);

            updateSelectedCells();

            $('.border').on('click', function () {
                let ambienteId = $(this).attr('id');

                if ($(this).hasClass('selected')) {
                    bandera = true

                    $(this).removeClass('selected');
                    localStorage.removeItem('ambienteData');

                    // Ocultar los botones y cajas de texto si no hay ninguna celda seleccionada
                    if ($('.celda-ambiente.selected.activo').length === 0 && $('.celda-ambiente.selected.inactivo').length === 0) {
                        $('#nuevo-btn').prop('disabled', false);
                        $('#guardar-btn').hide();
                        $('#modificar-btn').hide();
                        $('#eliminarActivar-btn').hide();
                        $('#cancelar-btn').hide();
                        $('#input-container').hide();
                    }
                } else {
                    $('#capacidad').prop('readonly', false);
                    $('#edificio_id').prop('disabled', false);
                    $('#piso_id').prop('disabled', false);
                    bandera = false

                    updateSelectedCells();  // Deselecciona todas las celdas

                    $(this).addClass('selected');

                    // Obtener los datos del ambiente y guardarlos en localStorage
                    $.getJSON('/listarAmbientes_id/' + ambienteId, function (data) {
                        localStorage.setItem('ambienteData', JSON.stringify(data));

                        // Mostrar los datos en las cajas de texto usando localStorage
                        let ambienteData = JSON.parse(localStorage.getItem('ambienteData'))[0];
                        console.log(ambienteData);
                        $('#descripcion_ambiente').val(ambienteData[1]);
                        $('#capacidad').val(ambienteData[2]);
                        $('#tipo_ambiente_id').val(ambienteData[4]).change();
                        $('#piso_id').val(ambienteData[5]);
                        $('#input-container').show();

                        if (ambienteData[3] == false) {
                            $('#nuevo-btn').prop('disabled', true);
                            $('#guardar-btn').show();
                            $('#guardar-btn').prop('disabled', true);
                            $('#modificar-btn').show();
                            $('#modificar-btn').prop('disabled', true);
                            $('#eliminarActivar-btn').show();
                            $('#eliminarActivar-btn').prop('disabled', false);
                            $('#cancelar-btn').show();
                            $('#cancelar-btn').prop('disabled', false);

                            eliminacionActivacion = false;
                            $('#eliminarActivar-btn').text('Activar');
                        } else {
                            $('#nuevo-btn').prop('disabled', true);
                            $('#guardar-btn').show();
                            $('#guardar-btn').prop('disabled', true);
                            $('#modificar-btn').show();
                            $('#modificar-btn').prop('disabled', false);
                            $('#eliminarActivar-btn').show();
                            $('#eliminarActivar-btn').prop('disabled', false);
                            $('#cancelar-btn').show();
                            $('#cancelar-btn').prop('disabled', false);

                            eliminacionActivacion = true;
                            $('#eliminarActivar-btn').text('Eliminar');
                        }

                        // Obtener el edificio al que pertenece el piso
                        $.getJSON('/obtenerEdificioDePiso/' + ambienteData[5], function (edificioData) {
                            var edificioId = edificioData.edificio_id;
                            console.log(edificioId);
                            $('#edificio_id').val(edificioId).change(); // Set value and trigger change event
                        }).fail(function (jqxhr, textStatus, error) {
                            console.error("Error en la solicitud AJAX: " + textStatus + ", " + error);
                        });
                    });
                }
            });

        }).fail(function (jqxhr, textStatus, error) {
            var err = textStatus + ", " + error;
            console.error("Error en la solicitud AJAX: " + err);
        });
    }

    $('#tipo_ambiente_id').change(function () {
        var tipo_ambiente_id = parseInt($(this).val());
        if (tipo_ambiente_id === 4) {
            $('#capacidad').val(100).prop('readonly', true);
            $('#edificio_id').val(2).change();
            $('#edificio_id').prop('disabled', true);
        } else {
            $('#capacidad').prop('readonly', false);
            $('#edificio_id').prop('disabled', false);
            $('#piso_id').prop('disabled', false);
        }
    });

    $('#edificios-nav .nav-link').click(function () {
        console.log("Haciendo clic en el edificio ID:", $(this).data('id'));
        $('#edificios-nav .nav-link').removeClass('active');
        $(this).addClass('active');

        // Eliminar ambienteData del localStorage
        localStorage.removeItem('ambienteData');

        // Ocultar los inputs y botones
        $('#nuevo-btn').prop('disabled', false);
        $('#guardar-btn').hide();
        $('#modificar-btn').hide();
        $('#eliminarActivar-btn').hide();
        $('#cancelar-btn').hide();
        $('#input-container').hide();

        $('[data-toggle="tooltip"]').tooltip('dispose');

        loadContent($(this).data('id'));
    });

    $('#id_escuela').change(function () {
        // Eliminar ambienteData del localStorage
        localStorage.removeItem('ambienteData');

        // Ocultar los inputs y botones
        $('#nuevo-btn').prop('disabled', false);
        $('#guardar-btn').hide();
        $('#modificar-btn').hide();
        $('#eliminarActivar-btn').hide();
        $('#cancelar-btn').hide();
        $('#input-container').hide();

        loadContent($('#edificios-nav .nav-link.active').data('id'));
    });

    $('#edificio_id').change(function () {
        var edificio_id = $(this).val();
        if (edificio_id) {
            $.getJSON('/listarPisos/' + edificio_id, function (data) {
                var select = $('#piso_id');
                select.empty(); // Limpiar opciones existentes
                data.forEach(function (piso) {
                    select.append($('<option>', {
                        value: piso.id,
                        text: piso.nombre
                    }));
                });
                if (bandera) {
                    $('#piso_id').val(0).change();
                } else {
                    let ambienteData = JSON.parse(localStorage.getItem('ambienteData'))[0];
                    $('#piso_id').val(ambienteData[5]).change();
                }

            }).fail(function (jqxhr, textStatus, error) {
                console.error("Error en la solicitud AJAX: " + textStatus + ", " + error);
            });
        }
    });

    loadContent($('#edificios-nav .nav-link.active').data('id'));

    $(document).on('click', '#eliminarActivar-btn', function () {
        if (eliminacionActivacion) {
            $('#confirmDeleteModal').modal('show');
        } else {
            $('#confirmActivateModal').modal('show');
        }
    });

    $('#confirmDeleteBtn').on('click', function () {
        $('#confirmDeleteModal').modal('hide');
        eliminarActivarAmbiente();
    });

    $('#confirmActivateBtn').on('click', function () {
        $('#confirmActivateModal').modal('hide');
        eliminarActivarAmbiente();
    });

    $('#CancelModal-btn').on('click', function () {
        $('#confirmDeleteModal').modal('hide');
    });

    $('#Cancel2Modal-btn').on('click', function () {
        $('#confirmActivateModal').modal('hide');
    });

});

function updateSelectedCells() {
    $('.celda-ambiente').each(function () {
        $(this).removeClass('selected');
        $(this).css('background-color', '');
        $(this).css('color', 'black');
    });
}

function cancelarAmbiente() {

    updateSelectedCells()

    localStorage.removeItem('ambienteData');

    // Ocultar los botones y cajas de texto si no hay ninguna celda seleccionada
    if ($('.celda-ambiente.selected.activo').length === 0 && $('.celda-ambiente.selected.inactivo').length === 0) {
        $('#nuevo-btn').prop('disabled', false);
        $('#guardar-btn').hide();
        $('#guardar-btn').prop('disabled', false);
        $('#modificar-btn').hide();
        $('#modificar-btn').prop('disabled', false);
        $('#eliminarActivar-btn').hide();
        $('#eliminarActivar-btn').prop('disabled', false);
        $('#cancelar-btn').hide();
        $('#cancelar-btn').prop('disabled', false);
        $('#input-container').hide();
    }
}

var bandera = true
var eliminacionActivacion = true;

function nuevoAmbiente() {

    bandera = true

    updateSelectedCells()

    localStorage.removeItem('ambienteData');

    // Ocultar los botones y cajas de texto si no hay ninguna celda seleccionada
    if ($('.celda-ambiente.selected.activo').length === 0 && $('.celda-ambiente.selected.inactivo').length === 0) {
        $('#nuevo-btn').prop('disabled', true);
        $('#guardar-btn').show();
        $('#guardar-btn').prop('disabled', false);
        $('#modificar-btn').show();
        $('#modificar-btn').prop('disabled', true);
        $('#eliminarActivar-btn').show();
        $('#eliminarActivar-btn').prop('disabled', true);
        $('#cancelar-btn').show();
        $('#cancelar-btn').prop('disabled', false);

        $('#input-container').show();
        $('#input-container div input').val('');
        $('#input-container div select').prop('selectedIndex', 0).change();
    }
}

function modificarAmbiente() {
    bandera = false

    $('#nuevo-btn').prop('disabled', true);
    $('#guardar-btn').show();
    $('#guardar-btn').prop('disabled', false);
    $('#modificar-btn').show();
    $('#modificar-btn').prop('disabled', true);
    $('#eliminarActivar-btn').show();
    $('#eliminarActivar-btn').prop('disabled', true);
    $('#cancelar-btn').show();
    $('#cancelar-btn').prop('disabled', false);
    $('#input-container').show();
}

function showFlashMessage(category, message) {
    var alertHtml = `
    <div class="alert alert-${category} alert-dismissible fade show" role="alert">
        ${message}
        <button type="button" class="close" data-dismiss="alert" aria-label="Close">
            <span aria-hidden="true">&times;</span>
        </button>
    </div>`;

    $('#overlay .message-container').html(alertHtml);
    $('#overlay').show();

    if (category === 'success') {
        $('#overlay .message-container').html(alertHtml);
        $('#overlay').show();

        var reloadTimer = setTimeout(function () {
            $('#overlay').hide();
            location.reload();
        }, 3000);

        // Asegurar que el botón de cerrar funcione correctamente
        $(document).on('click', '.close', function () {
            clearTimeout(reloadTimer);
            $('#overlay').hide();
            location.reload();
        });
    } else {
        $(document).on('click', '.close', function () {
            $(this).closest('.alert').fadeTo(500, 0).slideUp(500, function () {
                $(this).remove();
            });
            $('#overlay').hide();
        });
    }
}

function showAlert(containerId, message, type) {
    const alertContainer = document.getElementById(containerId);
    $(alertContainer).show();
    alertContainer.innerHTML = '';
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.role = 'alert';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="close" data-dismiss="alert" aria-label="Close">
            <span aria-hidden="true">&times;</span>
        </button>
    `;
    alertContainer.appendChild(alertDiv);

    var reloadTimer = setTimeout(function () {
        alertDiv.classList.remove('show');
        alertDiv.classList.add('fade');
        alertDiv.addEventListener('transitionend', function () {
            alertDiv.remove();
        });
        $(alertContainer).hide();
        if (type === 'success') {
            location.reload();
        }
    }, 1500);

    // Asegurar que el botón de cerrar funcione correctamente
    $(document).on('click', '.close', function () {
        clearTimeout(reloadTimer);
        $(alertContainer).hide();
        if (type === 'success') {
            location.reload();
        }
    });
}


$(document).ready(function () {
    $(document).on('click', '.close', function () {
        $(this).closest('.alert').fadeTo(500, 0).slideUp(500, function () {
            $(this).remove();
        });
        $('#overlay').hide();
    });
});

function guardarAmbiente() {
    var descripcionAmbiente = $('#descripcion_ambiente').val().trim();
    if (!descripcionAmbiente) {
        showAlert('alert-container', 'La descripción del ambiente no puede estar vacía.', 'warning');
        return;
    }
    var capacidad_ = $('#capacidad').val().trim();

    var tipo_ambiente_id = parseInt($('#tipo_ambiente_id').val());
    capacidad_ = parseInt(capacidad_);

    if (tipo_ambiente_id === 4) {
        capacidad_ = 100;
    } else {
        if (!capacidad_ || isNaN(capacidad_) || capacidad_ < 1 || capacidad_ > 60) {
            showAlert('alert-container', 'La capacidad no es adecuada. Debe estar entre 1 y 60.', 'warning');
            return;
        }
    }

    var pisoId = $('#piso_id').val();
    if (!pisoId || pisoId === '0') {
        showAlert('alert-container', 'El piso no puede ser nulo.', 'warning');
        return;
    }

    var data = {
        descripcion_ambiente: descripcionAmbiente,
        capacidad: capacidad_,
        estado_ambiente: true,
        tipo_ambiente_id: $('#tipo_ambiente_id').val(),
        piso_id: pisoId,
        edificio_id: $('#edificio_id').val()
    };

    console.log(data); // Agregar esto para verificar los datos

    if (bandera) {
        // Registrar nuevo ambiente
        $.ajax({
            url: '/crearAmbiente',
            type: 'POST',
            contentType: 'application/json',
            data: JSON.stringify(data),
            success: function (response) {
                showAlert('alert-container', response.mensaje,'success');
            },
            error: function (error) {
                var errorMessage = JSON.parse(error.responseText).mensaje;
                showAlert('alert-container', errorMessage, 'danger');
            }
        });
    } else {
        // Modificar ambiente existente
        var ambienteData = JSON.parse(localStorage.getItem('ambienteData'))[0];
        data.ambiente_id = ambienteData[0];

        $.ajax({
            url: '/modificarAmbiente',
            type: 'PUT',
            contentType: 'application/json',
            data: JSON.stringify(data),
            success: function (response) {
                showAlert('alert-container', response.mensaje, 'success');
            },
            error: function (error) {
                var errorMessage = JSON.parse(error.responseText).mensaje;
                showAlert('alert-container', errorMessage, 'danger');
            }
        });
    }

    updateSelectedCells();

    localStorage.removeItem('ambienteData');

    // Ocultar los botones y cajas de texto si no hay ninguna celda seleccionada
    if ($('.celda-ambiente.selected.activo').length === 0 && $('.celda-ambiente.selected.inactivo').length === 0) {
        $('#nuevo-btn').prop('disabled', false);
        $('#guardar-btn').hide();
        $('#guardar-btn').prop('disabled', false);
        $('#modificar-btn').hide();
        $('#modificar-btn').prop('disabled', false);
        $('#eliminarActivar-btn').hide();
        $('#eliminarActivar-btn').prop('disabled', false);
        $('#cancelar-btn').hide();
        $('#cancelar-btn').prop('disabled', false);
        $('#input-container').hide();
    }
}

function eliminarActivarAmbiente() {
    var ambienteData = JSON.parse(localStorage.getItem('ambienteData'))[0];
    var ambienteId = ambienteData[0];

    $.ajax({
        url: '/eliminarAmbiente/' + ambienteId,
        type: 'DELETE',
        success: function (response) {
            showAlert('alert-container', response.mensaje, 'success');
        },
        error: function (error) {
            console.error('Error al eliminar el ambiente:', error);
        }
    });

    updateSelectedCells();

    localStorage.removeItem('ambienteData');

    // Ocultar los botones y cajas de texto si no hay ninguna celda seleccionada
    if ($('.celda-ambiente.selected.activo').length === 0 && $('.celda-ambiente.selected.inactivo').length === 0) {
        $('#nuevo-btn').prop('disabled', false);
        $('#guardar-btn').hide();
        $('#guardar-btn').prop('disabled', false);
        $('#modificar-btn').hide();
        $('#modificar-btn').prop('disabled', false);
        $('#eliminarActivar-btn').hide();
        $('#eliminarActivar-btn').prop('disabled', false);
        $('#cancelar-btn').hide();
        $('#cancelar-btn').prop('disabled', false);
        $('#input-container').hide();
    }
}

