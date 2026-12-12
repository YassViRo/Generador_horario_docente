// Array de objetos que representa los días de la semana
const dias = [
    { id: 1, nombre: 'Lunes' },
    { id: 2, nombre: 'Martes' },
    { id: 3, nombre: 'Miércoles' },
    { id: 4, nombre: 'Jueves' },
    { id: 5, nombre: 'Viernes' },
    { id: 6, nombre: 'Sábado' },
    { id: 7, nombre: 'Domingo' }
];

// Referencia al cuerpo de la tabla donde se mostrarán los días
const cuerpoTabla = document.getElementById('tabla_dia');

// Campo oculto para almacenar las selecciones de días
const diasSeleccionadosInput = document.getElementById('diasSeleccionados');

// Función para cargar las selecciones guardadas en localStorage
function cargarSelecciones() {
    return JSON.parse(localStorage.getItem('diasSeleccionados')) || [];
}

// Función para guardar una selección en localStorage
function guardarSeleccion(id, estaMarcado) {
    let diasGuardados = cargarSelecciones();
    if (estaMarcado) {
        if (!diasGuardados.includes(id)) {
            diasGuardados.push(id);
        }
    } else {
        diasGuardados = diasGuardados.filter(diaId => diaId !== id);
    }
    localStorage.setItem('diasSeleccionados', JSON.stringify(diasGuardados));
    diasSeleccionadosInput.value = JSON.stringify(diasGuardados);
}

// Función para cargar días activos desde la API y actualizar localStorage
function cargarDiasActivos() {
    fetch('/api/diasactivos')
        .then(response => response.json())
        .then(data => {
            const diasActivos = data.diasac; // Asumiendo que la API devuelve un objeto con la clave 'diasac'
            localStorage.setItem('diasSeleccionados', JSON.stringify(diasActivos));
            diasSeleccionadosInput.value = JSON.stringify(diasActivos);
            marcarDiasActivos(diasActivos);
        })
        .catch(error => console.error('Error fetching días activos:', error));
}

// Función para marcar los días activos en la tabla
function marcarDiasActivos(diasActivos) {
    diasActivos.forEach(id => {
        const checkbox = document.getElementById(`dia_${id}`);
        if (checkbox) {
            checkbox.checked = true;
        }
    });
}

// Crear filas en la tabla para cada día
dias.forEach(dia => {
    const fila = document.createElement('tr');
    fila.innerHTML = `
        <td>${dia.id}</td>
        <td style="text-align: start;">${dia.nombre}</td>
        <td><input type="checkbox" name="dia_${dia.nombre.toLowerCase()}" id="dia_${dia.id}"></td>
    `;
    fila.querySelector('input[type="checkbox"]').addEventListener('change', (event) => {
        guardarSeleccion(dia.id, event.target.checked);
    });
    cuerpoTabla.appendChild(fila);
});

// Cargar las selecciones guardadas al finalizar la creación de las filas
const diasSeleccionados = cargarSelecciones();
if (diasSeleccionados.length === 0) {
    cargarDiasActivos();
} else {
    diasSeleccionadosInput.value = JSON.stringify(diasSeleccionados);
    marcarDiasActivos(diasSeleccionados);
}

// Manejar el envío del formulario para actualizar el campo oculto con las selecciones actuales
document.getElementById('form-activacion-dias').addEventListener('submit', () => {
    diasSeleccionadosInput.value = JSON.stringify(cargarSelecciones());
});

// Evento para el checkbox "todos_dias"
document.getElementById('todos-dias').addEventListener('change', (event) => {
    const todosMarcados = event.target.checked;
    dias.forEach(dia => {
        const checkbox = document.getElementById(`dia_${dia.id}`);
        checkbox.checked = todosMarcados;
        guardarSeleccion(dia.id, todosMarcados);
    });
});

// Botones para eliminar localStorage y recargar la página
document.querySelectorAll('.eliminarLocalStorageBtn').forEach(button => {
    button.addEventListener('click', function() {
        setTimeout(() => {
            localStorage.removeItem('diasSeleccionados');
            location.reload();
        }, 100); // Esperar 100 milisegundos antes de ejecutar
    });
});

