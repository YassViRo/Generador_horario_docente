from bd import obtener_conexion
from datetime import datetime

def obtenerHorarioDocente(dni_docente, semestre):
    conexion = obtener_conexion()
    horarios = []
    with conexion.cursor() as cursor:
        consulta = """
            SELECT d.nombre_dia, h.h_inicio, h.h_fin, g.denominacion, a.descripcion_ambiente, c.ciclo, c.nombre_curso, m.nombre_modalidad, e.abreviatura, 
            FLOOR(EXTRACT(EPOCH FROM (h.h_fin - h.h_inicio))/3600) AS canthoras
            FROM horario h
            INNER JOIN dia d ON h.dia = d.nombre_dia
            INNER JOIN grupo g ON h.grupo_id = g.grupo_id
            INNER JOIN asignacion_ambiente asi ON h.asignacion_id = asi.asignacion_id
            INNER JOIN ambiente a ON asi.ambiente_id = a.ambiente_id
            INNER JOIN docente_grupo dg ON g.grupo_id = dg.grupo_id
            INNER JOIN curso c ON g.curso_id = c.curso_id
            INNER JOIN modalidad_curso m ON c.modalidad_curso_id = m.modalidad_curso_id
            INNER JOIN plan_estudio pe ON pe.plan_id = c.plan_estudio_id
            INNER JOIN escuela e ON pe.escuela_id = e.escuela_id
            WHERE dg.dni_docente =  %s AND g.codigo_semestre = %s AND pe.estado_plan_estudio = true
        """
        cursor.execute(consulta, (dni_docente,semestre))
        resultados = cursor.fetchall()

        for resultado in resultados:
            dia_semana = resultado[0]
            hora_inicio = (datetime.combine(datetime.min, resultado[1])).time().strftime("%H:%M")
            hora_fin = (datetime.combine(datetime.min, resultado[2])).time().strftime("%H:%M")
            denominacion_grupo = resultado[3]
            descripcion_ambiente = resultado[4]
            ciclo = resultado[5]
            nombre_curso = resultado[6]
            modalidad_curso = resultado[7]
            abreviatura = resultado[8]
            canthoras = resultado[9]
            horarios.append(( dia_semana,hora_inicio,hora_fin,denominacion_grupo, descripcion_ambiente, ciclo, nombre_curso, modalidad_curso,abreviatura,canthoras))

    conexion.close()
    print(horarios)

    return horarios

def obtenerHorarioAmbiente(asignacion_id):
    conexion = obtener_conexion()
    horarios = []
    with conexion.cursor() as cursor:
        consulta = """
        SELECT h.dia, h.h_inicio, h.h_fin, g.denominacion, a.descripcion_ambiente, c.ciclo, 
		c.nombre_curso, m.nombre_modalidad, e.abreviatura, FLOOR(EXTRACT(EPOCH FROM (h.h_fin - h.h_inicio))/3600) AS canthoras
        FROM horario h
        INNER JOIN grupo g ON h.grupo_id = g.grupo_id
        INNER JOIN asignacion_ambiente aa ON h.asignacion_id = aa.asignacion_id
        INNER JOIN ambiente a ON aa.ambiente_id = a.ambiente_id
        INNER JOIN docente_grupo dg ON g.grupo_id = dg.grupo_id
        INNER JOIN curso c ON g.curso_id = c.curso_id
        INNER JOIN modalidad_curso m ON c.modalidad_curso_id = m.modalidad_curso_id
        INNER JOIN plan_estudio pe ON pe.plan_id = c.plan_estudio_id
        INNER JOIN escuela e ON pe.escuela_id = e.escuela_id
        WHERE aa.asignacion_id = %s
        """
        cursor.execute(consulta, (asignacion_id,))
        resultados = cursor.fetchall()

        for resultado in resultados:
            dia_semana = resultado[0]
            hora_inicio = (datetime.combine(datetime.min, resultado[1])).time().strftime("%H:%M")
            hora_fin = (datetime.combine(datetime.min, resultado[2])).time().strftime("%H:%M")
            denominacion_grupo = resultado[3]
            descripcion_ambiente = resultado[4]
            ciclo = resultado[5]
            nombre_curso = resultado[6]
            modalidad_curso = resultado[7]
            abreviatura = resultado[8]
            canthoras = resultado[9]
            horarios.append(( dia_semana,
                             hora_inicio,
                             hora_fin,
                             denominacion_grupo,
                             descripcion_ambiente,
                             ciclo,
                             nombre_curso,
                             modalidad_curso,
                             abreviatura,
                             canthoras))

    conexion.close()
    print(horarios)

    return horarios

