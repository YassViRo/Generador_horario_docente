from flask import Flask, render_template, jsonify, request, redirect, url_for, session , flash
from functools import wraps
from controllers import (
    controlador_horarios, controlador_grupos, controlador_docentes,
    controlador_semestres, controlador_cursos, controlador_escuelas,
    controlador_disponibilidad, controlador_dias, controlador_ambientes,
    controlador_docenteGrupo, controlador_asignacion_ambiente, controlador_usuarios, controlador_gestion,
    controlador_infoGeneracion, controlador_tipo_ambiente
)
import algoritmo as alg
import pandas as pd
import ast
import time

app = Flask(__name__)
app.secret_key = 'your_secret_key'

@app.before_request
def before_request():
    if 'usuario' not in session and request.endpoint not in ['login', 'static']:
        return redirect(url_for('login'))

@app.route("/")
def index():
    if 'usuario' in session:
        return render_template("inicio.html")
    return redirect(url_for('login'))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        correo_usuario = request.form["correo_usuario"]
        password_usuario = request.form["password_usuario"]
        
        usuario = controlador_usuarios.obtener_usuario_por_correo(correo_usuario)
        
        if usuario and usuario[1] == password_usuario:
            session['usuario'] = usuario[0] 
            session['nombre_usuario'] = usuario[2]
            session['cargo_id'] = controlador_usuarios.obtener_id_cargo(usuario[0])
            return redirect(url_for('index'))
        else:
            error = "Correo o contraseña incorrectos"
            return render_template("login.html", error=error)
    
    return render_template("login.html")

def require_cargo(*cargo_ids):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'usuario' not in session:
                return redirect(url_for('login'))
            if session.get('cargo_id') not in cargo_ids:
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@app.route("/logout")
def logout():
    session.pop('usuario', None)
    session.pop('nombre_usuario', None)
    session.pop('cargo_id', None)
    return render_template("login.html")

#TODO: FUNCIONALIDADES PRINCIPALES

#? INTERFAZ DE CARGA DE DISPONIBILIDAD ACADÉMICA DEL DOCENTE

@app.route("/carga_de_disponibilidad", methods=["GET", "POST"])
@require_cargo(1)
def carga_de_disponibilidad():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    mensajes = []
    if request.method == "POST":
        # Obtener el archivo subido
        file = request.files.get("fileUpload")
        if file:
            # Verificar la extensión del archivo
            if not file.filename.endswith(('.xls', '.xlsx')):
                mensajes.append("El tipo de documento no es compatible")
            else:
                try:
                    # Lee el archivo Excel directamente desde el objeto file
                    archivo_excel = pd.read_excel(file)
                    
                    # Verificar los encabezados del archivo Excel
                    required_columns = ["DNI", "DIA", "HORA_INICIO", "HORA_FIN"]
                    if not all(column in archivo_excel.columns for column in required_columns):
                        mensajes.append("El formato interno del documento de Excel ingresado no es el correcto")
                    else:
                        mensajes = controlador_disponibilidad.importar_disponibilidad_via_excel(archivo_excel) 
                except Exception as e:
                    mensajes.append(f"Error al procesar el archivo: {e}")

    return render_template("carga_de_disponibilidad.html", mensajes=mensajes)

#? INTERFAZ ACTIVACIÓN DE CURSOS

@app.route("/activacion_de_cursos", methods=["GET", "POST"])
@require_cargo(1)
def activacion_de_cursos():
    if 'usuario' not in session:
        return redirect(url_for('login'))


    if request.method == 'POST':
        curso = request.form.getlist('cursosSeleccionados')
        try:
            controlador_cursos.activar_cursos(curso)
            flash('Cursos activados con éxito.', 'success')  # Mensaje de éxito
        except Exception as e:
            flash(f'Error al activar cursos: {e}', 'error')  # Mensaje de error

    # Obtener el número de página actual de la URL (parámetro 'page')

    page = request.args.get('page', 1, type=int)
    per_page = 10  # Número de elementos por página
    escuela = controlador_usuarios.obtener_escuelaDocente(session['nombre_usuario'])
    semestres = controlador_semestres.obtenerSemestre()
    cursos, total_courses = controlador_cursos.obtener_todos_los_cursos_activacion(page, per_page, escuela)
    escuelas = controlador_escuelas.obtener_nombreEscuela(escuela)
    total_pages = (total_courses + per_page - 1) // per_page
    
    return render_template(
        "activacion_de_cursos.html",
        cursos=cursos,
        current_page=page,
        total_pages=total_pages,
        semestres=semestres,
        escuelas=escuelas
    )

@app.route('/api/cursos', methods=['GET'])
def get_cursos():
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    escuela = controlador_usuarios.obtener_escuelaDocente(session['nombre_usuario'])
    cursos, total_courses = controlador_cursos.obtener_todos_los_cursos_activacion(page, per_page, escuela)
    return jsonify({'cursos': cursos, 'total_courses': total_courses})

#! RUTA GET PARA BUSCAR CURSOS

@app.route('/filtrar_cursos', methods=['GET'])
def filtrar_cursos_route():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    nombre = request.args.get('nombre', '')
    print(nombre)
    escuela = controlador_usuarios.obtener_escuelaDocente(session['nombre_usuario'])

    return controlador_cursos.filtrar_cursos(nombre, escuela)

#? INTERFAZ ASIGNACION DE CARGA LECTIVA A DOCENTES

