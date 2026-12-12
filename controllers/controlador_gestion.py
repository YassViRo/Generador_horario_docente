from bd import obtener_conexion

def listarGruposHorarios(par_nombre_curso):
    conexion = obtener_conexion()
    grupos_horarios = []
    with conexion.cursor() as cursor:
        consulta="""    SELECT g.grupo_id, c.nombre_curso, c.ciclo, g.denominacion,
                            COALESCE(e.nombre_edificio, 'No asignado') AS nombre_edificio,
                            COALESCE(am.descripcion_ambiente, 'No asignado') AS descripcion_ambiente,
                            COALESCE(h.dia, 'No asignado') AS dia,
                            COALESCE(ta.nombre_tipo_ambiente, 'No asignado') as tipo_ambiente,
                            string_agg(d.dni_docente::text, ', ') AS dni_docentes,
                            h.horario_id
                        FROM grupo g
                        LEFT JOIN curso c ON g.curso_id = c.curso_id
                        LEFT JOIN horario h ON h.grupo_id = g.grupo_id
                        LEFT JOIN asignacion_ambiente a ON a.asignacion_id = h.asignacion_id
                        LEFT JOIN ambiente am ON am.ambiente_id = a.ambiente_id
                        LEFT JOIN tipo_ambiente ta ON ta.tipo_ambiente_id = am.tipo_ambiente_id
                        LEFT JOIN piso p ON p.piso_id = am.piso_id
                        LEFT JOIN edificio e ON e.edificio_id = p.edificio_id
                        INNER JOIN docente_grupo dg ON dg.grupo_id = g.grupo_id
                        LEFT JOIN docente d ON d.dni_docente = dg.dni_docente
                        WHERE c.nombre_curso = %s
                        GROUP BY g.grupo_id, c.nombre_curso, c.ciclo, g.denominacion, e.nombre_edificio, am.descripcion_ambiente, h.dia, ta.nombre_tipo_ambiente, h.horario_id
                        ORDER BY g.denominacion, h.dia;"""
        cursor.execute(consulta, (par_nombre_curso,))
        resultados = cursor.fetchall()

        for resultado in resultados:
            grupo_id= resultado[0]
            nombre_curso= resultado[1]
            ciclo= resultado[2]
            denominacion=resultado[3]
            edificio=resultado[4]
            ambiente=resultado[5]
            dia=resultado[6]
            tipo_ambiente=resultado[7]
            dni_docente=resultado[8]
            horario_id=resultado[9]
            grupos_horarios.append((grupo_id,nombre_curso,ciclo,denominacion,edificio,ambiente,dia,tipo_ambiente,dni_docente,horario_id))
                
    return grupos_horarios 

def listarCursosPorEscuela(par_escuela):
    conexion = obtener_conexion()
    cursos = []
    with conexion.cursor() as cursor:
        consulta = (""" select curso_id,nombre_curso
                        from curso c
                        inner join plan_estudio pe on pe.plan_id = c.plan_estudio_id
                        inner join escuela e on e.escuela_id = pe.escuela_id
                        where e.nombre_escuela = %s"""
                    )
        cursor.execute(consulta, (par_escuela,))
        resultados = cursor.fetchall()

        for resultado in resultados:
            curso = {
                'curso_id': resultado[0],
                'nombre_curso': resultado[1]
            }
            cursos.append((curso))
    return cursos

def listarEdificiosPorEscuela(par_escuela):
    conexion = obtener_conexion()
    edificios = []
    with conexion.cursor() as cursor:
        consulta = (""" select e.edificio_id,e.nombre_edificio
                        from asignacion_ambiente aa
                        inner join ambiente a on a.ambiente_id = aa.ambiente_id
                        inner join piso p on p.piso_id = a.piso_id
                        inner join edificio e on e.edificio_id = p.edificio_id
                        inner join escuela esc on aa.escuela_id = esc.escuela_id
                        where esc.nombre_escuela = %s
                        group by e.edificio_id,e.nombre_edificio
                        order by e.nombre_edificio """
                    )
        cursor.execute(consulta, (par_escuela,))
        resultados = cursor.fetchall()

        for resultado in resultados:
            edificio = {
                'edificio_id': resultado[0],
                'nombre_edificio': resultado[1]
            }
            edificios.append((edificio))
    return edificios

