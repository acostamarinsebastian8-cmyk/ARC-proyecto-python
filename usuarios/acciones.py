"""
Acciones de registro y login del proyecto ARC.
"""

import menu
import usuarios.usuario as modelo
import usuarios.conex as conex 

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

            # Creamos el usuario temporal para buscarlo en la base de datos
            usuario = modelo.Usuario('', '', '', correo, password, 0, 0, 0, 0)
            login = usuario.identificar()

            if login:
                # Esto lo convierte el nombre a texto normal para que se vea bonito.
                nombre = login[2]
                if isinstance(nombre, bytes):
                    nombre = nombre.decode('utf-8')
                
                print(f"\nBienvenido {nombre}, has ingresado correctamente.")
                
                # esto identifica el rol del usuario para mostrar el menú correspondiente
                id_rol = login[7] 
                
                # Verificamos si el rol es el 2 (Aseguramiento de Calidad)
                if id_rol == 2: 
                    self.menu_aseguramiento(login)
                else:
                    print("Menú no disponible para tu rol. Por favor, contacta al administrador.")
                    
            else:
                print("\nCredenciales incorrectas.")
        except Exception as e:
            print(f"Error en login: {e}")

    def menu_aseguramiento(self, usuario):
        # Mostramos el menú con las opciones enumeradas
        print(f"""
        \n=========================================
        MENÚ ASEGURAMIENTO DE CALIDAD
        Usuario: {usuario[2]}
        =========================================
        Acciones de aseguramiento de la calidad:
        1. Asignar evaluadores
        2. Agregar un registro calificado
        3. Consultar un registro calificado
        4. Eliminar programa
        5. Salir
        """)
        
        # Pedimos al usuario que ingrese el número de la opción
        opcion = input("Elige una opción (1-5): ")
        
        # Evaluamos la opción elegida
        if opcion == "1":
            print("\n--- ASIGNAR EVALUADORES ---")
            # Aquí iría la lógica para asignar evaluadores
            self.menu_aseguramiento(usuario) # Vuelve a mostrar el menú al terminar
            
        elif opcion == "2":
            print("\n--- AGREGAR REGISTRO CALIFICADO ---")
            # Aquí llamamos a la función que ya hicimos para crear la autoevaluación
            self.crear_autoevaluacion(usuario) 
            self.menu_aseguramiento(usuario) # Vuelve al menú
            
        elif opcion == "3":
            print("\n--- CONSULTAR REGISTRO CALIFICADO ---")
            # Aquí iría la lógica para mostrar los registros
            self.menu_aseguramiento(usuario)
            
        elif opcion == "4":
            print("\n--- ELIMINAR PROGRAMA ---")
            # Aquí iría la lógica para eliminar
            self.menu_aseguramiento(usuario)
            
        elif opcion == "5":
            print("\nSaliendo del sistema...")
            exit()
            
        else:
            print("\nOpción no válida. Por favor, elige un número del 1 al 5.")
            self.menu_aseguramiento(usuario) # Si se equivoca, le vuelve a mostrar el menú

    def crear_autoevaluacion(self, usuario):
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