@app.route("/asignacion_de_carga", methods=["GET", "POST"])
@require_cargo(1)
def asignacion_de_carga():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    semestre = controlador_semestres.obtenerSemestre()
    escuela = controlador_usuarios.obtener_escuelaDocente(session['nombre_usuario'])
    
    if request.method == 'POST':
        try:
            gruposDocentes = request.form.getlist('docentesAsignados')
            controlador_docenteGrupo.insertar_docenteGrupo(gruposDocentes, semestre, escuela)
            flash('Asignación de carga lectiva realizada con éxito', 'success')
        except Exception as e:
            flash(f"Error durante la asignación de carga: {str(e)}", 'error')

    # Obtener el número de página actual de la URL (parámetro 'page')
    page = request.args.get('page', 1, type=int)
    per_page = 15  # Número de elementos por página

    # Obtener cursos paginados y total de cursos usando el controlador
    cursos, total_courses = controlador_grupos.obtener_grupos_curso(semestre, escuela, page, per_page)
    escuelas = controlador_escuelas.obtener_nombreEscuela(escuela)
    docentes = controlador_docentes.listarDocentes()
    # Calcular el número total de páginas
    total_pages = (total_courses + per_page - 1) // per_page
    
    # Pasar datos de paginación y cursos a la plantilla
    return render_template(
        "asignacion_de_carga.html",
        cursos=cursos,
        current_page=page,
        total_pages=total_pages,
        semestre=semestre,
        escuelas=escuelas,
        docentes=docentes
    )

@app.route('/api/docente_grupo')
def obtener_docente_grupo_api():
    semestre = controlador_semestres.obtenerSemestre()
    escuela = controlador_usuarios.obtener_escuelaDocente(session['nombre_usuario'])
    docentesGrupo = controlador_docenteGrupo.obtener_docenteGrupo(semestre, escuela)
    return jsonify(docentesGrupo)

#! OBTENER DOCENTES DE GRUPO
@app.route("/get_gruposDocente/", methods=["GET"])
def get_gruposDocente():
    semestre = controlador_semestres.obtenerSemestre()
    escuela = controlador_usuarios.obtener_escuelaDocente(session['nombre_usuario'])
    gruposDocente = controlador_docenteGrupo.obtener_docenteGrupo(semestre, escuela)

    return gruposDocente

#! RUTA GET PARA FILTRAR GRUPOS DE CURSOS

@app.route('/filtrar_grupos', methods=['GET'])
def filtrar_grupos_route():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    nombre = request.args.get('nombre', '')
    semestre = controlador_semestres.obtenerSemestre()
    escuela = controlador_usuarios.obtener_escuelaDocente(session['nombre_usuario'])
    grupos = controlador_grupos.filtrar_grupos(nombre,semestre,escuela)
    docentes = controlador_docentes.listarDocentes()

    return jsonify({
        'grupos': grupos,
        'docentes': docentes
    })

#? FUNCIONALIDAD PRINCIPAL : GENERACION DE HORARIOS

@app.route("/generacion_de_horario", methods=["GET", "POST"])
@require_cargo(1)
def generacion_de_horario():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    horarios_existentes = len(controlador_horarios.obtenerTodosHorarios()) > 0
    docentes = controlador_docentes.obtener_num_docentes()
    docentes_registrados = controlador_docentes.obtener_num_docentes_con_horario_disponible()
    grupos = controlador_grupos.obtener_num_grupos()
    grupos_docentes = controlador_grupos.obtener_num_grupos_con_docente()
    tiempo_estimado = controlador_infoGeneracion.tiempo_estimado_generacion()
    horarios_sin_asignar = controlador_horarios.horarios_sin_asignar()  
    if tiempo_estimado:
        tiempo_estimado_formateado = controlador_infoGeneracion.formatear_tiempo(tiempo_estimado)
    else:
        tiempo_estimado_formateado = None
    return render_template("generacion_de_horario.html", horarios_existentes=horarios_existentes, docentes_registrados=docentes_registrados, grupos_docentes=grupos_docentes, docentes=docentes, grupos=grupos, tiempo_estimado=tiempo_estimado_formateado, horarios_sin_asignar=horarios_sin_asignar)


@app.route("/generar_horario", methods=["POST"])
def generar_horario():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    try:
        start_time = time.time()
        while True:
            resultados = alg.procesarYGenerarHorarios()
            if not alg.generarHorario(resultados):
                break
        end_time = time.time()
        tiempo_estimado = end_time - start_time  # Calcular el tiempo estimado
        controlador_infoGeneracion.guardarTiempoEstimado(tiempo_estimado)
        return jsonify({"success": True, "message": "Horario generado exitosamente.", "output": resultados, "tiempo_estimado": tiempo_estimado})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})

