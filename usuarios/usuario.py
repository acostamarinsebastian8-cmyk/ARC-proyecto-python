"""
Módulo que define la clase Usuario para el proyecto ARC.
Adaptado a la tabla 'usuarios' de la base de datos 'registrocalificado'.
"""

import datetime
import hashlib
import usuarios.conex as conex

connect = conex.connectar()
database = connect[0]
cursor = connect[1]


class Usuario:
    """Representa a un usuario del sistema ARC."""

    def __init__(self, numident, nombres, apellidos, correo, password,
                 id_rol, id_cargo, id_area, id_centro):
        self.numident = numident
        self.nombres = nombres
        self.apellidos = apellidos
        self.correo = correo
        self.password = password
        self.id_rol = id_rol
        self.id_cargo = id_cargo
        self.id_area = id_area
        self.id_centro = id_centro

    def registrar(self):
        """
        Inserta un usuario en la tabla 'usuarios'.
        Cifra la contraseña con SHA-256.
        """
        fecha = datetime.datetime.now()

        cifrado = hashlib.sha256()
        cifrado.update(self.password.encode('utf8'))

        sql = """
            INSERT INTO usuarios
            (numident, nombres, apellidos, correoInstitucional,
             `contraseña`, fechaRegistro, idRol, idCargo, idArea_FK,
             idCentroF_fk, estado)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Activo')
        """
        datos = (
            self.numident,
            self.nombres,
            self.apellidos,
            self.correo,
            cifrado.hexdigest(),
            fecha,
            self.id_rol,
            self.id_cargo,
            self.id_area,
            self.id_centro
        )

        try:
            cursor.execute(sql, datos)
            database.commit()
            result = [cursor.rowcount, self]
        except Exception as e:
            print("Error al registrar usuario:", e)
            result = [0, self]

        return result

    def identificar(self):
        """
        Busca al usuario por correo y contraseña cifrada.
        Retorna la fila completa del usuario si coincide.
        """
        cifrado = hashlib.sha256()
        cifrado.update(self.password.encode('utf8'))

        sql = """
            SELECT * FROM usuarios
            WHERE correoInstitucional = %s AND `contraseña` = %s
        """
        datos = (self.correo, cifrado.hexdigest())

        cursor.execute(sql, datos)
        return cursor.fetchone()