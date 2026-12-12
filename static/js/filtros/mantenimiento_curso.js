document.addEventListener('DOMContentLoaded', function() {
    // Selecciona los botones por su ID
    const nuevo = document.getElementById('btnNuevo');
    const guardar = document.getElementById('btnGuardar');
    const modificar = document.getElementById('btnModificar');
    const eliminar = document.getElementById('btnEliminar');
    const tabla = document.getElementById('hola');


    cargar_ciclos();
    // Desactiva los botones inicialmente
    guardar.disabled = true;
    modificar.disabled = true;
    eliminar.disabled = true;

    // Habilita el botón de guardar cuando se presiona el botón nuevo
    nuevo.addEventListener('click', function() {
        nuevo.disabled = true;
        guardar.disabled = false;
        modificar.disabled = true;
        eliminar.disabled = true;
    });

    // Habilita los botones de modificar y eliminar cuando se selecciona una fila de la tabla
    tabla.addEventListener('click', function(event) {
        // Asegúrate de que el evento de clic fue en una fila de la tabla
        if (event.target.tagName === 'TD' || event.target.tagName === 'TR') {
            nuevo.disabled = true;
            guardar.disabled = true;
            modificar.disabled = false;
            eliminar.disabled = false;
        }
    });
});

function cargar_ciclos() {
    const escuela = document.getElementById('id_escuela');
    const plan = document.getElementById('planEstudio');
    const ciclo = document.getElementById('ciclo');
    if (escuela && plan) {
        // Seleccionar una opción específica (por ejemplo, "Option 2")
        escuela.value = '1';
        plan.value = '1';
    }

    actualizarCiclos();
    actualizarCursos();
}

function validateLettersOnly() {
    const input = document.getElementById('curso_input');
    let value = input.value.toUpperCase();  // Convertir a mayúsculas
    const lettersOnly = /^[A-Z\s]+$/;  // Actualizar la expresión regular para incluir solo mayúsculas

    if (!lettersOnly.test(value)) {
        value = value.replace(/[^A-Z\s]/g, '');  // Reemplazar caracteres no válidos
        input.classList.add('input-error');
    } else {
        input.classList.remove('input-error');
    }

    input.value = value;  // Actualizar el valor del input
}


function filtrarCursos3() {
    const inputElement = document.getElementById('curso_input');
    const input = inputElement.value;
    const escuela = document.getElementById('id_escuela').value;
    const plan = document.getElementById('planEstudio').value;
    const ciclo = document.getElementById('ciclo').value;
    const resultadosCursos = document.getElementById('resultados_cursos');

    // Desactivar la selección de la paginación
    document.querySelectorAll('.pagination .page-item').forEach(item => {
        item.classList.remove('active');
    });

    let url = `/filtrar_cursos_normales?nombre=${encodeURIComponent(input)}&escuela=${encodeURIComponent(escuela)}&plan=${encodeURIComponent(plan)}`;
    if (ciclo) {
        url += `&ciclo=${encodeURIComponent(ciclo)}`;
    }

    fetch(url)
        .then(response => response.json())
        .then(data => {
            resultadosCursos.innerHTML = '';
            let cursoEncontrado = false;

            if (input.length > 0) {
                data.forEach(curso => {
                    const div = document.createElement('div');
                    div.textContent = curso.nombre_curso;
                    div.onclick = function () {
                        //selectCurso(curso);
                        resultadosCursos.innerHTML = '';
                        updateTable([curso]);
                        //filtrarCursosPorCiclo();
                    };
                    resultadosCursos.appendChild(div);
                    cursoEncontrado = true;
                });
            } else {
                updateTable(data);
            }

        })
        .catch(error => console.error('Error:', error));
}

function clearFormFields() {
    document.getElementById('curso_input').value = '';
    document.getElementById('curso_id').value = '';
    document.getElementById('codigo').value = '';
    document.getElementById('hrsTeoricas').value = '';
    document.getElementById('hrsPracticas').value = '';
    document.getElementById('creditos').value = '';
    document.getElementById('modalidad').value = '';
    document.getElementById('estado').checked = false;
    document.getElementById('areaEstudio').value = '';
}

