// -------> JA PARA VER EL CONTENIDO DEL ARCHIVO EXCEL <-------

function updateFileName() {
    const fileInput = document.getElementById('fileUpload');
    const fileName = fileInput.files.length > 0 ? fileInput.files[0].name : 'Sin archivos seleccionados';
    document.getElementById('file-name').textContent = fileName;
  }