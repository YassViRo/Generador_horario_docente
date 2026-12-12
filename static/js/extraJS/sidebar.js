// -------> JS PARA DESPLEGAR CONTENIDO CONTENIDO DE DERECHA A IZQUIERDA MEDIANTE EL TOGGLE <-------

const body = document.querySelector('body'),
    sidebar = body.querySelector('nav'),
    toggle = body.querySelector(".toggle-container")


toggle.addEventListener("click", () => {
    sidebar.classList.toggle("close");
})

// -------> JSs PARA DESPLEGAR CONTENIDO LI DE ARRIBA HACIA ABAJO <-------

function sidebarOpen() {
    if (sidebar.classList.contains('close')) {
        sidebar.classList.remove('close');
    }
}

// Restaurar el estado del menú de reportes al cargar la página
document.addEventListener('DOMContentLoaded', function() {
    var cargoId = document.querySelector('nav').getAttribute('data-cargo-id');
    var toggleContentReporte = document.getElementById('toggleContentReporte');

    // Mostrar el menú de reportes si cargo_id es 2 al cargar la página
    if (cargoId == 2) {
        sessionStorage.setItem('reporteOpen', 'true');
    }

    // Restaurar el estado del menú al cargar la página solo si cargo_id es 2
    if (sessionStorage.getItem('reporteOpen') === 'true' && cargoId == 2) {
        toggleContentReporte.style.display = 'block';
    } else {
        toggleContentReporte.style.display = 'none';
    }
});

// Alternar la visibilidad del contenido y guardar el estado
document.getElementById('toggleLinkHorario').addEventListener('click', function() {
    sidebarOpen();
    var toggleContentHorario = document.getElementById('toggleContentHorario');
    
    // Alternar la visibilidad del contenido
    if (toggleContentHorario.style.display === 'none' || toggleContentHorario.style.display === '') {
        toggleContentHorario.style.display = 'block';
    } else {
        toggleContentHorario.style.display = 'none';
    }
});

document.getElementById('toggleLinkReporte').addEventListener('click', function() {
    sidebarOpen();
    var toggleContentReporte = document.getElementById('toggleContentReporte');
    
    // Alternar la visibilidad del contenido
    if (toggleContentReporte.style.display === 'none' || toggleContentReporte.style.display === '') {
        toggleContentReporte.style.display = 'block';
        sessionStorage.setItem('reporteOpen', 'true');
    } else {
        toggleContentReporte.style.display = 'none';
        sessionStorage.setItem('reporteOpen', 'false');
    }
});

document.getElementById('toggleLinkConfiguracion').addEventListener('click', function() {
    sidebarOpen();
    var toggleContentConfiguracion = document.getElementById('toggleContentConfiguracion');
    
    // Alternar la visibilidad del contenido
    if (toggleContentConfiguracion.style.display === 'none' || toggleContentConfiguracion.style.display === '') {
        toggleContentConfiguracion.style.display = 'block';
    } else {
        toggleContentConfiguracion.style.display = 'none';
    }
});

document.getElementById('toggleLinkMantenimiento').addEventListener('click', function() {
    sidebarOpen();
    var toggleContentMantenimiento = document.getElementById('toggleContentMantenimiento');
    
    // Alternar la visibilidad del contenido
    if (toggleContentMantenimiento.style.display === 'none' || toggleContentMantenimiento.style.display === '') {
        toggleContentMantenimiento.style.display = 'block';
    } else {
        toggleContentMantenimiento.style.display = 'none';
    }
});

// Guardar el estado al hacer clic en cualquier enlace de reporte solo si cargo_id es 2
var cargoId = document.querySelector('nav').getAttribute('data-cargo-id');
if (cargoId == 2) {
    var reportLinks = document.querySelectorAll('#toggleContentReporte a');
    reportLinks.forEach(function(link) {
        link.addEventListener('click', function() {
            sessionStorage.setItem('reporteOpen', 'true');
        });
    });
}
