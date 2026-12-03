from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import PlantaViewSet, resumo

router = DefaultRouter()
router.register("plantas", PlantaViewSet)

urlpatterns = [
    path("plantas/resumo/", resumo),
    path("", include(router.urls)),
]
