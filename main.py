"""
Proyecto ARC en Python por consola.

- Abrir asistente
- Login y registro
- Si elegimos registro: campos para crear usuario
- Si elegimos login: identificar al usuario y mostrar según el rol
"""

from usuarios import acciones

print("""
====================================
   ARC - Sistema de gestión
====================================
Acciones disponibles:
    - registro
    - login
""")

hazel = acciones.Acciones()
accion = input("¿Qué quieres hacer?: ").strip().lower()

if accion == "registro":
    hazel.registro()
elif accion == "login":
    hazel.login()
else:
    print("Acción no válida, ingresa de nuevo")
