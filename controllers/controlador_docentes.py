from bd import obtener_conexion
from flask import jsonify

def listarDocentes():
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = "SELECT dni_docente, nombre_docente, apellido_paterno, apellido_materno FROM Docente Where estado_docente = true order by apellido_paterno"
        cursor.execute(consulta)
        docentes = [
            {
                "dni_docente": docente[0],
                "nombre_docente": docente[1],
                "apellido_paterno": docente[2],
                "apellido_materno": docente[3],
            }
            for docente in cursor.fetchall()
        ]
    conexion.close()
    return docentes

def obtener_docente_id(cursor, dni):
    cursor.execute("SELECT dni_docente FROM docente WHERE dni_docente = '%s'", (dni,))
    result_docente = cursor.fetchone()
    return result_docente[0] if result_docente else None

def obtener_todos_los_docentes(page, per_page, semestre):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        # Calcular el índice de inicio para la paginación
        start_index = (page - 1) * per_page
        
        # Consulta con LIMIT y OFFSET para paginación, ordenada por apellido paterno y dni_docente
        consulta = """
        WITH TotalHoras AS (
            SELECT d.dni_docente, ROUND(SUM(EXTRACT(EPOCH FROM (h.h_fin - h.h_inicio)) / 3600)) AS horas_asignadas
            FROM docente d
            LEFT JOIN docente_grupo dg ON d.dni_docente = dg.dni_docente
            LEFT JOIN grupo g ON dg.grupo_id = g.grupo_id
            LEFT JOIN horario h ON g.grupo_id = h.grupo_id
            WHERE g.codigo_semestre = %s
            GROUP BY d.dni_docente
        )
        SELECT d.dni_docente AS ID, CONCAT(d.apellido_paterno, ' ', d.apellido_materno, ' ', d.nombre_docente) AS nombre_completo,
            CASE 
                WHEN th.horas_asignadas IS NOT NULL THEN 'Con carga'
                ELSE 'Sin carga'
            END AS carga_academica,
            CASE 
                WHEN t.nombre_tipo_docente = 'TC' THEN '30 horas'
                WHEN t.nombre_tipo_docente = 'TP' THEN '20 horas'
                ELSE 'Desconocido'
            END AS max_horas,
            COALESCE(th.horas_asignadas, 0) AS horas_asignadas
        FROM docente d
        LEFT JOIN tipo_docente t ON d.tipo_docente_id = t.tipo_docente_id
        LEFT JOIN TotalHoras th ON d.dni_docente = th.dni_docente
        LEFT JOIN docente_grupo dg ON d.dni_docente = dg.dni_docente
        LEFT JOIN grupo g ON dg.grupo_id = g.grupo_id
        LEFT JOIN horario h ON g.grupo_id = h.grupo_id
        GROUP BY d.dni_docente, d.apellido_paterno, d.apellido_materno, d.nombre_docente, t.nombre_tipo_docente, th.horas_asignadas
        ORDER BY
        CASE 
            WHEN th.horas_asignadas IS NOT NULL THEN 0
            ELSE 1
        END,
        d.apellido_paterno, d.dni_docente
        LIMIT %s OFFSET %s;
        """
        cursor.execute(consulta, (semestre, per_page, start_index))
        docentes = [{"dni": docente[0], "nombre": docente[1], "estado": docente[2], "max_horas": docente[3], "horas_asignadas": docente[4]} for docente in cursor.fetchall()]
        
        # Obtener el número total de docentes para calcular el total de páginas
        cursor.execute("SELECT COUNT(*) FROM docente")
        total_docentes = cursor.fetchone()[0]
        
    conexion.close()
    return docentes, total_docentes


def filtrar_docentes(nombre, codigo_semestre):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """
        WITH TotalHoras AS (
            SELECT d.dni_docente, ROUND(SUM(EXTRACT(EPOCH FROM (h.h_fin - h.h_inicio)) / 3600)) AS horas_asignadas
            FROM docente d
            LEFT JOIN docente_grupo dg ON d.dni_docente = dg.dni_docente
            LEFT JOIN grupo g ON dg.grupo_id = g.grupo_id
            LEFT JOIN horario h ON g.grupo_id = h.grupo_id
            WHERE g.codigo_semestre = %s
            GROUP BY d.dni_docente
        )
        SELECT d.dni_docente AS ID, CONCAT(d.apellido_paterno, ' ', d.apellido_materno, ' ', d.nombre_docente) AS nombre_completo,
            CASE 
                WHEN th.horas_asignadas IS NOT NULL THEN 'Con carga'
                ELSE 'Sin carga'
            END AS carga_academica,
            CASE 
                WHEN t.nombre_tipo_docente = 'TC' THEN '30 horas'
                WHEN t.nombre_tipo_docente = 'TP' THEN '20 horas'
                ELSE 'Desconocido'
            END AS max_horas,
            COALESCE(th.horas_asignadas, 0) AS horas_asignadas
        FROM docente d
        LEFT JOIN tipo_docente t ON d.tipo_docente_id = t.tipo_docente_id
        LEFT JOIN TotalHoras th ON d.dni_docente = th.dni_docente
        WHERE CONCAT(d.apellido_paterno, ' ', d.apellido_materno, ' ', d.nombre_docente) ILIKE %s
        GROUP BY d.dni_docente, d.apellido_paterno, d.apellido_materno, d.nombre_docente, t.nombre_tipo_docente, th.horas_asignadas
        ORDER BY d.apellido_paterno
        LIMIT 10;
        """
        cursor.execute(consulta, (codigo_semestre, '%' + nombre + '%'))
        docentes = [{"dni": docente[0], "nombre": docente[1], "estado": docente[2], "max_horas": docente[3], "horas_asignadas": docente[4]} for docente in cursor.fetchall()]
    conexion.close()
    return jsonify(docentes)

def obtener_num_docentes_con_horario_disponible():
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        # Consulta para contar los docentes con horario disponible
        consulta = """
            SELECT COUNT(DISTINCT dd.dni_docente) AS num_docentes_con_horario_disponible
            FROM disponibilidad_docente dd
            JOIN docente d ON dd.dni_docente = d.dni_docente
            WHERE dd.h_inicio IS NOT NULL AND dd.h_fin IS NOT NULL;
        """
        cursor.execute(consulta)
        num_docentes_con_horario_disponible = cursor.fetchone()[0]
        
    conexion.close()
    return num_docentes_con_horario_disponible

def obtener_num_docentes():
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        # Consulta para contar los docentes con horario disponible
        consulta = """
            SELECT COUNT(distinct dni_docente) FROM docente
            where estado_docente = true;
        """
        cursor.execute(consulta)
        num_docentes_con_horario_disponible = cursor.fetchone()[0]
        
    conexion.close()
    return num_docentes_con_horario_disponible

def obtener_num_docentes_asignados_grupo():
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        # Consulta para contar los docentes asignados en al menos un grupo
        consulta = """
            SELECT COUNT(DISTINCT d.dni_docente) AS cantidad_docentes_asignados
            FROM docente d
            JOIN docente_grupo dg ON d.dni_docente = dg.dni_docente;
        """
        cursor.execute(consulta)
        num_docentes_con_horario_disponible = cursor.fetchone()[0]
        
    conexion.close()
    return num_docentes_con_horario_disponible
