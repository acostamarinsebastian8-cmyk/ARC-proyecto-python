# Importamos el modelo de usuario para usar la base de datos y consultar los programas
import datetime
import usuarios.usuario as modelo
# Importamos la conexión para hacer las consultas directas
import usuarios.conex as conex

# Hacemos la conexión una sola vez al principio del archivo
connect = conex.connectar()
database = connect[0]
cursor = connect[1]

def crear_autoevaluacion(usuario):
    print("\n--- CREAR AUTOEVALUACIÓN ---")
    
    consulta = modelo.Usuario('', '', '', '', '', 0, 0, 0, 0)
    
    # 1. Sacamos la regional del usuario logueado (posición 9 de la tupla)
    id_centro_usuario = usuario[9]
    regional_usuario = consulta.obtener_regional_del_usuario(id_centro_usuario)
    
    # Si no encuentra la regional, le avisamos y detenemos el proceso.
    if not regional_usuario:
        print("[ERROR] No se pudo determinar tu regional.")
        return

    # 2. Traemos los programas de esa regional que ya tengan registro calificado
    programas = consulta.obtener_programas_con_registro(regional_usuario)
    
    try:
        # Si la lista viene vacía, es porque ningún programa de esa regional tiene registro.
        if not programas:
            print("\n[AVISO] No hay programas con Registro Calificado en tu regional.")
            return

        print("\nSelecciona el programa para la autoevaluación:")
        # Mostramos los programas numerados
        for i, prog in enumerate(programas, start=1):
            print(f"{i}. {prog[1]}") 
            
        seleccion = int(input("\nElige el número del programa: ")) - 1
        
        if 0 <= seleccion < len(programas):
            id_programa = programas[seleccion][0]
            nombre_programa = programas[seleccion][1]
            id_registro = programas[seleccion][2] 
            
            nombre_eval = input("Escribe un nombre para esta autoevaluación: ")
            
            # --- 1. CREAMOS LA EVALUACIÓN PRIMERO ---
            # Definimos las fechas (Hoy y 30 días después)
            fecha_inicio = datetime.date.today()
            fecha_fin = fecha_inicio + datetime.timedelta(days=30)
            
            # AQUÍ VA EL BLOQUE QUE ME PREGUNTASTE
            # Llamamos al método que crea la evaluación y nos devuelve su ID.
            id_evaluacion_nueva = consulta.crear_nueva_evaluacion(
                id_registro, nombre_eval, 
                fecha_inicio.strftime('%Y-%m-%d'), fecha_fin.strftime('%Y-%m-%d')
            )
            
            # Si la función devolvió None, es porque hubo un error en la base de datos.
            if not id_evaluacion_nueva:
                print("\nNo se pudo crear la evaluación en la base de datos.")
                return
            
            # Si todo salió bien, mostramos el mensaje de éxito
            print(f"\n¡Evaluación base creada con ID: {id_evaluacion_nueva}!")

            # --- 2. TRAEMOS TODAS LAS CONDICIONES ---
            # Buscamos las condiciones en la base de datos.
            cursor.execute("SELECT idCondicion, nombreCondicion FROM condicion")
            # Convertimos a lista para poder ir borrando las condiciones que ya asignamos.
            condiciones = list(cursor.fetchall()) 
            
            # --- 3. BUCLE PARA ASIGNAR ÍTEMS A LAS CONDICIONES ---
            # Este bucle se repetirá hasta que la lista de 'condiciones' esté vacía o el usuario ponga 0.
            while len(condiciones) > 0:
                print("\n--- CONDICIONES PENDIENTES POR ASIGNAR ---")
                
                # Mostramos solo las condiciones que aún no se han asignado
                for i, cond in enumerate(condiciones, start=1):
                    print(f"{i}. {cond[1]}")
                    
                print("0. Terminar y guardar evaluación")
                
                opcion_cond = int(input("\nElige el número de la condición para asignar ítems: "))
                
                # Si elige 0, rompemos el bucle y terminamos.
                if opcion_cond == 0:
                    print("\nTerminando asignación de ítems...")
                    break
                
                # Validamos que elija un número correcto de la lista.
                if 1 <= opcion_cond <= len(condiciones):
                    # Como la lista empieza en 0 en Python, le restamos 1
                    indice_real = opcion_cond - 1
                    id_condicion = condiciones[indice_real][0]
                    nombre_condicion = condiciones[indice_real][1]
                    
                    # Traemos los ítems de la condición elegida
                    items = consulta.obtener_items_por_condicion(id_condicion)
                    
                    # Si la condición no tiene ítems, la quitamos de la lista y avisamos.
                    if not items:
                        print(f"La condición '{nombre_condicion}' no tiene ítems. Se quitará de la lista.")
                        condiciones.pop(indice_real) 
                        continue # Salta a la siguiente vuelta del bucle
                    
                    print(f"\n--- ÍTEMS DE: {nombre_condicion} ---")
                    for i, item in enumerate(items, start=1):
                        print(f"{i}. {item[1]}")
                        
                    entrada = input("\nEscribe los números de los ítems a evaluar (separados por coma): ")
                    
                    # Procesamos lo que escribió el usuario. Ej: "1, 3" -> [0, 2] (porque restamos 1).
                    indices_seleccionados = [int(x.strip()) - 1 for x in entrada.split(',')]
                    
                    items_validos = []
                    # Revisamos que los números que escribió sí existan en la lista de ítems.
                    for idx in indices_seleccionados:
                        if 0 <= idx < len(items):
                            items_validos.append(items[idx])
                            
                    if items_validos:
                        # Guardamos cada ítem seleccionado en la base de datos
                        for item in items_validos:
                            id_item = item[0]
                            # Los campos de calificación, porcentaje y evaluadores quedan en NULL.
                            # ¡Estos valores se calcularán después cuando se hagan las asignaciones!
                            sql_item = """
                                INSERT INTO evaluacion_item 
                                (idEvaluacion_FK, idItem_FK, calificacion_promedio, porcentaje, cantidad_evaluadores)
                                VALUES (%s, %s, NULL, NULL, NULL)
                            """
                            cursor.execute(sql_item, (id_evaluacion_nueva, id_item))
                        
                        # Guardamos todos los cambios de golpe en la base de datos.
                        database.commit()
                        print(f"\n¡Se guardaron {len(items_validos)} ítems para la condición '{nombre_condicion}'!")
                        
                        # QUITAMOS LA CONDICIÓN DE LA LISTA PARA QUE DESAPAREZCA
                        condiciones.pop(indice_real)
                    else:
                        print("No seleccionaste ítems válidos. Intenta de nuevo.")
                else:
                    print("Número de condición inválido.")
            
            print("\n¡Proceso de creación de autoevaluación terminado!")
            
        else:
            print("Selección inválida.")
            
    except ValueError:
        print("Por favor, ingresa un número válido.")

