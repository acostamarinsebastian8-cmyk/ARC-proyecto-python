# Importamos los módulos de cada subcarpeta
import evaluador.tareas.acciones as tareas_eval
import evaluador.calificar.acciones as calif_eval

def mostrar_menu(usuario):
    # Limpiamos el nombre para que no muestre la 'b' de bytes
    nombre_limpio = usuario[2].decode('utf-8') if isinstance(usuario[2], bytes) else usuario[2]
    
    print(f"""
    \n=========================================
    MENÚ EVALUADOR
    Usuario: {nombre_limpio}
    =========================================
    1. Ver mis evaluaciones asignadas
    2. Calificar un ítem
    3. Salir
    """)
    
    opcion = input("\nElige una opción (1-3): ")
    
    if opcion == "1":
        tareas_eval.ver_mis_tareas(usuario)
        mostrar_menu(usuario)
        
    elif opcion == "2":
        calif_eval.calificar_item(usuario)
        mostrar_menu(usuario)
        
    elif opcion == "3":
        print("\nSaliendo del sistema...")
        exit()
        
    else:
        print("\nOpción no válida. Por favor, elige un número del 1 al 3.")
        mostrar_menu(usuario)