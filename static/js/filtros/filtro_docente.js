function filtrarDocentesbutton() {
    let input = document.getElementById('docente_input').value;
    let codigoSemestre = document.getElementById('id_semestre').value;
    let docentesBody = document.getElementById('docentes_body');
    
    let url = `/filtrar_docentes?codigo_semestre=${codigoSemestre}`;
    
    if (input) {
        url += `&nombre=${input}`;
    }
    
    fetch(url)
        .then(response => response.json())
        .then(data => {
            docentesBody.innerHTML = ''; // Limpiar resultados anteriores
            data.forEach(docente => {
                let row = `<tr>
                            <td>${docente.dni}</td>
                            <td style="text-align: start">${docente.nombre}</td>
                            <td>${docente.estado}</td>
                            <td><input class="docentesselec" type="checkbox" ${docente.estado === "Sin carga" ? "disabled" : ""}></td>
                        </tr>`;
                docentesBody.insertAdjacentHTML('beforeend', row);
            });
        })
        .catch(error => console.error('Error:', error));
        
    if (input === '') {
        // Si el input está vacío, redirige a la URL de carga inicial
        window.location.href = `/descargar_horario?id_semestre=${codigoSemestre}`;
    }
}

function filtrarDocentes(inputId, resultadosId, url) {
    var terminoBusqueda = document.getElementById(inputId).value;
    var solicitud = new XMLHttpRequest();
    var fullUrl = url + '?query=' + encodeURIComponent(terminoBusqueda);

    solicitud.open('GET', fullUrl, true);
    solicitud.onreadystatechange = function() {
        if (solicitud.readyState === 4 && solicitud.status === 200) {
            var listaDocentes = JSON.parse(solicitud.responseText);
            var contenedorResultados = document.getElementById(resultadosId);
            contenedorResultados.innerHTML = '';
            
            listaDocentes.forEach(function(docente) {
                var resultado = document.createElement('div');
                resultado.textContent = docente.apellido_paterno + ' ' + docente.apellido_materno + ' ' + docente.nombre_docente;
                resultado.onclick = function() {
                    document.getElementById(inputId).value = resultado.textContent;
                    document.getElementById('docente_id').value = docente.dni_docente;
                    contenedorResultados.innerHTML = '';
                };
                contenedorResultados.appendChild(resultado);
            });
        }
    };
    solicitud.send();
}