def consultar_autoevaluacion(usuario):
    print("\n--- CONSULTAR AUTOEVALUACIONES ---")
    
    consulta = modelo.Usuario('', '', '', '', '', 0, 0, 0, 0)
    
    # 1. Sacamos la regional del usuario logueado
    id_centro_usuario = usuario[9]
    regional_usuario = consulta.obtener_regional_del_usuario(id_centro_usuario)
    
    if not regional_usuario:
        print("[ERROR] No se pudo determinar tu regional.")
        return

    # 2. Traemos solo las evaluaciones de esa regional
    evaluaciones = consulta.obtener_evaluaciones_por_regional(regional_usuario)
    
    try:
        if not evaluaciones:
            print(f"\nNo hay autoevaluaciones creadas en la regional {regional_usuario}.")
            return

        print(f"\n--- AUTOEVALUACIONES EN LA REGIONAL: {regional_usuario} ---")
        for i, ev in enumerate(evaluaciones, start=1):
            # Si el nombre o el estado vienen vacíos (None) de la BD, mostramos un texto por defecto.
            # Esto pasa con las evaluaciones viejas que se crearon antes del arreglo.
            nombre = ev[1] if ev[1] else "Sin nombre asignado"
            estado = ev[4] if ev[4] else "Sin estado"
            
            # Mostramos el nombre, el programa y el estado
            print(f"{i}. {nombre} | Programa: {ev[5]} | Estado: {estado}")
            
        seleccion = int(input("\nElige el número de la evaluación para ver sus ítems (0 para salir): ")) - 1
        
        if seleccion == -1:
            return
            
        if 0 <= seleccion < len(evaluaciones):
            id_evaluacion = evaluaciones[seleccion][0]
            nombre_eval = evaluaciones[seleccion][1]
            
            # 3. Traemos los ítems de esa evaluación
            items = consulta.obtener_items_de_evaluacion(id_evaluacion)
            
            print(f"\n=========================================")
            print(f" ÍTEMS DE LA EVALUACIÓN: {nombre_eval}")
            print("=========================================")
            
            if not items:
                print("Esta evaluación no tiene ítems asignados.")
            else:
                for item in items:
                    # item[0] = nombre_item, item[1] = calificacion_promedio, item[2] = cantidad_evaluadores
                    # Como la calificación está en NULL, mostramos un mensaje por defecto
                    calificacion = "Sin evaluar" if item[1] is None else item[1]
                    evaluadores = "0" if item[2] is None else item[2]
                    
                    print(f"- {item[0]}")
                    print(f"  Promedio: {calificacion} | Evaluadores asignados: {evaluadores}")
                    
        else:
            print("Selección inválida.")
            
    except ValueError:
        print("Por favor, ingresa un número válido.")