#? INTERFAZ DE GESTION DE HORARIOS
@app.route("/gestion_de_horario", methods=["GET", "POST"])
def gestion_de_horario():
    if 'usuario' not in session:
        return redirect(url_for('login'))

    disponibilidades = []
    denominaciones = []
    escuela = controlador_usuarios.obtener_escuelaDocente(session['nombre_usuario'])
    escuelas = controlador_escuelas.obtener_nombreEscuela(escuela)
    semestres = controlador_semestres.listarSemestres()
    diasdisponibles = controlador_dias.listarDiasDisponibles()

    # Listar cursos por escuela
    escuela_id = request.args.get('escuela')
    cursos = controlador_gestion.listarCursosPorEscuela(escuela_id)

    # Manejar POST request para obtener disponibilidades
    if request.method == "POST":
        semestre = controlador_semestres.obtenerSemestre()
        dni_docente = request.form["id_docente"]
        disponibilidades = controlador_disponibilidad.obtenerDisponibilidadDocente(dni_docente, semestre)
        return jsonify(disponibilidades)

    # Manejar GET request para búsqueda de cursos
    query = request.args.get('query', '')
    if query:
        cursos_con_filtro = []
        for curso in cursos:
            nombre_curso = curso['nombre_curso'].lower()
            if query.lower() in nombre_curso:
                cursos_con_filtro.append(curso)
        return jsonify(cursos_con_filtro)

    # Manejar GET request para búsqueda de grupos horarios
    curso_nombre = request.args.get('curso', '')
    if curso_nombre:
        grupos_horarios = controlador_gestion.listarGruposHorarios(curso_nombre)
        denominaciones = list(set(grupo[3] for grupo in grupos_horarios))
        denominaciones.sort()
        return jsonify({"grupos_horarios": grupos_horarios, "denominaciones": denominaciones})

    return render_template(
        "gestion_de_horario.html",
        disponibilidades=disponibilidades,
        cursos=cursos,
        semestres=semestres,
        diasdisponibles=diasdisponibles,
        escuelas=escuelas
    )

@app.route("/eliminar_horario", methods=["POST"])
def eliminar_horario():
    print("Intentando eliminar horarios")  # Punto de depuración
    try:
        controlador_horarios.eliminarHorarios()
        controlador_grupos.activarGrupos()
        return jsonify({"success": True, "message": "Horarios eliminados exitosamente."})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})


@app.route("/obtener_edificios", methods=["GET"])
def obtener_edificios():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    escuela_id = request.args.get('escuela_id')
    if escuela_id:
        edificios = controlador_gestion.listarEdificiosPorEscuela(escuela_id)
        return jsonify(edificios)
    return jsonify({})

@app.route("/obtener_tipos_ambiente", methods=["GET"])
def obtener_tipos_ambiente():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    edificio_id = request.args.get('edificio_id')
    if edificio_id:
        tipos = controlador_tipo_ambiente.listarTiposPorEdificio(edificio_id)
        return jsonify(tipos)
    return jsonify({})

@app.route("/obtener_ambientes", methods=["GET"])
def obtener_ambientes():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    escuela_id = request.args.get('escuela_id')
    tipoAmbiente_id = request.args.get('tipo_ambiente_id')
    edificio_id = request.args.get('edificio_id')
    if escuela_id and tipoAmbiente_id and edificio_id:
        ambientes = controlador_gestion.listarAmbientePorTipoAmb_Esc(escuela_id,tipoAmbiente_id,edificio_id)
        return jsonify(ambientes)
    
    return jsonify([])


@app.route("/buscar_docente_por_grupo", methods=["GET"])
def buscar_docente_por_grupo():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    grupo_horario = request.args.get('grupo_horario')
    denominacion = request.args.get('denominacion')
    if grupo_horario:
        docentes = controlador_gestion.buscarDocentePorGrupo(grupo_horario, denominacion)
        return jsonify(docentes)
    return jsonify([])

@app.route("/buscar_informacion_horario", methods=["GET"])
def buscar_informacion_horario():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    grupo_horario = request.args.get('grupo_horario')
    denominacion = request.args.get('denominacion')
    dia = request.args.get('dia')
    if grupo_horario:
        ambiente = controlador_gestion.buscarInformacionHorarioPorGrupo(grupo_horario,denominacion,dia)
        return jsonify(ambiente)
    return jsonify({})

@app.route("/buscar_informacion_curso", methods=["GET"])
def buscar_informacion_curso():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    curso = request.args.get('curso')
    if curso:
        ambiente = controlador_cursos.buscarInformacionCurso(curso)
        return jsonify(ambiente)
    return jsonify({})

@app.route("/obtener_horario_por_ambiente", methods=["GET"])
def obtener_horario_por_ambiente():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    ambiente_id = request.args.get('ambiente_id')
    if ambiente_id:
        horario_ambiente = controlador_horarios.obtenerHorarioPorAmbiente(ambiente_id)
        return jsonify(horario_ambiente)
    return jsonify({})
    
@app.route("/obtener_denominaciones_faltantes", methods=["GET"])
def obtener_denominaciones_faltantes():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    curso_id = request.args.get('curso_id')
    if curso_id:
        informacion_grupo = controlador_grupos.obtenerDenominacionesFaltantes(curso_id)
        return jsonify(informacion_grupo)
    return jsonify({})
    
@app.route("/eliminar_horario", methods=["GET"])
def eliminar_horario_tabla():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    nombre_curso = request.args.get('nombre_curso')
    denominacion = request.args.get('denominacion')
    dia = request.args.get('dia')
    if nombre_curso:
        controlador_horarios.eliminarHorario(nombre_curso,denominacion,dia)
    return jsonify({})

@app.route("/actualizar_horario", methods=["GET"])
def actualizar_horario():
    if 'usuario' not in session:
        return redirect(url_for('login'))

    h_inicio = request.args.get('h_inicio')
    h_fin = request.args.get('h_fin')
    dia = request.args.get('dia')

    ambiente_id = request.args.get('ambiente_id')
    escuela_id = request.args.get('escuela_id')
    asignacion_id = controlador_asignacion_ambiente.obtenerAsignacionPorNombre(ambiente_id,escuela_id)

    horario_id = request.args.get('horario_id')

    if asignacion_id:
        resultado = controlador_horarios.actualizarHorario(h_inicio, h_fin, dia, asignacion_id, horario_id)
        return jsonify({"codigo": resultado})
    return jsonify({})

