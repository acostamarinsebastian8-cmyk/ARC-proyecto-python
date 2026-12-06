import os

def crear_formato_excel(usuario):
    print("\n--- CREAR FORMATO EXCEL (SIMULACIÓN) ---")
    
    # Simulamos la creación de un archivo.
    # En un caso real, aquí usarías openpyxl o pandas.
    nombre_archivo = "plantilla_programas.xlsx"
    
    print(f"Generando plantilla estándar del SENA...")
    print(f"Creando encabezados: Nombre del Programa | Nivel | Modalidad | Duración | Centro")
    print(f"Creando lista de validación para los Centros de Formación...")
    
    # Simulamos que el archivo se guardó en el disco
    print(f"\n¡Éxito! Se ha generado el archivo '{nombre_archivo}' en tu carpeta del proyecto.")
    print("Ya puedes descargarlo, llenarlo con los datos de los nuevos programas y luego subirlo.")


def cargar_desde_excel(usuario):
    print("\n--- CARGAR PROGRAMAS DESDE EXCEL (SIMULACIÓN) ---")
    
    nombre_archivo = input("Ingresa el nombre del archivo Excel a cargar (ej: programas_nuevos.xlsx): ")
    
    # Simulamos que el programa busca el archivo.
    # Como es una simulación, vamos a suponer que el archivo existe y tiene datos.
    print(f"\nBuscando el archivo '{nombre_archivo}'...")
    print("Leyendo filas...")
    
    # --- DATOS SIMULADOS ---
    # Simulamos que el Excel tenía 2 filas de programas nuevos
    programas_simulados = [
        {"nombre": "Tecnología en Desarrollo de Videojuegos", "nivel": "Tecnólogo", "modalidad": "Presencial", "duracion": 3984, "centro": 1},
        {"nombre": "Técnico en Logística Empresarial", "nivel": "Técnico", "modalidad": "Virtual", "duracion": 1728, "centro": 2}
    ]
    
    print(f"Se encontraron {len(programas_simulados)} programas en el archivo.")
    print("Guardando en la base de datos...")
    
    # Aquí en un caso real harías un INSERT en la base de datos.
    # Como es simulado, solo mostramos el resumen.
    for prog in programas_simulados:
        print(f" -> Guardado: {prog['nombre']} ({prog['nivel']})")
        
    print("\n¡Carga masiva simulada completada con éxito!")
    print("Los nuevos programas ya están disponibles en el sistema.")