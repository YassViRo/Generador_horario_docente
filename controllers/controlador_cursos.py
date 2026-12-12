from bd import obtener_conexion
from flask import jsonify
from controllers.controlador_semestres import listarSemestres

def activar_cursos(cursos):
    conexion = obtener_conexion()
    cursos_lista = eval(cursos[0])
    ids_format = ', '.join(str(curso[0]) for curso in cursos_lista)
    cant_format = [curso[1] for curso in cursos_lista]  # Convertir a lista para iterar

    semestre = listarSemestres()
    codigo_semestre = semestre[0].get("codigo_semestre")

    with conexion.cursor() as cursor:
        # Obtener todos los cursos activos antes de realizar cualquier operación
        cursor.execute("SELECT curso_id FROM curso WHERE estado_curso = true")
        cursos_activos = set(curso[0] for curso in cursor.fetchall())
        cursos_procesados = set()

        # Ajustar la cantidad de grupos por curso según lo proporcionado
        for curso_id, cantidad in zip(ids_format.split(', '), cant_format):
            curso_id = int(curso_id)
            cantidad = int(cantidad)
            cursos_procesados.add(curso_id)

            # Asegurar que el curso esté activo
            cursor.execute(f"UPDATE curso SET estado_curso = true WHERE curso_id = {curso_id}")

            # Obtener la cantidad de grupos activos actualmente para el curso
            cursor.execute(f"SELECT COUNT(*) FROM grupo WHERE curso_id = {curso_id}")
            cantidad_anterior = cursor.fetchone()[0]

            if cantidad_anterior < cantidad:  # Si hay más grupos que anteriormente, insertar nuevos grupos
                for j in range(cantidad_anterior, cantidad):
                    denominacion = chr(65 + j)  # Genera 'A', 'B', 'C', etc.
                    cursor.execute(f"""
                        INSERT INTO grupo (numero_vacantes, estado_grupo, denominacion, curso_id, codigo_semestre)
                        VALUES (30, true, '{denominacion}', {curso_id}, '{codigo_semestre}')
                    """)
            elif cantidad_anterior > cantidad:  # Si hay menos grupos que anteriormente, eliminar los grupos extras
                # Eliminar grupos que exceden la nueva cantidad
                cursor.execute(f"""
                    DELETE FROM grupo WHERE curso_id = {curso_id} AND denominacion > '{chr(64 + cantidad)}'
                """)
                # Eliminar los horarios y asignaciones de docentes de los grupos eliminados
                cursor.execute(f"""
                    DELETE FROM horario WHERE grupo_id IN (
                        SELECT grupo_id FROM grupo WHERE curso_id = {curso_id} AND denominacion > '{chr(64 + cantidad)}'
                    )
                """)
                cursor.execute(f"""
                    DELETE FROM docente_grupo WHERE grupo_id IN (
                        SELECT grupo_id FROM grupo WHERE curso_id = {curso_id} AND denominacion > '{chr(64 + cantidad)}'
                    )
                """)

        # Desactivar cursos que no están en la lista proporcionada y eliminar sus asociaciones
        cursos_a_desactivar = cursos_activos - cursos_procesados
        for curso_id in cursos_a_desactivar:
            cursor.execute(f"DELETE FROM horario WHERE grupo_id IN (SELECT grupo_id FROM grupo WHERE curso_id = {curso_id})")
            cursor.execute(f"DELETE FROM docente_grupo WHERE grupo_id IN (SELECT grupo_id FROM grupo WHERE curso_id = {curso_id})")
            cursor.execute(f"DELETE FROM grupo WHERE curso_id = {curso_id}")
            cursor.execute(f"UPDATE curso SET estado_curso = false WHERE curso_id = {curso_id}")

    conexion.commit()
    conexion.close()

def obtener_todos_los_cursos(page, per_page):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        # Calcular el índice de inicio para la paginación
        start_index = (page - 1) * per_page
        
        # Consulta con LIMIT y OFFSET para paginación
        consulta = """
            SELECT curso_id, codigo_curso, ciclo, nombre_curso FROM curso ORDER BY ciclo, curso_id 
            LIMIT %s OFFSET %s
        """
        cursor.execute(consulta, (per_page, start_index))
        cursos = [{"curso_id":curso[0], "codigo_curso": curso[1], "ciclo": curso[2], "nombre_curso": curso[3]} for curso in cursor.fetchall()]
        
        # Obtener el número total de cursos para calcular el total de páginas
        cursor.execute("SELECT COUNT(*) FROM curso")
        total_courses = cursor.fetchone()[0]
        
    conexion.close()
    return cursos, total_courses

