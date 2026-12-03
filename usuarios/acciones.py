"""
Acciones de registro y login del proyecto ARC.
"""

import menu
import usuarios.usuario as modelo


class Acciones:
    """Acciones disponibles antes de iniciar sesión."""

    def registro(self):
        """
        Registra un usuario pidiendo todos los campos de la tabla.
        """
        print("\n--- FORMULARIO DE REGISTRO ---")

        numident = input("Número de identificación: ")
        nombres = input("Nombres: ")
        apellidos = input("Apellidos: ")
        correo = input("Correo institucional: ")
        password = input("Contraseña: ")

        # En un futuro pueden venir de un SELECT de sus respectivas tablas
        id_rol = int(input("ID Rol: "))
        id_cargo = int(input("ID Cargo: "))
        id_area = int(input("ID Área: "))
        id_centro = int(input("ID Centro de Formación: "))

        usuario = modelo.Usuario(
            numident, nombres, apellidos, correo, password,
            id_rol, id_cargo, id_area, id_centro
        )
        registro = usuario.registrar()

        if registro[0] >= 1:
            print(f"\nPerfecto {registro[1].nombres}, te has registrado con el correo {registro[1].correo}")
        else:
            print("\nNo registrado correctamente")

        def login(self):
            print("\n--- INICIO DE SESIÓN ---")
            try:
                correo = input("Correo institucional: ")
                password = input("Contraseña: ")

                usuario = modelo.Usuario('', '', '', correo, password, 0, 0, 0, 0)
                login = usuario.identificar()

                if login:
                    print(f"\nBienvenido {login[2]}, has ingresado correctamente.")
                    
                    # AQUI DETECTAMOS EL ROL. 
                    # En tu tabla, el idRol está en la posición 6 (índice 6) según tu INSERT.
                    # Asumiremos que el ID 7 es "Aseguramiento de Calidad" (según tu base de datos SQL).
                    id_rol = login[6] 
                    
                    if id_rol == 7: # Si es Aseguramiento de Calidad
                        self.menu_aseguramiento(login)
                    else:
                        print("Modulo para este rol en construcción...")
                        
                else:
                    print("\nCredenciales incorrectas.")
            except Exception as e:
                print(f"Error en login: {e}")

        def menu_aseguramiento(self, usuario):
            # Este es el menú exclusivo para el rol de Aseguramiento de Calidad
            print(f"""
            \n--- MENÚ ASEGURAMIENTO DE CALIDAD ---
            Bienvenido {usuario[2]}
            1. Regresar al menú principal (Login/Registro)
            2. Crear Autoevaluación (Seleccionar Programa)
            3. Salir del sistema
            """)
            
            opcion = input("Elige una opción: ")
            
            if opcion == "1":
                # Aquí podrías llamar a un método que te devuelva al inicio del main.py
                print("Volviendo al menú principal...")
                # Nota: Para volver al main, tendrías que importar main o reestructurar. 
                # Por ahora, saldremos para que lo pruebes.
                import main 
            elif opcion == "2":
                self.crear_autoevaluacion()
                self.menu_aseguramiento(usuario) # Lo devolvemos al menú después de crear
            elif opcion == "3":
                exit()

        def crear_autoevaluacion(self):
            print("\n--- CREAR NUEVA AUTOEVALUACIÓN ---")
            # 1. Seleccionar el programa de formación
            # (Asumimos que existe una tabla 'programa' o 'registrocalificado')
            
            # Vamos a simular que traemos los programas de la BD
            # En tu SQL, la tabla es 'registrocalificado', asumamos que tiene un 'nombrePrograma'
            sql = "SELECT idRegistro, nombrePrograma FROM registrocalificado" 
            # (Ajusta la consulta según tu tabla real)
            
            try:
                # Reutilizamos la conexión que ya tienes en usuario.py
                cursor.execute(sql)
                programas = cursor.fetchall()
                
                if not programas:
                    print("No hay programas registrados en el sistema.")
                    return

                print("\nProgramas disponibles:")
                for i, prog in enumerate(programas, start=1):
                    print(f"{i}. {prog[1]}") # prog[1] es el nombre del programa
                    
                seleccion = int(input("\nElige el número del programa a evaluar: ")) - 1
                
                if 0 <= seleccion < len(programas):
                    id_programa = programas[seleccion][0]
                    print(f"\nHas seleccionado el programa: {programas[seleccion][1]}")
                    print("Cargando condiciones y registro calificado desde la base de datos...")
                    
                    # 2. Traer las condiciones asociadas a ese programa (Simulado)
                    # En tu SQL, la tabla 'condicion' tiene las condiciones generales.
                    sql_condiciones = "SELECT idCondicion, nombreCondicion FROM condicion"
                    cursor.execute(sql_condiciones)
                    condiciones = cursor.fetchall()
                    
                    print("\n--- Condiciones Cargadas ---")
                    for cond in condiciones:
                        print(f"- {cond[1]}")
                        
                    print("\n¡Autoevaluación creada exitosamente! Ya puedes empezar a asignar evidencias.")
                    
                else:
                    print("Selección inválida.")
                    
            except Exception as e:
                print(f"Error al crear autoevaluación: {e}")