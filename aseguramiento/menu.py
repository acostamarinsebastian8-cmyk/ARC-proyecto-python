# Importamos los módulos específicos de cada subcarpeta
import aseguramiento.registro_calificado.acciones as reg_cal
import aseguramiento.autoevaluacion.acciones as autoeval
import aseguramiento.evidencias.acciones as evid
import aseguramiento.asignaciones.acciones as asig

def mostrar_menu(usuario):
    # Limpiamos el nombre para que no muestre la 'b' de bytes
    nombre_limpio = usuario[2].decode('utf-8') if isinstance(usuario[2], bytes) else usuario[2]
    
    print(f"""
    \n=========================================
    MENÚ ASEGURAMIENTO DE CALIDAD
    Usuario: {nombre_limpio}
    =========================================
    1. Agregar un registro calificado
    2. Consultar un registro calificado
    3. Crear autoevaluación
    4. Consultar autoevaluación
    5. Subir evidencias
    6. Asignar evaluadores
    7. Consultar asignación de evaluadores
    8. Salir
    """)
    
    opcion = input("Elige una opción (1-8): ")
    
    if opcion == "1":
        reg_cal.agregar_registro_calificado(usuario)
        mostrar_menu(usuario)
        
    elif opcion == "2":
        reg_cal.consultar_registro_calificado(usuario)
        mostrar_menu(usuario)
        
    elif opcion == "3":
        autoeval.crear_autoevaluacion(usuario)
        mostrar_menu(usuario)
        
    elif opcion == "4":
        autoeval.consultar_autoevaluacion(usuario)
        mostrar_menu(usuario)
        
    elif opcion == "5":
        evid.subir_evidencia(usuario)
        mostrar_menu(usuario)
        
    elif opcion == "6":
        asig.asignar_evaluadores(usuario)
        mostrar_menu(usuario)
        
    elif opcion == "7":
        asig.consultar_asignaciones(usuario)
        mostrar_menu(usuario)
        
    elif opcion == "8":
        print("\nSaliendo del sistema...")
        exit()
        
    else:
        print("\nOpción no válida. Por favor, elige un número del 1 al 8.")
        mostrar_menu(usuario)