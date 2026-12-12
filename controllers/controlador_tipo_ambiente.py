from bd import obtener_conexion
from flask import jsonify

def listarTipoAmbiente():
    conexion = obtener_conexion()
    with conexion.cursor() as cursor:
        consulta = "SELECT * from tipo_ambiente order by tipo_ambiente_id"
        cursor.execute(consulta)
        tipo_ambientes = cursor.fetchall()
    conexion.close()
    tipo_ambientes = [{"id": row[0], "nombre": row[1]} for row in tipo_ambientes]
    return tipo_ambientes

def listarTiposPorEdificio(par_edificio):
    conexion = obtener_conexion()
    tipos = []
    with conexion.cursor() as cursor:
        consulta = (""" select distinct ta.tipo_ambiente_id, ta.nombre_tipo_ambiente
                        from edificio e
                        inner join piso p on p.edificio_id = e.edificio_id
                        inner join ambiente a on a.piso_id = p.piso_id
                        inner join tipo_ambiente ta on ta.tipo_ambiente_id = a.tipo_ambiente_id
                        where e.edificio_id = %s
                        order by ta.nombre_tipo_ambiente """
                    )
        cursor.execute(consulta, (par_edificio,))
        resultados = cursor.fetchall()

        for resultado in resultados:
            tipo = {
                'tipo_ambiente_id': resultado[0],
                'nombre_tipo_ambiente': resultado[1]
            }
            tipos.append((tipo))
    return tipos