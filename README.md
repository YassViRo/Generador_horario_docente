# Proyecto de Gestión de Horarios

Este proyecto se centra en la gestión de horarios para docentes de la Universidad Santo Toribio de Mogrovejo. A continuación se detallan las funcionalidades realizadas y los pasos para configurar el entorno virtual, instalar las dependencias necesarias y configurar la base de datos.

## Funcionalidad


- **Funcionalidades Principales**
  - (*Horarios asignados por docente*)
  - (*Horarios asignados por curso*)
  - (*Horarios asignados por ambiente*)
  - (*Disponibilidad por docente*)
  - (*Horas asignadas por docente*)
  - (*Descarga de horarios según docentes*)

- **Reportes**
  - (*Cargar disponibilidad docente Excel*)
  - (*Activación de Cursos por semestre*)
  - (*Asignación de carga lectiva a docente*)
  - (*Generación de Horario*) 
  - (*Gestión de Horarios*)

- **Configuraciones**
  - (*Asignación de ambientes por escuela*)
  - (*Activación de días hábiles*)


## Configuración del Entorno Virtual

### Crean su ambiente virtual
        py -3 -m venv .venv

### Activan su ambiente virtual
        .venv\Scripts\activate

### Instalan Flask
        pip install Flask

### Instalan PostgreSQL
        pip install psycopg2
        
### Instalan librerías para el excel
        pip install pandas
        pip install openpyxl

## Configuración de la base de datos en el archivo bd.py

<div style="gap: 20px;">
    <div style="flex: 1; border: 1px solid black; padding: 10px;">
        <h4>Localmente</h4>
        <pre>
host = 'localhost'
port = 5432  # Reemplaza con tu puerto si es diferente
user = 'postgres' 
password = '########'  # Reemplaza con tu contraseña de PostgreSQL
dbname = '##########'  # Reemplaza con el nombre de tu base de datos local
        </pre>
    </div>
</div>
