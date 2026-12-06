import usuarios.conex as conex

# Hacemos la conexión a la base de datos
connect = conex.connectar()
database = connect[0]
cursor = connect[1]

def ver_mis_tareas(usuario):
    print("\n--- MIS EVALUACIONES ASIGNADAS ---")
    
    # El ID del usuario logueado está en la posición 0 de la tupla.
    id_usuario = usuario[0]
    
    # Buscamos en la tabla 'asignacion' todas las tareas que le pertenecen a este usuario.
    # Hacemos JOIN con 'evaluacion' para traer el nombre y con 'registrocalificado' para el programa.
    sql = """
        SELECT a.idAsignacion, e.nombreEvaluacion, p.nombrePrograma, a.fecha_finalizacion, a.estado_asignacion
        FROM asignacion a
        JOIN evaluacion e ON a.idEvaluacion_FK = e.idEvaluacion
        JOIN registrocalificado r ON e.idRegistroC_FK = r.idRegistro
        JOIN programaformacion p ON r.idPrograma = p.idPrograma
        WHERE a.idUsuario_asignado = %s
    """
    
    try:
        # Ejecutamos la consulta pasando el ID del usuario evaluador
        cursor.execute(sql, (id_usuario,))
        tareas = cursor.fetchall()
        
        # Si la lista está vacía, es porque no tiene tareas pendientes
        if not tareas:
            print("No tienes evaluaciones asignadas por el momento.")
            return
            
        # Recorremos las tareas para mostrarlas
        for t in tareas:
            # t[0] = idAsignacion, t[1] = nombreEvaluacion, t[2] = nombrePrograma
            # t[3] = fecha_finalizacion, t[4] = estado_asignacion
            print(f"\nTarea #{t[0]}")
            print(f"Evaluación: {t[1]}")
            print(f"Programa: {t[2]}")
            print(f"Fecha límite: {t[3]}")
            print(f"Estado: {t[4]}")
            print("-" * 40)
            
    except Exception as e:
        print(f"Error al consultar tus tareas: {e}")