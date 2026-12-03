from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import PlantaViewSet

router = DefaultRouter()
router.register("plantas", PlantaViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
