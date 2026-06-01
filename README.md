# Equinox StreamOS Grupo 8

Aplicacion web desarrollada con Django para administrar usuarios, playlists y vistas de una plataforma musical llamada Equinox. El proyecto pone enfasis en la integracion con SQL Server mediante procedimientos almacenados, un trigger de negocio y un proceso basado en cursor.

## Objetivo del proyecto

El sistema permite:

- consultar usuarios registrados
- crear, editar y eliminar usuarios
- crear playlists asociadas a usuarios
- validar reglas de negocio en la base de datos
- mostrar una interfaz moderna separando HTML, CSS y JavaScript en archivos estaticos

## Tecnologias principales

- Python 3
- Django 6.0.5
- SQL Server
- pyodbc 5.3.0
- HTML, CSS y JavaScript estaticos servidos por Django

## Enfasis en la base de datos

Este proyecto usa dos motores de datos con responsabilidades distintas:

1. SQL Server
   Almacena la informacion funcional del sistema. Aqui viven los usuarios, playlists y la logica de negocio implementada con objetos de base de datos.

2. SQLite
   El archivo `db.sqlite3` se usa como base local de soporte para Django. Sirve para componentes internos como sesiones, autenticacion, tablas administrativas y metadatos del framework. No es la base principal del negocio.

La logica central del proyecto depende de SQL Server y del script [database_setup.sql](database_setup.sql).

## Que crea la base de datos

El script [database_setup.sql](database_setup.sql) construye el entorno completo en SQL Server:

- base de datos `DatabaseBDDII_Fase3`
- esquema `Operaciones`
- tabla `Operaciones.Usuario`
- tabla `Operaciones.Playlist`
- login y usuario de aplicacion `AppStreamingUserV2`
- stored procedures para CRUD de usuarios
- stored procedure `usp_ActualizarSuscripcionesCaducadas` con cursor
- trigger `TR_LimitarPlaylistsNormal`
- datos iniciales de prueba

## Regla de negocio importante

El trigger `Operaciones.TR_LimitarPlaylistsNormal` limita a 3 playlists a los usuarios con plan normal. Si un usuario normal intenta crear una cuarta playlist, la transaccion se revierte y SQL Server devuelve un error que la aplicacion muestra en la interfaz.

## Arquitectura de acceso a datos

La capa [core/services.py](core/services.py) se conecta a SQL Server con `pyodbc` y ejecuta procedimientos almacenados o sentencias SQL directas segun el caso.

Flujo general:

1. la vista Django recibe la solicitud HTTP
2. la vista llama a una funcion de `core/services.py`
3. `core/services.py` abre una conexion `pyodbc`
4. SQL Server ejecuta SPs, trigger y validaciones
5. la vista devuelve el resultado a la plantilla

## Variables de entorno para la base de datos

Por seguridad, el repositorio ya no publica credenciales reales en el codigo fuente. Antes de ejecutar el proyecto, define estas variables de entorno:

- `DB_SERVER`: nombre del servidor o instancia SQL Server
- `DB_NAME`: nombre de la base de datos. Valor sugerido: `DatabaseBDDII_Fase3`
- `DB_USERNAME`: usuario SQL. Valor sugerido: `AppStreamingUserV2`
- `DB_PASSWORD`: contrasena del login SQL Server
- `DB_ODBC_DRIVER`: driver ODBC. Valor sugerido: `SQL Server`

Ejemplo en PowerShell para la sesion actual:

```powershell
$env:DB_SERVER = "localhost"
$env:DB_NAME = "DatabaseBDDII_Fase3"
$env:DB_USERNAME = "AppStreamingUserV2"
$env:DB_PASSWORD = "ChangeThisPassword123!"
$env:DB_ODBC_DRIVER = "SQL Server"
```

Existe una plantilla de referencia en [.env.example](.env.example).

## Instalacion local

### 1. Clonar el repositorio

```powershell
git clone https://github.com/NeithanSad/EquinoxStreamOS-Grupo8.git
cd EquinoxStreamOS-Grupo8
```

### 2. Configurar SQL Server

1. Abrir SQL Server Management Studio.
2. Abrir [database_setup.sql](database_setup.sql).
3. Revisar la contrasena placeholder del login antes de ejecutar el script.
4. Ejecutar el script completo.

### 3. Crear entorno virtual

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 4. Instalar dependencias

```powershell
pip install -r requirements.txt
```

### 5. Definir variables de entorno

Usa el bloque PowerShell anterior o configura las variables a nivel de sistema.

### 6. Crear tablas internas de Django

```powershell
python manage.py migrate
```

### 7. Ejecutar el servidor

```powershell
python manage.py runserver
```

### 8. Abrir el proyecto

- `http://127.0.0.1:8000/`
- `http://127.0.0.1:8000/usuarios/`
- `http://127.0.0.1:8000/usuarios/nuevo/`
- `http://127.0.0.1:8000/playlists/nueva/`

## Estructura del proyecto

```text
Fase4BDDII/
|-- app_streaming/
|   |-- settings.py
|   |-- urls.py
|   `-- wsgi.py
|-- core/
|   |-- static/
|   |   `-- core/
|   |       |-- css/
|   |       `-- js/
|   |-- templates/
|   |   `-- core/
|   |-- services.py
|   |-- urls.py
|   `-- views.py
|-- database_setup.sql
|-- INSTALAR.md
|-- manage.py
`-- requirements.txt
```

## Rutas principales

- `/` inicio
- `/biblioteca/` biblioteca musical
- `/perfil/` perfil del usuario
- `/configuracion/` configuracion
- `/usuarios/` lista de usuarios
- `/usuarios/nuevo/` crear usuario
- `/usuarios/editar/<id>/` editar usuario
- `/usuarios/eliminar/<id>/` eliminar usuario
- `/playlists/nueva/` crear playlist

## Archivos importantes para evaluar la base de datos

- [database_setup.sql](database_setup.sql)
- [core/services.py](core/services.py)
- [core/views.py](core/views.py)
- [INSTALAR.md](INSTALAR.md)

## Notas de seguridad

- No se versionan credenciales reales.
- `.venv`, `db.sqlite3` y archivos locales no deben subirse al repositorio.
- Si cambias la contrasena del login SQL en SQL Server, debes reflejarla en `DB_PASSWORD`.

## Estado funcional esperado

Con SQL Server configurado correctamente:

- la gestion de usuarios debe operar mediante stored procedures
- la creacion de playlists debe respetar el trigger de limite para usuarios normales
- la interfaz debe cargar estilos y scripts desde `core/static/core/`

Sin SQL Server disponible, algunas vistas pueden renderizar en estado vacio porque la capa de servicios falla de forma controlada y devuelve listas vacias o mensajes de error.