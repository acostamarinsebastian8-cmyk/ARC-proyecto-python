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
        agregar_registro_calificado(usuario)  # Volvemos a llamar la función para que el usuario intente de nuevo

    def consultar_registro_calificado(usuario):
        print("\n--- CONSULTAR REGISTRO CALIFICADO ---")
        
        # 1. Primero mostramos la lista de programas para que el usuario elija cuál quiere ver.
        consulta = modelo.Usuario('', '', '', '', '', 0, 0, 0, 0)
        programas = consulta.obtener_programas()
        
        try:
            if not programas:
                print("No hay programas registrados.")
                return

            print("\nSelecciona el programa que quieres consultar:")
            for i, prog in enumerate(programas, start=1):
                print(f"{i}. {prog[1]}") 
                
            seleccion = int(input("\nElige el número del programa: ")) - 1
            
            if 0 <= seleccion < len(programas):
                id_programa = programas[seleccion][0]
                
                # 2. Usamos el método que creamos en usuario.py para buscar en la base de datos
                registro = consulta.consultar_registro_calificado(id_programa)
                
                # 3. Si 'registro' tiene datos (no es None), los mostramos en pantalla
                if registro:
                    # Como usamos un JOIN en la consulta, los datos vienen en este orden:
                    # registro[0] = fechaExpedicion, registro[1] = fechaVencimiento
                    # registro[2] = añosVigencia, registro[3] = estado, registro[4] = nombrePrograma
                    
                    print("\n=========================================")
                    print(f" REGISTRO CALIFICADO: {registro[4]}")
                    print("=========================================")
                    print(f" Fecha de Expedición: {registro[0]}")
                    print(f" Fecha de Vencimiento: {registro[1]}")
                    print(f" Años de Vigencia:    {registro[2]} años")
                    print(f" Estado:              {registro[3]}")
                    print("=========================================")
                else:
                    # Si la consulta no trajo nada, es porque ese programa no tiene registro aún.
                    print(f"\n[AVISO] El programa seleccionado aún no tiene un registro calificado.")
                    print("Puedes agregarlo usando la opción 2 del menú.")
                    
            else:
                print("Selección inválida.")
                
        except ValueError:
            print("Por favor, ingresa un número válido.")
        except Exception as e:
            print(f"Error al consultar el registro: {e}")
