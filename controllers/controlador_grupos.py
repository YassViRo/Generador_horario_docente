from bd import obtener_conexion
from flask import jsonify

def obtener_num_grupos_con_docente():
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        # Consulta para contar los grupos con docente asignado
        consulta = """
            SELECT COUNT(DISTINCT g.grupo_id) AS num_grupos_con_docente
            FROM grupo g
            JOIN docente_grupo dg ON g.grupo_id = dg.grupo_id;
        """
        cursor.execute(consulta)
        num_grupos_con_docente = cursor.fetchone()[0]
        
    conexion.close()
    return num_grupos_con_docente

def obtener_num_grupos():
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        # Consulta para contar los grupos con docente asignado
        consulta = """
            SELECT COUNT(DISTINCT g.grupo_id) AS num_grupos
            FROM grupo g
            WHERE g.estado_grupo=true;
        """
        cursor.execute(consulta)
        num_grupos = cursor.fetchone()[0]
        
    conexion.close()
    return num_grupos

def obtener_grupos_curso (semestre, escuela, page, per_page):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        # Calcular el índice de inicio para la paginación
        start_index = (page - 1) * per_page
        
        # Consulta con LIMIT y OFFSET para paginación
        consulta = """
            SELECT gr.grupo_id, cu.curso_id, codigo_curso, cu.ciclo, nombre_curso, gr.denominacion
            FROM curso cu
            INNER JOIN grupo gr ON cu.curso_id = gr.curso_id
            INNER JOIN plan_estudio pe ON pe.plan_id = cu.plan_estudio_id
            WHERE (area_estudio = 'E' OR area_estudio = 'S' OR area_estudio = 'G') AND gr.estado_grupo = true AND gr.codigo_semestre = %s
            AND pe.escuela_id = %s
            ORDER BY cu.curso_id,ciclo, gr.denominacion
            LIMIT %s OFFSET %s
        """
        cursor.execute(consulta, (semestre, escuela, per_page, start_index))
        cursos = [{"grupo_id":curso[0], "curso_id":curso[1], "codigo_curso": curso[2], "ciclo": curso[3], "nombre_curso": curso[4], "denominacion": curso[5] } for curso in cursor.fetchall()]
        
        # Obtener el número total de grupos para calcular el total de páginas
        conteo = """
            SELECT COUNT(*)
            FROM curso cu
            INNER JOIN grupo gr ON cu.curso_id = gr.curso_id
            INNER JOIN plan_estudio pe ON pe.plan_id = cu.plan_estudio_id
            WHERE (area_estudio = 'E' OR area_estudio = 'S' OR area_estudio = 'G') AND gr.estado_grupo = true AND gr.codigo_semestre = %s
            AND pe.escuela_id = %s
            """
        cursor.execute(conteo, (semestre,escuela))
        total_grupos = cursor.fetchone()[0]
        
    conexion.close()
    return cursos, total_grupos

def filtrar_grupos(nombre, semestre, escuela,):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """
            SELECT gr.grupo_id, cu.curso_id, codigo_curso, cu.ciclo, nombre_curso, gr.denominacion
            FROM curso cu
            INNER JOIN grupo gr ON cu.curso_id = gr.curso_id
            INNER JOIN plan_estudio pe ON pe.plan_id = cu.plan_estudio_id
            WHERE (area_estudio = 'E' OR area_estudio = 'S' OR area_estudio = 'G') AND gr.estado_grupo = true AND gr.codigo_semestre = %s AND pe.escuela_id = %s AND cu.nombre_curso ILIKE %s
			LIMIT 10;
        """
        cursor.execute(consulta, (semestre, escuela, '%' + nombre + '%',))
        cursos = [{"grupo_id":curso[0], "curso_id":curso[1], "codigo_curso": curso[2], "ciclo": curso[3], "nombre_curso": curso[4], "denominacion": curso[5] } for curso in cursor.fetchall()]
    conexion.close()
    return cursos

def filtrar_denominacion(semestre, escuela, ciclo):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """
            select distinct denominacion from grupo gr
            INNER JOIN curso c ON c.curso_id = gr.curso_id
            INNER JOIN plan_estudio pe ON c.plan_estudio_id = pe.plan_id
            INNER JOIN escuela e ON pe.plan_id = e.escuela_id
            INNER JOIN semestre s ON gr.codigo_semestre = s.codigo_semestre
            WHERE s.codigo_semestre = %s AND e.escuela_id = %s AND c.ciclo = %s
            ORDER BY 1
        """
        cursor.execute(consulta, (semestre, escuela, ciclo))
        denominaciones = [{"denominacion": denominacion[0]} for denominacion in cursor.fetchall()]
    conexion.close()
    return denominaciones

def activarGrupos():
    conexion = obtener_conexion()
    try:
        conexion.autocommit = True
        with conexion.cursor() as cursor:
            cursor.execute("update grupo set estado_grupo = true")
    except Exception as e:
        print(f"Error al activar grupos: {e}")
    finally:
        conexion.close()

def obtenerDenominacionesFaltantes(par_curso_id):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = "SELECT * FROM obtenerDenominacionesFaltantes(%s)"
        cursor.execute(consulta, (par_curso_id,))
        resultados = cursor.fetchall()
        
        denominaciones = [{
            'denominacion': resultado[0],
            'ciclo': resultado[1],
            'grupo': resultado[2]
        } for resultado in resultados]
        
        ciclos = list(set(resultado[1] for resultado in resultados))
        
    conexion.close()
    
    return {
        'denominaciones': denominaciones,
        'ciclos': ciclos
    }

def obtener_grupo_id(par_curso_id,par_denominacion):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        # Consulta para contar los grupos con docente asignado
        consulta = """
            select grupo_id
            from grupo where curso_id = %s and denominacion = %s;
        """
        cursor.execute(consulta, (par_curso_id,par_denominacion,))
        grupo_id = cursor.fetchone()[0]
    conexion.close()
    return grupo_id