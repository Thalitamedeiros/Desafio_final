
from django.db.models import ProtectedError
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .models import Cuidado, Especie, Planta, Usuario
from .serializers import (
    CuidadoSerializer,
    EspecieSerializer,
    PlantaSerializer,
    UsuarioSerializer,
)

class PlantaViewSet(viewsets.ModelViewSet):
    queryset = Planta.objects.all()
    serializer_class = PlantaSerializer

    def get_queryset(self):
        plantas = Planta.objects.all()

        # filtro ?local=interno ou ?local=externo
        local = self.request.query_params.get("local")
        if local:
            plantas = plantas.filter(local=local)

        # filtro ?precisa_regar=true ou ?precisa_regar=false
        precisa_regar = self.request.query_params.get("precisa_regar")
        if precisa_regar == "true":
            ids = [planta.id for planta in plantas if planta.precisa_de_rega]
            plantas = plantas.filter(id__in=ids)
        elif precisa_regar == "false":
            ids = [planta.id for planta in plantas if not planta.precisa_de_rega]
            plantas = plantas.filter(id__in=ids)

        return plantas

    @action(detail=True, methods=["post"])
    def regar(self, request, pk=None):
        planta = self.get_object()
        hoje = timezone.localdate()

        if not planta.esta_ativa:
            return Response(
                {"erro": "Não é possível regar uma planta colhida ou morta."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if planta.ultima_rega == hoje:
            return Response(
                {"erro": "Esta planta já foi regada hoje."},
                status=status.HTTP_409_CONFLICT,
            )

        planta.ultima_rega = hoje
        planta.save()
        serializador = self.get_serializer(planta)
        return Response(serializador.data)


@api_view(["GET"])
def resumo(request):
    plantas = Planta.objects.all()
    precisam_regar = [planta for planta in plantas if planta.precisa_de_rega]

    return Response({
        "total": plantas.count(),
        "internas": plantas.filter(local="interno").count(),
        "externas": plantas.filter(local="externo").count(),
        "precisam_regar": len(precisam_regar),
    })
  

class EspecieViewSet(viewsets.ModelViewSet):
    queryset = Especie.objects.all()
    serializer_class = EspecieSerializer

    def destroy(self, request, *args, **kwargs):
        especie = self.get_object()
        try:
            especie.delete()
        except ProtectedError:
            return Response(
                {"erro": "Esta espécie não pode ser apagada porque ainda tem plantas cadastradas."},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class UsuarioViewSet(viewsets.ModelViewSet):
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer

    def destroy(self, request, *args, **kwargs):
        usuario = self.get_object()
        try:
            usuario.delete()
        except ProtectedError:
            return Response(
                {"erro": "Este usuário não pode ser apagado porque ainda tem plantas cadastradas."},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)

class CuidadoViewSet(viewsets.ModelViewSet):
    queryset = Cuidado.objects.all()
    serializer_class = CuidadoSerializer