@app.route("/insertar_horario", methods=["GET"])
def insertar_horario():
    if 'usuario' not in session:
        return redirect(url_for('login'))

    h_inicio = request.args.get('h_inicio')
    h_fin = request.args.get('h_fin')
    dia = request.args.get('dia')

    ambiente_id = request.args.get('ambiente_id')
    escuela_id = request.args.get('escuela_id')
    asignacion_id = controlador_asignacion_ambiente.obtenerAsignacionPorNombre(ambiente_id,escuela_id)
    
    curso_id = request.args.get('curso_id')
    denominacion = request.args.get('denominacion')
    grupo_id = controlador_grupos.obtener_grupo_id(curso_id,denominacion)

    if asignacion_id:
        resultado = controlador_horarios.insertarHorario(h_inicio, h_fin, dia, asignacion_id, grupo_id)
        return jsonify({"codigo": resultado})
    return jsonify({})


#TODO: REPORTES DE LA APLICACIÓN:

#? REPORTE HORARIOS POR DOCENTE

@app.route("/horario_docente", methods=["GET", "POST"])
@require_cargo(1, 2)
def horario_docente():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    docente_seleccionado = ""
    horarios = []
    docentes = controlador_docentes.listarDocentes()
    semestres = controlador_semestres.listarTodosSemestres()
    diasdisponibles = controlador_dias.listarDiasDisponibles()


    if request.method == "POST":
        semestre = request.form['id_semestre']
        dni_docente = request.form["id_docente"]

        horarios = controlador_horarios.obtenerHorarioDocente(dni_docente, semestre)
        for docente in docentes:
            if str(docente["dni_docente"]) == dni_docente:
                docente_seleccionado = (
                    f"{docente['apellido_paterno']} {docente['apellido_materno']} {docente['nombre_docente']}"
                )
                break
        if not horarios:
            flash('Docente sin horarios asignados', 'warning')
    # Manejar GET request para búsqueda de docentes
    query = request.args.get('query', '')
    if query:
        docentes_con_filtro = []
        for docente in docentes:
            nombre_completo = f"{docente['apellido_paterno']} {docente['apellido_materno']} {docente['nombre_docente']}".lower()
            if query.lower() in nombre_completo:
                docentes_con_filtro.append(docente)
        return jsonify(docentes_con_filtro)


    return render_template(
        "horario_docente.html", horarios=horarios, docentes=docentes, docente_seleccionado=docente_seleccionado, semestres=semestres, diasdisponibles=diasdisponibles
    )

#? REPORTE DE HORARIOS POR CURSO

@app.route("/horario_cursos", methods=["GET", "POST"])
@require_cargo(1, 2)
def horario_cursos():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    semestres = controlador_semestres.listarSemestres()
    escuelas = controlador_escuelas.listarEscuelas()
    diasdisponibles = controlador_dias.listarDiasDisponibles()
    escuela_seleccionada = ""
    semestre_seleccionado = ""
    curso_seleccionado = ""
    ciclo = ""
    denominacion = ""
    nombre_docente = ""
    horarios = []
    horarios_por_denominacion = {}

    if request.method == "POST":
        id_escuela = request.form["id_escuela"]
        id_semestre = request.form["id_semestre"]
        if id_escuela and id_semestre:
            id_curso = request.form["curso_id"]
            nombre_cursos = controlador_cursos.obtener_nombre_curso_id(id_curso)
            if not nombre_cursos:
                print('No se selecciono un curso')
            else:
                cursos = controlador_cursos.listarCursos(id_curso)

            for escuela in escuelas:
                if str(escuela["escuela_id"]) == id_escuela:
                    escuela_seleccionada = escuela["nombre_escuela"]
                    break
            
            for semestre in semestres:
                if str(semestre["codigo_semestre"]) == id_semestre:
                    semestre_seleccionado = semestre["codigo_semestre"]
                    break
            
            if id_curso:
                for curso in cursos:
                    if str(curso["curso_id"]) == id_curso:
                        curso_seleccionado = curso["nombre_curso"]
                        ciclo = curso["ciclo"]
                        denominacion = curso["denominacion"]
                        nombre_docente = curso["nombre_docente"]
                        horarios = controlador_horarios.obtenerHorarioCurso(id_curso, semestre_seleccionado)
                        break  
                        
            for horario in horarios:
                denominacion_actual = horario["denominacion"]
                if denominacion_actual not in horarios_por_denominacion:
                    horarios_por_denominacion[denominacion_actual] = {
                        "horarios": [],
                        "docente": horario["docente"]
                    }
                horarios_por_denominacion[denominacion_actual]["horarios"].append(horario)
            
            horarios_ordenados = dict(sorted(horarios_por_denominacion.items()))
            if not horarios:
                flash('No se encontraron horarios para el curso seleccionado', 'warning')
            return render_template(
                "horario_cursos.html",
                escuelas=escuelas,
                semestres=semestres,
                ciclo=ciclo,
                denominacion=denominacion,
                nombre_docente=nombre_docente,
                horarios_por_denominacion=horarios_ordenados,
                escuela_seleccionada=escuela_seleccionada,
                semestre_seleccionado=semestre_seleccionado,
                curso_seleccionado=curso_seleccionado,
                diasdisponibles=diasdisponibles
            )
    return render_template("horario_cursos.html", semestres=semestres, escuelas=escuelas, diasdisponibles=diasdisponibles, horarios_por_denominacion=horarios_por_denominacion)


