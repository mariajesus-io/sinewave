from django.urls import include, path
from rest_framework.routers import SimpleRouter

from .auth import LoginView, RefreshView
from .views.v0 import (CatalogoSoundShopView, EntrantesViewSet, LogoutView, MeView,
                       OpcionesView, ProductoViewSet, SalientesViewSet)

router = SimpleRouter()
router.register('productos', ProductoViewSet, basename='api-productos')
router.register('traspasos/entrantes', EntrantesViewSet, basename='api-entrantes')
router.register('traspasos/salientes', SalientesViewSet, basename='api-salientes')

urlpatterns = [
    path('auth/login/', LoginView.as_view()),
    path('auth/refresh/', RefreshView.as_view()),
    path('auth/logout/', LogoutView.as_view()),
    path('auth/me/', MeView.as_view()),
    path('opciones/', OpcionesView.as_view()),
    path('soundshop/productos/', CatalogoSoundShopView.as_view()),
    path('', include(router.urls)),
]
