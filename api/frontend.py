from django.conf import settings
from django.http import FileResponse, HttpResponse


def gestion(request):
    index = settings.BASE_DIR / 'frontend' / 'dist' / 'index.html'
    if not index.is_file():
        return HttpResponse('Primero ejecuta npm ci y npm run build dentro de frontend/.', status=503, content_type='text/plain; charset=utf-8')
    return FileResponse(index.open('rb'), content_type='text/html; charset=utf-8')
