function mergeTableCellsByContent(tableId) {
    var table = document.getElementById(tableId);
    var rows = table.getElementsByTagName('tr');
    var cols;
    var i, j, cell, nextCell;
    var cellContent, nextCellContent;
    var rowspanCount;

    for (j = 1; j < rows[0].cells.length; j++) { // empezar en 1 para evitar la columna de la hora
        cell = null;
        rowspanCount = 1;
        for (i = 1; i < rows.length; i++) {
            cols = rows[i].cells;
            if (!cell) {
                cell = cols[j];
                cellContent = cell.innerHTML.trim();
            } else {
                nextCell = cols[j];
                nextCellContent = nextCell.innerHTML.trim();
                if (cellContent === nextCellContent && cellContent !== '') {
                    rowspanCount++;
                    nextCell.style.display = 'none';
                    cell.rowSpan = rowspanCount;
                } else {
                    cell = nextCell;
                    cellContent = nextCellContent;
                    rowspanCount = 1;
                }
            }
        }
    }
}

// Asegúrate de que esta función esté disponible globalmente
window.mergeTableCellsByContent = mergeTableCellsByContent;
