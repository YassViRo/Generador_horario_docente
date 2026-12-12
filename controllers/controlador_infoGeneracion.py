from bd import obtener_conexion
from flask import jsonify

def tiempo_estimado_generacion():
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = """
        SELECT AVG(tiempo_estimado) FROM informacion_generacion;
        """
        cursor.execute(consulta)
        tiempo_estimado = cursor.fetchone()[0]      
    conexion.close()
    return tiempo_estimado if tiempo_estimado is not None else None  

def guardarTiempoEstimado(tiempo_estimado):
    conexion = obtener_conexion()
    try:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT setval('informacion_generacion_infgen_id_seq', (SELECT MAX(infgen_id) FROM informacion_generacion))")
            cursor.execute('INSERT INTO informacion_generacion (tiempo_estimado) VALUES (%s)', (tiempo_estimado,))
        conexion.commit()
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conexion.close()

def formatear_tiempo(segundos):
    horas = int(segundos // 3600)
    minutos = int((segundos % 3600) // 60)
    resultado = ''
    if horas > 0:
        resultado += f"{horas} hor. "
    if minutos > 0:
        resultado += f"{minutos} min."
    return resultado
