import usuarios.conex as conex

# Hacemos la conexión a la base de datos
connect = conex.connectar()
database = connect[0]
cursor = connect[1]

def listar_programas_nacional(usuario):
    print("\n--- LISTADO NACIONAL DE PROGRAMAS DE FORMACIÓN ---")
    
    # Esta consulta trae todos los programas, junto con el centro al que pertenecen
    # y los datos del registro calificado si es que lo tienen.
    # Usamos LEFT JOIN porque un programa puede no tener registro calificado todavía.
    sql = """
        SELECT p.nombrePrograma, p.nivel, c.nombreCentro, rc.fechaFin, rc.estado
        FROM programaformacion p
        JOIN programas_centros pc ON p.idPrograma = pc.idProgramas_FK
        JOIN centroformacion c ON pc.idCentros_FK = c.idCentro
        LEFT JOIN registrocalificado rc ON p.idPrograma = rc.idPrograma
    """
    
    try:
        cursor.execute(sql)
        programas = cursor.fetchall()
        
        if not programas:
            print("No hay programas registrados en el sistema.")
            return
            
        for prog in programas:
            # prog[0] = nombre programa, prog[1] = nivel, prog[2] = centro
            # prog[3] = fecha fin registro (puede ser None), prog[4] = estado registro
            fecha_fin = prog[3] if prog[3] else "Sin registro"
            estado = prog[4] if prog[4] else "No aplica"
            
            print(f"- {prog[0]} ({prog[1]})")
            print(f"  Centro: {prog[2]} | Vence: {fecha_fin} | Estado: {estado}")
            print("-" * 40)
            
    except Exception as e:
        print(f"Error al listar programas: {e}")