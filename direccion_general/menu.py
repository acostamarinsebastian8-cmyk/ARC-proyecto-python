# Importamos los módulos de cada subcarpeta
import direccion_general.programas.acciones as prog_dg
import direccion_general.alertas.acciones as alertas_dg
import direccion_general.excel.acciones as excel_dg

def mostrar_menu(usuario):
    # Limpiamos el nombre para que no muestre la 'b' de bytes
    nombre_limpio = usuario[2].decode('utf-8') if isinstance(usuario[2], bytes) else usuario[2]
    
    print(f"""
    \n=========================================
    MENÚ ASEGURAMIENTO DIRECCIÓN GENERAL
    Usuario: {nombre_limpio}
    =========================================
    1. Listar programas de formación (a nivel nacional)
    2. Alertas nacionales de renovación
    3. Crear formato Excel para subir programas
    4. Cargar programas desde Excel
    5. Salir
    """)
    
    opcion = input("\nElige una opción (1-5): ")
    
    if opcion == "1":
        prog_dg.listar_programas_nacional(usuario)
        mostrar_menu(usuario)
        
    elif opcion == "2":
        alertas_dg.alertas_renovacion_nacional(usuario)
        mostrar_menu(usuario)
        
    elif opcion == "3":
        excel_dg.crear_formato_excel(usuario)
        mostrar_menu(usuario)
        
    elif opcion == "4":
        excel_dg.cargar_desde_excel(usuario)
        mostrar_menu(usuario)
        
    elif opcion == "5":
        print("\nSaliendo del sistema...")
        exit()
        
    else:
        print("\nOpción no válida. Por favor, elige un número del 1 al 5.")
        mostrar_menu(usuario)