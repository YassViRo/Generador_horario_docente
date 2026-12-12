from bd import obtener_conexion
from datetime import datetime
from controllers.controlador_semestres import listarSemestres
from controllers.controlador_docentes import obtener_docente_id

def insertar_disponibilidad(cursor, docente_id, codigo_semestre, dia, hora_inicio, hora_fin):
    cursor.execute("INSERT INTO disponibilidad_docente (dni_docente, codigo_semestre, estado_disponiblidad_docente, dia_id, h_inicio, h_fin ) VALUES (%s, %s, true, %s, %s , %s )", ( docente_id,codigo_semestre, dia, hora_inicio, hora_fin))

def obtenerDisponibilidadDocente(dni_docente, semestre):
    conexion = obtener_conexion()
    disponibilidades = []
    with conexion.cursor() as cursor:
        consulta = """
        SELECT i.nombre_dia, d.h_inicio, d.h_fin
        FROM disponibilidad_docente d
        INNER JOIN dia i ON d.dia_id = i.dia_id
        WHERE d.dni_docente = %s AND d.codigo_semestre = %s 
        """
        cursor.execute(consulta, (dni_docente,semestre,))
        resultados = cursor.fetchall()

        for resultado in resultados:
            dia_semana = resultado[0]
            hora_inicio = (datetime.combine(datetime.min, resultado[1])).time().strftime("%H:%M")
            hora_fin = (datetime.combine(datetime.min, resultado[2])).time().strftime("%H:%M")
            disponibilidades.append((dia_semana, hora_inicio, hora_fin))
    
    return disponibilidades



def importar_disponibilidad_via_excel(archivo_excel):
    mensajes = []
    try:
        with obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                # Elimina todos los registros de disponibilidad existentes
                cursor.execute("DELETE FROM disponibilidad_docente")
                
                for index, row in archivo_excel.iterrows():
                    dni = row.get("DNI")
                    dia = row.get("DIA")
                    hora_inicio = row.get("HORA_INICIO")
                    hora_fin = row.get("HORA_FIN")

                    if not all([dni, dia, hora_inicio, hora_fin]):
                        mensajes.append(f"Datos incompletos en la fila {index + 2}: {row}")
                        continue

                    docente_id = obtener_docente_id(cursor, dni)
                    if not docente_id:
                        mensajes.append(f"No se encontró el docente con DNI: {dni} en la fila {index + 2}")
                        continue

                    semestre = listarSemestres()

                    insertar_disponibilidad(cursor, docente_id, semestre[0].get("codigo_semestre"), dia, hora_inicio, hora_fin)

                conexion.commit()

                # Solo añade el mensaje de éxito si no hay otros mensajes
                if not mensajes:
                    mensajes.append("La disponibilidad de los docentes se importó correctamente")

    except Exception as e:
        mensajes.append(f"Error al insertar disponibilidad: {e}")

    return mensajes