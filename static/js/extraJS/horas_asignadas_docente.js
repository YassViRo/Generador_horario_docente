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
                            <td>${docente.max_horas}</td>
                            <td>${docente.horas_asignadas}</td>
                        </tr>`;
                docentesBody.insertAdjacentHTML('beforeend', row);
            });
        })
        .catch(error => console.error('Error:', error));
        
    if (input === '') {
        // Si el input está vacío, redirige a la URL de carga inicial
        window.location.href = `/rep_horas_asignadas_docente?id_semestre=${codigoSemestre}`;
    }
}
