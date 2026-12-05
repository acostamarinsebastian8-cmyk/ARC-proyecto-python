"""
Módulo que define la clase Usuario para el proyecto ARC.
Adaptado a la tabla 'usuarios' de la base de datos 'registrocalificado'.
"""

import datetime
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
        Inserta un usuario usando la función encrypt_data de MySQL.
        """
        fecha = datetime.datetime.now()

        # Usamos encrypt_data(%s) para que MySQL cifre la contraseña
        sql = """
            INSERT INTO usuario
            (numident, nombres, apellidos, correoInstitucional,
            `contrasena`, fechaRegistro, idRol, idCargo, idArea_FK,
            idCentroF_fk, estado)
            VALUES (%s, %s, %s, %s, encrypt_data(%s), %s, %s, %s, %s, %s, 'Activo')
        """
        datos = (
            self.numident,
            self.nombres,
            self.apellidos,
            self.correo,
            self.password, # Pasamos el texto plano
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
        # Consultamos si existe el correo y si su contrasena descifrada es igual a la ingresada
        sql = """
            SELECT * FROM usuario
            WHERE correoInstitucional = %s
            AND decrypt_data(contrasena) = %s
        """
        # Enviamos el correo y la contraseña tal cual la escribe el usuario
        datos = (self.correo, self.password)
        
        cursor.execute(sql, datos)
        return cursor.fetchone()

    def obtener_programas(self):
        # Esta consulta va a la tabla 'programaformacion' porque ahí es donde
        # realmente están guardados los nombres de los programas (ej: Análisis y Desarrollo de Software).
        # La tabla 'registrocalificado' solo guarda las fechas y el estado.
        sql = "SELECT idPrograma, nombrePrograma FROM programaformacion"
        cursor.execute(sql)
        return cursor.fetchall()

    def consultar_registro_calificado(self, id_programa):
        # Armamos la consulta SQL con la nueva estructura de tu base de datos.
        # 1. Buscamos en 'registrocalificado' (r) las fechas y el estado.
        # 2. Hacemos un JOIN con 'programas_centros' (pc) para saber qué programa es.
        # 3. Hacemos otro JOIN con 'programaformacion' (p) para traer el nombre del programa.
        sql = """
            SELECT r.codigoRC, r.fechaInicio, r.fechaFin, r.añosVigencia, r.estado, p.nombrePrograma
            FROM registrocalificado r
            JOIN programas_centros pc ON r.idCentro_FK = pc.idCentros_FK
            JOIN programaformacion p ON pc.idProgramas_FK = p.idPrograma
            WHERE p.idPrograma = %s
        """
        # Ejecutamos la consulta pasando el ID del programa
        cursor.execute(sql, (id_programa,))
        
        # fetchone() trae solo una fila porque un programa debería tener un solo registro
        return cursor.fetchone()