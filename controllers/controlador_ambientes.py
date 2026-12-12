from bd import obtener_conexion
from flask import jsonify

def filtrarAmbientesPorDisponibilidad(semestre, edificio,  escuela):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """
        SELECT DISTINCT aa.asignacion_id, a.descripcion_ambiente
        FROM ambiente a
        INNER JOIN piso p ON p.piso_id = a.piso_id
        INNER JOIN edificio e ON e.edificio_id = p.edificio_id
        INNER JOIN asignacion_ambiente aa ON a.ambiente_id = aa.ambiente_id
        INNER JOIN escuela es ON es.escuela_id = aa.escuela_id
        INNER JOIN horario h ON h.asignacion_id = aa.asignacion_id
        INNER JOIN grupo g ON g.grupo_id = h.grupo_id
        INNER JOIN semestre s ON s.codigo_semestre = g.codigo_semestre
        WHERE s.codigo_semestre = %s 
        AND e.edificio_id = %s 
        AND es.escuela_id = %s;
        """
        cursor.execute(consulta, (semestre, edificio, escuela))
        ambientes = [
            {"asignacion_id": ambiente[0], "descripcion_ambiente": ambiente[1]}
            for ambiente in cursor.fetchall()
        ]
        conexion.close()
        return ambientes      

def listarEdificios():
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = "SELECT edificio_id, nombre_edificio FROM edificio"
        cursor.execute(consulta)
        edificios = [
            {"edificio_id": edificio[0], "nombre_edificio": edificio[1]}
            for edificio in cursor.fetchall()
        ]
        conexion.close()
        return edificios
    
def listarEdificios_order():
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = "SELECT edificio_id, nombre_edificio FROM edificio order by edificio_id"
        cursor.execute(consulta)
        edificios = [
            {"edificio_id": edificio[0], "nombre_edificio": edificio[1]}
            for edificio in cursor.fetchall()
        ]
        conexion.close()
        return edificios
        
def listarAmbientes_id(ambiente_id):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = "SELECT * from ambiente where ambiente_id = %s"
        cursor.execute(consulta, (ambiente_id,))
        ambientes = cursor.fetchall()
    conexion.close()
    return ambientes

def listar_pisos(edificio_id):
    try:
        conexion = obtener_conexion()
        with conexion.cursor() as cursor:
            consulta = """
                SELECT piso.piso_id, piso.numero_piso
                FROM edificio
                INNER JOIN piso ON edificio.edificio_id = piso.edificio_id
                WHERE edificio.edificio_id = %s
                order by piso.piso_id
            """
            cursor.execute(consulta, (edificio_id,))
            pisos = cursor.fetchall()
        conexion.close()
        pisos = [{"id": row[0], "nombre": row[1]} for row in pisos]
        return pisos
    except Exception as e:
        print(f"Error: {e}")
        return {"error": str(e)}, 500
    
def listar_edificio_pisos(piso_id):
    try:
        conexion = obtener_conexion()
        with conexion.cursor() as cursor:
            consulta = """
                SELECT edificio.edificio_id
                FROM piso
                INNER JOIN edificio ON piso.edificio_id = edificio.edificio_id
                WHERE piso.piso_id = %s
            """
            cursor.execute(consulta, (piso_id,))
            edificio = cursor.fetchone()
        conexion.close()
        if edificio:
            return {"edificio_id": edificio[0]}
        else:
            return {"error": "No se encontró el edificio para el piso especificado"}, 404
    except Exception as e:
        print(f"Error: {e}")
        return {"error": str(e)}, 500
        
def obtenerPisosYAmbientes(edificio_id):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """
            select p.numero_piso, a.ambiente_id, a.descripcion_ambiente, a.capacidad, a.estado_ambiente
            from edificio
            inner join piso p on edificio.edificio_id = p.edificio_id
            inner join ambiente a on p.piso_id = a.piso_id
            where edificio.edificio_id = %s
            order by p.numero_piso, a.ambiente_id;
        """
        cursor.execute(consulta, (edificio_id,))
        ambientes = cursor.fetchall()
    conexion.close()
    return ambientes

def verificar_ambiente_existe(descripcion_ambiente, edificio_id):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """
            SELECT COUNT(*)
            FROM ambiente a
            INNER JOIN piso p ON a.piso_id = p.piso_id
            WHERE a.descripcion_ambiente = %s AND p.edificio_id = %s
        """
        cursor.execute(consulta, (descripcion_ambiente, edificio_id))
        resultado = cursor.fetchone()[0]
    conexion.close()
    return resultado > 0