def obtener_cursos_por_ids(ids, page, per_page):
    conexion = obtener_conexion()
    cursos = []
    with conexion.cursor() as cursor:
        start_index = (page - 1) * per_page
        placeholders = ', '.join(['%s'] * len(ids))
        consulta = f"""
                SELECT curso_id, codigo_curso, ciclo, nombre_curso 
                FROM curso 
                WHERE curso_id IN ({placeholders})
                LIMIT %s OFFSET %s
                """

        cursor.execute(consulta, (*ids,per_page, start_index))
        cursos = [{"curso_id":curso[0], "codigo_curso": curso[1], "ciclo": curso[2], "nombre_curso": curso[3]} for curso in cursor.fetchall()]

        # Obtener el número total de cursos para calcular el total de páginas
        consulta_total = f"SELECT COUNT(*) FROM curso WHERE curso_id IN ({placeholders})"
        cursor.execute(consulta_total, ids)
        total_courses = cursor.fetchone()[0]

    conexion.close()
    return cursos, total_courses

def obtener_todos_los_cursos_activacion(page, per_page, escuela):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        # Calcular el índice de inicio para la paginación
        start_index = (page - 1) * per_page
        
        # Consulta con LIMIT y OFFSET para paginación
        consulta = """
            select cur.curso_id ,cur.codigo_curso,cur.ciclo, cur.nombre_curso,
            count(gr.denominacion) as grupo_horario, cur.estado_curso
            from curso cur 
            left join grupo gr on cur.curso_id = gr.curso_id
            inner join plan_estudio pe on cur.plan_estudio_id = pe.plan_id
            inner join escuela e on pe.escuela_id = e.escuela_id
            where e.escuela_id = %s and pe.estado_plan_estudio = true
            group by cur.curso_id, cur.codigo_curso, cur.ciclo, cur.nombre_curso, cur.estado_curso
            order by cur.ciclo, cur.curso_id 
            LIMIT %s OFFSET %s
        """
        cursor.execute(consulta, (escuela, per_page, start_index))
        cursos = [{"curso_id":curso[0], "codigo_curso": curso[1], "ciclo": curso[2], "nombre_curso": curso[3], "grupo_horario": curso[4], "estado_curso" : curso[5] } for curso in cursor.fetchall()]
        
        # Obtener el número total de cursos para calcular el total de páginas
        cursor.execute("SELECT COUNT(*) FROM curso")
        total_courses = cursor.fetchone()[0]
        
    conexion.close()
    return cursos, total_courses

def filtrar_cursos(nombre, escuela):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """
            SELECT c.curso_id, c.codigo_curso, c.ciclo, c.nombre_curso, COALESCE(COUNT(g.grupo_id), 1) AS numero_grupo_horario
            FROM curso c
            LEFT JOIN grupo g ON c.curso_id = g.curso_id
            inner join plan_estudio pe on c.plan_estudio_id = pe.plan_id
            inner join escuela e on pe.escuela_id = e.escuela_id
            where e.escuela_id = %s and pe.estado_plan_estudio = true AND c.nombre_curso ILIKE %s
            GROUP BY c.curso_id, c.codigo_curso, c.ciclo, c.nombre_curso
            LIMIT 10;
        """
        cursor.execute(consulta, (escuela, '%' + nombre + '%',))
        cursos = [{"curso_id": curso[0], "codigo_curso": curso[1], "ciclo": curso[2], "nombre_curso": curso[3], "numero_grupo_horario": curso[4]} for curso in cursor.fetchall()]
    conexion.close()
    return jsonify(cursos)

def listarCursosPorTermino(id_semestre, id_escuela, termino_busqueda):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """
            SELECT distinct c.curso_id, c.nombre_curso
            FROM curso c
            INNER JOIN plan_estudio pe ON c.plan_estudio_id = pe.plan_id
            INNER JOIN escuela e ON pe.plan_id = e.escuela_id
            INNER JOIN grupo gr ON c.curso_id = gr.curso_id
            INNER JOIN semestre s ON gr.codigo_semestre = s.codigo_semestre
            WHERE s.codigo_semestre = %s 
            AND e.escuela_id = %s
            AND c.nombre_curso ILIKE %s
        """
        cursor.execute(consulta, (id_semestre, id_escuela, '%' + termino_busqueda + '%'))
        cursos = [{"curso_id": curso[0], "nombre_curso": curso[1]} for curso in cursor.fetchall()]
    conexion.close()
    return cursos

