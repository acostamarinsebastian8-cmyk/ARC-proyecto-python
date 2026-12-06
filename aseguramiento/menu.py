# Importamos las acciones de aseguramiento que crearemos en el otro archivo
import aseguramiento.acciones as acciones_aseg

def mostrar_menu(usuario):
    # MySQL a veces devuelve el nombre como "bytes".
    # Esto revisa si es así, y si lo es, lo pasa a texto normal para que se vea bonito.
    nombre_limpio = usuario[2].decode('utf-8') if isinstance(usuario[2], bytes) else usuario[2]
    
    print(f"""
    \n=========================================
    MENÚ ASEGURAMIENTO DE CALIDAD
    Usuario: {nombre_limpio}
    =========================================
    1. Agregar un registro calificado
    2. Consultar un registro calificado
    3. crear autoevaluación
    4. consultar autoevaluación
    5. subir evidencias
    6. Asignar evaluadores
    7. consultar asignación de evaluadores
    8. Salir
    """)
    
    opcion = input("Elige una opción (1-8): ")
    
    if opcion == "1":
        acciones_aseg.agregar_registro_calificado(usuario) 
        mostrar_menu(usuario)
        
    elif opcion == "2":
        acciones_aseg.consultar_registro_calificado(usuario)
        mostrar_menu(usuario) 
        
    elif opcion == "3":
        acciones_aseg.crear_autoevaluacion(usuario)
        mostrar_menu(usuario)
        
    elif opcion == "4":
        acciones_aseg.consultar_autoevaluacion(usuario)
        mostrar_menu(usuario)

    elif opcion == "5":
            print("\n--- subir evidencias ---")
            mostrar_menu(usuario)

    elif opcion == "6":
            print("\n--- Asignar evaluadores ---")
            mostrar_menu(usuario)

    elif opcion == "7":
            print("\n--- consultar asignación de evaluadores ---")
            mostrar_menu(usuario)
        
    elif opcion == "8":
        print("\nSaliendo del sistema...")
        exit()
        
    else:
        print("\nOpción no válida. Por favor, elige un número del 1 al 5.")
        mostrar_menu(usuario)