#! RUTA GET PARA OBTENER CURSOS
    
@app.route("/obtener_cursos", methods=["POST"])
def obtener_cursos():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    data = request.get_json()
    id_semestre = data.get("id_semestre")
    id_escuela = data.get("id_escuela")
    termino_busqueda = data.get("termino_busqueda")

    if id_semestre and id_escuela and termino_busqueda:
        cursos = controlador_cursos.listarCursosPorTermino(id_semestre, id_escuela, termino_busqueda)
        return jsonify(cursos)
    else:
        return jsonify([])
    
#? REPORTE HORARIOS POR AMBIENTE

@app.route("/horarios_segun_ambiente", methods=["GET", "POST"])
@require_cargo(1, 2)
def reporte_horarios_segun_ambiente():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    escuela_seleccionada = ""
    edificio_seleccionada = ""
    asignacion_seleccionada = ""
    horarios = []
    semestres = controlador_semestres.listarSemestres()
    escuelas = controlador_escuelas.listarEscuelas()
    edificios = controlador_ambientes.listarEdificios()
    diasdisponibles = controlador_dias.listarDiasDisponibles()

    if request.method == "POST":
        id_semestre = request.form["id_semestre"]
        id_escuela = request.form["id_escuela"]
        id_edificio = request.form["id_edificio"]

        if id_semestre and id_edificio and id_escuela:
            id_asignacion = request.form["id_asignacion"]
            asignaciones = controlador_ambientes.filtrarAmbientesPorDisponibilidad(id_semestre, id_edificio, id_escuela)

            for escuela in escuelas:
                if str(escuela["escuela_id"]) == id_escuela:
                    escuela_seleccionada = escuela["nombre_escuela"]
                    break

            for edificio in edificios:
                if str(edificio["edificio_id"]) == id_edificio:
                    edificio_seleccionada = edificio["nombre_edificio"]
                    break
            
            if id_asignacion:
                for asignacion in asignaciones:
                    if str(asignacion["asignacion_id"]) == id_asignacion:
                        asignacion_seleccionada = asignacion["descripcion_ambiente"]
                        horarios = controlador_horarios.obtenerHorarioAmbiente(id_asignacion)
                        break
            if not horarios:
                flash('No se encontraron horarios para el ambiente seleccionado', 'warning')            
            return render_template(
                "horarios_ambiente.html",
                edificios=edificios,
                escuelas=escuelas,
                semestres=semestres,
                horarios=horarios,
                escuela_seleccionada=escuela_seleccionada,
                edificio_seleccionada=edificio_seleccionada,
                asignacion_seleccionada=asignacion_seleccionada,
                diasdisponibles=diasdisponibles
            )
    return render_template("horarios_ambiente.html", edificios=edificios, semestres=semestres, escuelas=escuelas, horarios=horarios, diasdisponibles=diasdisponibles)
    
#! RUTA GET PARA FILTRAR AMBIENTES

@app.route('/filtrar_ambientes', methods=['GET'])
def filtrar_ambientes_route():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    semestre = request.args.get('semestre_id')
    edificio = request.args.get('edificio_id')
    escuela = request.args.get('escuela_id')
    ambientes = controlador_ambientes.filtrarAmbientesPorDisponibilidad(semestre, edificio, escuela)
    return jsonify(ambientes)

#? REPORTE DESCARGA DE HORARIOS SEGUN DOCENTES SELECCIONADOS

@app.route('/visualizar_descarga', methods=['POST'])
def visualizar_descarga():
    data = request.get_json()
    semestre = data.get('semestre')
    dnis = data.get('dnis', [])
    horarios = controlador_horarios.obtenerHorariosDocentes(dnis)
    diasdisponibles = controlador_dias.listarDiasDisponibles()
    horarios_por_docente = {}

    # Agrupar horarios por docente
    for horario in horarios:
        nombre_completo = horario[-1]
        if nombre_completo not in horarios_por_docente:
            horarios_por_docente[nombre_completo] = []
        horarios_por_docente[nombre_completo].append(horario)
    
    # Debug: imprimir los datos en el servidor
    print(horarios_por_docente)
    
    return render_template("visualizar_descarga.html", horarios_por_docente=horarios_por_docente, diasdisponibles=diasdisponibles, semestre = semestre)

@app.route("/descargar_horario", methods=["GET", "POST"])
def descargar_horario():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    if request.method == "POST":
        semestre = request.form.get("id_semestre")
    else:
        semestre = request.args.get('id_semestre', controlador_semestres.obtenerSemestre())

    page = request.args.get('page', 1, type=int)
    per_page = 10  # Número de elementos por página

    nombre_docente = request.args.get('docente_nombre', '')

    if nombre_docente:
        docentes = controlador_docentes.filtrar_docentes(nombre_docente, semestre)
    else:
        docentes, total_docentes = controlador_docentes.obtener_todos_los_docentes(page, per_page, semestre)
        total_pages = (total_docentes + per_page - 1) // per_page

    semestres = controlador_semestres.listarTodosSemestres()
    query = request.args.get('query', '')
    if query:
        docentes_con_filtro = []
        for docente in docentes:
            nombre_completo = f"{docente['apellido_paterno']} {docente['apellido_materno']} {docente['nombre_docente']}".lower()
            if query.lower() in nombre_completo:
                docentes_con_filtro.append(docente)
        return jsonify(docentes_con_filtro)
    
    return render_template(
        "descargar_horario.html",
        docentes=docentes,
        current_page=page,
        total_pages=total_pages,
        per_page=per_page,
        semestres=semestres,
        selected_semestre=semestre,
        docente_nombre=nombre_docente
    )

