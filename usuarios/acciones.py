"""
Acciones de registro y login del proyecto ARC.
"""

import aseguramiento.menu as menu_aseg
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
                    menu_aseg.mostrar_menu(login)
                else:
                    print("Menú no disponible para tu rol. Por favor, contacta al administrador.")
                    
            else:
                print("\nCredenciales incorrectas.")
        except Exception as e:
            print(f"Error en login: {e}")