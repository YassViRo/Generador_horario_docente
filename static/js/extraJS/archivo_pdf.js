document.addEventListener("DOMContentLoaded", () => {
    const $botonDI = document.querySelector("#btnDI");
    const $botonDB = document.querySelector("#btnDB");
    const tituloElement = document.querySelector('.text-title-pantalla');
    const tituloText = tituloElement.innerText;
    const semestre = tituloText.match(/Semestre:\s*(\S+)/)[1];
    const docentesSeleccionados = JSON.parse(localStorage.getItem(`docentesSeleccionados_${semestre}`)) || [];
    const cantidadElementos = docentesSeleccionados.length;
    if (cantidadElementos > 1) {
        $botonDB.classList.remove('d-none');
    } else {
        $botonDB.classList.add('d-none');
    }

    $botonDI.removeEventListener("click", generarPDFIndividual);
    $botonDI.addEventListener("click", generarPDFIndividual);

    $botonDB.removeEventListener("click", generarPDFBloque);
    $botonDB.addEventListener("click", generarPDFBloque);
});

function generarPDFIndividual() {
    const $elementoParaConvertir = document.getElementById("prueba");
    const secciones = $elementoParaConvertir.querySelectorAll(".page-break");
    const semestreElement = document.querySelector(".text-title-pantalla").innerText;
    const semestre = semestreElement.match(/Semestre: (\S+)/)[1].toUpperCase();
    secciones.forEach((seccion) => {
        const nombreDocente = seccion.querySelector(".docente-name").innerText.replace("Docente:", "").trim().toUpperCase();
        const tabla = seccion.querySelector("table");

        if (tabla) {
            const contenidoParaPDF = document.createElement('div');
            
            // Crear contenedor para el nombre
            const infoContainer = document.createElement('div');
            infoContainer.innerHTML = `<p><strong>Docente:</strong> ${nombreDocente}</p><p><strong>Semestre:</strong> ${semestre}</p>`;
            contenidoParaPDF.appendChild(infoContainer);
            
            // Clonar y agregar la tabla
            const tablaContainer = document.createElement('div');
            tablaContainer.appendChild(tabla.cloneNode(true));
            tablaContainer.classList.add('pdf-style');
            contenidoParaPDF.appendChild(tablaContainer);

            html2pdf()
                .set({
                    margin: [10, 10, 10, 10],
                    filename: `${nombreDocente}_HORARIO_${semestre}.pdf`,
                    image: {
                        type: 'jpeg',
                        quality: 0.98
                    },
                    html2canvas: {
                        scale: 2, // Ajustamos la escala para el formato A3
                        letterRendering: true,
                    },
                    jsPDF: {
                        unit: "mm",
                        format: "a3",
                        orientation: 'portrait'
                    }
                })
                .from(contenidoParaPDF)
                .save()
                .catch(err => console.log(err))
                .finally(() => {
                    // Removemos la clase después de la generación del PDF
                    tablaContainer.classList.remove('pdf-style');
                });
        }
    });

    
}

function generarPDFBloque() {
    const $elementoParaConvertir = document.getElementById("prueba");
    // Obtener el semestre de la página
    const semestreElement = document.querySelector(".text-title-pantalla").innerText;
    const semestre = semestreElement.match(/Semestre: (\S+)/)[1].toUpperCase();
    // Añadimos la clase para estilos de PDF
    $elementoParaConvertir.classList.add('pdf-style');

    html2pdf()
        .set({
            margin: [10, 10, 10, 10],
            filename: `HORARIOS_${semestre}.pdf`,
            image: {
                type: 'jpeg',
                quality: 0.98
            },
            html2canvas: {
                scale: 2, // Ajustamos la escala para el formato A3
                letterRendering: true,
            },
            jsPDF: {
                unit: "mm",
                format: "a3",
                orientation: 'portrait'
            }
        })
        .from($elementoParaConvertir)
        .save()
        .catch(err => console.log(err))
        .finally(() => {
            // Removemos la clase después de la generación del PDF
            $elementoParaConvertir.classList.remove('pdf-style');
        });
}