function filtrarCursos() {
    const input = document.getElementById('curso_input').value;
    const cursosBody = document.getElementById('cursos_body');
    
    fetch(`/filtrar_cursos?nombre=${input}`)
        .then(response => response.json())
        .then(data => {
            cursosBody.innerHTML = data.map(curso => `
                <tr>
                    <td class="w-1">${curso.codigo_curso}</td>
                    <td>${curso.ciclo}</td>
                    <td style="text-align: justify;">${curso.nombre_curso}</td>
                    <td>
                        <input class="cant" type="number" id="spinner_${curso.curso_id}" name="spinner_${curso.curso_id}" min="1" max="100" step="1" value="${curso.numero_grupo_horario}">
                    </td>
                    <td id="${curso.curso_id}" class="g">
                        <input class="cursosselec" type="checkbox">
                    </td>
                </tr>
            `).join('');
            addEventListenersToCheckboxes();
            addEventListenersToCantidadInputs(); // Asegúrate de llamar a esta función aquí
            cargarEstado();
        })
        .catch(error => console.error('Error:', error));
}


function filtrarCursos2(inputId, resultadosId, url) {
    // Obtener el valor del campo de entrada
    var terminoBusqueda = document.getElementById(inputId).value.trim();
    var semestreId = document.getElementById("id_semestre").value;
    var escuelaId = document.getElementById("id_escuela").value;
// Crear una solicitud AJAX
    var solicitud = new XMLHttpRequest();
    solicitud.open('POST', url, true);
    solicitud.setRequestHeader('Content-Type', 'application/json');

    // Manejar la respuesta
    solicitud.onload = function () {
        if (solicitud.status === 200) {
            // Convertir la respuesta JSON en una lista de cursos
            var listaCursos = JSON.parse(solicitud.responseText);
            
            // Obtener el contenedor de resultados
            var contenedorResultados = document.getElementById(resultadosId);
            
            // Limpiar resultados anteriores
            contenedorResultados.innerHTML = '';
            
            // Mostrar los cursos filtrados
            listaCursos.forEach(function(curso) {
                var resultado = document.createElement('div');
                resultado.textContent = curso.nombre_curso;
                
                // Agregar un evento al resultado
                resultado.onclick = function() {
                    // Al hacer clic, establecer el campo de entrada y el ID oculto
                    document.getElementById(inputId).value = resultado.textContent;
                    document.getElementById('curso_id').value = curso.curso_id;
                    // Limpiar el contenedor de resultados
                    contenedorResultados.innerHTML = '';
                };
                
                // Agregar el resultado al contenedor
                contenedorResultados.appendChild(resultado);
            });
        } else {
            console.error('Error al cargar los cursos: ' + solicitud.statusText);
        }
    };
    
    // Enviar la solicitud con los datos JSON
    solicitud.send(JSON.stringify({ termino_busqueda: terminoBusqueda, id_semestre: semestreId, id_escuela: escuelaId }));
}

document.getElementById('curso_input').addEventListener('input', function() {
    filtrarCursos('curso_input', 'resultados_cursos', '/obtener_cursos');
});