def obtenerHorarioPorAmbiente(par_ambiente_id):
    conexion = obtener_conexion()
    horarios = []
    with conexion.cursor() as cursor:
        consulta = """
        SELECT DISTINCT h.dia, 
			COALESCE(h.h_inicio,'00:00:00'), 
			COALESCE(h.h_fin,'00:00:00'), g.denominacion, a.descripcion_ambiente, c.ciclo, 
        c.nombre_curso, m.nombre_modalidad,e.abreviatura,FLOOR(EXTRACT(EPOCH FROM (h.h_fin - h.h_inicio))/3600) AS numHoras
        FROM horario h
        INNER JOIN grupo g ON h.grupo_id = g.grupo_id
        INNER JOIN asignacion_ambiente aa ON h.asignacion_id = aa.asignacion_id
        INNER JOIN escuela e on e.escuela_id = aa.escuela_id
        INNER JOIN ambiente a ON aa.ambiente_id = a.ambiente_id
        INNER JOIN docente_grupo dg ON g.grupo_id = dg.grupo_id
        INNER JOIN curso c ON g.curso_id = c.curso_id
        INNER JOIN modalidad_curso m ON c.modalidad_curso_id = m.modalidad_curso_id
        WHERE a.ambiente_id = %s
        """
        cursor.execute(consulta, (par_ambiente_id,))
        resultados = cursor.fetchall()

        for resultado in resultados:
            dia_semana = resultado[0]
            hora_inicio = (datetime.combine(datetime.min, resultado[1])).time().strftime("%H:%M")
            hora_fin = (datetime.combine(datetime.min, resultado[2])).time().strftime("%H:%M")
            denominacion_grupo = resultado[3]
            descripcion_ambiente = resultado[4]
            ciclo = resultado[5]
            nombre_curso = resultado[6]
            modalidad_curso = resultado[7]
            abreviatura = resultado[8]
            numHoras = resultado[9]
            horarios.append(( dia_semana, hora_inicio, hora_fin, denominacion_grupo, descripcion_ambiente, ciclo, nombre_curso, modalidad_curso,abreviatura,numHoras,))
    conexion.close()

    return horarios
def obtenerHorarioCurso(curso_id, semestre):
    conexion = obtener_conexion()
    horarios = []
    with conexion.cursor() as cursor:
        consulta = """
            SELECT h.dia, 
            h.h_inicio,
              h.h_fin, 
              g.denominacion, 
              a.descripcion_ambiente, 
              c.ciclo, 
              c.nombre_curso, 
              m.nombre_modalidad, 
              doc.apellido_paterno || ' ' || doc.apellido_materno || ', ' || doc.nombre_docente as nombre,
              e.abreviatura, 
             FLOOR(EXTRACT(EPOCH FROM (h.h_fin - h.h_inicio))/3600) AS canthoras 
            FROM horario h
            INNER JOIN dia d ON h.dia = d.nombre_dia
            INNER JOIN grupo g ON h.grupo_id = g.grupo_id
            INNER JOIN asignacion_ambiente asi ON h.asignacion_id = asi.asignacion_id
            INNER JOIN ambiente a ON asi.ambiente_id = a.ambiente_id
            INNER JOIN docente_grupo dg ON g.grupo_id = dg.grupo_id
            INNER JOIN curso c ON g.curso_id = c.curso_id
            INNER JOIN modalidad_curso m ON c.modalidad_curso_id = m.modalidad_curso_id
            INNER JOIN docente doc on dg.dni_docente = doc.dni_docente
            INNER JOIN plan_estudio pe ON pe.plan_id = c.plan_estudio_id
            INNER JOIN escuela e ON pe.escuela_id = e.escuela_id
            WHERE c.curso_id =  %s AND g.codigo_semestre = %s 
        """
        cursor.execute(consulta, (curso_id, semestre))
        resultados = cursor.fetchall()

        horarios_dict = {}

        for resultado in resultados:
            dia_semana = resultado[0]
            hora_inicio = (datetime.combine(datetime.min, resultado[1])).time().strftime("%H:%M")
            hora_fin = (datetime.combine(datetime.min, resultado[2])).time().strftime("%H:%M")
            denominacion_grupo = resultado[3]
            descripcion_ambiente = resultado[4]
            ciclo = resultado[5]
            nombre_curso = resultado[6]
            modalidad_curso = resultado[7]
            nombre_docente = resultado[8]
            abreviatura = resultado[9]
            canthoras = resultado[10]

            key = (dia_semana, hora_inicio, hora_fin, denominacion_grupo, descripcion_ambiente, ciclo, nombre_curso, modalidad_curso, abreviatura, canthoras)
            
            if key in horarios_dict:
                horarios_dict[key]["docente"] += f" y {nombre_docente}"
            else:
                horarios_dict[key] = {
                    "denominacion": denominacion_grupo,
                    "hora_inicio": hora_inicio,
                    "hora_fin": hora_fin,
                    "dia": dia_semana,
                    "ambiente": descripcion_ambiente,
                    "ciclo": ciclo,
                    "nombre_curso": nombre_curso,
                    "modalidad": modalidad_curso,
                    "docente": nombre_docente,
                    "abreviatura": abreviatura,
                    "canthoras": canthoras
                }

        horarios = list(horarios_dict.values())

    conexion.close()
    print(horarios)

    return horarios


