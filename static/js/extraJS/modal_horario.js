// -------> JS PARA MOSTRAR EL CONTENIDO DEL HORARIO EN UN MODAL <-------

$(document).ready(function () {
    $('.td-contenido').click(function () {
        var contenido = $(this).text();
        if (contenido.trim() !== '') {
            $('#modalContent').text(contenido);
            $('#myModal').modal('show');
        }
    });
});
