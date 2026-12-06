# Importamos el modelo de usuario para usar la base de datos y consultar los programas
import datetime
import usuarios.usuario as modelo
# Importamos la conexión para hacer las consultas directas
import usuarios.conex as conex

# Hacemos la conexión una sola vez al principio del archivo
connect = conex.connectar()
database = connect[0]
cursor = connect[1]

def asignar_evaluadores(usuario):
    print("\n--- ASIGNAR EVALUADORES A UN ÍTEM ---")
    
    consulta = modelo.Usuario('', '', '', '', '', 0, 0, 0, 0)
    
    # 1. Sacamos la regional del usuario logueado
    id_centro_usuario = usuario[9]
    regional_usuario = consulta.obtener_regional_del_usuario(id_centro_usuario)
    
    if not regional_usuario:
        print("[ERROR] No se pudo determinar tu regional.")
        return

    # 2. Traemos las evaluaciones de esa regional
    evaluaciones = consulta.obtener_evaluaciones_por_regional(regional_usuario)
    
    try:
        if not evaluaciones:
            print(f"\nNo hay autoevaluaciones creadas en la regional {regional_usuario}.")
            return

        print("\nSelecciona la evaluación a la que le vas a asignar evaluadores:")
        for i, ev in enumerate(evaluaciones, start=1):
            nombre = ev[1] if ev[1] else "Sin nombre asignado"
            print(f"{i}. {nombre} | Programa: {ev[5]}")
            
        seleccion_eval = int(input("\nElige el número de la evaluación: ")) - 1
        
        if 0 <= seleccion_eval < len(evaluaciones):
            id_evaluacion = evaluaciones[seleccion_eval][0]
            
            # 3. Traemos los ítems de esa evaluación
            items = consulta.obtener_items_de_evaluacion(id_evaluacion)
            
            if not items:
                print("Esta evaluación no tiene ítems asignados.")
                return
                
            print("\nSelecciona el ítem al que le vas a asignar evaluadores:")
            for i, item in enumerate(items, start=1):
                print(f"{i}. {item[0]}") 
                
            seleccion_item = int(input("\nElige el número del ítem: ")) - 1
            
            if 0 <= seleccion_item < len(items):
                nombre_item = items[seleccion_item][0]
                
                # --- SELECCIÓN DE EVALUADORES ---
                # 4. Traemos los usuarios evaluadores de la regional
                evaluadores = consulta.obtener_evaluadores_por_regional(regional_usuario)
                
                if not evaluadores:
                    print(f"No hay usuarios con rol de Evaluador en la regional {regional_usuario}.")
                    return
                    
                print(f"\n--- EVALUADORES DISPONIBLES PARA: {nombre_item} ---")
                for i, eval in enumerate(evaluadores, start=1):
                    # Ahora que usamos decrypt_data en la consulta, los nombres deberían llegar limpios.
                    nombre = eval[1]
                    apellido = eval[2]
                    cargo = eval[3]
                    
                    # Imprimimos la opción con su nombre y cargo
                    print(f"{i}. {nombre} {apellido} ({cargo})")
                    
                # Pedimos hasta 4 usuarios separados por coma
                entrada = input("\nEscribe los números de los evaluadores a asignar (separados por coma, máximo 4): ")
                
                # Procesamos la entrada del usuario
                indices_seleccionados = [int(x.strip()) - 1 for x in entrada.split(',')]
                
                # Validamos que no sean más de 4
                if len(indices_seleccionados) > 4:
                    print("\n[ERROR] No puedes asignar más de 4 evaluadores por ítem.")
                    return
                    
                evaluadores_validos = []
                for idx in indices_seleccionados:
                    if 0 <= idx < len(evaluadores):
                        evaluadores_validos.append(evaluadores[idx])
                        
                if not evaluadores_validos:
                    print("No seleccionaste ningún evaluador válido.")
                    return
                    
                print(f"\nAsignando {len(evaluadores_validos)} evaluadores al ítem...")
                
                # 5. Guardamos cada asignación en la base de datos
                exitos = 0
                for eval in evaluadores_validos:
                    id_evaluador = eval[0]
                    
                    # Primero: Guardamos en la tabla 'asignacion' y obtenemos el ID.
                    id_asignacion_nueva = consulta.guardar_asignacion(id_evaluacion, usuario[0], id_evaluador)
                    
                    # Si se guardó bien, guardamos también en la tabla 'asignacion_evaluador'.
                    if id_asignacion_nueva:
                        exito_ev = consulta.guardar_asignacion_evaluador(
                            id_asignacion_nueva, id_evaluador, id_evaluacion
                        )
                        if exito_ev:
                            exitos += 1
                            
                print(f"\n¡Se asignaron exitosamente {exitos} evaluadores al ítem '{nombre_item}'!")
                
                # 6. Actualizamos la cantidad de evaluadores en la tabla 'evaluacion_item'
                # Le pasamos la variable 'exitos' que sabe exactamente cuántos evaluadores 
                # se acaban de asignar en este momento (por ejemplo, 4).
                id_evaluacion_item_simulado = seleccion_item + 1
                nueva_cantidad = consulta.actualizar_cantidad_evaluadores(id_evaluacion_item_simulado, exitos)
                
                print(f"[INFO] Se actualizó la cantidad de evaluadores en el ítem a: {nueva_cantidad}")
                
            else:
                print("Selección de ítem inválida.")
        else:
            print("Selección de evaluación inválida.")
            
    except ValueError:
        print("Por favor, ingresa un número válido.")

def consultar_asignaciones(usuario):
    print("\n--- CONSULTAR ASIGNACIONES DE EVALUADORES ---")
    
    consulta = modelo.Usuario('', '', '', '', '', 0, 0, 0, 0)
    
    # 1. Sacamos la regional del usuario logueado (posición 9 de la tupla)
    id_centro_usuario = usuario[9]
    regional_usuario = consulta.obtener_regional_del_usuario(id_centro_usuario)
    
    if not regional_usuario:
        print("[ERROR] No se pudo determinar tu regional.")
        return

    # 2. Traemos las asignaciones de esa regional desde la base de datos
    asignaciones = consulta.consultar_asignaciones_por_regional(regional_usuario)
    
    try:
        # Si no hay registros, avisamos y salimos
        if not asignaciones:
            print(f"\nNo hay asignaciones de evaluadores en la regional {regional_usuario}.")
            return

        print(f"\n--- ASIGNACIONES EN LA REGIONAL: {regional_usuario} ---")
        # Recorremos la lista de asignaciones para imprimirlas una por una
        for i, asig in enumerate(asignaciones, start=1):
            # El orden de los datos según el SELECT que hicimos es:
            # asig[0] = idAsignacion
            # asig[1] = evaluador (nombre limpio)
            # asig[2] = nombreEvaluacion
            # asig[3] = nombrePrograma
            # asig[4] = fecha_finalizacion
            # asig[5] = estado_asignacion
            
            print(f"\n{i}. Evaluador: {asig[1]}")
            print(f"   Programa: {asig[3]}") # NUEVO: Mostramos el nombre del programa
            print(f"   Evaluación: {asig[2]}")
            print(f"   Fecha límite: {asig[4]}")
            print(f"   Estado: {asig[5]}")
            print("-" * 50)
            
    except Exception as e:
        # Si algo falla en la base de datos, mostramos el error
        print(f"Error al consultar las asignaciones: {e}")