def verificar_ambiente_id(descripcion_ambiente, edificio_id):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """
            SELECT ambiente_id
            FROM ambiente a
            INNER JOIN piso p ON a.piso_id = p.piso_id
            WHERE a.descripcion_ambiente = %s AND p.edificio_id = %s
        """
        cursor.execute(consulta, (descripcion_ambiente, edificio_id))
        resultado = cursor.fetchone()
    conexion.close()
    return resultado[0] if resultado else None

def crear_ambiente(data):
    try:
        if verificar_ambiente_existe(data['descripcion_ambiente'], data['edificio_id']):
            return {"mensaje": "El ambiente ya existe en el edificio seleccionado"}, 400
        conexion = obtener_conexion()
        with conexion.cursor() as cursor:
            cursor.execute("SELECT setval('ambiente_ambiente_id_seq', (SELECT MAX(ambiente_id) FROM ambiente))")
            consulta = """
                INSERT INTO ambiente (descripcion_ambiente, capacidad, estado_ambiente, tipo_ambiente_id, piso_id)
                VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(consulta, (
                data['descripcion_ambiente'],
                data['capacidad'],
                data['estado_ambiente'],
                data['tipo_ambiente_id'],
                data['piso_id']
            ))
            conexion.commit()
        conexion.close()
        return {"mensaje": "Ambiente creado exitosamente"}, 201
    except Exception as e:
        print(f"Error: {e}")
        return {"error": str(e)}, 500

def modificar_ambiente(data):
    try:
        if verificar_ambiente_existe(data['descripcion_ambiente'], data['edificio_id']):
            ambiente_id_existente = verificar_ambiente_id(data['descripcion_ambiente'], data['edificio_id'])
            if ambiente_id_existente != data['ambiente_id']:
                return {"mensaje": "El ambiente ya existe en el edificio seleccionado"}, 400
        conexion = obtener_conexion()
        with conexion.cursor() as cursor:
            consulta = """
                UPDATE ambiente
                SET descripcion_ambiente = %s, capacidad = %s, estado_ambiente = %s, tipo_ambiente_id = %s, piso_id = %s
                WHERE ambiente_id = %s
            """
            cursor.execute(consulta, (
                data['descripcion_ambiente'],
                data['capacidad'],
                data['estado_ambiente'],
                data['tipo_ambiente_id'],
                data['piso_id'],
                data['ambiente_id']
            ))
            conexion.commit()
        conexion.close()
        return {"mensaje": "Ambiente modificado exitosamente"}, 200
    except Exception as e:
        print(f"Error: {e}")
        return {"error": str(e)}, 500
    
def eliminar_activar_ambiente(ambiente_id):
    try:
        conexion = obtener_conexion()
        with conexion.cursor() as cursor:
            # Verificar el estado del ambiente
            consulta_estado = """
                SELECT estado_ambiente FROM ambiente WHERE ambiente_id = %s
            """
            cursor.execute(consulta_estado, (ambiente_id,))
            estado_actual = cursor.fetchone()[0]
            
            if estado_actual:
                # Si el ambiente está activo, proceder con la eliminación
                consulta_asignacion = """
                    SELECT COUNT(*) FROM asignacion_ambiente WHERE ambiente_id = %s
                """
                cursor.execute(consulta_asignacion, (ambiente_id,))
                asignaciones = cursor.fetchone()[0]
                
                if asignaciones > 0:
                    # Realizar eliminación lógica
                    consulta_eliminar_logica = """
                        UPDATE ambiente SET estado_ambiente = FALSE WHERE ambiente_id = %s
                    """
                    cursor.execute(consulta_eliminar_logica, (ambiente_id,))
                    mensaje = "Ambiente desactivado lógicamente"
                else:
                    # Realizar eliminación física
                    consulta_eliminar_fisica = """
                        DELETE FROM ambiente WHERE ambiente_id = %s
                    """
                    cursor.execute(consulta_eliminar_fisica, (ambiente_id,))
                    mensaje = "Ambiente eliminado físicamente"
            else:
                # Si el ambiente está inactivo, activarlo
                consulta_activar = """
                    UPDATE ambiente SET estado_ambiente = TRUE WHERE ambiente_id = %s
                """
                cursor.execute(consulta_activar, (ambiente_id,))
                mensaje = "Ambiente activado"
                
            conexion.commit()
        conexion.close()
        return {"mensaje": mensaje}, 200
    except Exception as e:
        print(f"Error: {e}")
        return {"error": str(e)}, 500
