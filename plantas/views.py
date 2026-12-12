
from django.db import transaction
from django.db.models import Count, ProtectedError
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import Cuidado, Especie, Planta, Usuario
from .serializers import (
    CuidadoSerializer,
    EspecieSerializer,
    PlantaSerializer,
    UsuarioSerializer,
)


def id_do_filtro(nome, valor):
    if not valor.isdigit():
        raise ValidationError({nome: f"O filtro {nome} deve ser o id numérico."})
    return int(valor)


class PlantaViewSet(viewsets.ModelViewSet):
    queryset = Planta.objects.select_related("especie", "usuario")
    serializer_class = PlantaSerializer

    def get_queryset(self):
        plantas = Planta.objects.select_related("especie", "usuario")

        # filtro ?local=interno ou ?local=externo
        local = self.request.query_params.get("local")
        if local:
            plantas = plantas.filter(local=local)

        status_planta = self.request.query_params.get("status")
        if status_planta:
            plantas = plantas.filter(status=status_planta)

        especie = self.request.query_params.get("especie")
        if especie:
            plantas = plantas.filter(especie_id=id_do_filtro("especie", especie))

        usuario = self.request.query_params.get("usuario")
        if usuario:
            plantas = plantas.filter(usuario_id=id_do_filtro("usuario", usuario))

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

        cuidado = CuidadoSerializer(data={
            "planta": planta.id,
            "tipo": Cuidado.Tipo.REGA,
            "quantidade_agua_ml": request.data.get("quantidade_agua_ml"),
            "observacao": request.data.get("observacao") or "",
        })
        cuidado.is_valid(raise_exception=True)

        with transaction.atomic():
            planta = Planta.objects.select_for_update().get(pk=planta.pk)

            if planta.ultima_rega == hoje:
                return Response(
                    {"erro": "Esta planta já foi regada hoje."},
                    status=status.HTTP_409_CONFLICT,
                )

            cuidado.save()
            planta.ultima_rega = hoje
            planta.save(update_fields=["ultima_rega", "atualizado_em"])

        return Response(
            {"planta": self.get_serializer(planta).data, "cuidado": cuidado.data},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["get"])
    def historico(self, request, pk=None):
        planta = self.get_object()
        cuidados = planta.cuidados.all()

        tipo = request.query_params.get("tipo")
        if tipo:
            cuidados = cuidados.filter(tipo=tipo)

        serializador = CuidadoSerializer(cuidados, many=True)
        return Response(serializador.data)


@api_view(["GET"])
def resumo(request):
    plantas = Planta.objects.all()
    precisam_regar = [planta for planta in plantas if planta.precisa_de_rega]

    por_especie = (
        plantas.values("especie_id", "especie__nome_popular")
        .annotate(total=Count("id"))
        .order_by("especie__nome_popular")
    )

    cuidados_por_tipo = {tipo: 0 for tipo in Cuidado.Tipo.values}
    contagem = Cuidado.objects.values_list("tipo").annotate(total=Count("id")).order_by()
    cuidados_por_tipo.update(dict(contagem))

    return Response({
        "total": plantas.count(),
        "internas": plantas.filter(local="interno").count(),
        "externas": plantas.filter(local="externo").count(),
        "precisam_regar": len(precisam_regar),
        "regadas_hoje": plantas.filter(ultima_rega=timezone.localdate()).count(),
        "por_especie": [
            {
                "especie_id": item["especie_id"],
                "especie": item["especie__nome_popular"],
                "total": item["total"],
            }
            for item in por_especie
        ],
        "cuidados": {
            "total": sum(cuidados_por_tipo.values()),
            "por_tipo": cuidados_por_tipo,
        },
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