function restoreFormFields(savedValues) {
    document.getElementById('curso_input').value = savedValues.nombre;
    document.getElementById('codigo').value = savedValues.codigo;
    document.getElementById('hrsTeoricas').value = savedValues.teoria;
    document.getElementById('hrsPracticas').value = savedValues.practica;
    document.getElementById('creditos').value = savedValues.credito;
    document.getElementById('modalidad').value = savedValues.modalidad;
    document.getElementById('estado').checked = savedValues.estado;
    document.getElementById('areaEstudio').value = savedValues.area;
}

function updateTable(data) {
    const cursosBody = document.getElementById('cursos_body');
    cursosBody.innerHTML = data.map(curso => `
        <tr onclick="selectCurso(${JSON.stringify(curso).replace(/"/g, '&quot;')})">
            <td>${curso.codigo_curso}</td>
            <td>${curso.ciclo}</td>
            <td style="text-align: justify;">${curso.nombre_curso}</td>
            <td>${curso.h_teoria}</td>
            <td>${curso.h_practica}</td>
            <td>${curso.creditos}</td>
            <td>${curso.estado_curso}</td>
            <td>${curso.area_estudio}</td>
            <td>${curso.nombre_modalidad}</td>
        </tr>
    `).join('');
}

function selectCurso(curso) {
    document.getElementById('curso_input').value = curso.nombre_curso;
    document.getElementById('curso_id').value = curso.codigo_curso;
    document.getElementById('codigo').value = curso.codigo_curso;
    document.getElementById('hrsTeoricas').value = curso.h_teoria;
    document.getElementById('hrsPracticas').value = curso.h_practica;
    document.getElementById('creditos').value = curso.creditos;

    const modalidadSelect = document.getElementById('modalidad');
    for (let i = 0; i < modalidadSelect.options.length; i++) {
        if (modalidadSelect.options[i].text === curso.nombre_modalidad) {
            modalidadSelect.selectedIndex = i;
            break;
        }
    }

    document.getElementById('estado').checked = curso.estado_curso === 'Activado';

    const areaEstudioSelect = document.getElementById('areaEstudio');
    for (let i = 0; i < areaEstudioSelect.options.length; i++) {
        if (areaEstudioSelect.options[i].text === curso.area_estudio) {
            areaEstudioSelect.selectedIndex = i;
            break;
        }
    }

    document.getElementById('ciclo').value = curso.ciclo;
}

document.addEventListener('DOMContentLoaded', function () {
    const hrsTeoricasInput = document.getElementById('hrsTeoricas');
    const hrsPracticasInput = document.getElementById('hrsPracticas');
    const creditosInput = document.getElementById('creditos');
    const cicloSelect = document.getElementById('ciclo');

    function calculateCredits() {
        let hrsTeoricas = parseFloat(hrsTeoricasInput.value) || 0;
        let hrsPracticas = parseFloat(hrsPracticasInput.value) || 0;

        if (hrsTeoricas < 1) hrsTeoricas = 1;
        if (hrsPracticas < 1) hrsPracticas = 1;

        const creditos = Math.round(hrsTeoricas + (hrsPracticas / 2));
        creditosInput.value = creditos;
    }

    calculateCredits();

    hrsTeoricasInput.addEventListener('input', calculateCredits);
    hrsPracticasInput.addEventListener('input', calculateCredits);
    const modificar = document.getElementById('btnModificar');

    const selectedCiclo = localStorage.getItem('selectedCiclo');
    if (selectedCiclo) {
        cicloSelect.value = selectedCiclo;
        filtrarCursos3();
    }

    cicloSelect.addEventListener('change', () => {
        if(!modificar.disabled && !cicloSelect.value){
            clearFormFields();

            const guardar = document.getElementById('btnGuardar');
            const modificar = document.getElementById('btnModificar');
            const eliminar = document.getElementById('btnEliminar');
        
            // Desactiva los botones inicialmente
            guardar.disabled = true;
            modificar.disabled = true;
            eliminar.disabled = true;
        }

        filtrarCursos3();
        
        const nuevo = document.getElementById('btnNuevo');
        if (nuevo.disabled && !cicloSelect.value){
            const nuevo = document.getElementById('btnNuevo');
            nuevo.disabled = false;

            const guardar = document.getElementById('btnGuardar');
            guardar.disabled = true;
        }

        const guardar = document.getElementById('btnGuardar');
        if(guardar.disabled && !cicloSelect.value){
            clearFormFields();
        }

    });
    cicloSelect.addEventListener('input', filtrarCursos3);
});

