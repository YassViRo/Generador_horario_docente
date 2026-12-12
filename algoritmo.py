from bd import obtener_conexion
from datetime import datetime
from flask import jsonify

def insertarHorario(dia, h_inicio, grupo, asignacion, docente, curso):
    conexion = obtener_conexion()
    conexion.autocommit = True  # Habilitar autocommit
    resultado = -1
    try:
        with conexion.cursor() as cursor:
            consulta = "SELECT generarHorarioM9(%s, %s, %s, %s, %s, %s)"
            cursor.execute(consulta, (dia, h_inicio, grupo, asignacion, docente, curso))
            resultado = cursor.fetchone()[0]
    except Exception as e:
        print(f"Error al insertar horario: {e}")
    finally:
        conexion.close()
    return resultado

def obtener_horario_final(dia, asignacion_id):
    conexion = obtener_conexion()
    conexion.autocommit = True  # Habilitar autocommit
    horarios = []
    try:
        with conexion.cursor() as cursor:
            consulta = "SELECT * FROM fn_obtener_horario_final(%s, %s);"
            cursor.execute(consulta, (dia, asignacion_id))
            # Convierte los resultados a cadenas de texto en formato HH:MM
            horarios = [fila[0].strftime("%H:%M:%S") for fila in cursor.fetchall()]
    except Exception as e:
        print(f"Error al obtener horario final: {e}")
    finally:
        conexion.close()
    return horarios

def filtrarDocentesConMenorDisponibilidadTP():
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("""
    SELECT * FROM (SELECT ROUND(EXTRACT(EPOCH FROM SUM(h_fin - h_inicio)) / 3600, 0) 
    AS num_horas, ddc.dni_docente, dg.grupo_id 
    FROM disponibilidad_docente ddc 
    INNER JOIN dia d ON d.dia_id = ddc.dia_id 
    INNER JOIN docente dc ON dc.dni_docente = ddc.dni_docente 
    INNER JOIN docente_grupo dg on dc.dni_docente = dg.dni_docente
    INNER JOIN grupo gr on gr.grupo_id = dg.grupo_id
    INNER JOIN tipo_docente tpd ON tpd.tipo_docente_id = dc.tipo_docente_id
    WHERE ddc.estado_disponiblidad_docente = true AND gr.estado_grupo = True 
    GROUP BY ddc.dni_docente, dg.grupo_id) 
    AS subquery WHERE num_horas < 20 
    ORDER BY num_horas, grupo_id;""")
    dnis_grupos = [(row[1], row[2]) for row in cursor.fetchall()]
    conexion.close()
    return dnis_grupos

def filtrarDocentesConMenorDisponibilidadTPVC():
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("""SELECT * FROM (SELECT ROUND(EXTRACT(EPOCH FROM SUM(h_fin - h_inicio)) / 3600, 0) 
    AS num_horas, ddc.dni_docente, dg.grupo_id 
    FROM disponibilidad_docente ddc 
    INNER JOIN dia d ON d.dia_id = ddc.dia_id 
    INNER JOIN docente dc ON dc.dni_docente = ddc.dni_docente 
    INNER JOIN docente_grupo dg on dc.dni_docente = dg.dni_docente
    INNER JOIN grupo gr on gr.grupo_id = dg.grupo_id
    INNER JOIN tipo_docente tpd ON tpd.tipo_docente_id = dc.tipo_docente_id
    WHERE ddc.estado_disponiblidad_docente = true AND gr.estado_grupo = True 
    GROUP BY ddc.dni_docente, dg.grupo_id) 
    AS subquery WHERE num_horas >= 20 AND num_horas < 40  
    ORDER BY num_horas, grupo_id;""")
    dnis_grupos = [(row[1], row[2]) for row in cursor.fetchall()]
    conexion.close()
    return dnis_grupos

