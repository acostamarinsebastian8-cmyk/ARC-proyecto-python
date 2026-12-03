# Importamos las acciones de aseguramiento que crearemos en el otro archivo
import aseguramiento.acciones as acciones_aseg

def mostrar_menu(usuario):
    # Este menú solo lo verán los de Aseguramiento. Recibe 'usuario' (la lista con sus datos).
    print(f"""
    \n=========================================
    MENÚ ASEGURAMIENTO DE CALIDAD
    Usuario: {usuario[2]}
    =========================================
    1. Asignar evaluadores
    2. Agregar un registro calificado
    3. Consultar un registro calificado
    4. Eliminar programa
    5. Salir
    """)
    
    opcion = input("Elige una opción (1-5): ")
    
    if opcion == "1":
        print("\n--- ASIGNAR EVALUADORES ---")
        # Aquí a futuro llamarías a acciones_aseg.asignar_evaluadores(usuario)
        mostrar_menu(usuario) # Vuelve a mostrar el menú
        
    elif opcion == "2":
        # Llamamos a la función de la nueva carpeta
        acciones_aseg.crear_autoevaluacion(usuario)
        mostrar_menu(usuario) 
        
    elif opcion == "3":
        print("\n--- CONSULTAR REGISTRO CALIFICADO ---")
        mostrar_menu(usuario)
        
    elif opcion == "4":
        print("\n--- ELIMINAR PROGRAMA ---")
        mostrar_menu(usuario)
        
    elif opcion == "5":
        print("\nSaliendo del sistema...")
        exit()
        
    else:
        print("\nOpción no válida. Por favor, elige un número del 1 al 5.")
        mostrar_menu(usuario)