// -------> JS PARA FILTRAR LAS ESCUELAS <-------

function filtrarEscuelas(inputId, resultadosId, url) {
    // Obtener el valor del campo de entrada
    var terminoBusqueda = document.getElementById(inputId).value;

    // Crear una solicitud AJAX
    var solicitud = new XMLHttpRequest();
    var fullUrl = url + '?query=' + encodeURIComponent(terminoBusqueda);

    solicitud.open('GET', fullUrl, true);
    solicitud.onreadystatechange = function() {
        if (solicitud.readyState === 4 && solicitud.status === 200) {
            // Convertir la respuesta JSON en una lista de docentes
            var listaEscuelas = JSON.parse(solicitud.responseText);
            
            // Obtener el contenedor de resultados
            var contenedorResultados = document.getElementById(resultadosId);
            
            // Limpiar resultados anteriores
            contenedorResultados.innerHTML = '';
            
            // Mostrar los docentes filtrados
            listaEscuelas.forEach(function(docente) {
                var resultado = document.createElement('div');
                resultado.textContent = docente.apellido_paterno + ' ' + docente.apellido_materno + ' ' + docente.nombre_docente;
                
                // Agregar un evento al resultado
                resultado.onclick = function() {
                    // Al hacer clic, establecer el campo de entrada y el ID oculto
                    document.getElementById(inputId).value = resultado.textContent;
                    document.getElementById('docente_id').value = docente.dni_docente;
                    // Limpiar el contenedor de resultados
                    contenedorResultados.innerHTML = '';
                };
                
                // Agregar el resultado al contenedor
                contenedorResultados.appendChild(resultado);
            });
        }
    };
    
    // Enviar la solicitud
    solicitud.send();
}