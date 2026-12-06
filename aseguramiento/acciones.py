# Importamos el modelo de usuario para usar la base de datos y consultar los programas
import datetime
import usuarios.usuario as modelo
# Importamos la conexión para hacer las consultas directas
import usuarios.conex as conex

# Hacemos la conexión una sola vez al principio del archivo
connect = conex.connectar()
database = connect[0]
cursor = connect[1]

def agregar_registro_calificado(usuario):
    print("\n--- AGREGAR REGISTRO CALIFICADO (REGIONAL) ---")
    
    consulta = modelo.Usuario('', '', '', '', '', 0, 0, 0, 0)
    
    # 1. Sacamos el ID del centro del usuario. Según tu BD, está en la posición 9.
    id_centro_usuario = usuario[9] 
    
    # 2. Usamos ese centro para averiguar a qué regional pertenece.
    regional_usuario = consulta.obtener_regional_del_usuario(id_centro_usuario)
    
    if not regional_usuario:
        print("[ERROR] No se pudo determinar tu regional. Verifica que tu centro esté asignado a un municipio.")
        return
        
    print(f"[INFO] Mostrando programas de tu regional: {regional_usuario}")

    # 3. Buscamos los programas pasándole la regional para que filtre.
    programas = consulta.obtener_programas(regional_usuario)
    
    try:
        if not programas:
            print(f"No hay programas registrados en la regional {regional_usuario}.")
            return

        print("\nSelecciona el programa al que le vas a dar el Registro Calificado:")
        for i, prog in enumerate(programas, start=1):
            print(f"{i}. {prog[1]}") 
            
        seleccion = int(input("\nElige el número del programa: ")) - 1
        
        if 0 <= seleccion < len(programas):
            id_programa = programas[seleccion][0]
            nombre_programa = programas[seleccion][1]
            
            # --- NUEVO: PEDIMOS EL CÓDIGO DEL REGISTRO CALIFICADO ---
            # Le pedimos al usuario que digite el código del registro (ej: 12345).
            codigo_rc = int(input("Ingresa el código del Registro Calificado: "))
            
            # --- LÓGICA DE FECHAS AUTOMÁTICAS ---
            # 1. Sacamos la fecha de hoy
            fecha_hoy = datetime.date.today()
            
            # 2. Como la regla dice que SIEMPRE son 7 años, lo dejamos fijo aquí
            anios_vigencia = 7
            
            # 3. Calculamos la fecha de fin sumando los 7 años
            fecha_fin = fecha_hoy.replace(year=fecha_hoy.year + anios_vigencia)
            
            # 4. NUEVO: Calculamos la fecha de renovación (fecha_fin menos 367 días)
            # Usamos datetime.timedelta para restar los días fácilmente.
            fecha_renovacion = fecha_fin - datetime.timedelta(days=367)
            
            # Estado por defecto
            estado = "Vigente"
            
            # Convertimos todas las fechas a texto para que la base de datos las entienda
            fecha_inicio_str = fecha_hoy.strftime('%Y-%m-%d')
            fecha_fin_str = fecha_fin.strftime('%Y-%m-%d')
            fecha_renovacion_str = fecha_renovacion.strftime('%Y-%m-%d')
            
            print(f"\nFecha de inicio (Hoy): {fecha_inicio_str}")
            print(f"Fecha de fin (A 7 años): {fecha_fin_str}")
            print(f"Fecha de renovación (Fin - 367 días): {fecha_renovacion_str}")
            
            # --- GUARDAR EN LA BASE DE DATOS ---
            # Preparamos la consulta SQL para insertar el nuevo registro.
            # Agregamos 'codigoRC' y 'fechaRenovacion' a la consulta.
            sql = """
                INSERT INTO registrocalificado 
                (codigoRC, fechaInicio, fechaFin, fechaRenovacion, añosVigencia, estado, idPrograma, idCentro_FK)
                VALUES (%s, %s, %s, %s, %s, %s, %s, 1)
            """
            datos = (codigo_rc, fecha_inicio_str, fecha_fin_str, fecha_renovacion_str, anios_vigencia, estado, id_programa)
            
            # Usamos un bloque try/except especial para atrapar si el programa ya tiene un registro.
            try:
                cursor.execute(sql, datos)
                database.commit()
                print(f"\n¡Registro Calificado agregado exitosamente para {nombre_programa}!")
                
            except Exception as e:
                if "Duplicate entry" in str(e):
                    print(f"\n[AVISO] El programa '{nombre_programa}' ya tiene un registro calificado.")
                else:
                    print(f"\nError al guardar: {e}")
                    
        else:
            print("Selección inválida.")
            
    except ValueError:
        print("Por favor, ingresa un número válido para el código RC o la selección.")