#? REPORTE DISPONIBILIDAD DOCENTE

@app.route("/disponibilidad_docente", methods=["GET", "POST"])
@require_cargo(1, 2)
def disponibilidad_docente():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    docente_seleccionado = ""
    disponibilidades = []
    docentes = controlador_docentes.listarDocentes()
    semestre = controlador_semestres.obtenerSemestre()
    diasdisponibles = controlador_dias.listarDiasDisponibles()
    # Manejar POST request
    if request.method == "POST":
        semestre = controlador_semestres.obtenerSemestre()
        dni_docente = request.form["id_docente"]
        disponibilidades = controlador_disponibilidad.obtenerDisponibilidadDocente(dni_docente, semestre)
        
        for docente in docentes:
            if str(docente["dni_docente"]) == dni_docente:
                docente_seleccionado = (
                    f"{docente['nombre_docente']} {docente['apellido_paterno']} {docente['apellido_materno']}"
                )
                break
        if not disponibilidades:
            flash('Docente sin disponibilidad', 'warning')    
    # Manejar GET request para búsqueda de docentes
    query = request.args.get('query', '')
    if query:
        docentes_con_filtro = []
        for docente in docentes:
            nombre_completo = f"{docente['nombre_docente']} {docente['apellido_paterno']} {docente['apellido_materno']}".lower()
            if query.lower() in nombre_completo:
                docentes_con_filtro.append(docente)
        return jsonify(docentes_con_filtro)
    
    # Renderizar la plantilla principal
    return render_template(
        "disponibilidad_docente.html", disponibilidades=disponibilidades, docentes=docentes, docente_seleccionado=docente_seleccionado, semestre=semestre, diasdisponibles=diasdisponibles
    )

#? REPORTE HORAS ASIGNADAS POR DOCENTE

@app.route("/rep_horas_asignadas_docente", methods=["GET", "POST"])
@require_cargo(1, 2)
def rep_horas_asignadas_docente():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    if request.method == "POST":
        semestre = request.form.get("id_semestre")
    else:
        semestre = request.args.get('id_semestre', controlador_semestres.obtenerSemestre())
    
    page = request.args.get('page', 1, type=int)
    per_page = 10  # Número de elementos por página

    # Obtener docentes paginados y total de docentes usando el controlador
    docentes, total_docentes = controlador_docentes.obtener_todos_los_docentes(page, per_page, semestre)
    semestres = controlador_semestres.listarTodosSemestres()

    # Calcular el número total de páginas
    total_pages = (total_docentes + per_page - 1) // per_page
    
    return render_template(
        "rep_horas_asignadas_docente.html",
        docentes=docentes,
        current_page=page,
        total_pages=total_pages,
        semestres=semestres,
        selected_semestre=semestre
    )

#! RUTA GET PARA FILTRAR DOCENTES

@app.route('/filtrar_docentes', methods=['GET'])
def filtrar_docentes_route():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    nombre = request.args.get('nombre', '')
    codigo_semestre = request.args.get('codigo_semestre', '')

    return controlador_docentes.filtrar_docentes(nombre, codigo_semestre)

#? REPORTE HORARIOS POR CICLO
@app.route('/horario_ciclo', methods=['GET', 'POST'])
@require_cargo(1, 2)
def horario_ciclo():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    semestres = controlador_semestres.listarSemestres()
    escuelas = controlador_escuelas.listarEscuelas()
    diasdisponibles = controlador_dias.listarDiasDisponibles()
    ciclo_seleccionado = ""
    denominacion_seleccionada = ""
    horarios = []
    horarios_por_denominacion = {}

    if request.method == "POST":
        semestre = request.form["id_semestre"]
        escuela = request.form["id_escuela"]
        if escuela and semestre:
            ciclos = request.form["id_ciclo"]
            if escuela and semestre and ciclos:
                denominaciones = request.form["id_denominacion"]            
                horarios = controlador_horarios.obtenerHorarioCiclo(semestre, escuela, ciclos, denominaciones)

                for ciclo in ciclos:
                    if ciclo == ciclos:
                        ciclo_seleccionado = ciclo
                        break

                for denominacion in denominaciones:
                    if denominacion == denominaciones:
                        denominacion_seleccionada = denominacion
                        break

            if not horarios:
                flash('No se encontraron horarios para la selección asignada', 'warning')
            
    return render_template(
        "horario_ciclo.html",
        semestres=semestres,
        escuelas=escuelas,
        horarios=horarios,
        ciclo_seleccionado=ciclo_seleccionado,
        denominacion_seleccionada=denominacion_seleccionada,
        diasdisponibles=diasdisponibles,
        horarios_por_denominacion=horarios_por_denominacion
    )

#! RUTA GET PARA FILTRAR CICLOS
           
@app.route('/filtrar_ciclos', methods=['GET'])
def filtrar_ciclos_route():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    semestre = request.args.get('semestre_id')
    escuela = request.args.get('escuela_id')
    ciclos = controlador_cursos.filtrarCiclosPorEscuela(semestre, escuela)
    return jsonify(ciclos)

#! RUTA GET PARA FILTRAR DENOMINACIONES

