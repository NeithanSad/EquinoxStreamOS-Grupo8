-- ==========================================================
--   Equinox - Script Completo de Base de Datos
--   DatabaseBDDII_Fase3
--   Ejecutar en SQL Server Management Studio (SSMS)
--   como administrador (sa o Windows Auth)
-- ==========================================================

USE master;
GO

-- 1. Eliminar BD si existe y recrear limpia
IF EXISTS (SELECT name FROM sys.databases WHERE name = 'DatabaseBDDII_Fase3')
BEGIN
    ALTER DATABASE DatabaseBDDII_Fase3 SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE DatabaseBDDII_Fase3;
    PRINT '[OK] Base de datos anterior eliminada.';
END
GO

CREATE DATABASE DatabaseBDDII_Fase3;
GO
PRINT '[OK] Base de datos DatabaseBDDII_Fase3 creada.';
GO

USE DatabaseBDDII_Fase3;
GO

-- ==========================================================
-- 2. ESQUEMAS
-- ==========================================================
CREATE SCHEMA Operaciones;
GO
PRINT '[OK] Esquema Operaciones creado.';
GO

-- ==========================================================
-- 3. TABLAS
-- ==========================================================

CREATE TABLE Operaciones.Usuario (
    idUsuario       INT             NOT NULL,
    nombreUsuario   VARCHAR(100)    NOT NULL,
    emailUsuario    VARCHAR(150)    NOT NULL,
    tipoSuscripcion BIT             NOT NULL DEFAULT 0,  -- 0=Normal, 1=Premium
    fechaRegistro   DATETIME        NOT NULL DEFAULT GETDATE(),

    CONSTRAINT PK_Usuario PRIMARY KEY (idUsuario),
    CONSTRAINT UQ_Email   UNIQUE (emailUsuario)
);
GO

CREATE TABLE Operaciones.Playlist (
    idPlaylist      INT             NOT NULL,
    idUsuario       INT             NOT NULL,
    nombrePlaylist  VARCHAR(200)    NOT NULL,
    fechaCreacion   DATETIME        NOT NULL DEFAULT GETDATE(),

    CONSTRAINT PK_Playlist      PRIMARY KEY (idPlaylist),
    CONSTRAINT FK_Playlist_User FOREIGN KEY (idUsuario)
        REFERENCES Operaciones.Usuario(idUsuario)
        ON DELETE CASCADE
);
GO
PRINT '[OK] Tablas creadas.';
GO

-- ==========================================================
-- 4. LOGIN Y USUARIO DE APLICACION
-- ==========================================================

-- Crear login si no existe
IF NOT EXISTS (SELECT name FROM sys.server_principals WHERE name = 'AppStreamingUserV2')
BEGIN
    CREATE LOGIN AppStreamingUserV2 WITH PASSWORD = 'ChangeThisPassword123!',
        DEFAULT_DATABASE = DatabaseBDDII_Fase3,
        CHECK_EXPIRATION = OFF,
        CHECK_POLICY = OFF;
    PRINT '[OK] Login AppStreamingUserV2 creado.';
END
ELSE
BEGIN
    PRINT '[INFO] Login AppStreamingUserV2 ya existe. Continuando...';
END
GO

-- Crear usuario de BD y dar permisos
CREATE USER AppStreamingUserV2 FOR LOGIN AppStreamingUserV2;
GO

GRANT EXECUTE ON SCHEMA::Operaciones TO AppStreamingUserV2;
GRANT SELECT, INSERT, UPDATE, DELETE ON SCHEMA::Operaciones TO AppStreamingUserV2;
GO
PRINT '[OK] Usuario y permisos configurados.';
GO

-- ==========================================================
-- 5. STORED PROCEDURES
-- ==========================================================

-- SP: Consultar Usuarios
CREATE OR ALTER PROCEDURE Operaciones.SP_ConsultarUsuarios
AS
BEGIN
    SET NOCOUNT ON;
    SELECT idUsuario, nombreUsuario, emailUsuario, tipoSuscripcion, fechaRegistro
    FROM Operaciones.Usuario
    ORDER BY idUsuario;
END
GO

-- SP: Insertar Usuario
CREATE OR ALTER PROCEDURE Operaciones.SP_InsertarUsuario
    @ID         INT,
    @Nombre     VARCHAR(100),
    @Email      VARCHAR(150),
    @TipoSusc   BIT
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO Operaciones.Usuario (idUsuario, nombreUsuario, emailUsuario, tipoSuscripcion)
    VALUES (@ID, @Nombre, @Email, @TipoSusc);
END
GO

-- SP: Actualizar Usuario
CREATE OR ALTER PROCEDURE Operaciones.SP_ActualizarUsuario
    @ID         INT,
    @Nombre     VARCHAR(100),
    @Email      VARCHAR(150),
    @TipoSusc   BIT,
    @FechaReg   DATETIME
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE Operaciones.Usuario
    SET nombreUsuario   = @Nombre,
        emailUsuario    = @Email,
        tipoSuscripcion = @TipoSusc,
        fechaRegistro   = @FechaReg
    WHERE idUsuario = @ID;
