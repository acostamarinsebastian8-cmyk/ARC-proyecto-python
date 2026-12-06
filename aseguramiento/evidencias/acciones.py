# Importamos el modelo de usuario para usar la base de datos y consultar los programas
import datetime
import usuarios.usuario as modelo
# Importamos la conexión para hacer las consultas directas
import usuarios.conex as conex

# Hacemos la conexión una sola vez al principio del archivo
connect = conex.connectar()
database = connect[0]
cursor = connect[1]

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