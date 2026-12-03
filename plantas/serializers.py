from django.utils import timezone
from rest_framework import serializers

from .models import Planta


class PlantaSerializer(serializers.ModelSerializer):
    precisa_de_rega = serializers.ReadOnlyField()

    class Meta:
        model = Planta
        fields = [
            "id",
            "nome",
            "especie",
            "canteiro",
            "local",
            "quantidade",
            "frequencia_rega_dias",
            "precisa_sol",
            "status",
            "data_plantio",
            "ultima_rega",
            "precisa_de_rega",
            "criado_em",
            "atualizado_em",
        ]
        read_only_fields = ["id", "criado_em", "atualizado_em"]

    def validate_frequencia_rega_dias(self, valor):
        if valor < 1 or valor > 60:
            raise serializers.ValidationError("A frequência de rega deve ser entre 1 e 60 dias.")
        return valor

    def validate_ultima_rega(self, valor):
        if valor and valor > timezone.localdate():
            raise serializers.ValidationError("A data da última rega não pode estar no futuro.")
        return valor