END
GO

-- SP: Eliminar Usuario (también borra sus playlists por CASCADE)
CREATE OR ALTER PROCEDURE Operaciones.SP_EliminarUsuario
    @ID INT
AS
BEGIN
    SET NOCOUNT ON;
    DELETE FROM Operaciones.Usuario WHERE idUsuario = @ID;
END
GO

-- SP: Actualizar suscripciones caducadas (con cursor)
CREATE OR ALTER PROCEDURE Operaciones.usp_ActualizarSuscripcionesCaducadas
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @idUsr INT;
    DECLARE @fechaReg DATETIME;

    DECLARE cur_usuarios CURSOR FOR
        SELECT idUsuario, fechaRegistro
        FROM Operaciones.Usuario
        WHERE tipoSuscripcion = 1;

    OPEN cur_usuarios;
    FETCH NEXT FROM cur_usuarios INTO @idUsr, @fechaReg;

    WHILE @@FETCH_STATUS = 0
    BEGIN
        -- Degradar a Normal si el plan Premium tiene más de 1 año
        IF DATEDIFF(DAY, @fechaReg, GETDATE()) > 365
        BEGIN
            UPDATE Operaciones.Usuario
            SET tipoSuscripcion = 0
            WHERE idUsuario = @idUsr;
        END
        FETCH NEXT FROM cur_usuarios INTO @idUsr, @fechaReg;
    END

    CLOSE cur_usuarios;
    DEALLOCATE cur_usuarios;
END
GO
PRINT '[OK] Stored Procedures creados.';
GO

-- ==========================================================
-- 6. TRIGGER: Limite de playlists para usuarios Normal
-- ==========================================================
CREATE OR ALTER TRIGGER Operaciones.TR_LimitarPlaylistsNormal
ON Operaciones.Playlist
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @idUsuario      INT;
    DECLARE @tipoSusc       BIT;
    DECLARE @totalPlaylists INT;

    SELECT @idUsuario = idUsuario FROM inserted;

    SELECT @tipoSusc = tipoSuscripcion
    FROM Operaciones.Usuario
    WHERE idUsuario = @idUsuario;

    IF @tipoSusc = 0  -- Usuario Normal
    BEGIN
        SELECT @totalPlaylists = COUNT(*)
        FROM Operaciones.Playlist
        WHERE idUsuario = @idUsuario;

        IF @totalPlaylists > 3
        BEGIN
            ROLLBACK TRANSACTION;
            RAISERROR('Límite de Playlists alcanzado: los usuarios Normal solo pueden tener hasta 3 playlists.', 16, 1);
        END
    END
END
GO
PRINT '[OK] Trigger TR_LimitarPlaylistsNormal creado.';
GO

-- ==========================================================
-- 7. DATOS DE PRUEBA
-- ==========================================================
INSERT INTO Operaciones.Usuario (idUsuario, nombreUsuario, emailUsuario, tipoSuscripcion, fechaRegistro)
VALUES
    (1, 'Carlos Mendoza',  'carlos.mendoza@email.com',  1, '2024-01-15 09:00:00'),  -- Premium
    (2, 'Maria Lopez',     'maria.lopez@email.com',     0, '2024-03-22 14:30:00'),  -- Normal
    (3, 'Juan Perez',      'juan.perez@email.com',      1, '2023-06-10 08:00:00'),  -- Premium (>1 año)
    (4, 'Sofia Gutierrez', 'sofia.gutierrez@email.com', 0, '2025-11-05 11:15:00');  -- Normal
GO

-- Playlists de prueba para usuario Normal (ID 2) — máximo 3
INSERT INTO Operaciones.Playlist (idPlaylist, idUsuario, nombrePlaylist)
VALUES
    (101, 1, 'Favoritos Rock'),
    (102, 1, 'Chill Vibes'),
    (103, 2, 'Pop Hits'),
    (104, 2, 'Workout Mix'),
    (105, 2, 'Relax');
GO
PRINT '[OK] Datos de prueba insertados.';
GO

-- ==========================================================
-- 8. VERIFICACION FINAL
-- ==========================================================
PRINT '============================================';
PRINT ' VERIFICACION DEL SETUP';
PRINT '============================================';

SELECT 'Usuarios' AS Tabla, COUNT(*) AS Registros FROM Operaciones.Usuario
UNION ALL
SELECT 'Playlists', COUNT(*) FROM Operaciones.Playlist;

SELECT 
    u.idUsuario,
    u.nombreUsuario,
    CASE u.tipoSuscripcion WHEN 1 THEN 'Premium' ELSE 'Normal' END AS Suscripcion,
    COUNT(p.idPlaylist) AS TotalPlaylists
FROM Operaciones.Usuario u
LEFT JOIN Operaciones.Playlist p ON u.idUsuario = p.idUsuario
GROUP BY u.idUsuario, u.nombreUsuario, u.tipoSuscripcion
ORDER BY u.idUsuario;

PRINT '[LISTO] Base de datos configurada exitosamente.';
GO
