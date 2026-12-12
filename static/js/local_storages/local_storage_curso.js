document.addEventListener('DOMContentLoaded', function() {
    const checkboxPrincipal = document.getElementById('todos-cursos');

    if (!localStorage.getItem('cursosSeleccionados')) {
        fetchCursosFromDB();
    } else {
        cargarEstado();
    }
    addEventListenersToCheckboxes();
    addEventListenersToCantidadInputs();

    // Manejar el cambio en el estado del checkbox principal
    checkboxPrincipal.addEventListener('change', () => toggleAllChecks(checkboxPrincipal));

    

    var form = document.getElementById('formCursos'); // Asegúrate de que tu formulario tenga este ID
    form.addEventListener('submit', function(event) {
        event.preventDefault(); // Prevenir el envío normal del formulario

        // Obtener datos del localStorage
        var cursosSeleccionados = [];
        for (var i = 0; i < localStorage.length; i++) {
            var key = localStorage.key(i);
            var value = JSON.parse(localStorage.getItem(key));
            if (Array.isArray(value) && value.length === 2) {
                cursosSeleccionados.push(value); // Añadir directamente el par [id, cantidad]
            }
        }

        // Convertir los datos a un string JSON
        var inputHidden = document.createElement('input');
        inputHidden.type = 'hidden';
        inputHidden.name = 'cursosSeleccionados';
        inputHidden.value = JSON.stringify(cursosSeleccionados);
        form.appendChild(inputHidden);

        // Enviar el formulario
        form.submit();
    });
});

function fetchCursosFromDB() {
    fetch('/api/cursos?page=1&per_page=100') // Ajusta los parámetros según sea necesario
        .then(response => response.json())
        .then(data => {
            const cursosConGrupo = data.cursos.filter(curso => curso.grupo_horario > 0); // Filtrar cursos con grupo_horario > 0
            const cursosSeleccionados = cursosConGrupo.map(curso => [curso.curso_id, curso.grupo_horario]);
            localStorage.setItem('cursosSeleccionados', JSON.stringify(cursosSeleccionados));
            console.log("Datos almacenados en localStorage:", cursosSeleccionados); // Verificar los datos almacenados en localStorage
            cargarEstado();
        })
        .catch(error => console.error('Error fetching cursos:', error));
}

function toggleAllChecks(source) {
    document.querySelectorAll('.cursosselec').forEach(checkbox => {
        checkbox.checked = source.checked;
        const inputCantidad = checkbox.closest('tr').querySelector('.cant');
        inputCantidad.disabled = !checkbox.checked;

        // Si el checkbox se activa y el valor del input es 0, establece el valor del input en 1
        if (source.checked && inputCantidad.value === '0') {
            inputCantidad.value = '1';
        }
        
        guardarEstado(checkbox, inputCantidad.value);
    });
}


function addEventListenersToCheckboxes() {
    document.querySelectorAll('.cursosselec').forEach(checkbox => {
        checkbox.addEventListener('change', () => {
            const inputCantidad = checkbox.closest('tr').querySelector('.cant');
            inputCantidad.disabled = !checkbox.checked;

            // Si el checkbox se activa y el valor del input es 0, establece el valor del input en 1
            if (checkbox.checked && inputCantidad.value === '0') {
                inputCantidad.value = '1';
            }

            guardarEstado(checkbox, inputCantidad.value);
            document.getElementById('todos-cursos').checked = Array.from(document.querySelectorAll('.cursosselec')).every(chk => chk.checked);
        });
    });
}


function addEventListenersToCantidadInputs() {
    document.querySelectorAll('.cant').forEach(input => {
        input.addEventListener('input', () => {
            const checkbox = input.closest('tr').querySelector('.cursosselec');
            if (checkbox.checked) {
                console.log(`Actualizando cantidad para el curso ${checkbox.closest('td').id}: ${input.value}`);
                guardarEstado(checkbox, input.value);
            }
        });
    });
}


function cargarEstado() {
    const data = JSON.parse(localStorage.getItem('cursosSeleccionados')) || [];
    
    document.querySelectorAll('.cursosselec').forEach(checkbox => {
        const checkboxId = checkbox.closest('td').id;
        const estado = data.find(item => item[0] === parseInt(checkboxId));
        const inputCantidad = checkbox.closest('tr').querySelector('.cant');
        
        if (estado) {
            checkbox.checked = true;
            inputCantidad.value = estado[1];
            inputCantidad.disabled = false;
        } else {
            checkbox.checked = false;
            inputCantidad.disabled = true;
        }
    });
    document.getElementById('todos-cursos').checked = Array.from(document.querySelectorAll('.cursosselec')).every(chk => chk.checked);
}


// Función para guardar el estado del input de cantidad en localStorage
function guardarEstado(checkbox, cantidad) {
    const checkboxId = checkbox.closest('td').id; // El id del td que contiene el checkbox
    let data = JSON.parse(localStorage.getItem('cursosSeleccionados')) || [];

    // Si el checkbox está marcado, se guarda el par [id, cantidad], de lo contrario, se elimina
    if (checkbox.checked) {
        const index = data.findIndex(item => item[0] === parseInt(checkboxId));
        if (index !== -1) {
            data[index] = [parseInt(checkboxId, 10), parseInt(cantidad, 10)];
        } else {
            data.push([parseInt(checkboxId, 10), parseInt(cantidad, 10)]);
        }
    } else {
        data = data.filter(item => item[0] !== parseInt(checkboxId, 10));
    }

    localStorage.setItem('cursosSeleccionados', JSON.stringify(data)); // Guardar en localStorage
    var inputHidden = document.getElementById('cursosSeleccionados');

    // Obtener datos del localStorage
    var cursosSeleccionados = JSON.parse(localStorage.getItem('cursosSeleccionados')) || [];

    // Asignar los datos al input oculto
    inputHidden.value = JSON.stringify(cursosSeleccionados);
    
}


document.addEventListener('DOMContentLoaded', function() {
    // Obtener el input oculto
    var inputHidden = document.getElementById('cursosSeleccionados');

    // Obtener datos del localStorage
    var cursosSeleccionados = JSON.parse(localStorage.getItem('cursosSeleccionados')) || [];

    // Asignar los datos al input oculto
    inputHidden.value = JSON.stringify(cursosSeleccionados);
});


document.querySelectorAll('.eliminarLocalStorageCursosSeleccionados').forEach(button => {
    button.addEventListener('click', function() {
            localStorage.removeItem('cursosSeleccionados');
            localStorage.removeItem('docentesAsignados');
    });
});
