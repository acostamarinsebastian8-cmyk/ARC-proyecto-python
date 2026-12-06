import usuarios.conex as conex
import datetime

connect = conex.connectar()
database = connect[0]
cursor = connect[1]

def alertas_renovacion_nacional(usuario):
    print("\n--- ALERTAS NACIONALES DE RENOVACIÓN ---")
    
    # Calculamos la fecha de hoy y la fecha en 1 año (para ver qué vence pronto)
    hoy = datetime.date.today()
    en_un_anio = hoy.replace(year=hoy.year + 1)
    
    # Buscamos los registros que vencen en el próximo año o que ya están vencidos
    sql = """
        SELECT p.nombrePrograma, c.nombreCentro, rc.fechaFin, rc.estado
        FROM registrocalificado rc
        JOIN programaformacion p ON rc.idPrograma = p.idPrograma
        JOIN centroformacion c ON rc.idCentro_FK = c.idCentro
        WHERE rc.fechaFin <= %s OR rc.estado = 'Vencido'
    """
    
    try:
        # Ejecutamos la consulta pasando la fecha límite (1 año en el futuro)
        cursor.execute(sql, (en_un_anio.strftime('%Y-%m-%d'),))
        alertas = cursor.fetchall()
        
        if not alertas:
            print("No hay programas próximos a vencer en el próximo año.")
            return
            
        for al in alertas:
            print(f"[ALERTA] Programa: {al[0]}")
            print(f"         Centro: {al[1]}")
            print(f"         Vence el: {al[2]} | Estado: {al[3]}")
            print("-" * 40)
            
    except Exception as e:
        print(f"Error al consultar alertas: {e}")