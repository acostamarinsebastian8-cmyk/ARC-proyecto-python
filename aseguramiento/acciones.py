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
    print("\n--- AGREGAR REGISTRO CALIFICADO ---")
    
    consulta = modelo.Usuario('', '', '', '', '', 0, 0, 0, 0)
    programas = consulta.obtener_programas()
    
    try:
        if not programas:
            print("No hay programas registrados.")
            return

        print("\nSelecciona el programa al que le vas a dar el Registro Calificado:")
        for i, prog in enumerate(programas, start=1):
            print(f"{i}. {prog[1]}") 
            
        seleccion = int(input("\nElige el número del programa: ")) - 1
        
        if 0 <= seleccion < len(programas):
            id_programa = programas[seleccion][0]
            nombre_programa = programas[seleccion][1]
            
            # --- LÓGICA DE FECHAS AUTOMÁTICAS ---
            # 1. Sacamos la fecha de hoy
            fecha_hoy = datetime.date.today()
            
            # 2. Como la regla dice que SIEMPRE son 7 años, lo dejamos fijo aquí
            anios_vigencia = 7
            
            # 3. Calculamos la fecha de vencimiento sumando los 7 años
            fecha_vencimiento = fecha_hoy.replace(year=fecha_hoy.year + anios_vigencia)
            
            # Estado por defecto
            estado = "Vigente"
            
            # Convertimos las fechas a texto (ej: "2026-12-03") para que la base de datos las entienda.
            fecha_expedicion_str = fecha_hoy.strftime('%Y-%m-%d')
            fecha_vencimiento_str = fecha_vencimiento.strftime('%Y-%m-%d')
            
            print(f"\nFecha de expedición (Hoy): {fecha_expedicion_str}")
            print(f"Fecha de vencimiento (A 7 años): {fecha_vencimiento_str}")
            
            # --- GUARDAR EN LA BASE DE DATOS ---
            # Preparamos la consulta SQL para insertar el nuevo registro.
            sql = """
            INSERT INTO registrocalificado 
            (fechaExpedicion, fechaVencimiento, añosVigencia, estado, idPrograma, idCentro_FK)
            VALUES (%s, %s, %s, %s, %s, 1)
            """
            datos = (fecha_expedicion_str, fecha_vencimiento_str, anios_vigencia, estado, id_programa)
            
            # Usamos un bloque try/except especial para atrapar si el programa ya tiene un registro.
            try:
                # Intentamos ejecutar el guardado en la base de datos.
                cursor.execute(sql, datos)
                database.commit()
                print(f"\n¡Registro Calificado agregado exitosamente para {nombre_programa}!")
                
            except Exception as e:
                # Si la base de datos nos devuelve un error, revisamos qué tipo de error es.
                # Si el error dice "Duplicate entry" (entrada duplicada), es porque ese programa ya tiene registro.
                if "Duplicate entry" in str(e):
                    print(f"\n[AVISO] El programa '{nombre_programa}' ya tiene un registro calificado en el sistema.")
                    print("No se puede agregar otro.")
                else:
                    # Si es un error diferente (como que se cayó la conexión), lo mostramos tal cual.
                    print(f"\nError al guardar: {e}")
                    
        else:
            print("Selección inválida.")
            
    except ValueError:
        print("Por favor, ingresa un número válido.")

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