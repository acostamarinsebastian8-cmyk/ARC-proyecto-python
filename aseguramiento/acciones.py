# Importamos el modelo de usuario para usar la base de datos y consultar los programas
import datetime
import usuarios.usuario as modelo
# Importamos la conexión para hacer las consultas directas
import usuarios.conex as conex

# Hacemos la conexión una sola vez al principio del archivo
connect = conex.connectar()
database = connect[0]
cursor = connect[1]

# Este archivo sirve como puente para agrupar las funciones de aseguramiento.
# Importamos todo desde las subcarpetas para que sea más fácil de llamar.

from aseguramiento.registro_calificado.acciones import (
    agregar_registro_calificado, 
    consultar_registro_calificado
)
from aseguramiento.autoevaluacion.acciones import (
    crear_autoevaluacion, 
    consultar_autoevaluacion
)
from aseguramiento.evidencias.acciones import (
    subir_evidencia
)
from aseguramiento.asignaciones.acciones import (
    asignar_evaluadores, 
    consultar_asignaciones
)