@app.route ('/filtrar_denominaciones', methods=['GET'])
def filtrar_denominaciones_route():
    if 'usuario' not in session:
        return redirect(url_for('login'))    
    semestre = request.args.get('semestre_id')
    escuela = request.args.get('escuela_id')
    ciclo = request.args.get('ciclo_id')
    denominaciones = controlador_grupos.filtrar_denominacion(semestre, escuela, ciclo)
    return jsonify(denominaciones)

#TODO: CONFIGURACION SEMESTRAL

#? ASIGNACIÓN DE AMBIENTES
@app.route("/asignacion_ambiente", methods=["GET", "POST"])
@require_cargo(1)
def asignacion_ambiente():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    semestres = controlador_semestres.listarSemestres()
    escuelas = controlador_escuelas.listarEscuelas()
    edificios = controlador_ambientes.listarEdificios_order()
    return render_template("asignacion_ambiente.html", semestres=semestres, escuelas=escuelas, edificios=edificios)

#! OBTENCION DE INFORMACION DE PISOS Y AMBIENTES
@app.route('/get_data/<int:edificio_id>')
def get_data(edificio_id):
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    data = controlador_ambientes.obtenerPisosYAmbientes(edificio_id)
    return jsonify(data)

#! GUARDAR INFORMACION DE AMBIENTE
@app.route("/save_ambiente_escuela", methods=["POST"])
def save_ambiente_escuela():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    data = request.get_json()
    return controlador_asignacion_ambiente.guardarAmbienteEscuela(data)

#! OBTENER ASIGNACIONES DE AMBIENTES
@app.route("/get_asignaciones/<int:escuela_id>")
def get_asignaciones(escuela_id):
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    asignaciones = controlador_asignacion_ambiente.obtenerAsignaciones(escuela_id)
    return jsonify(asignaciones)

#? INTERFAZ DE ACTIVACION DE DÍAS

@app.route("/activacion_dias", methods=["GET", "POST"])
@require_cargo(1)
def activacion_dias():
    if 'usuario' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        dias = request.form.getlist('diasSeleccionados')
        controlador_dias.seleccionar_dias_lectivos(dias)

    return render_template("activacion_dias.html", )

@app.route('/api/diasactivos', methods=['GET'])
def get_dias_activos():
    dias = controlador_dias.obtener_dias_activos()
    print(dias)
    return jsonify({'diasac': dias})

#TODO: MANTENIMIENTOS

#? MANTENIMIENTO DE AMBIENTES
@app.route("/mantenimiento_ambiente", methods=["GET", "POST"])
@require_cargo(1)
def mantenimiento_ambiente():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    semestres = controlador_semestres.listarSemestres()
    escuelas = controlador_escuelas.listarEscuelas()
    edificios = controlador_ambientes.listarEdificios_order()
    tipo_ambientes = controlador_tipo_ambiente.listarTipoAmbiente()
    return render_template("mantenimiento_ambiente.html", semestres=semestres, escuelas=escuelas, edificios=edificios, tipo_ambientes=tipo_ambientes)

#! OBTENCIÓN DE DATOS DEL AMBIENTE SELECCIONADO
@app.route('/listarAmbientes_id/<int:ambiente_id>', methods=['GET'])
def obtener_ambiente(ambiente_id):
    try:
        ambientes = controlador_ambientes.listarAmbientes_id(ambiente_id)
        return jsonify(ambientes)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

#! OBTENCIÓN DE PISOS EN BASE AL EDIFICIO SELECCIONADO    
@app.route('/listarPisos/<int:edificio_id>', methods=['GET'])
def listar_pisos(edificio_id):
    try:
        pisos = controlador_ambientes.listar_pisos(edificio_id)
        return jsonify(pisos)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

#! OBTENCIÓN DE EDIFICIOS EN BASE AL PISO_ID
@app.route('/obtenerEdificioDePiso/<int:piso_id>', methods=['GET'])
def obtener_edificio_de_piso(piso_id):
    try:
        edificio = controlador_ambientes.listar_edificio_pisos(piso_id)
        print(edificio)
        print(jsonify(edificio))
        if "error" in edificio:
            return jsonify(edificio), 404
        return jsonify(edificio)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

#! INSERCIÓN DE AMBIENTE
@app.route('/crearAmbiente', methods=['POST'])
def handle_crear_ambiente():
    data = request.get_json()
    resultado, status = controlador_ambientes.crear_ambiente(data)
    return jsonify(resultado), status

#! MODIFICACIÓN DEL AMBIENTE SELECCIONADO
@app.route('/modificarAmbiente', methods=['PUT'])
def handle_modificar_ambiente():
    data = request.get_json()
    resultado, status = controlador_ambientes.modificar_ambiente(data)
    return jsonify(resultado),status

#! ELIMINACION Y ACTIVACIÓN DEL AMBIENTE SELECCIONADO
@app.route('/eliminarAmbiente/<int:ambiente_id>', methods=['DELETE'])
def handle_eliminar_ambiente(ambiente_id):
    try:
        resultado, status = controlador_ambientes.eliminar_activar_ambiente(ambiente_id)
        return jsonify(resultado), status
    except Exception as e:
        print(f"Error al eliminar ambiente: {e}")
        return jsonify({"error": str(e)}), 500

