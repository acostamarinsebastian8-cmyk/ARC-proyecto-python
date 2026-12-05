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
            
            # --- LÓGICA DE FECHAS Y DATOS ---
            # Pedimos el código del registro calificado (nuevo campo en tu BD)
            codigo_rc = int(input("Ingresa el código del Registro Calificado (ej: 12345): "))
            
            # Sacamos la fecha de hoy
            fecha_hoy = datetime.date.today()
            
            # Calculamos la fecha de fin sumando 7 años
            anios_vigencia = 7
            fecha_fin = fecha_hoy.replace(year=fecha_hoy.year + anios_vigencia)
            
            # Estado por defecto
            estado = "Vigente"
            
            # Convertimos a texto para MySQL
            fecha_inicio_str = fecha_hoy.strftime('%Y-%m-%d')
            fecha_fin_str = fecha_fin.strftime('%Y-%m-%d')
            
            print(f"\nFecha de inicio (Hoy): {fecha_inicio_str}")
            print(f"Fecha de fin (A 7 años): {fecha_fin_str}")
            
            # --- GUARDAR EN LA BASE DE DATOS ---
            # OJO: Usamos 'idCentro_FK' como 1 porque en tu tabla intermedia 
            # los 3 programas están asociados al centro 1.
            sql = """
                INSERT INTO registrocalificado 
                (codigoRC, fechaInicio, fechaFin, añosVigencia, estado, idCentro_FK)
                VALUES (%s, %s, %s, %s, %s, 1)
            """
            datos = (codigo_rc, fecha_inicio_str, fecha_fin_str, anios_vigencia, estado)
            
            try:
                cursor.execute(sql, datos)
                database.commit()
                print(f"\n¡Registro Calificado agregado exitosamente para {nombre_programa}!")
                
            except Exception as e:
                if "Duplicate entry" in str(e):
                    print(f"\n[AVISO] El programa '{nombre_programa}' ya tiene un registro calificado en el sistema.")
                else:
                    print(f"\nError al guardar: {e}")
                    
        else:
            print("Selección inválida.")
            
    except ValueError:
        print("Por favor, ingresa un número válido.")

def consultar_registro_calificado(usuario):
    print("\n--- CONSULTAR REGISTRO CALIFICADO ---")
    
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
            
            # Buscamos en la base de datos
            registro = consulta.consultar_registro_calificado(id_programa)
            
            # Si encontró datos, los mostramos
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
                print(f"\n[AVISO] El programa seleccionado aún no tiene un registro calificado.")
                print("Puedes agregarlo usando la opción 2 del menú.")
                
        else:
            print("Selección inválida.")
            
    except Exception as e:
        print(f"Error al consultar el registro: {e}")
