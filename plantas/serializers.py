from datetime import timedelta
from django.utils import timezone
from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from .models import Cuidado, Especie, Planta, Usuario


REGA_MINIMA_DIAS = 1
REGA_MAXIMA_DIAS = 60
AGUA_MAXIMA_ML = 10000

TOLERANCIA_FUTURO = timedelta(minutes=5)


class EspecieSerializer(serializers.ModelSerializer):
    total_plantas = serializers.IntegerField(source="plantas.count", read_only=True)

    class Meta:
        model = Especie
        fields = [
            "id",
            "nome_popular",
            "nome_cientifico",
            "luminosidade",
            "rega_recomendada_dias",
            "total_plantas",
        ]
        read_only_fields = ["id", "total_plantas"]
        extra_kwargs = {

            "nome_cientifico": {
                "validators": [
                    UniqueValidator(
                        queryset=Especie.objects.all(),
                        lookup="iexact",
                        message="Já existe uma espécie com este nome científico.",
                    )
                ]
            }
        }

    def validate_nome_popular(self, valor):
        if len(valor) < 2:
            raise serializers.ValidationError(
                "O nome popular deve ter pelo menos 2 caracteres."
            )
        return valor

    def validate_nome_cientifico(self, valor):
        if len(valor.split()) < 2:
            raise serializers.ValidationError(
                "Informe o nome científico completo, com gênero e espécie "
                "(ex.: Ocimum basilicum)."
            )
        return valor

    def validate_rega_recomendada_dias(self, valor):
        if valor < REGA_MINIMA_DIAS or valor > REGA_MAXIMA_DIAS:
            raise serializers.ValidationError(
                f"A rega recomendada deve ser entre {REGA_MINIMA_DIAS} e "
                f"{REGA_MAXIMA_DIAS} dias."
            )
        return valor