def obtenerHorariosDocentes(dnis_docentes):
    conexion = obtener_conexion()
    horarios = []

    with conexion.cursor() as cursor:
        consulta = """
            SELECT d.nombre_dia, h.h_inicio, h.h_fin, g.denominacion, a.descripcion_ambiente, c.ciclo, c.nombre_curso, m.nombre_modalidad, 
            e.abreviatura,
            FLOOR(EXTRACT(EPOCH FROM (h.h_fin - h.h_inicio))/3600) AS canthoras,
            dg.dni_docente, CONCAT(dc.apellido_paterno, ' ', dc.apellido_materno, ' ', dc.nombre_docente) AS nombre_completo
            FROM horario h
            INNER JOIN dia d ON h.dia = d.nombre_dia
            INNER JOIN grupo g ON h.grupo_id = g.grupo_id
            INNER JOIN asignacion_ambiente asi ON h.asignacion_id = asi.asignacion_id
            INNER JOIN ambiente a ON asi.ambiente_id = a.ambiente_id
            INNER JOIN docente_grupo dg ON g.grupo_id = dg.grupo_id
            INNER JOIN curso c ON g.curso_id = c.curso_id
            INNER JOIN modalidad_curso m ON c.modalidad_curso_id = m.modalidad_curso_id
            INNER JOIN plan_estudio pe ON pe.plan_id = c.plan_estudio_id
            INNER JOIN escuela e ON pe.escuela_id = e.escuela_id
            INNER JOIN docente dc ON dg.dni_docente = dc.dni_docente
            WHERE dg.dni_docente = %s
        """
        
        for dni in dnis_docentes:
            cursor.execute(consulta, (dni,))
            resultados = cursor.fetchall()

            for resultado in resultados:
                dia_semana = resultado[0]
                hora_inicio = (datetime.combine(datetime.min, resultado[1])).time().strftime("%H:%M")
                hora_fin = (datetime.combine(datetime.min, resultado[2])).time().strftime("%H:%M")
                denominacion_grupo = resultado[3]
                descripcion_ambiente = resultado[4]
                ciclo = resultado[5]
                nombre_curso = resultado[6]
                modalidad_curso = resultado[7]
                abreviatura = resultado[8]
                canthoras = resultado[9]
                dni_docente = resultado[10]
                nombre_completo = resultado[11]
                horarios.append((dia_semana, hora_inicio, hora_fin, denominacion_grupo, descripcion_ambiente, ciclo, nombre_curso, modalidad_curso, abreviatura, canthoras, dni_docente, nombre_completo))
    
    conexion.close()
    print(horarios)
    
    return horarios

def obtenerHorarioCiclo(semestre, escuela, ciclo, denominacion):
    conexion = obtener_conexion()
    horarios = []
    with conexion.cursor() as cursor:
        consulta = """
            SELECT d.nombre_dia, h.h_inicio, h.h_fin, g.denominacion, a.descripcion_ambiente, c.ciclo, c.nombre_curso, m.nombre_modalidad, e.abreviatura, FLOOR(EXTRACT(EPOCH FROM (h.h_fin - h.h_inicio))/3600) AS canthoras 
            FROM horario h
            INNER JOIN dia d ON h.dia = d.nombre_dia
            INNER JOIN grupo g ON h.grupo_id = g.grupo_id
            INNER JOIN asignacion_ambiente asi ON h.asignacion_id = asi.asignacion_id
            INNER JOIN ambiente a ON asi.ambiente_id = a.ambiente_id
            INNER JOIN docente_grupo dg ON g.grupo_id = dg.grupo_id
            INNER JOIN curso c ON g.curso_id = c.curso_id
            INNER JOIN modalidad_curso m ON c.modalidad_curso_id = m.modalidad_curso_id
            INNER JOIN plan_estudio pe ON pe.plan_id = c.plan_estudio_id
            INNER JOIN escuela e ON pe.escuela_id = e.escuela_id
            WHERE g.codigo_semestre = %s AND pe.escuela_id = %s AND c.ciclo = %s AND g.denominacion = %s
        """

        cursor.execute(consulta, (semestre, escuela, ciclo, denominacion))
        resultados = cursor.fetchall()

        for resultado in resultados:
            dia_semana = resultado[0]
            hora_inicio = (datetime.combine(datetime.min, resultado[1])).time().strftime("%H:%M")
            hora_fin = (datetime.combine(datetime.min, resultado[2])).time().strftime("%H:%M")
            denominacion_grupo = resultado[3]
            descripcion_ambiente = resultado[4]
            ciclo = resultado[5]
            nombre_curso = resultado[6]
            modalidad_curso = resultado[7]
            abreviatura = resultado[8]
            canthoras = resultado[9]
            horarios.append(( dia_semana,hora_inicio,hora_fin,denominacion_grupo, descripcion_ambiente, ciclo, nombre_curso, modalidad_curso,abreviatura,canthoras))

    conexion.close()
    print(horarios)
    
    return horarios