def filtrarDocentesConMenorDisponibilidadTC():
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("""SELECT * FROM (SELECT ROUND(EXTRACT(EPOCH FROM SUM(h_fin - h_inicio)) / 3600, 0) 
    AS num_horas, ddc.dni_docente, dg.grupo_id 
    FROM disponibilidad_docente ddc 
    INNER JOIN dia d ON d.dia_id = ddc.dia_id 
    INNER JOIN docente dc ON dc.dni_docente = ddc.dni_docente 
    INNER JOIN docente_grupo dg on dc.dni_docente = dg.dni_docente
    INNER JOIN grupo gr on gr.grupo_id = dg.grupo_id
    INNER JOIN tipo_docente tpd ON tpd.tipo_docente_id = dc.tipo_docente_id
    WHERE ddc.estado_disponiblidad_docente = true AND gr.estado_grupo = True  
    GROUP BY ddc.dni_docente, dg.grupo_id) 
    AS subquery WHERE num_horas >= 40 
    ORDER BY num_horas, grupo_id;""")
    dnis_grupos = [(row[1], row[2]) for row in cursor.fetchall()]
    conexion.close()
    return dnis_grupos

def obtenerCicloCurso(curso_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    ciclo = None

    try:
        cursor.execute("SELECT ciclo FROM curso WHERE curso_id = %s", (curso_id,))
        ciclo = cursor.fetchone()[0]
    except Exception as e:
        print(f"Error al obtener ciclo para el curso {curso_id}: {e}")

    conexion.close()
    return ciclo

def obtenerGrupoCurso(grupo_ids):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    resultados = []

    for grupo_id in grupo_ids:
        try:
            cursor.execute("""
                SELECT gr.grupo_id, gr.curso_id 
                FROM grupo gr
                INNER JOIN semestre sem ON sem.codigo_semestre = gr.codigo_semestre
                WHERE gr.grupo_id = %s AND sem.estado_semestre = true;
            """, (grupo_id,))

            resultados.extend(cursor.fetchall())
        except Exception as e:
            print(f"Error al obtener grupo y curso para el grupo {grupo_id}: {e}")

    conexion.close()
    return resultados

def obtenerDisponibilidadMatriz2(dni):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    disponibilidad_docente = []

    try:
        cursor.execute("""
            SELECT i.nombre_dia, d.h_inicio, d.h_fin
            FROM disponibilidad_docente d
            INNER JOIN dia i ON d.dia_id = i.dia_id
            WHERE d.dni_docente = %s
            AND estado_disponiblidad_docente = true;
        """, (dni,))

        disponibilidad_docente = cursor.fetchall()
    except Exception as e:
        print(f"Error al obtener disponibilidad para el docente {dni}: {e}")

    conexion.close()
    return disponibilidad_docente

def obtenerAsignacionAmbiente(curso):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    resultados = []

    try:
        cursor.execute("SELECT fn_obtenerAmbienteCurso(%s)", (curso,))
        resultados = cursor.fetchall()
    except Exception as e:
        print(f"Error al obtener asignación de ambiente para el curso {curso}: {e}")

    conexion.close()
    return resultados

# Definir las funciones de filtrado en una lista
filtros_disponibilidad = [
    filtrarDocentesConMenorDisponibilidadTP,   # < 20
    filtrarDocentesConMenorDisponibilidadTPVC, # 20 < X < 40
    filtrarDocentesConMenorDisponibilidadTC    # = 40
]

# Función para procesar y generar el horario en cada iteración
def procesarYGenerarHorarios():
    resultados = []
    for filtrar in filtros_disponibilidad:
        try:
            dnis_grupos = filtrar()
            for dni, grupo_id in dnis_grupos:
                disponibilidades = obtenerDisponibilidadMatriz2(dni)
                grupos_cursos = obtenerGrupoCurso([grupo_id])

                for grupo_id, curso_id in grupos_cursos:
                    asignacion = obtenerAsignacionAmbiente(curso_id)
                    ciclo = obtenerCicloCurso(curso_id)
                    for dia, h_inicio, h_fin in disponibilidades:
                        h_inicio_str = h_inicio.strftime("%H:%M:%S")
                        resultados.append({
                            "dia": dia,
                            "h_inicio": h_inicio_str,
                            "grupo_id": grupo_id,
                            "asignacion": asignacion,
                            "curso_id": curso_id,
                            "docente": dni,
                            "ciclo": ciclo
                        })
        except Exception as e:
            print(f"Error al procesar docentes con el filtro {filtrar.__name__}: {e}")
    return resultados

# Función para generar el horario
def generarHorario(result):
    for resultado in result:
        try:
            dia = resultado["dia"]
            h_inicio = resultado["h_inicio"]
            grupo = resultado["grupo_id"]
            asignacion_list = resultado["asignacion"]
            curso = resultado["curso_id"]
            docente = resultado["docente"]
            ciclo = resultado["ciclo"]
            
            h_ini_ma = datetime.strptime("07:00:00", "%H:%M:%S")
            h_fin_ma = datetime.strptime("14:00:00", "%H:%M:%S")
            h_ini_ta = datetime.strptime("15:00:00", "%H:%M:%S")
            h_fin_ta = datetime.strptime("23:00:00", "%H:%M:%S")
            h_inicio_time = datetime.strptime(h_inicio, "%H:%M:%S")

            if ciclo % 2 == 1 and h_inicio_time.time() >=  h_ini_ma.time() and h_inicio_time.time()  <=  h_fin_ma.time():  # Ciclo impar
                h_inicio_preferido = h_inicio
            elif ciclo % 2 == 0 and h_inicio_time.time()  >=  h_ini_ta.time() and h_inicio_time.time()  <=  h_fin_ta.time()  :  # Ciclo par
                h_inicio_preferido = h_inicio
                
            insercion_exitosa = False

            for asignacion in asignacion_list:
                resultado_insercion = insertarHorario(dia, h_inicio_preferido, grupo, asignacion, docente, curso)
                if resultado_insercion == 0:
                    insercion_exitosa = True
                    print(f"Horario insertado correctamente en horario preferido para el docente {docente}")
                    break
        
            if not insercion_exitosa:

                    for asignacion in asignacion_list:
                        print(f"Dia: {dia}, inicio: {h_inicio}, grupo: {grupo}, asignacion: {asignacion}, curso: {curso}, docente: {docente}")
                        resultado_insercion = insertarHorario(dia, h_inicio, grupo, asignacion, docente, curso)

                        if resultado_insercion == 0:
                            insercion_exitosa = True
                            print(f"Horario insertado correctamente para el docente {docente}")
                            break

                        if resultado_insercion == 11:
                            horario_list = obtener_horario_final(dia, asignacion)
                            for newHora in horario_list:
                                print("Prueba del segundo intento")
                                print(f"Dia: {dia}, inicio: {newHora}, grupo: {grupo}, asignacion: {asignacion}, curso: {curso}, docente: {docente}")
                                resultado_insercion = insertarHorario(dia, newHora, grupo, asignacion, docente, curso)

                                if resultado_insercion == 0:
                                    insercion_exitosa = True
                                    print(f"Horario insertado correctamente para el docente {docente}")
                                    break

                            if insercion_exitosa:
                                break
                            else:
                                print(f"El ambiente {asignacion} ya está ocupado en ese horario")
                        elif resultado_insercion == 9:
                            print(f"El curso {curso} tiene todas sus horas asignadas.")
                        elif resultado_insercion == 8:
                            print(f"El ambiente {asignacion} ya está asignado a otro grupo")
                        elif resultado_insercion == 10:
                            print(f"El docente {docente} no está asignado al grupo {grupo}")
                        elif resultado_insercion == 3:
                            print(f"El grupo {grupo} ya tiene un horario asignado")
                        elif resultado_insercion == 2:
                            horario_list = obtener_horario_final(dia, asignacion)
                            for newHora in horario_list:
                                print("Prueba del segundo intento")
                                print(f"Dia: {dia}, inicio: {newHora}, grupo: {grupo}, asignacion: {asignacion}, curso: {curso}, docente: {docente}")
                                resultado_insercion = insertarHorario(dia, newHora, grupo, asignacion, docente, curso)

                                if resultado_insercion == 0:
                                    insercion_exitosa = True
                                    print(f"Horario insertado correctamente para el docente {docente}")
                                    break

                            if insercion_exitosa:
                                break
                            else:
                                print(f"El {docente} no tiene la disponibilidad suficiente el dia {dia} para dictar el grupo {grupo}")
                        else:
                            print(f"No se pudo insertar el horario para el docente {docente} con parámetros {resultado}")

            if insercion_exitosa:
                return True  # Indicar que se debe volver a ejecutar el proceso
        except Exception as e:
            print(f"Error al generar horario para el docente {resultado['docente']}: {e}")

    return False  # No se requieren más iteraciones

def eliminarHorarios():
    conexion = obtener_conexion()
    conexion.autocommit = True
    try:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT eliminarHorarios()")
    except Exception as e:
        print(f"Error al eliminar horarios: {e}")
    finally:
        conexion.close()
