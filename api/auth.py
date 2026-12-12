from django.contrib.auth import get_user_model
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied
from rest_framework.throttling import AnonRateThrottle
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer, TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


def comprobar_rol(user, externo):
    socio = getattr(user, 'integracion', None)
    autorizado = bool(socio and socio.activo and not user.is_staff) if externo else bool(user.is_staff and not socio)
    if not user.is_active or not autorizado:
        raise PermissionDenied('La cuenta no tiene permiso para esta versión de la API.')


class LoginThrottle(AnonRateThrottle):
    scope = 'login'


class LoginSerializer(TokenObtainPairSerializer):
    externo = False

    @classmethod
    def get_token(cls, user):
        comprobar_rol(user, cls.externo)
        return super().get_token(user)


class LoginExternoSerializer(LoginSerializer):
    externo = True


class RefreshSerializer(TokenRefreshSerializer):
    externo = False

    def validate(self, attrs):
        token = RefreshToken(attrs['refresh'])
        user = get_user_model().objects.filter(pk=token.get('user_id')).first()
        if not user:
            raise AuthenticationFailed('La cuenta ya no existe.')
        comprobar_rol(user, self.externo)
        return super().validate(attrs)


class RefreshExternoSerializer(RefreshSerializer):
    externo = True


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer
    throttle_classes = [LoginThrottle]


class LoginExternoView(LoginView):
    serializer_class = LoginExternoSerializer


class RefreshView(TokenRefreshView):
    serializer_class = RefreshSerializer


class RefreshExternoView(RefreshView):
    serializer_class = RefreshExternoSerializer
