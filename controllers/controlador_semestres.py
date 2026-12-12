from bd import obtener_conexion
from datetime import datetime
from flask import jsonify

def listarSemestres():
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = "SELECT codigo_semestre FROM semestre where estado_semestre = true"
        cursor.execute(consulta)
        semestres = [{"codigo_semestre": semestre[0]} for semestre in cursor.fetchall()]
    conexion.close()
    return semestres

def listarTodosSemestres():
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = "SELECT codigo_semestre FROM semestre order by estado_semestre desc"
        cursor.execute(consulta)
        semestres = [{"codigo_semestre": semestre[0]} for semestre in cursor.fetchall()]
    conexion.close()
    return semestres

def obtenerSemestre():
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = "SELECT codigo_semestre FROM semestre where estado_semestre = true "
        cursor.execute(consulta)
        semestre = cursor.fetchone()[0]
    conexion.close()
    return semestre

def obtenerPlanEstudio():
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = "SELECT plan_id,descripcion FROM plan_estudio where estado_plan_estudio = true "
        cursor.execute(consulta)
        plan_estudios = [{"plan_id": plan_estudio[0],"descripcion": plan_estudio[1]} for plan_estudio in cursor.fetchall()]
    conexion.close()
    return plan_estudios

def obtenerModalidad():
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = "SELECT modalidad_curso_id,nombre_modalidad FROM modalidad_curso"
        cursor.execute(consulta)
        modalidad_cursos = [{"modalidad_curso_id": modalidad_curso[0],"nombre_modalidad": modalidad_curso[1]} for modalidad_curso in cursor.fetchall()]
    conexion.close()
    return modalidad_cursos

