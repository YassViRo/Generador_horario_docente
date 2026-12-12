let banderaAccion = 0;

window.onload = function () {
    verificarCursoVacio();
}

document.addEventListener("DOMContentLoaded", function () {
    const nuevoBtn = document.getElementById("nuevoHorario");
    const actualizarBtn = document.getElementById("actualizarHorario");
    const cancelarBtn = document.getElementById("cancelar");
    const cursoInputNuevo = document.getElementById("curso_input");
    const cursoInputActualizar = document.getElementById("curso");

    nuevoBtn.addEventListener("click", function () {
        actualizarBtn.disabled = true;
        cancelarBtn.disabled = false;
        banderaAccion = 1;
        habilitarSecciones();
    });

    actualizarBtn.addEventListener("click", function () {
        nuevoBtn.disabled = true;
        cancelarBtn.disabled = false;
        console.log("seccion actualizar")
        banderaAccion = 2;
        habilitarSecciones();
    });

    cancelarBtn.addEventListener("click", function () {
        nuevoBtn.disabled = false;
        actualizarBtn.disabled = false;
        cancelarBtn.disabled = true;
        document.getElementById('curso_input').value = '';
        document.getElementById('fieldset-curso').disabled = true;
        document.getElementById('fieldset-disponibilidad').disabled = true;
        document.getElementById('fieldset-horario').disabled = true;
        limpiarFieldsets();
        
        verificarCursoVacio();
        banderaAccion = 0;
    });

    cursoInputNuevo.addEventListener("keyup", function () {
        filtrarCursos('id_escuela', 'curso_input', 'resultados_cursos', '/gestion_de_horario');
    });

    cursoInputActualizar.addEventListener("keyup", function () {
        filtrarCursos('id_escuela', 'curso', 'resultados_cursos_horario', '/gestion_de_horario');
    });

    //asignarFuncionClickCeldas();
});

function habilitarSecciones() {
    if (banderaAccion == 1) { // Nuevo horario
        listarEdificios();
        document.getElementById('fieldset-curso').disabled = true;
        document.getElementById('fieldset-disponibilidad').disabled = false;
        document.getElementById('curso').disabled = false;
        document.getElementById('fieldset-horario').disabled = false;
    } else if (banderaAccion == 2) { // Actualizar horario
        listarEdificios();
        document.getElementById('fieldset-curso').disabled = false;
        document.getElementById('fieldset-disponibilidad').disabled = true;
        document.getElementById('curso').disabled = true;
        document.getElementById('fieldset-horario').disabled = false;
    }
}