function handleKeyUp() {
    const inputElement = document.getElementById('curso_input').value;
    const cicloSelect = document.getElementById('ciclo').value;
        if(!inputElement && cicloSelect)  {
            const cicloSelect = document.getElementById('ciclo');
            cicloSelect.value = '';


            const guardar = document.getElementById('btnGuardar');
            const modificar = document.getElementById('btnModificar');
            const eliminar = document.getElementById('btnEliminar');
        
            // Desactiva los botones inicialmente
            guardar.disabled = true;
            modificar.disabled = true;
            eliminar.disabled = true;
            //clearFormFields();

            document.getElementById('codigo').value = '';
            document.getElementById('hrsTeoricas').value = '';
            document.getElementById('hrsPracticas').value = '';
            document.getElementById('creditos').value = '';
            document.getElementById('modalidad').value = '';
            document.getElementById('estado').checked = false;
            document.getElementById('areaEstudio').value = '';

            const nuevo = document.getElementById('btnNuevo');
            nuevo.disabled = false;
        }


    filtrarCursos3();
    validateLettersOnly();
}

/*
async function generarCodigoCurso(event) {
    event.preventDefault(); // Evitar que el botón provoque un submit del formulario
    const response = await fetch('/api/codigos_curso');
    const data = await response.json();
    const codigosExistentes = data.cursos.map(curso => curso.codigo_curso);

    let codigo;
    do {
        codigo = generarCodigoAleatorio();
    } while (codigosExistentes.includes(codigo));

    document.getElementById('codigo').value = codigo;
}

function generarCodigoAleatorio() {
    const caracteres = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
    let codigo = '';
    for (let i = 0; i < 12; i++) {  // Ajuste de la longitud del código a 12 caracteres
        const indiceAleatorio = Math.floor(Math.random() * caracteres.length);
        codigo += caracteres.charAt(indiceAleatorio);
    }
    return codigo;
}
*/
async function guardarCurso() {
    const formData = new FormData(document.getElementById('formMantenimientoCurso'));
    const data = {};
    formData.forEach((value, key) => {
        if (value === '') {
            data[key] = null; // Asigna null si el valor está vacío
        } else {
            data[key] = value;
        }
    });

    const response = await fetch('/guardar_cursos', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
    });

    if (response.ok) {
        showFlashMessage('success', 'Curso guardado exitosamente');
        setTimeout(() => location.reload(), 1500);
    } else {
        const errorData = await response.json();
        showFlashMessage('warning', errorData.error);
    }
}

document.getElementById('guardarBtn').addEventListener('click', (event) => {
    event.preventDefault();
    guardarCurso();
});

async function modificarCurso() {
    const formData = new FormData(document.getElementById('formMantenimientoCurso'));
    const data = {};
    formData.forEach((value, key) => {
        if (value === '') {
            data[key] = null; // Asigna null si el valor está vacío
        } else {
            data[key] = value;
        }
    });

    // Convertir los valores booleanos del checkbox
    data['estado'] = document.getElementById('estado').checked ? "on" : "off";

    const response = await fetch('/modificar_cursos', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
    });

    if (response.ok) {
        showFlashMessage('success', 'Curso modificado exitosamente');
        setTimeout(() => location.reload(), 1500);
    } else {
        const errorData = await response.json();
        showFlashMessage('warning', errorData.error);
    }
}

