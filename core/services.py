import os

import pyodbc 


def _obtener_configuracion_bd():
    return {
        'name_server': os.getenv('DB_SERVER'),
        'database': os.getenv('DB_NAME', 'DatabaseBDDII_Fase3'),
        'username': os.getenv('DB_USERNAME', 'AppStreamingUserV2'),
        'password': os.getenv('DB_PASSWORD'),
        'controlador_odbc': os.getenv('DB_ODBC_DRIVER', 'SQL Server'),
    }

def obtener_conexion():
    """Establece y retorna la conexión a la base de datos SQL Server."""
    configuracion = _obtener_configuracion_bd()
    faltantes = [
        clave for clave in ('name_server', 'password')
        if not configuracion[clave]
    ]

    if faltantes:
        variables = ', '.join(
            'DB_SERVER' if clave == 'name_server' else 'DB_PASSWORD'
            for clave in faltantes
        )
        print(f"\n[!] Configuracion incompleta de base de datos. Defina: {variables}\n")
        return None

    connection_string = (
        f"DRIVER={{{configuracion['controlador_odbc']}}};"
        f"SERVER={configuracion['name_server']};"
        f"DATABASE={configuracion['database']};"
        f"UID={configuracion['username']};"
        f"PWD={configuracion['password']}"
    )
    
    try:
        conexion = pyodbc.connect(connection_string)
        return conexion
    except Exception as e:
        print("\n[!] Error crítico al conectar a la Base de Datos:\n", e)
        return None

# ==========================================
#          CRUD DE USUARIOS (SPs)
# ==========================================

def consultar_usuarios():
    """Ejecuta el SP y retorna una lista de diccionarios con los usuarios."""
    conexion = obtener_conexion()
    if not conexion: return []

    usuarios_lista = []
    try:
        cursor = conexion.cursor()
        cursor.execute("EXEC Operaciones.SP_ConsultarUsuarios")
        rows = cursor.fetchall()
        
        for row in rows:
            usuarios_lista.append({
                'idUsuario': row.idUsuario,
                'nombreUsuario': row.nombreUsuario,
                'emailUsuario': row.emailUsuario,
                'tipoSuscripcion': row.tipoSuscripcion,
                'fechaRegistro': row.fechaRegistro
            })
    except Exception as e:
        print("[!] Error al consultar usuarios:", e)
    finally:
        conexion.close()
    return usuarios_lista

def insertar_usuario(id_usr, nombre, email, tipo_susc):
    """Inserta un usuario mediante el procedimiento almacenado."""
    conexion = obtener_conexion()
    if not conexion: return False

    try:
        cursor = conexion.cursor()
        cursor.execute("EXEC Operaciones.SP_InsertarUsuario @ID=?, @Nombre=?, @Email=?, @TipoSusc=?", 
                       (id_usr, nombre, email, tipo_susc))
        cursor.commit()
        return True
    except Exception as e:
        print("[!] Error al insertar usuario:", e)
        return False
    finally:
        conexion.close()

def actualizar_usuario(id_usr, nombre, email, tipo_susc, fecha_reg):
    """Actualiza un usuario existente mediante el procedimiento almacenado."""
    conexion = obtener_conexion()
    if not conexion: return False

    try:
        cursor = conexion.cursor()
        cursor.execute("EXEC Operaciones.SP_ActualizarUsuario @ID=?, @Nombre=?, @Email=?, @TipoSusc=?, @FechaReg=?", 
                       (id_usr, nombre, email, tipo_susc, fecha_reg))
        cursor.commit()
        return True
    except Exception as e:
        print("[!] Error al actualizar usuario:", e)
        return False
    finally:
        conexion.close()

def eliminar_usuario(id_usr):
    """Elimina un usuario mediante el procedimiento almacenado."""
    conexion = obtener_conexion()
    if not conexion: return False

    try:
        cursor = conexion.cursor()
        cursor.execute("EXEC Operaciones.SP_EliminarUsuario @ID=?", (id_usr,))
        cursor.commit()
        return True
    except Exception as e:
        print("[!] Error al eliminar usuario:", e)
        return False
    finally:
        conexion.close()


# ==========================================
#       CRUD DE PLAYLISTS & TRIGGER
# ==========================================

def crear_playlist(id_playlist, id_usuario, nombre_playlist):
    """
    Intenta crear una playlist. 
    Retorna (True, "Mensaje de éxito") o (False, "Mensaje de error del Trigger").
    """
    conexion = obtener_conexion()
    if not conexion: return False, "Error de conexión con la base de datos."

    try:
        cursor = conexion.cursor()
        sentencia_sql = """
            INSERT INTO Operaciones.Playlist (idPlaylist, idUsuario, nombrePlaylist)
            VALUES (?, ?, ?)
        """
        cursor.execute(sentencia_sql, (id_playlist, id_usuario, nombre_playlist))
        cursor.commit()
        return True, f"Playlist '{nombre_playlist}' creada exitosamente."
        
    except pyodbc.Error as e:
        error_msg = str(e)
        # Capturamos el RAISERROR del Trigger
        if "Límite de Playlists alcanzado" in error_msg:
            return False, "Límite alcanzado: Los usuarios con plan Normal solo pueden tener hasta 3 playlists."
        return False, f"Error de base de datos: {error_msg}"
    finally:
        conexion.close()

def consultar_playlists_usuario(id_usuario):
    """Retorna las playlists de un usuario específico."""
    conexion = obtener_conexion()
    if not conexion: return []

    playlists = []
    try:
        cursor = conexion.cursor()
        sentencia_sql = """
            SELECT idPlaylist, nombrePlaylist, fechaCreacion 
            FROM Operaciones.Playlist 
            WHERE idUsuario = ?
        """
        cursor.execute(sentencia_sql, (id_usuario,))
        rows = cursor.fetchall()
        
        for row in rows:
            playlists.append({
                'idPlaylist': row.idPlaylist,
                'nombrePlaylist': row.nombrePlaylist,
                'fechaCreacion': row.fechaCreacion
            })
    except Exception as e:
        print("[!] Error al consultar playlists:", e)
    finally:
        conexion.close()
    return playlists


# ==========================================
#       PROCESOS ESPECIALES (CURSORES)
# ==========================================

def ejecutar_revision_suscripciones():
    """Ejecuta el SP con el cursor para actualizar planes vencidos."""
    conexion = obtener_conexion()
    if not conexion: return False

    try:
        cursor = conexion.cursor()
        cursor.execute("EXEC Operaciones.usp_ActualizarSuscripcionesCaducadas")
        cursor.commit()
        return True
    except Exception as e:
        print("[!] Error al ejecutar proceso de suscripciones:", e)
        return False
    finally:
        conexion.close()