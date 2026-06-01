from django.contrib import admin
from django.urls import path, include 

urlpatterns = [
    path('admin/', admin.site.urls),
    # Conectamos las rutas de la app 'core' al flujo principal
    path('', include('core.urls')), 
]