document.getElementById('modificarBtn').addEventListener('click', (event) => {
    event.preventDefault();
    modificarCurso();
});

/*
function showAlert(message, type) {
    Swal.fire({
        icon: type,
        title: message,
        showConfirmButton: false,
        timer: 10000,
        toast: true,
        position: 'top-end',
        customClass: {
            popup: 'custom-swal-popup'
        }
    });
}
*/

async function eliminarCurso() {
    const formData = new FormData(document.getElementById('formMantenimientoCurso'));
    const data = {};
    formData.forEach((value, key) => (data[key] = value));

    try {
        const response = await fetch('/eliminar_cursos', {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });

        if (response.ok) {
            var closeButton = document.querySelector('button.btn-close[data-bs-dismiss="modal"]');

            // Verificar si el botón ha sido encontrado
            if (closeButton) {
                // Realizar alguna acción, por ejemplo, hacer clic en el botón
                closeButton.click();
            }
            showFlashMessage('success', 'Curso eliminado exitosamente');
            setTimeout(() => location.reload(), 1500);
        } else {
            const errorData = await response.json();
            showFlashMessage('warning', errorData.error);
        }
    } catch (error) {
        showFlashMessage('danger', 'Error al eliminar el curso: ' + error.message);
    }
}


function nuevoCurso() {
    clearFormFields();
}

function cancelarCurso() {
    document.getElementById('formMantenimientoCurso').reset();
    const nuevo = document.getElementById('btnNuevo');
    const guardar = document.getElementById('btnGuardar');
    const modificar = document.getElementById('btnModificar');
    const eliminar = document.getElementById('btnEliminar');
    // Desactiva los botones inicialmente
    nuevo.disabled = false;
    guardar.disabled = true;
    modificar.disabled = true;
    eliminar.disabled = true;
    
    cargar_ciclos();
}

function actualizarCiclos() {
    const escuelaId = document.getElementById('id_escuela').value;
    const planId = document.getElementById('planEstudio').value;

    if (escuelaId && planId) {
        fetch(`/api/ciclos?escuela_id=${encodeURIComponent(escuelaId)}&plan_id=${encodeURIComponent(planId)}`)
            .then(response => response.json())
            .then(data => {
                const cicloSelect = document.getElementById('ciclo');
                cicloSelect.innerHTML = '';
                const option = document.createElement('option');
                option.value = '';
                option.text = '-Seleccione un ciclo-';
                cicloSelect.appendChild(option);
                data.ciclos.forEach(ciclo => {
                    const option = document.createElement('option');
                    option.value = ciclo.ciclo;
                    option.text = ciclo.ciclo;
                    cicloSelect.appendChild(option);
                });

                const selectedCiclo = localStorage.getItem('selectedCiclo');
                if (selectedCiclo) {
                    cicloSelect.value = selectedCiclo;
                }

            });
    }
}

function actualizarCursos() {
    const escuela = document.getElementById('id_escuela').value;
    const plan = document.getElementById('planEstudio').value;
    const page = 1; // Reiniciar la paginación a la primera página

    if (escuela && plan) {
        fetch(`/obtener_cursos_normales?page=${page}&escuela=${escuela}&plan=${plan}`)
            .then(response => response.json())
            .then(data => {
                updateTable(data.cursos);
                updatePagination(data.total_pages, page);
            })
            .catch(error => console.error('Error:', error));
    }
}

function updatePagination(totalPages, currentPage) {
    const pagination = document.querySelector('.pagination');
    pagination.innerHTML = `
        <li class="page-item ${currentPage == 1 ? 'disabled' : ''}">
            <a class="page-link" href="#" aria-label="Previous" onclick="changePage(${currentPage - 1})">
                <span aria-hidden="true">&laquo;</span>
            </a>
        </li>
        ${Array.from({ length: totalPages }, (_, i) => `
            <li class="page-item ${i + 1 == currentPage ? 'active' : ''}">
                <a class="page-link" href="#" onclick="changePage(${i + 1})">${i + 1}</a>
            </li>
        `).join('')}
        <li class="page-item ${currentPage == totalPages ? 'disabled' : ''}">
            <a class="page-link" href="#" aria-label="Next" onclick="changePage(${currentPage + 1})">
                <span aria-hidden="true">&raquo;</span>
            </a>
        </li>
    `;
}