#? MANTENIMIENTO DE CURSOS
@app.route("/mantenimiento_cursos", methods=["GET", "POST"])
@require_cargo(1)
def mantenimiento_cursos():
    if 'usuario' not in session:
        return redirect(url_for('login'))

    plan_estudios = controlador_semestres.obtenerPlanEstudio()
    modalidad_cursos = controlador_semestres.obtenerModalidad()
    escuelas = controlador_escuelas.listarEscuelas()

    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)

    cursos, total_courses = controlador_cursos.obtener_todos_los_cursos_normales_escuela_plan(page, per_page)
    total_pages = (total_courses + per_page - 1) // per_page

    return render_template(
        "mantenimiento_curso.html",
        escuelas=escuelas,
        plan_estudios=plan_estudios,
        modalidad_cursos=modalidad_cursos,
        cursos=cursos,
        current_page=page,
        total_pages=total_pages
    )

@app.route('/obtener_cursos_normales')
def obtener_cursos_normales():
    escuela = request.args.get('escuela')
    plan = request.args.get('plan')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)

    cursos, total_courses = controlador_cursos.obtener_todos_los_cursos_normales(escuela, plan, page, per_page)
    total_pages = (total_courses + per_page - 1) // per_page
    
    return jsonify({"cursos": cursos, "total_pages": total_pages})
#! Guardar Cursos
@app.route("/guardar_cursos", methods=["POST"])
@require_cargo(1)
def guardar_cursos():
    if 'usuario' not in session:
        return redirect(url_for('login'))

    data = request.get_json()
    nombre_curso = data.get("curso_input")
    codigo_curso = data.get("codigo")
    h_teorica = data.get("hrsTeoricas")
    h_practica = data.get("hrsPracticas")
    modalidad = data.get("modalidad")
    area = data.get("areaEstudio")
    creditos = data.get("creditos")
    estado = data.get("estado") == "on"
    ciclo = data.get("ciclo")
    plan = data.get("planEstudio")

    print(codigo_curso,nombre_curso, creditos, h_teorica, h_practica, ciclo, estado, area, plan, modalidad)

    if not all([nombre_curso, codigo_curso, h_teorica, h_practica, modalidad, area, creditos, estado, ciclo, plan]):
        return jsonify({"error": "Todos los campos son obligatorios."}), 400

    if controlador_cursos.curso_existe(codigo_curso,nombre_curso):
        return jsonify({"error": "El código de este curso ya está en uso. Por favor, elija otro."}), 400

    controlador_cursos.insertar_curso(codigo_curso,nombre_curso, creditos, h_teorica, h_practica, ciclo, estado, area, plan, modalidad)
    return jsonify({"success": "Curso guardado exitosamente"}), 200

#! Modificar Cursos
@app.route("/modificar_cursos", methods=["POST"])
@require_cargo(1)
def modificar_cursos():
    if 'usuario' not in session:
        return redirect(url_for('login'))

    data = request.get_json()
    nombre_curso = data.get("curso_input")
    codigo_curso = data.get("codigo")
    h_teorica = data.get("hrsTeoricas")
    h_practica = data.get("hrsPracticas")
    modalidad = data.get("modalidad")
    area = data.get("areaEstudio")
    creditos = data.get("creditos")
    estado = data.get("estado") == "on"
    ciclo = data.get("ciclo")
    plan = data.get("planEstudio")

    if not all([nombre_curso, codigo_curso, h_teorica, h_practica, modalidad, area, creditos, ciclo, plan]):
        return jsonify({"error": "Todos los campos son obligatorios."}), 400
    
    if not controlador_cursos.curso_existe_por_id(codigo_curso):
        return jsonify({"error": "El código de este curso no existe. Por favor, elija otro."}), 400
    
    controlador_cursos.actualizar_curso(nombre_curso, creditos, h_teorica, h_practica, ciclo, estado, area, plan, modalidad, codigo_curso)
    return jsonify({"success": "Curso modificado exitosamente"}), 200

#! Eliminar Cursos
@app.route("/eliminar_cursos", methods=["DELETE"])
@require_cargo(1)
def eliminar_cursos():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    data = request.get_json()
    curso_id = data.get("codigo")
    
    if not all([curso_id]):
        return jsonify({"error": "Todos los campos son obligatorios."}), 400
    if not controlador_cursos.curso_existe_por_id(curso_id):
        return jsonify({"error": "El curso no existe."}), 400
    elif controlador_cursos.curso_existe_grupo(curso_id)>=1:
        controlador_cursos.eliminar_curso_logico(curso_id)
    else:
        controlador_cursos.eliminar_curso(curso_id)
    return jsonify({"success": "Curso eliminado exitosamente"}), 200

#! Obtener codigos de curso
@app.route('/api/codigos_curso', methods=['GET'])
def get_cursos_id():
    print("Endpoint /api/codigos_curso alcanzado")  # Mensaje de depuración
    cursos = controlador_cursos.listar_curso_id()
    return jsonify({'cursos': cursos})

#! Obtener ciclos
@app.route("/api/ciclos", methods=['GET'])
def obtener_ciclos():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    escuela_id = request.args.get('escuela_id','')
    plan_id = request.args.get('plan_id','')
    
    ciclos = controlador_cursos.obtener_ciclos(escuela_id, plan_id)
    return jsonify({'ciclos': ciclos})
    
#! Filtrar cursos
@app.route('/filtrar_cursos_normales', methods=['GET'])
def filtrar_cursos_route_normales():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    nombre = request.args.get('nombre', '')
    escuela = request.args.get('escuela', '')
    plan = request.args.get('plan', '')
    ciclo = request.args.get('ciclo', None)  # Permitir que ciclo sea None

    if not escuela or not plan:
        return jsonify({"error": "Parámetros inválidos"}), 400

    return controlador_cursos.filtrar_cursos_normales(nombre, escuela, plan, ciclo)


#TODO: MAIN

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
