from bd import obtener_conexion

def obtener_usuario_por_correo(correo):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = "SELECT correo_usuario, password_usuario, nombre_usuario FROM usuario WHERE correo_usuario = %s"
        cursor.execute(consulta, (correo,))
        usuario = cursor.fetchone()
    conexion.close()
    return usuario

def obtener_id_cargo(correo_usuario):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """
        SELECT u.cargo_id FROM usuario u
        WHERE u.correo_usuario = %s
        """
        cursor.execute(consulta, (correo_usuario,))
        id_cargo = cursor.fetchone()
    conexion.close()
    return id_cargo[0] if id_cargo else None

def obtener_escuelaDocente(nomDocente):
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = 'SELECT escuela_id FROM USUARIO WHERE nombre_usuario = %s'
        cursor.execute(consulta, (nomDocente,))
        escuelaDocente = cursor.fetchone()[0]
        
    conexion.close()
    return escuelaDocente