def obtener_nombre_curso_id(id_curso):
    conexion = obtener_conexion()
    try:
        with conexion.cursor() as cursor:
            consulta = """
                SELECT distinct nombre_curso
                FROM curso 
                Where curso_id = %s
            """
            cursor.execute(consulta, (id_curso,))
            cursos = [{"nombre_curso": curso[0]} for curso in cursor.fetchall()]
            conexion.close()
            return cursos 
    except:
        print('No se selecciono un curso')
        return None

def listarCursos(id_curso):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """
            SELECT distinct c.curso_id, c.nombre_curso, c.ciclo, gr.denominacion, doc.apellido_paterno || ' ' || doc.apellido_materno || ', ' || doc.nombre_docente as nombre
            FROM curso c
            INNER JOIN plan_estudio pe ON c.plan_estudio_id = pe.plan_id
            INNER JOIN escuela e ON pe.plan_id = e.escuela_id
            INNER JOIN grupo gr ON c.curso_id = gr.curso_id
            INNER JOIN semestre s ON gr.codigo_semestre = s.codigo_semestre
			INNER JOIN docente_grupo gd on gr.grupo_id = gd.grupo_id
			INNER JOIN docente doc on gd.dni_docente = doc.dni_docente
            WHERE c.curso_id = %s
        """
        cursor.execute(consulta, (id_curso,))
        cursos = [{"curso_id": curso[0], "nombre_curso": curso[1], "ciclo": curso[2], "denominacion": curso[3], "nombre_docente": curso[4]} for curso in cursor.fetchall()]
    conexion.close()
    return cursos

def listar_curso_id():
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """
            select codigo_curso from curso
        """
        cursor.execute(consulta)
        cursos = [{"codigo_curso": curso[0]} for curso in cursor.fetchall()]
    conexion.close()
    return cursos

def filtrar_cursos_normales(nombre, escuela, plan, ciclo):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        if ciclo:
            consulta = """
                select c.codigo_curso, c.nombre_curso, c.creditos, c.h_teoria, c.h_practica, c.ciclo,
                case
                    when c.estado_curso=True then 'Activado'
                    when c.estado_curso=False then 'Desactivado' end as estado_curso,
                case 
                    when c.area_estudio='G' then 'General'
                    when c.area_estudio='E' then 'Especifico'
                    when c.area_estudio='S' then 'Especializado' end as area_estudio, 
                m.nombre_modalidad, m.modalidad_curso_id, c.area_estudio as area
                from curso c 
                inner join modalidad_curso m on m.modalidad_curso_id=c.modalidad_curso_id
                INNER JOIN plan_estudio pe ON c.plan_estudio_id = pe.plan_id
                INNER JOIN escuela e ON pe.plan_id = e.escuela_id
                WHERE (c.area_estudio = 'E' OR c.area_estudio = 'S' OR c.area_estudio = 'G')
                AND e.escuela_id = %s AND pe.plan_id = %s
                AND c.nombre_curso ILIKE %s
                AND c.ciclo = %s
                ORDER BY 
    CASE 
        WHEN c.nombre_curso ILIKE %s THEN 0 
        ELSE 1 
    END,
    nombre_curso
                LIMIT 10;
            """
            cursor.execute(consulta, (escuela, plan, '%' + nombre + '%', ciclo,'%' + nombre + '%'))
        else:
            consulta = """
                select c.codigo_curso, c.nombre_curso, c.creditos, c.h_teoria, c.h_practica, c.ciclo,
                case
                    when c.estado_curso=True then 'Activado'
                    when c.estado_curso=False then 'Desactivado' end as estado_curso,
                case 
                    when c.area_estudio='G' then 'General'
                    when c.area_estudio='E' then 'Especifico'
                    when c.area_estudio='S' then 'Especializado' end as area_estudio, 
                m.nombre_modalidad, m.modalidad_curso_id, c.area_estudio as area
                from curso c 
                inner join modalidad_curso m on m.modalidad_curso_id=c.modalidad_curso_id
                INNER JOIN plan_estudio pe ON c.plan_estudio_id = pe.plan_id
                INNER JOIN escuela e ON pe.plan_id = e.escuela_id
                WHERE (c.area_estudio = 'E' OR c.area_estudio = 'S' OR c.area_estudio = 'G')
                AND e.escuela_id = %s AND pe.plan_id = %s
                AND c.nombre_curso ILIKE %s
                                ORDER BY 
    CASE 
        WHEN c.nombre_curso ILIKE %s THEN 0 
        ELSE 1 
    END,
    nombre_curso
                LIMIT 10;
            """
            cursor.execute(consulta, (escuela, plan, '%' + nombre + '%','%' + nombre + '%'))
        
        cursos = [{"codigo_curso": curso[0], "nombre_curso": curso[1], "creditos": curso[2], "h_teoria": curso[3], "h_practica": curso[4], "ciclo": curso[5], "estado_curso": curso[6], "area_estudio": curso[7], "nombre_modalidad": curso[8], "modalidad_curso_id": curso[9], "area": curso[10]} for curso in cursor.fetchall()]
    
    conexion.close()
    return jsonify(cursos)