def buscarDocentePorGrupo(par_grupo_horario,par_denominacion):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """
        SELECT DISTINCT d.dni_docente, d.nombre_docente, d.apellido_paterno, d.apellido_materno
        FROM grupo g
        LEFT join horario h on h.grupo_id = g.grupo_id
        INNER JOIN docente_grupo dg ON g.grupo_id = dg.grupo_id
        INNER JOIN docente d ON dg.dni_docente = d.dni_docente
        WHERE g.grupo_id = %s and g.denominacion = %s
        """
        cursor.execute(consulta, (par_grupo_horario, par_denominacion,))
        resultados = cursor.fetchall()
        docentes = []
        for resultado in resultados:
            docente = {
                'dni_docente': resultado[0],
                'nombre_docente': resultado[1],
                'apellido_paterno': resultado[2],
                'apellido_materno': resultado[3]
            }
            docentes.append(docente)
        return docentes if docentes else []

def buscarInformacionHorarioPorGrupo(par_grupo_horario,par_denominacion,par_dia):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """  SELECT  ta.tipo_ambiente_id,ta.nombre_tipo_ambiente, 
                                a.ambiente_id,a.descripcion_ambiente,
                                h.h_inicio,h.h_fin
                        FROM grupo g
                        LEFT join horario h on g.grupo_id = h.grupo_id
                        LEFT JOIN docente_grupo dg ON dg.grupo_id = g.grupo_id
                        LEFT JOIN docente d ON dg.dni_docente = d.dni_docente
                        LEFT join asignacion_ambiente aa on h.asignacion_id = aa.asignacion_id
                        LEFT join ambiente a on aa.ambiente_id = a.ambiente_id
                        LEFT join tipo_ambiente ta on a.tipo_ambiente_id = ta.tipo_ambiente_id
                        WHERE g.grupo_id = %s and g.denominacion = %s and h.dia = %s
                        """
        cursor.execute(consulta, (par_grupo_horario,par_denominacion,par_dia))
        resultado = cursor.fetchone()
        if resultado:
            tipoAmbiente = {
                'tipo_ambiente_id': resultado[0],
                'nombre_tipo_ambiente': resultado[1],
                'ambiente_id':resultado[2],
                'descripcion_ambiente':resultado[3],
                'h_inicio': resultado[4].strftime('%H:%M') if resultado[4] else None,
                'h_fin': resultado[5].strftime('%H:%M') if resultado[5] else None
            }

            return tipoAmbiente
        
    return None




def listarTipoAmbiente():
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = "select tipo_ambiente_id, nombre_tipo_ambiente from tipo_ambiente"
        cursor.execute(consulta)
        tipoambientes = [
            {
                "tipo_ambiente_id": tipoambiente[0],
                "nombre_tipo_ambiente": tipoambiente[1]
            } 
            for tipoambiente in cursor.fetchall()
            ]
    conexion.close()
    return tipoambientes

def listarAmbientePorTipoAmb_Esc(par_escuela, par_tipo_ambiente,par_edificio):
    conexion = obtener_conexion()
    ambientes = []
    with conexion.cursor() as cursor:
        consulta = """  select a.ambiente_id,a.descripcion_ambiente
                        from asignacion_ambiente aa
                        inner join ambiente a on a.ambiente_id = aa.ambiente_id
                        inner join tipo_ambiente ta on ta.tipo_ambiente_id = a.tipo_ambiente_id
                        inner join piso p on p.piso_id = a.piso_id
                        inner join edificio ed on ed.edificio_id = p.edificio_id
                        inner join escuela e on e.escuela_id = aa.escuela_id
                        where e.nombre_escuela = %s and ta.tipo_ambiente_id = %s and ed.edificio_id = %s """
        cursor.execute(consulta,(par_escuela,par_tipo_ambiente,par_edificio))
        resultados = cursor.fetchall()
        
        for resultado in resultados:
            ambiente = {
                'ambiente_id': resultado[0],
                'descripcion_ambiente': resultado[1]
            }
            ambientes.append((ambiente))
    return ambientes