function changePage(page) {
    const escuela = document.getElementById('id_escuela').value;
    const plan = document.getElementById('planEstudio').value;
    const cicloSelect = document.getElementById('ciclo');
    const nombre = document.getElementById('curso_id').value;

    // Resetear el ciclo a "-Seleccione un ciclo-"
    cicloSelect.value = '';

    let url = `/obtener_cursos_normales?page=${page}&escuela=${escuela}&plan=${plan}`;
    if (cicloSelect.value) {
        url += `&ciclo=${encodeURIComponent(cicloSelect.value)}`;
    }

    fetch(url)
        .then(response => response.json())
        .then(data => {
            updateTable(data.cursos);
            updatePagination(data.total_pages, page);
        })
        .catch(error => console.error('Error:', error));
}

function handleKeyUp_1() {
    actualizarCursos();
    actualizarCiclos();
}

function validateNumbersOnly_1() {
    const input = document.getElementById('hrsTeoricas');
    let value = input.value;
    const numbersOnly = /^(0?[1-9]|[1-9][0-9]|100)$/;

    // Check if the entire value is valid
    if (numbersOnly.test(value)) {
        input.classList.remove('input-error');
    } else {
        // If not valid, check part of the value from the start
        let validValue = '';
        for (let i = 0; i < value.length; i++) {
            validValue += value[i];
            if (!numbersOnly.test(validValue)) {
                validValue = validValue.slice(0, -1);
                break;
            }
        }
        input.value = validValue;
        input.classList.add('input-error');
    }
}

function validateNumbersOnly_2() {
    const input = document.getElementById('hrsPracticas');
    let value = input.value;
    const numbersOnly = /^(0?[1-9]|[1-9][0-9]|100)$/;

    // Check if the entire value is valid
    if (numbersOnly.test(value)) {
        input.classList.remove('input-error');
    } else {
        // If not valid, check part of the value from the start
        let validValue = '';
        for (let i = 0; i < value.length; i++) {
            validValue += value[i];
            if (!numbersOnly.test(validValue)) {
                validValue = validValue.slice(0, -1);
                break;
            }
        }
        input.value = validValue;
        input.classList.add('input-error');
    }
}

function validateLettersOnly_3() {
    const input = document.getElementById('codigo');
    let value = input.value;
    value = value.toUpperCase(); // Convertir todas las letras a mayúsculas
    const lettersOnly = /^[A-Z0-9]+$/;

    if (!lettersOnly.test(value)) {
        input.value = value.replace(/[^A-Z0-9]/g, '');
        input.classList.add('input-error');
    } else {
        input.value = value; // Actualizar el valor del input con la conversión a mayúsculas
        input.classList.remove('input-error');
    }
}

function filtrarCursosPorCiclo() {
    const escuela = document.getElementById('id_escuela').value;
    const plan = document.getElementById('planEstudio').value;
    const ciclo = document.getElementById('ciclo').value;

    // Guardar los valores del formulario
    const nombre = document.getElementById('curso_input').value;
    const codigo = document.getElementById('codigo').value;
    const teoria = document.getElementById('hrsTeoricas').value;
    const practica = document.getElementById('hrsPracticas').value;
    const credito = document.getElementById('creditos').value;
    const modalidad = document.getElementById('modalidad').value;
    const estado = document.getElementById('estado').checked;
    const area = document.getElementById('areaEstudio').value;

    // Limpiar los campos del formulario
    clearFormFields();


    let url = `/filtrar_cursos_normales?escuela=${encodeURIComponent(escuela)}&plan=${encodeURIComponent(plan)}`;
    if (ciclo) {
        url += `&ciclo=${encodeURIComponent(ciclo)}`;
    }

    fetch(url)
        .then(response => response.json())
        .then(data => {
            updateTable(data);

            // Restaurar los valores del formulario
            document.getElementById('curso_input').value = nombre;
            document.getElementById('codigo').value = codigo;
            document.getElementById('hrsTeoricas').value = teoria;
            document.getElementById('hrsPracticas').value = practica;
            document.getElementById('creditos').value = credito;
            document.getElementById('modalidad').value = modalidad;
            document.getElementById('estado').checked = estado;
            document.getElementById('areaEstudio').value = area;
        })
        .catch(error => console.error('Error:', error));
}

