from django.shortcuts import render, redirect
from django.contrib import messages
from core import services


# ── Vista principal / Home Dashboard ──────────────────────────────────────────
def home(request):
    return render(request, 'core/home.html')


# ── Biblioteca ────────────────────────────────────────────────────────────────
def biblioteca(request):
    return render(request, 'core/biblioteca.html')


# ── Perfil ────────────────────────────────────────────────────────────────────
def perfil(request):
    return render(request, 'core/perfil.html')


# ── Configuración ─────────────────────────────────────────────────────────────
def configuracion(request):
    return render(request, 'core/configuracion.html')


# Vista para Listar Usuarios (READ)
def lista_usuarios(request):
    # Llamamos función de base de datos
    usuarios = services.consultar_usuarios()
    
    # Pasamos la lista al contexto para que el HTML la pueda usar
    context = {
        'usuarios': usuarios
    }
    return render(request, 'core/usuarios.html', context)


# Vista para Crear un Nuevo Usuario (CREATE)
def crear_usuario(request):
    # Si el usuario presiona el botón "Guardar" en el formulario HTML (Método POST)
    if request.method == 'POST':
        id_usr = request.POST.get('idUsuario')
        nombre = request.POST.get('nombreUsuario')
        email = request.POST.get('emailUsuario')
        # Si el checkbox está marcado llega un valor, si no, es None
        tipo_susc = 1 if request.POST.get('tipoSuscripcion') else 0 

        # Ejecutamos Stored Procedure
        exito = services.insertar_usuario(id_usr, nombre, email, tipo_susc)
        
        if exito:
            messages.success(request, f"¡El usuario {nombre} fue registrado con éxito!")
            # Si sale bien, lo redirigimos a la lista de usuarios para ver el cambio
            return redirect('lista_usuarios')
        else:
            messages.error(request, "Hubo un error al registrar el usuario. Revisa la consola.")

    # Si entra por primera vez (GET), solo mostramos la página con el formulario vacío
    return render(request, 'core/crear_usuario.html')

# Vista para Editar un Usuario (UPDATE)
def editar_usuario(request, id_usuario):
    # Nota: En un proyecto real, aquí primero consultaríamos el usuario por su ID 
    # para llenar el formulario. Para simplificar, recibiremos los datos directamente.
    if request.method == 'POST':
        nombre = request.POST.get('nombreUsuario')
        email = request.POST.get('emailUsuario')
        tipo_susc = 1 if request.POST.get('tipoSuscripcion') else 0
        
        # Ojo: Tu SP de actualizar requiere la fecha. La tomaremos del formulario.
        fecha_reg = request.POST.get('fechaRegistro') 

        exito = services.actualizar_usuario(id_usuario, nombre, email, tipo_susc, fecha_reg)
        
        if exito:
            messages.success(request, f"Usuario ID {id_usuario} actualizado correctamente.")
            return redirect('lista_usuarios')
        else:
            messages.error(request, "Error al actualizar el usuario.")

    return render(request, 'core/editar_usuario.html', {'id_usuario': id_usuario})


# Vista para Eliminar un Usuario (DELETE)
def eliminar_usuario(request, id_usuario):
    # Para mayor seguridad, la eliminación debe hacerse por POST
    if request.method == 'POST':
        exito = services.eliminar_usuario(id_usuario)
        if exito:
            messages.success(request, f"Usuario ID {id_usuario} eliminado del sistema.")
        else:
            messages.error(request, "Error al eliminar el usuario.")
            
    return redirect('lista_usuarios')


# Vista para Crear Playlist y probar el Trigger de SQL Server
def nueva_playlist(request):
    if request.method == 'POST':
        id_playlist = request.POST.get('idPlaylist')
        id_usuario = request.POST.get('idUsuario')
        nombre = request.POST.get('nombrePlaylist')

        # Llamamos al service que contiene el try-except de pyodbc
        exito, mensaje = services.crear_playlist(id_playlist, id_usuario, nombre)

        if exito:
            # Si el Trigger lo permite, mensaje de éxito (verde)
            messages.success(request, mensaje)
        else:
            # Si el Trigger lo bloquea, mostramos error personalizado (rojo)
            messages.error(request, mensaje)

        # Recargamos la misma página para ver el resultado inmediatamente
        return redirect('nueva_playlist')

    return render(request, 'core/nueva_playlist.html')