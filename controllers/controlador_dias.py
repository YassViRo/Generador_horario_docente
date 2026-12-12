from bd import obtener_conexion

def seleccionar_dias_lectivos(dias):
    conexion = obtener_conexion()    
    ids_format = ', '.join(map(str, eval(dias[0])))
    
    with conexion.cursor() as cursor:
        cursor.execute("UPDATE dia SET estado_dia = false WHERE dia_id IN (1, 2, 3, 4, 5, 6, 7)")
        consulta = "UPDATE dia SET estado_dia = true WHERE dia_id IN (%s) " % ids_format
        print(consulta)
        cursor.execute(consulta)
    
    conexion.commit()
    conexion.close()

def listarDiasDisponibles():    
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = "SELECT nombre_dia FROM dia where estado_dia = true order by dia_id"
        cursor.execute(consulta)
        dias = [dia[0] for dia in cursor.fetchall()]
    conexion.close()
    return dias

def obtener_dias_activos():    
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = "SELECT dia_id, nombre_dia FROM dia WHERE estado_dia = true ORDER BY dia_id"
        cursor.execute(consulta)
        dias = [dia[0] for dia in cursor.fetchall()]
    conexion.close()
    return dias