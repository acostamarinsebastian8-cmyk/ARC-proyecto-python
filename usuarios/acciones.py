"""
Acciones de registro y login del proyecto ARC.
"""

import evaluador.menu as menu_eval
import direccion_general.menu as menu_dg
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
        id_programa = int(input("ID Programa de Formación: "))
        id_centro = int(input("ID Centro de Formación: "))

        usuario = modelo.Usuario(
            numident, nombres, apellidos, correo, password,
            id_rol, id_cargo, id_programa, id_centro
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
                # 1. Limpiamos el nombre (por si viene con la 'b' de bytes)
                nombre = login[2].decode('utf-8') if isinstance(login[2], bytes) else login[2]
                
                print(f"\nBienvenido {nombre}, has ingresado correctamente.")
                
                # 2. Según la estructura de tu tabla, el idRol está en la posición 7.
                # Usamos el número (7) en lugar de la palabra ('idRol').
                id_rol = login[7] 
                
                # 3. Redirigimos según el rol
                if id_rol == 1:
                    # Rol 1: Dirección General
                    menu_dg.mostrar_menu(login)
                elif id_rol == 2:
                    # Rol 2: Aseguramiento Regional
                    menu_aseg.mostrar_menu(login)
                elif id_rol == 3:
                    # Rol 3: Evaluador
                    menu_eval.mostrar_menu(login)
                else:
                    print("Menú no disponible para tu rol.")
        except Exception as e:
            print(f"Error en login: {e}")