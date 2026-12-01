"""
Módulo de conexión a la base de datos MySQL para el proyecto ARC.
"""

import mysql.connector


def connectar():
    """
    Establece la conexión con la base de datos registrocalificado.
    Retorna [database, cursor].
    """
    database = mysql.connector.connect(
        host="localhost",
        user="root",
        passwd="",
        database="registrocalificado",  # <-- CAMBIO IMPORTANTE
        port=3306
    )

    cursor = database.cursor(buffered=True)
    return [database, cursor]