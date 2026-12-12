document.addEventListener("DOMContentLoaded", function () {
    const edificioDropdown = document.getElementById('id_edificio');
    const escuelaDropdown = document.getElementById('id_escuela');
    const semestreDropdown = document.getElementById('id_semestre');
    const ambienteDropdown = document.getElementById('id_asignacion');

    function updateAmbienteDropdown() {
        const edificioId = edificioDropdown.value;
        const escuelaId = escuelaDropdown.value;
        const semestreId = semestreDropdown.value;

        if (edificioId && escuelaId && semestreId) {
            fetch(`/filtrar_ambientes?edificio_id=${edificioId}&escuela_id=${escuelaId}&semestre_id=${semestreId}`)
                .then(response => {
                    if (!response.ok) {
                        throw new Error('Network response was not ok');
                    }
                    return response.json();
                })
                .then(data => {
                    ambienteDropdown.innerHTML = '<option value="">Seleccione una opción</option>';
                    data.forEach(ambiente => {
                        const option = document.createElement('option');
                        option.value = ambiente['asignacion_id'];
                        option.textContent = ambiente['descripcion_ambiente'];
                        ambienteDropdown.appendChild(option);
                    });
                })
                .catch(error => console.error('Error fetching ambientes:', error));
        } else {
            ambienteDropdown.innerHTML = '<option value="">Seleccione una opción</option>';
        }
    }

    edificioDropdown.addEventListener('change', updateAmbienteDropdown);
    escuelaDropdown.addEventListener('change', updateAmbienteDropdown);
    semestreDropdown.addEventListener('change', updateAmbienteDropdown);

    updateAmbienteDropdown();
});