def insertar_curso(codigo_curso, nombre_curso, creditos, h_teorica, h_practica, ciclo, estado_curso, area_estudio, plan_estudio_id, modalidad_curso_id):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """
            INSERT INTO curso (codigo_curso, nombre_curso, creditos, h_teoria, h_practica, ciclo, estado_curso, area_estudio, plan_estudio_id, modalidad_curso_id) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(consulta, (codigo_curso, nombre_curso, creditos, h_teorica, h_practica, ciclo, estado_curso, area_estudio, plan_estudio_id, modalidad_curso_id))
    conexion.commit()
    conexion.close()


def obtener_todos_los_cursos_normales(escuela,plan,page, per_page):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        # Calcular el índice de inicio para la paginación
        start_index = (page - 1) * per_page
        
        # Consulta con LIMIT y OFFSET para paginación
        consulta = """
            select c.codigo_curso,c.nombre_curso,c.creditos,c.h_teoria,c.h_practica,c.ciclo,
            case
	            when c.estado_curso=True then 'Activado'
	            when c.estado_curso=False then 'Desactivado' end as estado_curso,
            case 
	            when c.area_estudio='G' then 'General'
	            when c.area_estudio='E' then 'Especifico'
	            when c.area_estudio='S' then 'Especializado' end as area_estudio, m.nombre_modalidad
                from curso c inner join modalidad_curso m on m.modalidad_curso_id=c.modalidad_curso_id
                INNER JOIN plan_estudio pe ON c.plan_estudio_id = pe.plan_id
                INNER JOIN escuela e ON pe.plan_id = e.escuela_id
                WHERE e.escuela_id = %s AND pe.plan_id = %s
                order by c.ciclo,c.nombre_curso
            LIMIT %s OFFSET %s
        """
        cursor.execute(consulta, (escuela,plan,per_page, start_index))
        cursos = [{"codigo_curso":curso[0], "nombre_curso": curso[1], "creditos": curso[2], "h_teoria": curso[3], "h_practica" : curso[4], "ciclo" : curso[5],"estado_curso" : curso[6],"area_estudio" : curso[7],"nombre_modalidad" : curso[8] } for curso in cursor.fetchall()]
        
        # Obtener el número total de cursos para calcular el total de páginas
        cursor.execute("SELECT COUNT(*) FROM curso")
        total_courses = cursor.fetchone()[0]
        
    conexion.close()
    return cursos, total_courses


def obtener_todos_los_cursos_normales_escuela_plan(page, per_page):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        # Calcular el índice de inicio para la paginación
        start_index = (page - 1) * per_page
        
        # Consulta con LIMIT y OFFSET para paginación
        consulta = """
            select c.codigo_curso,c.nombre_curso,c.creditos,c.h_teoria,c.h_practica,c.ciclo,
            case
	            when c.estado_curso=True then 'Activado'
	            when c.estado_curso=False then 'Desactivado' end as estado_curso,
            case 
	            when c.area_estudio='G' then 'General'
	            when c.area_estudio='E' then 'Especifico'
	            when c.area_estudio='S' then 'Especializado' end as area_estudio, m.nombre_modalidad
                from curso c inner join modalidad_curso m on m.modalidad_curso_id=c.modalidad_curso_id
                order by c.ciclo,c.nombre_curso
            LIMIT %s OFFSET %s
        """
        cursor.execute(consulta, (per_page, start_index))
        cursos = [{"codigo_curso":curso[0], "nombre_curso": curso[1], "creditos": curso[2], "h_teoria": curso[3], "h_practica" : curso[4], "ciclo" : curso[5],"estado_curso" : curso[6],"area_estudio" : curso[7],"nombre_modalidad" : curso[8] } for curso in cursor.fetchall()]
        
        # Obtener el número total de cursos para calcular el total de páginas
        cursor.execute("SELECT COUNT(*) FROM curso")
        total_courses = cursor.fetchone()[0]
        
    conexion.close()
    return cursos, total_courses

def curso_existe(codigo,nombre):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM curso WHERE codigo_curso = %s or nombre_curso = %s", (codigo,nombre,))
        resultado = cursor.fetchone()
        existe = resultado[0] > 0
    conexion.close()
    return existe

def curso_existe_nombre(nombre):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM curso WHERE nombre_curso = %s", (nombre,))
        resultado = cursor.fetchone()
        existe = resultado[0] > 0
    conexion.close()
    return existe

def curso_existe_por_id(codigo):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM curso WHERE codigo_curso = %s", (codigo,))
        resultado = cursor.fetchone()
        existe = resultado[0] > 0
    conexion.close()
    return existe

def curso_existe_grupo(codigo):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        cursor.execute("select count(*) as conteo from grupo g inner join curso c on g.curso_id=c.curso_id where c.codigo_curso= %s", (codigo,))
        resultado = cursor.fetchone()
        existe = resultado[0] > 0
    conexion.close()
    return existe

def eliminar_curso(curso_id):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        cursor.execute(
            "DELETE FROM curso WHERE codigo_curso = %s", (curso_id,))
    conexion.commit()
    conexion.close()

def eliminar_curso_logico(curso_id):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        cursor.execute(
            "update curso set estado_curso=false WHERE codigo_curso = %s", (curso_id,))
    conexion.commit()
    conexion.close()

def actualizar_curso(nombre_curso, creditos, h_teorica,h_practica,ciclo, estado_curso,area_estudio,plan_estudio_id,modalidad_estudio_id,codigo_curso):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        cursor.execute("UPDATE curso SET nombre_curso = %s, creditos = %s, h_teoria = %s, h_practica = %s, ciclo = %s,estado_curso = %s, area_estudio = %s, plan_estudio_id = %s, modalidad_curso_id = %s WHERE codigo_curso = %s", (nombre_curso, creditos, h_teorica,h_practica,ciclo, estado_curso,area_estudio,plan_estudio_id,modalidad_estudio_id,codigo_curso,))
    conexion.commit()
    conexion.close()

def filtrarCiclosPorEscuela(id_semestre, id_escuela):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """
            select distinct ciclo from curso c
            INNER JOIN plan_estudio pe ON c.plan_estudio_id = pe.plan_id
            INNER JOIN escuela e ON pe.plan_id = e.escuela_id
            INNER JOIN grupo gr ON c.curso_id = gr.curso_id
            INNER JOIN semestre s ON gr.codigo_semestre = s.codigo_semestre
            WHERE s.codigo_semestre = %s AND e.escuela_id = %s
            ORDER BY 1
        """
        cursor.execute(consulta, (id_semestre, id_escuela))
        ciclos = [{"ciclo": ciclo[0]} for ciclo in cursor.fetchall()]
        conexion.close()
        return ciclos

def buscarInformacionCurso(nombre_curso):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """

        """
        cursor.execute(consulta, (nombre_curso, ))
        cursos = [{
                    "ciclo" : curso[0],
                    "grupo_horario" : curso[1]
                    } 
                    for curso in cursor.fetchall()
                ]
    conexion.close()
    return jsonify(cursos)

def obtener_ciclos(escuela_id, plan_id):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """
            SELECT DISTINCT c.ciclo FROM curso c
            INNER JOIN plan_estudio p ON c.plan_estudio_id = p.plan_id
            INNER JOIN escuela e ON e.escuela_id = p.escuela_id
            WHERE e.escuela_id = %s AND p.plan_id = %s
            ORDER BY c.ciclo
        """
        cursor.execute(consulta, (escuela_id, plan_id))
        cursos = [{"ciclo":curso[0]} for curso in cursor.fetchall()]
    conexion.close()
    return cursos
