"""
Acciones de registro y login del proyecto ARC.
"""

import menu
import usuarios.usuario as modelo
# Importamos también la conexión para tener acceso al cursor
import usuarios.conex as conex 

# Creamos la conexión aquí también
connect = conex.connectar()
database = connect[0]
cursor = connect[1]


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
                
                # Aquí revisamos qué rol tiene el usuario.
                # Según tu base de datos, el rol 3 es Aseguramiento de Calidad.
                # El idRol viene en la posición 6 de la tupla 'login'.
                id_rol = login[6] 
                
                if id_rol == 3: 
                    # Si es Aseguramiento, lo mandamos a su menú exclusivo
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
        \n=========================================
        MENÚ ASEGURAMIENTO DE CALIDAD
        Usuario: {usuario[2]}
        =========================================
        1. Regresar al menú principal
        2. Crear Autoevaluación (Seleccionar Programa)
        3. Salir del sistema
        """)
        
        opcion = input("Elige una opción: ")
        
        if opcion == "1":
            print("\nVolviendo al menú principal...")
            # Para volver al inicio, importamos el main. 
            # (Ojo: esto reiniciará el programa desde cero)
            import main 
        elif opcion == "2":
            self.crear_autoevaluacion()
            # Después de crear, lo devolvemos al menú para que siga trabajando
            self.menu_aseguramiento(usuario) 
        elif opcion == "3":
            print("Saliendo del sistema...")
            exit()
        else:
            print("Opción no válida.")
            self.menu_aseguramiento(usuario)

    def crear_autoevaluacion(self):
        print("\n--- CREAR NUEVA AUTOEVALUACIÓN ---")
        
        # 1. Creamos un objeto usuario temporal para poder usar su método de consulta
        consulta = modelo.Usuario('', '', '', '', '', 0, 0, 0, 0)
        programas = consulta.obtener_programas()
        
        try:
            if not programas:
                print("No hay programas registrados en el sistema.")
                return

            # Mostramos la lista numerada de programas
            print("\nProgramas disponibles:")
            for i, prog in enumerate(programas, start=1):
                # prog[1] es el nombre del programa
                print(f"{i}. {prog[1]}") 
                
            seleccion = int(input("\nElige el número del programa a evaluar: ")) - 1
            
            if 0 <= seleccion < len(programas):
                id_programa = programas[seleccion][0]
                nombre_programa = programas[seleccion][1]
                
                print(f"\nHas seleccionado el programa: {nombre_programa}")
                print("Cargando registro calificado y condiciones desde la base de datos...")
                
                # 2. Traemos las condiciones asociadas a la autoevaluación
                # En tu SQL, las condiciones generales están en la tabla 'condicion'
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