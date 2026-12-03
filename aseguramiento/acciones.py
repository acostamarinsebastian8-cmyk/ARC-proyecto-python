# Importamos el modelo de usuario para usar la base de datos y consultar los programas
import usuarios.usuario as modelo
# Importamos la conexión para hacer las consultas directas
import usuarios.conex as conex

# Hacemos la conexión una sola vez al principio del archivo
connect = conex.connectar()
database = connect[0]
cursor = connect[1]

def crear_autoevaluacion(usuario):
    print("\n--- CREAR NUEVA AUTOEVALUACIÓN (REGISTRO CALIFICADO) ---")
    
    # Creamos un usuario temporal para usar la función de consultar programas
    consulta = modelo.Usuario('', '', '', '', '', 0, 0, 0, 0)
    programas = consulta.obtener_programas()
    
    try:
        if not programas:
            print("No hay programas registrados en el sistema.")
            return

        # Mostramos los programas enumerados
        print("\nProgramas disponibles:")
        for i, prog in enumerate(programas, start=1):
            print(f"{i}. {prog[1]}") 
            
        seleccion = int(input("\nElige el número del programa a evaluar: ")) - 1
        
        if 0 <= seleccion < len(programas):
            nombre_programa = programas[seleccion][1]
            
            print(f"\nHas seleccionado el programa: {nombre_programa}")
            print("Cargando condiciones del registro calificado...")
            
            # Traemos las condiciones de la base de datos
            sql_condiciones = "SELECT idCondicion, nombreCondicion FROM condicion"
            cursor.execute(sql_condiciones)
            condiciones = cursor.fetchall()
            
            # Llamamos a la función para asignar evidencias
            asignar_evidencias(condiciones, usuario)
            
        else:
            print("Selección inválida.")
            
    except ValueError:
        print("Por favor, ingresa un número válido.")
    except Exception as e:
        print(f"Error al crear autoevaluación: {e}")

def asignar_evidencias(condiciones, usuario):
    print("\n--- CONDICIONES DEL REGISTRO CALIFICADO ---")
    
    for i, cond in enumerate(condiciones, start=1):
        print(f"{i}. {cond[1]}")
        
    print("0. Volver al menú anterior")
    
    try:
        opcion = int(input("\nElige una condición para asignar evidencia (o 0 para salir): "))
        
        if opcion == 0:
            return 
            
        if 1 <= opcion <= len(condiciones):
            nombre_condicion = condiciones[opcion-1][1]
            
            print(f"\n--- Asignando evidencia para: {nombre_condicion} ---")
            
            archivo = input("Nombre del documento a cargar (ej: acta_reunion.pdf): ")
            descripcion = input("Descripción breve del documento: ")

            # Generamos IDs aleatorios para la evidencia y el item
            import random
            id_evaluacion_item = random.randint(2, 100) 
            id_item = random.randint(2, 40)             
            id_area = 1
            id_usuario = usuario[0] 
            
            sql = """
                INSERT INTO evidencia 
                (idEvaluacionItem_FK, idItem_FK, idArea_FK, idTipoEvidencia_FK, 
                nombre_archivo, ruta_archivo, descripcion, fecha_carga, idUsuario_Area_FK)
                VALUES (%s, %s, %s, 1, %s, '/docs/', %s, CURDATE(), %s)
            """
            datos = (id_evaluacion_item, id_item, id_area, archivo, descripcion, id_usuario)
            
            try:
                cursor.execute(sql, datos)
                database.commit()
                print(f"\n¡Éxito! El documento '{archivo}' ha sido guardado.")
            except Exception as e:
                print(f"\nError al guardar en la base de datos: {e}")
            
            # Volvemos a llamar a la función para seguir subiendo documentos
            asignar_evidencias(condiciones, usuario)
            
        else:
            print("Opción inválida.")
            asignar_evidencias(condiciones, usuario)
            
    except ValueError:
        print("Por favor, ingresa un número válido.")
        asignar_evidencias(condiciones, usuario)