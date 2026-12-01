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

            # Si 'login' tiene datos, significa que el correo y la contraseña coincidieron
            if login:
                # login[2] debería ser 'nombres' según tu tabla
                print(f"\nBienvenido {login[2]}, has ingresado correctamente.")
                print(f"Tu rol es: {login[7]}")
            else:
                print("\nCredenciales incorrectas. Verifica tu correo y contraseña.")
        except Exception as e:
            print(f"Error en login: {e}")
            
    # def proximasAcciones(self, usuario):
    #         print("""
    #         \n--- Acciones disponibles ---
    #         1.
    #         2. mostrar tus notas
    #         3. eliminar nota
    #         4. para salir
    #         """)
    
    #         accion = input("que quieres hacer ? : ")
    
    #         hazEl = menu.acciones.Acciones()
    
    #         if accion == "1":
    #             #print("Vamos a crear la nota")
    #             hazEl.crear(usuario)
    #             self.proximasAcciones(usuario)
    #         elif accion == "2":
    #             #print("vamos a mostrar tu nota")
    #             hazEl.mostrar(usuario)
    #             self.proximasAcciones(usuario)
    #         elif accion == "3":
    #             #print("vamos a mostrar tu nota")
    #             hazEl.eliminar(usuario)
    #             self.proximasAcciones(usuario)
    #         elif accion == "4":
    #             print(f"ok {usuario[1]}, hasta pronto!!!")
    #             exit()