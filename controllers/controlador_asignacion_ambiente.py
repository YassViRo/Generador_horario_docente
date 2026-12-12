from bd import obtener_conexion
from flask import jsonify

def obtenerAsignaciones(escuela_id):
    conexion = obtener_conexion()
    try:
        with conexion.cursor() as cursor:
            consulta = "SELECT ambiente_id, escuela_id FROM asignacion_ambiente WHERE escuela_id = %s"
            cursor.execute(consulta, (escuela_id,))
            asignaciones = cursor.fetchall()
        return [{"ambiente_id": a[0], "escuela_id": a[1]} for a in asignaciones]
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        conexion.close()

def guardarAmbienteEscuela(data):
    conexion = obtener_conexion()
    try:
        with conexion.cursor() as cursor:
            # Obtener las asignaciones existentes
            cursor.execute("SELECT ambiente_id, escuela_id FROM asignacion_ambiente")
            existing_assignments = cursor.fetchall()
            existing_assignments_set = {(a[0], a[1]) for a in existing_assignments}
            
            # Procesar asignaciones nuevas y eliminar las removidas
            new_assignments_set = {(item['ambiente_id'], item['escuela_id']) for item in data}

            # Asignaciones a agregar
            assignments_to_add = new_assignments_set - existing_assignments_set

            # Asignaciones a eliminar
            assignments_to_remove = existing_assignments_set - new_assignments_set

            cursor.execute("SELECT setval('asignacion_ambiente_asignacion_id_seq', (SELECT MAX(asignacion_id) FROM asignacion_ambiente))")

            # Insertar nuevas asignaciones
            for ambiente_id, escuela_id in assignments_to_add:
                cursor.execute("INSERT INTO asignacion_ambiente (ambiente_id, escuela_id) VALUES (%s, %s)", (ambiente_id, escuela_id))

            # Eliminar asignaciones removidas
            for ambiente_id, escuela_id in assignments_to_remove:
                cursor.execute("DELETE FROM asignacion_ambiente WHERE ambiente_id = %s AND escuela_id = %s", (ambiente_id, escuela_id))
                
        conexion.commit()
        return jsonify({"status": "success"}), 200
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        conexion.close()

def obtenerAsignacion(par_ambiente_id, par_escuela_id):
    conexion = obtener_conexion()
    try:
        with conexion.cursor() as cursor:
            consulta = "SELECT asignacion_id FROM asignacion_ambiente WHERE ambiente_id = %s AND escuela_id = %s"
            cursor.execute(consulta, (par_ambiente_id, par_escuela_id,))
            asignacion = cursor.fetchone()  # Usar fetchone para obtener solo un resultado
            if asignacion:
                return asignacion[0]  # Devolver el primer (y único) valor
            else:
                return None
    except Exception as e:
        print(f"Error al obtener la asignación: {e}")
        return None
    finally:
        conexion.close()
        


def obtenerAsignacionPorNombre(par_ambiente_id, par_nombre_escuela):
    conexion = obtener_conexion()
    try:
        with conexion.cursor() as cursor:
            consulta = """
                            SELECT asignacion_id
                            FROM asignacion_ambiente aa
                            inner join escuela e on e.escuela_id = aa.escuela_id
                            WHERE ambiente_id = %s AND e.nombre_escuela = %s                        
                            """
            cursor.execute(consulta, (par_ambiente_id, par_nombre_escuela,))
            asignacion = cursor.fetchone()
            if asignacion:
                return asignacion[0]
            else:
                return None
    except Exception as e:
        return None
    finally:
        conexion.close()
