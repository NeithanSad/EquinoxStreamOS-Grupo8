# Equinox — Guía de Instalación Completa
## Fase 4 · Django + SQL Server

---

## RESUMEN DE PASOS

| # | Qué hacer | Dónde |
|---|-----------|-------|
| 1 | Ejecutar `database_setup.sql` | SQL Server Management Studio |
| 2 | Definir variables de entorno de SQL Server | Editor de variables / terminal |
| 3 | Crear entorno virtual e instalar deps | CMD/PowerShell |
| 4 | Correr el servidor Django | CMD/PowerShell |
| 5 | Abrir el navegador | http://127.0.0.1:8000/usuarios/ |

---

## PASO 1 — Base de Datos en SQL Server

### 1.1 Abrir SQL Server Management Studio (SSMS)
- Conectarte con autenticación de Windows (o como `sa`)
- Asegurarte de tener permisos de administrador

### 1.2 Abrir el script SQL
- Menú **File → Open → File…**
- Seleccionar el archivo: `C:\Dev\Fase4BDDII\database_setup.sql`

### 1.3 Ejecutar el script completo
- Presionar **F5** o el botón **Execute**
- El script hará todo automáticamente:
  - Crea la base de datos `DatabaseBDDII_Fase3`
  - Crea el esquema `Operaciones`
  - Crea las tablas `Usuario` y `Playlist`
  - Crea el login `AppStreamingUserV2` con una contrasena de ejemplo que debes cambiar si lo necesitas
  - Crea los 4 Stored Procedures + 1 SP con cursor
  - Crea el Trigger de límite de playlists
  - Inserta 4 usuarios y 5 playlists de prueba

### 1.4 Verificar resultado esperado en SSMS
```
[OK] Base de datos DatabaseBDDII_Fase3 creada.
[OK] Esquema Operaciones creado.
[OK] Tablas creadas.
[OK] Login AppStreamingUserV2 creado.
[OK] Usuario y permisos configurados.
[OK] Stored Procedures creados.
[OK] Trigger TR_LimitarPlaylistsNormal creado.
[OK] Datos de prueba insertados.
[LISTO] Base de datos configurada exitosamente.
```

---

## PASO 2 — Configurar la Conexion a SQL Server

Definir las variables de entorno antes de ejecutar Django:

```powershell
$env:DB_SERVER = "localhost"
$env:DB_NAME = "DatabaseBDDII_Fase3"
$env:DB_USERNAME = "AppStreamingUserV2"
$env:DB_PASSWORD = "ChangeThisPassword123!"
$env:DB_ODBC_DRIVER = "SQL Server"
```

### ¿Cómo saber el nombre de tu instancia?
Abrir CMD y ejecutar:
```cmd
sqlcmd -L
```
O en SSMS, el nombre que aparece en el campo "Server name" al conectarte.

Si cambias el nombre de la base, el usuario o la contrasena en SQL Server, debes usar los mismos valores aqui.

---

## PASO 3 — Entorno Virtual Python

Abrir **CMD** o **PowerShell** y ejecutar los siguientes comandos **en orden**:

### 3.1 Navegar a la carpeta del proyecto
```cmd
cd C:\Dev\Fase4BDDII
```

### 3.2 Crear el entorno virtual
```cmd
python -m venv mi_entorno
```

### 3.3 Activar el entorno virtual

En CMD:
```cmd
mi_entorno\Scripts\activate.bat
```

En PowerShell:
```powershell
mi_entorno\Scripts\activate
```

> El prompt cambiará a `(mi_entorno) C:\Dev\Fase4BDDII>` — eso confirma que está activo.

### 3.4 Instalar las dependencias
```cmd
pip install django pyodbc
```

Verificar instalación:
```cmd
python -m django --version
```
Debe mostrar algo como `6.0.x`.

---

## PASO 4 — Ejecutar el Servidor Django

Con el entorno virtual activo y estando en `C:\Dev\Fase4BDDII>`:

```cmd
python manage.py runserver
```

Deberías ver:
```
Django version 6.0.x, using settings 'app_streaming.settings'
Starting development server at http://127.0.0.1:8000/
Quit the server with CTRL-BREAK.
```

---

## PASO 5 — Verificar en el Navegador

| URL | Qué hace |
|-----|----------|
| http://127.0.0.1:8000/usuarios/ | Lista todos los usuarios |
| http://127.0.0.1:8000/usuarios/nuevo/ | Formulario crear usuario |
| http://127.0.0.1:8000/usuarios/editar/1/ | Editar usuario ID 1 |
| http://127.0.0.1:8000/playlists/nueva/ | Crear playlist (prueba Trigger) |

---

## PRUEBA DEL TRIGGER

1. Ir a **Nueva Playlist**
2. Ingresar **ID Usuario = 2** (Maria Lopez, plan Normal — ya tiene 3 playlists)
3. Poner cualquier ID de playlist y nombre
4. Hacer clic en **Generar Playlist**
5. El sistema debe mostrar el mensaje de error del Trigger en rojo

Para el caso **permitido**, usar **ID Usuario = 1** (Carlos Mendoza, Premium).

---

## SOLUCIÓN DE PROBLEMAS

### Error: "No module named 'django'"
El entorno virtual no está activo. Ejecutar primero:
```cmd
mi_entorno\Scripts\activate.bat
```

### Error de conexion a la BD
- Verificar que SQL Server esté corriendo (Services → SQL Server)
- Verificar `DB_SERVER` y `DB_PASSWORD` en el entorno actual
- Verificar que el login `AppStreamingUserV2` exista en SSMS

### Error: PowerShell no permite ejecutar scripts
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Error: "Login failed for user AppStreamingUserV2"
Abrir SSMS → Security → Logins → AppStreamingUserV2 → Properties  
Verificar que "SQL Server authentication" esté habilitado.  
Si no existe, volver a ejecutar el script SQL desde el PASO 1.

---

## ESTRUCTURA DEL PROYECTO

```
C:\Dev\Fase4BDDII\
│
├── manage.py                        ← Punto de entrada Django
├── database_setup.sql               ← Script SQL completo
├── INSTALAR.md                      ← Esta guía
│
├── app_streaming/                   ← Configuración del proyecto
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
└── core/                            ← App principal
    ├── services.py                  ← Conexion SQL Server via variables de entorno
    ├── views.py
    ├── urls.py
    └── templates/core/
        ├── usuarios.html            ← Lista + CRUD
        ├── crear_usuario.html       ← Formulario alta
        ├── editar_usuario.html      ← Formulario edición
        └── nueva_playlist.html      ← Prueba Trigger SQL
```
