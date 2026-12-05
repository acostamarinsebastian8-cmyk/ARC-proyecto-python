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
    
    # 1. Sacamos el ID del centro del usuario. Según tu BD, está en la posición 10.
    id_centro_usuario = usuario[10] 
    
    # 2. Usamos ese centro para averiguar a qué regional pertenece.
    regional_usuario = consulta.obtener_regional_del_usuario(id_centro_usuario)
    
    if not regional_usuario:
        print("[ERROR] No se pudo determinar tu regional. Contacta al administrador.")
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
            
            # --- LÓGICA DE FECHAS AUTOMÁTICAS ---
            # 1. Sacamos la fecha de hoy
            fecha_hoy = datetime.date.today()
            
            # 2. Como la regla dice que SIEMPRE son 7 años, lo dejamos fijo aquí
            anios_vigencia = 7
            
            # 3. Calculamos la fecha de fin sumando los 7 años
            fecha_fin = fecha_hoy.replace(year=fecha_hoy.year + anios_vigencia)
            
            # Estado por defecto
            estado = "Vigente"
            
            # Convertimos las fechas a texto (ej: "2026-12-03") para que la base de datos las entienda.
            fecha_inicio_str = fecha_hoy.strftime('%Y-%m-%d')
            fecha_fin_str = fecha_fin.strftime('%Y-%m-%d')
            
            print(f"\nFecha de inicio (Hoy): {fecha_inicio_str}")
            print(f"Fecha de fin (A 7 años): {fecha_fin_str}")
            
            # --- GUARDAR EN LA BASE DE DATOS ---
            # Preparamos la consulta SQL para insertar el nuevo registro.
            # OJO: Ajusta las columnas según tu HeidiSQL real (si es fechaExpedicion o fechaInicio)
            sql = """
                INSERT INTO registrocalificado 
                (fechaInicio, fechaFin, añosVigencia, estado, idPrograma, idCentro_FK)
                VALUES (%s, %s, %s, %s, %s, 1)
            """
            datos = (fecha_inicio_str, fecha_fin_str, anios_vigencia, estado, id_programa)
            
            # Usamos un bloque try/except especial para atrapar si el programa ya tiene un registro.
            try:
                # Intentamos ejecutar el guardado en la base de datos.
                cursor.execute(sql, datos)
                database.commit()
                print(f"\n¡Registro Calificado agregado exitosamente para {nombre_programa}!")
                
            except Exception as e:
                # Si la base de datos nos devuelve un error, revisamos qué tipo de error es.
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

def consultar_registro_calificado(usuario):
    print("\n--- CONSULTAR REGISTRO CALIFICADO (REGIONAL) ---")
    
    consulta = modelo.Usuario('', '', '', '', '', 0, 0, 0, 0)
    
    # 1. Sacamos el centro y la regional del usuario logueado.
    id_centro_usuario = usuario[10] 
    regional_usuario = consulta.obtener_regional_del_usuario(id_centro_usuario)
    
    if not regional_usuario:
        print("[ERROR] No se pudo determinar tu regional.")
        return
        
    print(f"[INFO] Filtrando programas de la regional: {regional_usuario}")

    # 2. Traemos SOLO los programas de su regional.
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
            
            # 3. Buscamos los datos del registro en la base de datos usando el método del modelo.
            registro = consulta.consultar_registro_calificado(id_programa)
            
            # Si 'registro' tiene datos (no es None), los mostramos en pantalla.
            if registro:
                # El orden de los datos depende del SELECT que hicimos en usuario.py:
                # registro[0] = codigoRC, registro[1] = fechaInicio, registro[2] = fechaFin
                # registro[3] = añosVigencia, registro[4] = estado, registro[5] = nombrePrograma
                
                print("\n=========================================")
                print(f" REGISTRO CALIFICADO: {registro[5]}")
                print("=========================================")
                print(f" Código RC:           {registro[0]}")
                print(f" Fecha de Inicio:     {registro[1]}")
                print(f" Fecha de Fin:        {registro[2]}")
                print(f" Años de Vigencia:    {registro[3]} años")
                print(f" Estado:              {registro[4]}")
                print("=========================================")
            else:
                # Si la consulta no trajo nada, es porque ese programa no tiene registro aún.
                print(f"\n[AVISO] El programa seleccionado aún no tiene un registro calificado.")
                print("Puedes agregarlo usando la opción 2 del menú.")
                
        else:
            print("Selección inválida.")
            
    except Exception as e:
        print(f"Error al consultar el registro: {e}")
