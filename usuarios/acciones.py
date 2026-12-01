"""
Acciones de registro y login del proyecto ARC.
"""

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
        """
        Identifica al usuario y muestra su rol.
        """
        print("\n--- INICIO DE SESIÓN ---")
        try:
            correo = input("Correo institucional: ")
            password = input("Contraseña: ")

            usuario = modelo.Usuario('', '', '', correo, password, 0, 0, 0, 0)
            login = usuario.identificar()

            if login and correo == login[4]:
                print(f"\nBienvenido {login[2]}, has ingresado correctamente.")
                print(f"Tu rol es: {login[7]}")  # idRol
                # Aquí después mostrarías menú según rol
            else:
                print("\nCredenciales incorrectas.")
        except Exception as e:
            print(f"Error en login: {e}")