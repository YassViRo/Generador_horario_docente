$(document).ready(function () {
    // Desactivar tooltips de Bootstrap existentes
    $('[data-toggle="tooltip"]').tooltip('dispose');

    function formatDescription(description) {
        if (description.startsWith("Laboratorio")) {
            let parts = description.split(" ");
            // Para laboratorios de software
            if (description.includes("Software") || description.includes("software")) {
                let softwareIndex = parts.findIndex(part => part.toLowerCase() === "software");
                let numberPart = parts.slice(softwareIndex + 1).join(" "); // Obtener la parte que sigue a "Software"
                return "Soft - " + numberPart;
            } else {
                // Verificar si el laboratorio tiene un número
                let hasNumber = parts.some(part => /\d/.test(part));
                if (hasNumber) {
                    // Encontrar la parte que contiene el número y la palabra anterior para obtener las tres primeras letras
                    let numberIndex = parts.findIndex(part => /\d/.test(part));
                    let numberPart = parts[numberIndex];
                    let wordPart = parts[numberIndex - 1].substring(0, 3).toUpperCase();
                    return "Lab " + wordPart + " " + numberPart;
                } else {
                    // Generar iniciales para otros laboratorios, omitiendo "y", "de" y "e"
                    let initials = "Lab. ";
                    let remainingWords = parts.slice(1).filter(word => word.toLowerCase() !== "y" && word.toLowerCase() !== "de" && word.toLowerCase() !== "e");

                    remainingWords.forEach(word => {
                        initials += word.charAt(0).toUpperCase() + ". ";
                    });
                    return initials.trim();
                }
            }
        } else if (description.startsWith("Aula")) {
            let parts = description.split(" ");
            // Verificar si el aula tiene solo un número
            if (parts.length === 2 && /\d/.test(parts[1])) {
                return parts[1];
            } else {
                // Generar el formato "Primera palabra (número)" si existe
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
            // Filtrar las palabras no deseadas
            let filteredParts = parts.filter(word => word.toLowerCase() !== "aula" && word.toLowerCase() !== "sala" && word.toLowerCase() !== "de" && word.toLowerCase() !== "y" && word.toLowerCase() !== "e");

            // Crear abreviaturas si hay más de 4 palabras
            if (filteredParts.length > 4) {
                let initials = "Taller - ";
                filteredParts.slice(1).forEach(word => {
                    if (word.match(/^[a-zA-Zñ]+$/)) {  // Verificar si la palabra es solo letras
                        initials += word.charAt(0).toUpperCase() + ". ";
                    }
                });
                return initials.trim();
            }

            return "Taller " + filteredParts.slice(1).join(" ");
        }
        return description;
    }

    function updateSelectedCells() {
        $('.celda-ambiente').each(function() {
            let ambienteId = $(this).attr('id');
            let ambienteData = JSON.parse(localStorage.getItem(ambienteId));
            if (ambienteData) {
                $(this).addClass('selected');
                $(this).css('background-color', 'red');
                $(this).css('color', 'white');
            } else {
                $(this).removeClass('selected');
                $(this).css('background-color', '');
                $(this).css('color', 'black');
            }
        });
    }        

    function loadContent(edificio_id) {
        console.log("Cargando contenido para edificio ID:", edificio_id);  // Confirmar que el archivo JS está cargado
        $.getJSON('/get_data/' + edificio_id, function (data) {
            console.log("Datos recibidos:", data);  // Confirmar que el archivo JS está cargado

            // Crear un diccionario para almacenar los ambientes por piso
            let pisos = {};
            data.forEach(function (item) {
                const [floor, ambienteId, description, capacidad] = item;
                if (!pisos[floor]) {
                    pisos[floor] = [];
                }
                pisos[floor].push({ ambienteId: ambienteId, description: formatDescription(description), capacidad: capacidad });
            });

            // Ordenar los ambientes por descripción
            for (let piso in pisos) {
                pisos[piso].sort((a, b) => a.description.localeCompare(b.description));
            }

            // Obtener las claves de los pisos y calcular la división en dos columnas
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
                                let isSelected = localStorage.getItem(ambiente.ambienteId) ? 'selected' : '';
                                content += `<div class="col-2 border p-2 d-flex justify-content-center align-items-center celda-ambiente ${isSelected}" data-toggle="tooltip" data-placement="top" id="${ambiente.ambienteId}" title="Aforo: ${ambiente.capacidad}">${ambiente.description}</div>`;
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
            
            // Desactivar tooltips de Bootstrap existentes
            $('[data-toggle="tooltip"]').tooltip('dispose');

            setTimeout(function() {
                $('[data-toggle="tooltip"]').tooltip();
            }, 1000);

            updateSelectedCells();

            $('.border').on('mouseenter', function() {
                if (!$(this).hasClass('selected')) {
                    $(this).css('background-color', '#E33439FF');
                    $(this).css('color', 'white');
                }
            }).on('mouseleave', function() {
                if (!$(this).hasClass('selected')) {
                    $(this).css('background-color', '');
                    $(this).css('color', 'black');
                }
            });
            
            $('.border').on('click', function() {
                let ambienteId = $(this).attr('id');
                let escuelaId = $('#id_escuela').val(); // Obtener la escuela seleccionada
            
                if ($(this).hasClass('selected')) {
                    $(this).removeClass('selected');
                    localStorage.removeItem(ambienteId);
                    $(this).css('background-color', '');
                    $(this).css('color', 'black');
                } else {
                    $(this).addClass('selected');
                    let ambienteData = {
                        escuela_id: escuelaId,
                        ambiente_id: ambienteId
                    };
                    localStorage.setItem(ambienteId, JSON.stringify(ambienteData));
                    $(this).css('background-color', '#E33439FF');
                    $(this).css('color', 'white');
                }
            });                  

        }).fail(function (jqxhr, textStatus, error) {
            var err = textStatus + ", " + error;
            console.error("Error en la solicitud AJAX: " + err);  // Confirmar que el archivo JS está cargado
        });
    }

    function loadAsignaciones() {
        let escuelaId = $('#id_escuela').val();
        $.getJSON('/get_asignaciones/' + escuelaId, function (data) {
            localStorage.clear(); // Limpiar el localStorage antes de cargar nuevas asignaciones
            data.forEach(function (asignacion) {
                localStorage.setItem(asignacion.ambiente_id, JSON.stringify({
                    escuela_id: asignacion.escuela_id,
                    ambiente_id: asignacion.ambiente_id
                }));
            });
            updateSelectedCells();
        });
    }

    $('#edificios-nav .nav-link').click(function () {
        console.log("Haciendo clic en el edificio ID:", $(this).data('id'));  // Confirmar que el archivo JS está cargado
        $('#edificios-nav .nav-link').removeClass('active');
        $(this).addClass('active');

        // Desactivar tooltips de Bootstrap existentes
        $('[data-toggle="tooltip"]').tooltip('dispose');

        loadContent($(this).data('id'));
    });    

    loadAsignaciones();
    loadContent($('#edificios-nav .nav-link.active').data('id'));

    $('#id_escuela').change(function () {
        loadAsignaciones();
        loadContent($('#edificios-nav .nav-link.active').data('id'));
    });
    
});

function asignarAmbienteEscuelaButton() {
    let data = [];

    for (let i = 0; i < localStorage.length; i++) {
        let key = localStorage.key(i);
        let value = JSON.parse(localStorage.getItem(key));
        data.push(value);
    }

    $.ajax({
        url: "/save_ambiente_escuela",
        type: "POST",
        contentType: "application/json",
        data: JSON.stringify(data),
        success: function(response) {
            alert("Datos guardados exitosamente");
            localStorage.clear();
            location.reload();
        },
        error: function(xhr, status, error) {
            alert("Error al guardar los datos: " + error);
        }
    });
}