document.addEventListener('DOMContentLoaded', function () {
    const cicloSelect = document.getElementById('ciclo');

    cicloSelect.addEventListener('change', filtrarCursosPorCiclo);
    cicloSelect.addEventListener('input', filtrarCursosPorCiclo);
});

document.getElementById('ciclo').addEventListener('change', () => {
    filtrarCursos3();
});

document.getElementById('curso_input').addEventListener('input', () => {
    filtrarCursos3();
});

function showFlashMessage(category, message) {
    const alertBox = document.getElementById('custom-alert');
    const alertMessage = document.getElementById('custom-alert-message');
    const closeButton = alertBox.querySelector('.close-btn');

    // Set the message
    alertMessage.textContent = message;

    // Determine the class based on the category
    let alertClass;
    if (category === 'success') {
        alertClass = 'alert-success';
    } else if (category === 'danger') {
        alertClass = 'alert-danger';
    } else if (category === 'warning') {
        alertClass = 'alert-warning';
    } else {
        alertClass = 'alert-info';
    }

    // Remove existing classes and add new class
    alertBox.className = `alert ${alertClass}`;
    alertBox.classList.remove('alert-hidden');

    // Remove hidden attribute
    alertBox.removeAttribute('hidden');

    // Close button functionality
    closeButton.onclick = () => {
        alertBox.classList.add('alert-hidden');
        alertBox.setAttribute('hidden', true);

    };
}

document.addEventListener('DOMContentLoaded', function() {
    document.querySelector('#custom-alert .close-btn').addEventListener('click', function() {
        document.getElementById('custom-alert').classList.add('alert-hidden');
    });
});

/*
function showFlashMessage(category, message) {
    let icon;
    let toastClass;

    if (category === 'success') {
        icon = 'success';
        toastClass = 'toast-success';
    } else if (category === 'danger') {
        icon = 'error';
        toastClass = 'toast-danger';
    } else {
        icon = 'info';
        toastClass = 'toast-info';
    }

    Swal.fire({
        title: message,
        showConfirmButton: false,
        timer: 3000,
        customClass: {
             popup: `colored-toast ${toastClass}`
        },
        didOpen: (toast) => {
            const closeButton = document.createElement('button');
            closeButton.innerHTML = '&times;';
            closeButton.classList.add('swal2-close');
            closeButton.onclick = () => Swal.close();
            toast.appendChild(closeButton);
        }
    });
}
*/

/*function showFlashMessage(category, message) {
    let icon;
    if (category === 'success') {
        icon = 'success';
    } else if (category === 'danger') {
        icon = 'error';
    } else {
        icon = 'info';
    }

    Swal.fire({
        icon: icon,
        title: message,
        showConfirmButton: true,
        timer: 3000,
        customClass: {
            popup: 'colored-toast'
        }
    });
}*/

/*function showFlashMessage(category, message) {
    let icon;
    if (category === 'success') {
        icon = 'success';
    } else if (category === 'danger') {
        icon = 'error';
    } else {
        icon = 'info';
    }

    Swal.fire({
        icon: icon,
        title: message,
        showConfirmButton: false,
        timer: 3000,
        toast: true,
        position: 'top-end',
        customClass: {
            popup: 'colored-toast'
        }
    });
}*/