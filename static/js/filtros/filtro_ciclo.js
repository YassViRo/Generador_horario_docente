document.addEventListener("DOMContentLoaded", function () {
    const cicloDropdown = document.getElementById('id_ciclo');
    const escuelaDropdown = document.getElementById('id_escuela');
    const semestreDropdown = document.getElementById('id_semestre');
    const denominacionDropdown = document.getElementById('id_denominacion');

    function updateCicloDropdown() {
        const escuelaId = escuelaDropdown.value;
        const semestreId = semestreDropdown.value;

        if (escuelaId && semestreId) {
            fetch(`/filtrar_ciclos?semestre_id=${semestreId}&escuela_id=${escuelaId}`)
                .then(response => {
                    if (!response.ok) {
                        throw new Error('Network response was not ok');
                    }
                    return response.json();
                })
                .then(data => {
                    cicloDropdown.innerHTML = '<option value="">Seleccione una opción</option>';
                    data.forEach(ciclo => {
                        const option = document.createElement('option');
                        option.value = ciclo['ciclo'];
                        option.textContent = ciclo['ciclo'];
                        cicloDropdown.appendChild(option);
                    });
                })
                .catch(error => console.error('Error fetching ciclos:', error));
        } else {
            cicloDropdown.innerHTML = '<option value="">Seleccione una opción</option>';
        }
    }

    function updateDenominacionDropdown() {
        const escuelaId = escuelaDropdown.value;
        const semestreId = semestreDropdown.value;
        const cicloId = cicloDropdown.value;

        if (escuelaId && semestreId && cicloId) {
            fetch(`/filtrar_denominaciones?semestre_id=${semestreId}&escuela_id=${escuelaId}&ciclo_id=${cicloId}`)
                .then(response => {
                    if (!response.ok) {
                        throw new Error('Network response was not ok');
                    }
                    return response.json();
                })
                .then(data => {
                    denominacionDropdown.innerHTML = ' ';
                    data.forEach(denominacion => {
                        const option = document.createElement('option');
                        option.value = denominacion['denominacion'];
                        option.textContent = denominacion['denominacion'];
                        denominacionDropdown.appendChild(option);
                    });
                })
                .catch(error => console.error('Error fetching denominaciones:', error));
        } else {
            denominacionDropdown.innerHTML = '<option value="">Seleccione una opción</option>';
        }
    }

    escuelaDropdown.addEventListener('change', updateCicloDropdown);
    semestreDropdown.addEventListener('change', updateCicloDropdown);
    cicloDropdown.addEventListener('change', updateDenominacionDropdown);

    updateCicloDropdown();
});