def consultar_registro_calificado(usuario):
    print("\n--- CONSULTAR REGISTRO CALIFICADO (REGIONAL) ---")
    
    consulta = modelo.Usuario('', '', '', '', '', 0, 0, 0, 0)
    
    # 1. Sacamos el centro de la posición 9 (según tu BD).
    id_centro_usuario = usuario[9] 
    
    # 2. Averiguamos la regional.
    regional_usuario = consulta.obtener_regional_del_usuario(id_centro_usuario)
    
    if not regional_usuario:
        print("[ERROR] No se pudo determinar tu regional.")
        return
        
    print(f"[INFO] Filtrando programas de la regional: {regional_usuario}")

    # 3. Traemos SOLO los programas de su regional.
    programas = consulta.obtener_programas(regional_usuario)
    
    try:
        if not programas:
            print(f"No hay programas registrados en la regional {regional_usuario}.")
            return

        print("\nSelecciona el programa que quieres consultar:")
        for i, prog in enumerate(programas, start=1):
            print(f"{i}. {prog[1]}") 
            
        seleccion = int(input("\nElige el número del programa: ")) - 1
        
        if 0 <= seleccion < len(programas):
            id_programa = programas[seleccion][0]
            
            # Buscamos los datos del registro en la base de datos
            registro = consulta.consultar_registro_calificado(id_programa)
            
            if registro:
                # El orden de los datos ahora es:
                # registro[0] = codigoRC, registro[1] = fechaInicio, registro[2] = fechaFin
                # registro[3] = fechaRenovacion, registro[4] = añosVigencia, registro[5] = estado, registro[6] = nombrePrograma
                
                print("\n=========================================")
                print(f" REGISTRO CALIFICADO: {registro[6]}")
                print("=========================================")
                print(f" Código RC:           {registro[0]}")
                print(f" Fecha de Inicio:     {registro[1]}")
                print(f" Fecha de Fin:        {registro[2]}")
                print(f" Fecha de Renovación: {registro[3]}")
                print(f" Años de Vigencia:    {registro[4]} años")
                print(f" Estado:              {registro[5]}")
                print("=========================================")
            else:
                print(f"\n[AVISO] El programa seleccionado aún no tiene un registro calificado.")
                
        else:
            print("Selección inválida.")
            
    except Exception as e:
        print(f"Error al consultar el registro: {e}")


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

def subir_evidencia(usuario):
    print("\n--- SUBIR EVIDENCIAS ---")
    
    consulta = modelo.Usuario('', '', '', '', '', 0, 0, 0, 0)
    
    # 1. Sacamos la regional del usuario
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

        # 3. Mostramos las evaluaciones para elegir
        print("\nSelecciona la evaluación a la que le vas a subir evidencias:")
        for i, ev in enumerate(evaluaciones, start=1):
            nombre = ev[1] if ev[1] else "Sin nombre asignado"
            print(f"{i}. {nombre} | Programa: {ev[5]}")
            
        seleccion_eval = int(input("\nElige el número de la evaluación: ")) - 1
        
        if 0 <= seleccion_eval < len(evaluaciones):
            id_evaluacion = evaluaciones[seleccion_eval][0]
            
            # 4. Traemos los ítems de esa evaluación
            items = consulta.obtener_items_de_evaluacion(id_evaluacion)
            
            if not items:
                print("Esta evaluación no tiene ítems asignados.")
                return
                
            print("\nSelecciona el ítem al que le vas a subir la evidencia:")
            for i, item in enumerate(items, start=1):
                print(f"{i}. {item[0]}") 
                
            seleccion_item = int(input("\nElige el número del ítem: ")) - 1
            
            if 0 <= seleccion_item < len(items):
                nombre_item = items[seleccion_item][0]
                
                # --- VALIDACIÓN DE LÍMITE DE 4 DOCUMENTOS ---
                # Usamos el número del ítem elegido como ID simulado para la prueba.
                id_evaluacion_item = seleccion_item + 1
                
                # Contamos cuántas evidencias tiene ya ese ítem
                cantidad_evidencias = consulta.contar_evidencias_por_item(id_evaluacion_item)
                
                # Si ya tiene 4 o más, bloqueamos la subida.
                if cantidad_evidencias >= 4:
                    print(f"\n[AVISO] El ítem '{nombre_item}' ya tiene 4 documentos subidos.")
                    print("No se pueden subir más evidencias para este ítem.")
                    return
                
                print(f"\n[INFO] Este ítem tiene {cantidad_evidencias} de 4 documentos permitidos.")
                print(f"\n--- Subiendo evidencia para: {nombre_item} ---")
                
                # --- SIMULACIÓN DE CARGA DE ARCHIVO ---
                archivo = input("Nombre del documento (ej: acta_reunion.pdf): ")
                descripcion = input("Descripción breve del documento: ")
                
                # Usamos el número del ítem elegido como ID simulado
                id_item = seleccion_item + 1
                
                # 5. Guardamos en la base de datos
                exito = consulta.guardar_evidencia(
                    id_evaluacion_item, id_item, archivo, descripcion, usuario[0]
                )
                
                if exito:
                    print(f"\n¡Documento '{archivo}' guardado exitosamente como evidencia!")
                else:
                    print("\nHubo un problema al guardar la evidencia.")
            else:
                print("Selección de ítem inválida.")
        else:
            print("Selección de evaluación inválida.")
            
    except ValueError:
        print("Por favor, ingresa un número válido.")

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