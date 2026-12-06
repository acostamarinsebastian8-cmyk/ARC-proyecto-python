"""
Módulo que define la clase Usuario para el proyecto ARC.
Adaptado a la tabla 'usuarios' de la base de datos 'registrocalificado'.
"""

import datetime
import usuarios.conex as conex

connect = conex.connectar()
database = connect[0]
cursor = connect[1]

# Login y registro de usuarios.

class Usuario:
    """Representa a un usuario del sistema ARC."""

    def __init__(self, numident, nombres, apellidos, correo, password,
                id_rol, id_cargo, id_programa, id_centro):
        self.numident = numident
        self.nombres = nombres
        self.apellidos = apellidos
        self.correo = correo
        self.password = password
        self.id_rol = id_rol
        self.id_cargo = id_cargo
        self.id_programa = id_programa
        self.id_centro = id_centro

    def registrar(self):
        # Insertamos el usuario con las columnas exactas de tu tabla HeidiSQL.
        # NOTA: Quitamos 'idArea_FK' porque esa columna no existe en la tabla 'usuario'.
        # El programa al que pertenece se guarda en 'programaf_FK'.
        fecha = datetime.datetime.now()

        sql = """
            INSERT INTO usuario
            (numident, nombres, apellidos, correoInstitucional,
            `contrasena`, fechaRegistro, idRol, idCargo, idCentroF_fk,
            programaf_FK, estado)
            VALUES (%s, %s, %s, %s, encrypt_data(%s), %s, %s, %s, %s, %s, 'Activo')
        """
        datos = (
            self.numident,
            self.nombres,
            self.apellidos,
            self.correo,
            self.password, # Pasamos el texto plano para que se encripte
            fecha,
            self.id_rol,
            self.id_cargo,
            self.id_centro,
            self.id_programa # Asumimos que el ID del programa viene en esta variable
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

    def obtener_programas(self, nombre_regional=None) -> list:
        # Si le pasamos el nombre de una regional, filtramos los programas para que solo salgan los de esa zona.
        if nombre_regional:
            sql = """
                SELECT p.idPrograma, p.nombrePrograma 
                FROM programaformacion p
                JOIN programas_centros pc ON p.idPrograma = pc.idProgramas_FK
                JOIN centroformacion c ON pc.idCentros_FK = c.idCentro
                JOIN municipio m ON c.idMunicipio_FK = m.idMunicipio
                JOIN regional r ON m.idRegional_FK = r.idRegional
                WHERE r.nombreRegional = %s
            """
            cursor.execute(sql, (nombre_regional,))
        else:
            # Si no hay regional (por ejemplo, si es Dirección General), traemos TODOS los programas.
            sql = "SELECT idPrograma, nombrePrograma FROM programaformacion"
            cursor.execute(sql)
            
        return cursor.fetchall()

    # Crear registro calificado, consultar registro calificado.

    def consultar_registro_calificado(self, id_programa):
        # Actualizamos la consulta para traer también el codigoRC y la fechaRenovacion.
        sql = """
            SELECT r.codigoRC, r.fechaInicio, r.fechaFin, r.fechaRenovacion, r.añosVigencia, r.estado, p.nombrePrograma
            FROM registrocalificado r
            JOIN programas_centros pc ON r.idCentro_FK = pc.idCentros_FK
            JOIN programaformacion p ON pc.idProgramas_FK = p.idPrograma
            WHERE p.idPrograma = %s
        """
        cursor.execute(sql, (id_programa,))
        return cursor.fetchone()

    def obtener_regional_del_usuario(self, id_centro):
        # Esta consulta busca a qué regional pertenece el centro de formación del usuario.
        # Hacemos los JOIN necesarios desde el centro hasta la regional.
        sql = """
            SELECT reg.nombreRegional 
            FROM regional reg
            JOIN municipio mun ON reg.idRegional = mun.idRegional_FK
            JOIN centroformacion cen ON mun.idMunicipio = cen.idMunicipio_FK
            WHERE cen.idCentro = %s
        """
        cursor.execute(sql, (id_centro,))
        resultado = cursor.fetchone()
        
        # Si encuentra la regional, la devuelve. Si no, devuelve None.
        return resultado[0] if resultado else None

    def obtener_regional_del_usuario(self, id_centro):
        # Esta consulta busca a qué regional pertenece el centro de formación del usuario.
        # Hacemos los JOIN necesarios desde el centro hasta la regional.
        sql = """
            SELECT reg.nombreRegional 
            FROM regional reg
            JOIN municipio mun ON reg.idRegional = mun.idRegional_FK
            JOIN centroformacion cen ON mun.idMunicipio = cen.idMunicipio_FK
            WHERE cen.idCentro = %s
        """
        cursor.execute(sql, (id_centro,))
        resultado = cursor.fetchone()
        
        # Si encuentra la regional, la devuelve. Si no, devuelve None.
        return resultado[0] if resultado else None

    def obtener_programas_con_registro(self, nombre_regional):
        # Esta consulta es igual a la de obtener_programas, pero con un detalle clave:
        # Hace un JOIN con la tabla 'registrocalificado' (r).
        # Al hacer el JOIN, si un programa no tiene registro, simplemente no aparecerá en la lista.
        sql = """
            SELECT p.idPrograma, p.nombrePrograma, r.idRegistro
            FROM programaformacion p
            JOIN programas_centros pc ON p.idPrograma = pc.idProgramas_FK
            JOIN centroformacion c ON pc.idCentros_FK = c.idCentro
            JOIN municipio m ON c.idMunicipio_FK = m.idMunicipio
            JOIN regional reg ON m.idRegional_FK = reg.idRegional
            JOIN registrocalificado r ON p.idPrograma = r.idPrograma
            WHERE reg.nombreRegional = %s
        """
        cursor.execute(sql, (nombre_regional,))
        return cursor.fetchall()

    # Crear autoevaluación, consultar autoevaluación.

    def crear_nueva_evaluacion(self, id_registro, nombre_eval, fecha_inicio, fecha_fin):
        # Esta función inserta una nueva autoevaluación en la tabla 'evaluacion'.
        # Le pasamos el ID del registro calificado al que pertenece (idRegistroC_FK).
        sql = """
            INSERT INTO evaluacion (idRegistroC_FK, nombreEvaluacion, fecha_inicio, fecha_fin, estadoEvaluacion)
            VALUES (%s, %s, %s, %s, 'En Curso')
        """
        datos = (id_registro, nombre_eval, fecha_inicio, fecha_fin)
        
        try:
            # Ejecutamos la consulta y guardamos los cambios
            cursor.execute(sql, datos)
            database.commit()
            
            # En lugar de devolver True, devolvemos el ID de la evaluación recién creada.
            # cursor.lastrowid es una propiedad de MySQL que da el último ID insertado.
            return cursor.lastrowid 
            
        except Exception as e:
            print(f"Error en BD al crear evaluación: {e}")
            return None

    def obtener_items_por_condicion(self, id_condicion):
        # Esta consulta busca todos los ítems que le pertenecen a una condición específica.
        # Usamos el idCondicion_FK que vimos en tu tabla 'items'.
        sql = "SELECT idItem, nombre_item FROM items WHERE idCondicion_FK = %s"
        cursor.execute(sql, (id_condicion,))
        return cursor.fetchall()

    def obtener_evaluaciones_por_regional(self, nombre_regional):
        # Esta consulta une la evaluación con el registro, el programa y la regional.
        # Filtra para que solo muestre las evaluaciones de los programas de esa regional.
        sql = """
            SELECT e.idEvaluacion, e.nombreEvaluacion, e.fecha_inicio, e.fecha_fin, e.estadoEvaluacion, p.nombrePrograma
            FROM evaluacion e
            JOIN registrocalificado r ON e.idRegistroC_FK = r.idRegistro
            JOIN programaformacion p ON r.idPrograma = p.idPrograma
            JOIN programas_centros pc ON p.idPrograma = pc.idProgramas_FK
            JOIN centroformacion c ON pc.idCentros_FK = c.idCentro
            JOIN municipio m ON c.idMunicipio_FK = m.idMunicipio
            JOIN regional reg ON m.idRegional_FK = reg.idRegional
            WHERE reg.nombreRegional = %s
        """
        cursor.execute(sql, (nombre_regional,))
        return cursor.fetchall()

    def obtener_items_de_evaluacion(self, id_evaluacion):
        # Buscamos los ítems en la tabla evaluacion_item que pertenezcan a esa evaluación.
        # Hacemos JOIN con la tabla 'items' para traer el nombre real del ítem.
        sql = """
            SELECT i.nombre_item, ei.calificacion_promedio, ei.cantidad_evaluadores
            FROM evaluacion_item ei
            JOIN items i ON ei.idItem_FK = i.idItem
            WHERE ei.idEvaluacion_FK = %s
        """
        # Ejecutamos la consulta pasando el ID de la evaluación
        cursor.execute(sql, (id_evaluacion,))
        
        # Devolvemos todos los resultados encontrados
        return cursor.fetchall()

    # subir y guardar evidencias.

    def guardar_evidencia(self, id_evaluacion_item, id_item, nombre_archivo, descripcion, id_usuario):
        # Esta función inserta el registro en la tabla 'evidencia'.
        # Usamos la fecha actual del sistema con CURDATE().
        # OJO: La última columna en tu HeidiSQL se llama 'idAseguramiento_FK'.
        sql = """
            INSERT INTO evidencia 
            (idEvaluacionItem_FK, idItem_FK, idArea_FK, idTipoEvidencia_FK, 
            nombre_archivo, ruta_archivo, descripcion, fecha_carga, idAseguramiento_FK)
            VALUES (%s, %s, 1, 1, %s, '/docs/', %s, CURDATE(), %s)
        """
        datos = (id_evaluacion_item, id_item, nombre_archivo, descripcion, id_usuario)
        
        try:
            cursor.execute(sql, datos)
            database.commit()
            return True
        except Exception as e:
            print(f"Error al guardar la evidencia en BD: {e}")
            return False

    def contar_evidencias_por_item(self, id_evaluacion_item):
        # Esta función cuenta cuántos documentos ya están asociados a un ítem de evaluación.
        # Nos sirve para validar que no se superen los 4 documentos permitidos.
        sql = "SELECT COUNT(*) FROM evidencia WHERE idEvaluacionItem_FK = %s"
        cursor.execute(sql, (id_evaluacion_item,))
        return cursor.fetchone()[0]

    # Asignar evaluadores a una evaluación.

    def obtener_evaluadores_por_regional(self, nombre_regional):
        # Esta consulta busca a los usuarios que pertenecen a la regional y que tengan el rol 3 (Evaluador).
        # IMPORTANTE: Usamos tu propia función 'decrypt_data' para que los nombres se vean limpios,
        # en lugar de la función CAST que no funcionaba con la encriptación.
        sql = """
            SELECT u.idUsuario, 
                   decrypt_data(u.nombres) AS nombres, 
                   decrypt_data(u.apellidos) AS apellidos, 
                   c.nombreCargo
            FROM usuario u
            JOIN centroformacion cto ON u.idCentroF_fk = cto.idCentro
            JOIN municipio m ON cto.idMunicipio_FK = m.idMunicipio
            JOIN regional r ON m.idRegional_FK = r.idRegional
            JOIN cargo c ON u.idCargo = c.idCargo
            WHERE r.nombreRegional = %s AND u.idRol = 3
        """
        cursor.execute(sql, (nombre_regional,))
        return cursor.fetchall()

    def guardar_asignacion(self, id_evaluacion, id_usuario_asigna, id_usuario_asignado):
        # Esta función inserta una tarea de evaluación en la tabla 'asignacion'.
        sql = """
            INSERT INTO asignacion 
            (fechaRegistroAsignacion, fecha_Inicio, fecha_finalizacion, idUsuario_asigna, idUsuario_asignado, idEvaluacion_FK, estado_asignacion)
            VALUES (CURDATE(), CURDATE(), DATE_ADD(CURDATE(), INTERVAL 30 DAY), %s, %s, %s, 'Pendiente')
        """
        datos = (id_usuario_asigna, id_usuario_asignado, id_evaluacion)
        
        try:
            cursor.execute(sql, datos)
            database.commit()
            # Devolvemos el ID de la asignación que se acaba de crear.
            return cursor.lastrowid
        except Exception as e:
            print(f"Error al guardar la asignación: {e}")
            return None

    def guardar_asignacion_evaluador(self, id_asignacion, id_evaluador, id_evaluacion):
        # Esta función inserta el registro en la tabla intermedia 'asignacion_evaluador'.
        sql = """
            INSERT INTO asignacion_evaluador 
            (idAsignacion_FK, idEvaluador_FK, idEvaluacion_FK, fechaAsignacion, estado)
            VALUES (%s, %s, %s, CURDATE(), 'Pendiente')
        """
        datos = (id_asignacion, id_evaluador, id_evaluacion)
        
        try:
            cursor.execute(sql, datos)
            database.commit()
            return True
        except Exception as e:
            print(f"Error al guardar en asignacion_evaluador: {e}")
            return False

    def actualizar_cantidad_evaluadores(self, id_evaluacion_item, cantidad_asignada):
        # Esta función actualiza la columna cantidad_evaluadores en la tabla 'evaluacion_item'.
        # En lugar de hacer un COUNT en la base de datos (que contaría registros viejos),
        # le pasamos directamente la 'cantidad_asignada' que acabamos de calcular en Python.
        sql_update = "UPDATE evaluacion_item SET cantidad_evaluadores = %s WHERE idEvaluacionItem = %s"
        
        try:
            # Ejecutamos la actualización enviando la cantidad exacta y el ID del ítem
            cursor.execute(sql_update, (cantidad_asignada, id_evaluacion_item))
            database.commit()
            
            # Devolvemos la cantidad para que el programa principal pueda mostrarla
            return cantidad_asignada
        except Exception as e:
            print(f"Error al actualizar cantidad de evaluadores: {e}")
            return 0

    def consultar_asignaciones_por_regional(self, nombre_regional):
        # Esta consulta une varias tablas para traer toda la información de la tarea asignada.
        # Usamos JOINs para navegar desde 'asignacion' hasta 'programaformacion'.
        # Usamos decrypt_data para que el nombre del evaluador se vea limpio.
        sql = """
            SELECT a.idAsignacion, 
                   decrypt_data(u.nombres) AS evaluador, 
                   e.nombreEvaluacion, 
                   p.nombrePrograma,
                   a.fecha_finalizacion, 
                   a.estado_asignacion
            FROM asignacion a
            JOIN usuario u ON a.idUsuario_asignado = u.idUsuario
            JOIN evaluacion e ON a.idEvaluacion_FK = e.idEvaluacion
            JOIN registrocalificado r ON e.idRegistroC_FK = r.idRegistro
            JOIN programaformacion p ON r.idPrograma = p.idPrograma
            JOIN centroformacion cto ON u.idCentroF_fk = cto.idCentro
            JOIN municipio m ON cto.idMunicipio_FK = m.idMunicipio
            JOIN regional reg ON m.idRegional_FK = reg.idRegional
            WHERE reg.nombreRegional = %s
        """
        cursor.execute(sql, (nombre_regional,))
        return cursor.fetchall()