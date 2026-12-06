import usuarios.conex as conex
import datetime

connect = conex.connectar()
database = connect[0]
cursor = connect[1]

def calificar_item(usuario):
    print("\n--- CALIFICAR UN ÍTEM ---")
    
    id_usuario = usuario[0]
    
    try:
        # 1. Primero le mostramos al evaluador sus tareas pendientes
        sql_tareas = """
            SELECT a.idAsignacion, e.idEvaluacion, e.nombreEvaluacion, p.nombrePrograma
            FROM asignacion a
            JOIN evaluacion e ON a.idEvaluacion_FK = e.idEvaluacion
            JOIN registrocalificado r ON e.idRegistroC_FK = r.idRegistro
            JOIN programaformacion p ON r.idPrograma = p.idPrograma
            WHERE a.idUsuario_asignado = %s AND a.estado_asignacion = 'Pendiente'
        """
        cursor.execute(sql_tareas, (id_usuario,))
        tareas = cursor.fetchall()
        
        if not tareas:
            print("No tienes tareas pendientes por calificar.")
            return
            
        print("\nSelecciona la evaluación que vas a calificar:")
        for i, t in enumerate(tareas, start=1):
            # t[1] = idEvaluacion, t[2] = nombreEvaluacion
            print(f"{i}. {t[2]} (Programa: {t[3]})")
            
        seleccion = int(input("\nElige el número de la evaluación: ")) - 1
        
        if 0 <= seleccion < len(tareas):
            id_evaluacion = tareas[seleccion][1]
            nombre_eval = tareas[seleccion][2]
            
            # 2. Buscamos los ítems de esa evaluación
            sql_items = """
                SELECT ei.idEvaluacionItem, i.nombre_item
                FROM evaluacion_item ei
                JOIN items i ON ei.idItem_FK = i.idItem
                WHERE ei.idEvaluacion_FK = %s
            """
            cursor.execute(sql_items, (id_evaluacion,))
            items = cursor.fetchall()
            
            if not items:
                print("Esta evaluación no tiene ítems registrados.")
                return
                
            print(f"\n--- ÍTEMS DE LA EVALUACIÓN: {nombre_eval} ---")
            for i, item in enumerate(items, start=1):
                print(f"{i}. {item[1]}")
                
            seleccion_item = int(input("\nElige el número del ítem a calificar: ")) - 1
            
            if 0 <= seleccion_item < len(items):
                id_evaluacion_item = items[seleccion_item][0]
                nombre_item = items[seleccion_item][1]
                
                print(f"\nCalificando: {nombre_item}")
                
                # 3. Pedimos la nota y la observación
                try:
                    nota = float(input("Ingresa la calificación (de 1.0 a 5.0): "))
                    if nota < 1.0 or nota > 5.0:
                        print("La nota debe estar entre 1.0 y 5.0")
                        return
                        
                    observacion = input("Ingresa una observación (opcional): ")
                    
                    # 4. Guardamos en la tabla 'calificacion_detalle'
                    sql_insert = """
                        INSERT INTO calificacion_detalle 
                        (idEvaluacionItem_FK, idEvaluador_FK, calificacion, observacion)
                        VALUES (%s, %s, %s, %s)
                    """
                    cursor.execute(sql_insert, (id_evaluacion_item, id_usuario, nota, observacion))
                    database.commit()
                    
                    print(f"\n¡Calificación guardada exitosamente para el ítem '{nombre_item}'!")
                    
                except ValueError:
                    print("Por favor, ingresa un número válido para la nota.")
            else:
                print("Selección de ítem inválida.")
        else:
            print("Selección inválida.")
            
    except Exception as e:
        print(f"Error al calificar: {e}")