def obtenerTodosHorarios():
    conexion = obtener_conexion()
    horarios = []
    with conexion.cursor() as cursor:
        cursor.execute("SELECT * FROM horario;")
        resultados = cursor.fetchall()
        for resultado in resultados:
            horarios.append(resultado)
    conexion.close()
    return horarios

def eliminarHorarios():
    conexion = obtener_conexion()
    try:
        conexion.autocommit = True
        with conexion.cursor() as cursor:
            # Ejecutar la función almacenada
            cursor.execute("SELECT eliminarHorarios()")
            print("Los horarios han sido eliminados y la secuencia reiniciada exitosamente.")
    except Exception as e:
        print(f"Error al eliminar horarios: {e}")
    finally:
        conexion.close()

def insertarHorario(par_h_inicio, par_h_fin, par_dia, par_asignacion_id, par_grupo_id):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        cursor.execute("select insertarhorariodoble(%s,%s,%s,%s,%s)", (par_h_inicio, par_h_fin, par_dia, par_asignacion_id, par_grupo_id))
        resultado = cursor.fetchone()[0]  # Captura el retorno de la función
    print("Resultado de la función:", resultado)
    conexion.commit()
    conexion.close()
    return resultado

def actualizarHorario(par_h_inicio, par_h_fin,par_dia,par_asignacion,par_horarioid):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        cursor.execute("select actualizarhorariodoble(%s,%s,%s,%s,%s)", (par_h_inicio, par_h_fin,par_dia,par_asignacion,par_horarioid))
        resultado = cursor.fetchone()[0]  # Captura el retorno de la función
    print("Resultado de la función:", resultado)
    conexion.commit()
    conexion.close()
    return resultado

def eliminarHorario(p_nombre_curso,p_denominacion,p_dia):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        cursor.execute("select eliminarHorario(%s,%s,%s)", (p_nombre_curso,p_denominacion,p_dia))
    conexion.commit()
    conexion.close()

def horarios_sin_asignar():
    conexion = obtener_conexion()
    horarios = []
    with conexion.cursor() as cursor:
        cursor.execute("update grupo set estado_grupo = true where codigo_semestre = '2024-II'")
        conexion.commit()
        
        consulta = """
            WITH horas_calculadas AS (
                SELECT 
                    c.nombre_curso, g.denominacion, d.apellido_paterno || ' ' || d.apellido_materno || ' ' || d.nombre_docente as docente,
                    COALESCE(ROUND(SUM(EXTRACT(EPOCH FROM (h.h_fin - h.h_inicio)) / 3600)), 0) AS horas_asignadas,
                    c.h_teoria + c.h_practica AS horas_totales,
                    (c.h_teoria + c.h_practica) - COALESCE(ROUND(SUM(EXTRACT(EPOCH FROM (h.h_fin - h.h_inicio)) / 3600)), 0) AS horas_faltantes,
                    s.estado_semestre
                FROM 
                    docente_grupo dg
                LEFT JOIN 
                    horario h ON dg.grupo_id = h.grupo_id
                JOIN 
                    grupo g ON dg.grupo_id = g.grupo_id
                JOIN
                    docente d on dg.dni_docente = d.dni_docente
                JOIN 
                    curso c ON g.curso_id = c.curso_id
                JOIN
                    semestre s on g.codigo_semestre = s.codigo_semestre
                GROUP BY 
                    c.nombre_curso, g.grupo_id, docente,  c.h_teoria, c.h_practica, s.estado_semestre
            )
            SELECT * 
            FROM horas_calculadas
            WHERE horas_faltantes > 0 AND estado_semestre = true
            ORDER BY horas_faltantes;

        """
        cursor.execute(consulta)
        resultados = cursor.fetchall()

        for resultado in resultados:
            nombre_curso = resultado[0]
            denominacion = resultado[1]
            docente = resultado[2]
            horas_asignadas = resultado[3]
            horas_totales = resultado[4]
            horas_faltantes = resultado[5]
            horarios.append(( nombre_curso,denominacion,docente,horas_asignadas, horas_totales, horas_faltantes))

    conexion.close()
    print(horarios)

    return horarios
