"""
Proyecto ARC en Python por consola.

- Abrir asistente
- Login y registro
- Si elegimos registro: campos para crear usuario
- Si elegimos login: identificar al usuario y mostrar según el rol
"""

from usuarios import acciones

def mostrar_menu_principal():
    print("""
    ====================================
                ARC 
    ====================================
    Acciones disponibles:
        1. registro
        2. login
    """)

    hazel = acciones.Acciones()
    accion = input("¿Qué quieres hacer?: ").strip().lower()

    if accion == "1":
        hazel.registro()
        mostrar_menu_principal()  # Volvemos a mostrar el menú principal después del registro
    elif accion == "2":
        hazel.login()
    else:
        print("Acción no válida, ingresa de nuevo")

mostrar_menu_principal()    