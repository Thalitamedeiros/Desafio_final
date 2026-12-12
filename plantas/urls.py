from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CuidadoViewSet,
    EspecieViewSet,
    PlantaViewSet,
    UsuarioViewSet,
    resumo,
)

router = DefaultRouter()
router.register("plantas", PlantaViewSet)
router.register("especies", EspecieViewSet)
router.register("usuarios", UsuarioViewSet)
router.register("cuidados", CuidadoViewSet)

urlpatterns = [
    path("plantas/resumo/", resumo),
    path("", include(router.urls)),
]