from bd import obtener_conexion

def insertar_docenteGrupo(gruposDocentes, semestre, escuela):
    conexion = obtener_conexion()
    gruposDocentes_lista = eval(gruposDocentes[0])
    eliminar_docenteGrupo(semestre, escuela)

    with conexion.cursor() as cursor:
        # Insertar docentes para los grupos en la lista
        for grupo in gruposDocentes_lista:
            grupo_id = grupo[0]
            dni_docentes = grupo[1]
            print(f"Insertando docentes para el grupo {grupo_id}...")
            print(dni_docentes)
            for docente_id in dni_docentes:
                # Verificar si el registro ya existe
                cursor.execute("""
                    SELECT 1 FROM docente_grupo 
                    WHERE dni_docente = %s AND grupo_id = %s
                """, (docente_id, grupo_id))
                
                if cursor.fetchone() is None:
                    # Insertar solo si el registro no existe
                    cursor.execute("""
                        INSERT INTO docente_grupo (dni_docente, grupo_id) 
                        VALUES (%s, %s)
                    """, (docente_id, grupo_id))
                    conexion.commit()
                else:
                    print(f"El registro (dni_docente={docente_id}, grupo_id={grupo_id}) ya existe y no se ha insertado.")

        # Obtener los grupos que no están en gruposDocentes_lista
        grupo_ids = [grupo[0] for grupo in gruposDocentes_lista]
        grupo_ids_tuple = tuple(grupo_ids) if len(grupo_ids) > 1 else f"({grupo_ids[0]})"

        cursor.execute(f"""
            SELECT grupo_id FROM grupo
            WHERE grupo_id NOT IN {grupo_ids_tuple}
        """)
        grupos_sin_docente = cursor.fetchall()

        # Insertar docente '99999999' para los grupos que no tienen docente
        for grupo in grupos_sin_docente:
            cursor.execute("""
                INSERT INTO docente_grupo (dni_docente, grupo_id) 
                VALUES (%s, %s)
            """, ('99999999', grupo[0]))

        conexion.commit()
    conexion.close()


def eliminar_docenteGrupo(semestre, escuela):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = ("""
                DELETE FROM DOCENTE_GRUPO 
                    WHERE grupo_id IN (
                        SELECT GR.grupo_id 
                        FROM GRUPO GR 
                        INNER JOIN curso CU ON CU.curso_id = GR.curso_id 
                        INNER JOIN plan_estudio PE ON PE.plan_id = CU.plan_estudio_id 
                        WHERE GR.codigo_semestre = %s 
                        AND PE.escuela_id = %s
                    );
        """)
        cursor.execute(consulta, (semestre, escuela,))
    conexion.commit()
    conexion.close()

def obtener_docenteGrupo(semestre, escuela):
    conexion = obtener_conexion()
    docentesGrupo = []
    with conexion.cursor() as cursor:
        cursor.execute("""
            SELECT DG.grupo_id, DG.dni_docente 
            FROM DOCENTE_GRUPO DG 
            INNER JOIN GRUPO GR ON DG.grupo_id = GR.grupo_id 
            INNER JOIN CURSO CU ON CU.curso_id = GR.curso_id 
            INNER JOIN PLAN_ESTUDIO PE ON PE.plan_id = CU.plan_estudio_id 
            WHERE GR.codigo_semestre = %s 
            AND PE.escuela_id = %s 
            ORDER BY DG.grupo_id
        """, (semestre, escuela))
        docentesGrupo = cursor.fetchall()

    conexion.close()
    return docentesGrupo