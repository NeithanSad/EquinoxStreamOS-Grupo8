from django.urls import path
from . import views

urlpatterns = [
    # Home / Dashboard
    path('', views.home, name='home'),

    # Biblioteca, Perfil, Configuración
    path('biblioteca/', views.biblioteca, name='biblioteca'),
    path('perfil/', views.perfil, name='perfil'),
    path('configuracion/', views.configuracion, name='configuracion'),

    # Ruta para ver la lista: http://127.0.0.1:8000/usuarios/
    path('usuarios/', views.lista_usuarios, name='lista_usuarios'),

    # Ruta para el formulario: http://127.0.0.1:8000/usuarios/nuevo/
    path('usuarios/nuevo/', views.crear_usuario, name='crear_usuario'),

    # Ruta para editar usuario
    path('usuarios/editar/<int:id_usuario>/', views.editar_usuario, name='editar_usuario'),

    # Ruta para eliminar usuario
    path('usuarios/eliminar/<int:id_usuario>/', views.eliminar_usuario, name='eliminar_usuario'),

    # Ruta para nueva playlist
    path('playlists/nueva/', views.nueva_playlist, name='nueva_playlist'),
]