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
