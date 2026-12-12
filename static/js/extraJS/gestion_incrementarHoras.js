function incrementTime(inputId, delta) {
    const input = document.getElementById(inputId);
    const date = new Date();
    const parts = input.value.split(':');

    if (parts.length === 2) {
        date.setHours(parts[0]);
        date.setMinutes(0);  // Siempre establecer los minutos a 00
        date.setHours(date.getHours() + delta);

        let newTime = date.toTimeString().substr(0, 5);

        if (inputId === 'start-time') {
            const endTimeInput = document.getElementById('end-time');
            if (endTimeInput && newTime >= endTimeInput.value) {
                mostrarPopover(input, "La hora de inicio debe ser menor que la hora de fin.");
                return;
            }
            if (parseInt(newTime.split(':')[0]) < 7) {
                newTime = '07:00';
                mostrarPopover(input, "La hora de inicio no puede ser antes de las 07:00.");
            }
        } else if (inputId === 'end-time') {
            const startTimeInput = document.getElementById('start-time');
            if (startTimeInput && newTime <= startTimeInput.value) {
                mostrarPopover(input, "La hora de fin debe ser mayor que la hora de inicio.");
                return;
            }
            if (parseInt(newTime.split(':')[0]) >= 23) {
                newTime = '23:00';
                mostrarPopover(input, "La hora de fin no puede ser después de las 23:00.");
            }
        }

        input.value = newTime;
    }
}

// Evento para asegurar que los minutos siempre sean 00 al ingresar tiempo manualmente
function forzarMinutos(inputId) {
    const input = document.getElementById(inputId);

    input.addEventListener('input', () => {
        const parts = input.value.split(':');
        if (parts.length === 2) {
            input.value = parts[0] + ':00';
        }
    });

    input.addEventListener('blur', () => {
        const parts = input.value.split(':');
        if (parts.length === 2) {
            const hours = parseInt(parts[0]);
            if (inputId === 'start-time' && hours < 7) {
                input.value = '07:00';
                mostrarPopover(input, "La hora de inicio no puede ser antes de las 07:00.");
            } else if (inputId === 'end-time' && hours >= 23) {
                input.value = '23:00';
                mostrarPopover(input, "La hora de fin no puede ser después de las 23:00.");
            } else {
                input.value = parts[0] + ':00';
            }
        }

        validateTime();
    });
}

// Función para validar que la hora de fin sea mayor a la hora de inicio
function validateTime() {
    const startTimeInput = document.getElementById('start-time');
    const endTimeInput = document.getElementById('end-time');

    if (startTimeInput && endTimeInput) {
        const startTime = startTimeInput.value;
        const endTime = endTimeInput.value;

        if (startTime && endTime) {
            if (startTime >= endTime) {
                mostrarPopover(endTimeInput, "La hora de fin debe ser mayor que la hora de inicio.");
                endTimeInput.value = ''; // Opcional: borrar el valor incorrecto
            }

            if (parseInt(startTime.split(':')[0]) < 7) {
                startTimeInput.value = '07:00';
                mostrarPopover(startTimeInput, "La hora de inicio no puede ser antes de las 07:00.");
            }

            if (parseInt(endTime.split(':')[0]) >= 23) {
                endTimeInput.value = '23:00';
                mostrarPopover(endTimeInput, "La hora de fin no puede ser después de las 23:00.");
            }
        }
    }
}

function mostrarPopover(element, message) {
    element.setAttribute('data-bs-toggle', 'popover');
    element.setAttribute('data-bs-content', message);
    element.setAttribute('data-bs-placement', 'top');
    const popover = new bootstrap.Popover(element);
    popover.show();

    setTimeout(() => popover.hide(), 5000);  // Ocultar el popover después de 5 segundos
}

// Aplicar la validación a los inputs necesarios
forzarMinutos('start-time');
forzarMinutos('end-time');
