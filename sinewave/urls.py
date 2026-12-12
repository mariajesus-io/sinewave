"""
URL configuration for sinewave project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
# URLs PRINCIPALES del proyecto: es lo primero que revisa Django cuando llega una petición.
# Las rutas de la tienda están en tienda/urls.py y se "incluyen" aquí.
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path, re_path
from django.views.static import serve
from api.frontend import gestion

urlpatterns = [
    path('gestion/', gestion, name='gestion-react'),
    path('api/v0/', include('api.urls_v0')),
    path('api/v1/', include('api.urls_v1')),
    path('', include('tienda.urls')),       # todas las páginas de la tienda
]

# En desarrollo, Django sirve las fotos subidas en /media/
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
if settings.DEBUG:
    urlpatterns += [re_path(r'^gestion/assets/(?P<path>.*)$', serve, {'document_root': settings.BASE_DIR / 'frontend' / 'dist' / 'assets'})]
