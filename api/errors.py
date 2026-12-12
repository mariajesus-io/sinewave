import logging

from django.db import IntegrityError
from django.db.models.deletion import ProtectedError
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

logger = logging.getLogger(__name__)


class Conflicto(APIException):
    status_code = 409
    default_detail = 'La operación no es válida en el estado actual.'


def exception_handler(exc, context):
    if isinstance(exc, ProtectedError):
        return Response({'detail': 'Este registro tiene operaciones asociadas y no se puede eliminar.'}, status=409)
    if isinstance(exc, IntegrityError):
        return Response({'detail': 'Los datos entran en conflicto con otro registro.'}, status=409)
    response = drf_exception_handler(exc, context)
    if response is None:
        logger.exception('Error en API', exc_info=exc)
        return Response({'detail': 'No se pudo completar la operación.'}, status=500)
    if isinstance(response.data, list):
        response.data = {'detail': response.data}
    return response
