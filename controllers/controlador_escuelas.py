from bd import obtener_conexion

def listarEscuelas():
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = ( "SELECT escuela_id, nombre_escuela FROM escuela where escuela_id = 1")
        cursor.execute(consulta)
        escuelas = [
            {"escuela_id": escuela[0], "nombre_escuela": escuela[1]}
            for escuela in cursor.fetchall()
        ]
    conexion.close()
    return escuelas

def obtener_nombreEscuela(idEscuela):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """
        SELECT nombre_escuela FROM escuela
        WHERE escuela_id = %s
        """
        cursor.execute(consulta, (idEscuela,))
        escuela = cursor.fetchone()
    conexion.close()
    return escuela[0] if escuela else None

