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


class UsuarioSerializer(serializers.ModelSerializer):
    total_plantas = serializers.IntegerField(source="plantas.count", read_only=True)

    class Meta:
        model = Usuario
        fields = [
            "id",
            "nome",
            "email",
            "cidade",
            "data_cadastro",
            "total_plantas",
        ]
        read_only_fields = ["id", "data_cadastro", "total_plantas"]
        extra_kwargs = {
            "email": {
                "validators": [
                    UniqueValidator(
                        queryset=Usuario.objects.all(),
                        lookup="iexact",
                        message="Já existe um usuário cadastrado com este e-mail.",
                    )
                ],
                "error_messages": {"invalid": "Informe um e-mail válido."},
            }
        }

    def validate_nome(self, valor):
        if len(valor) < 3:
            raise serializers.ValidationError(
                "O nome deve ter pelo menos 3 caracteres."
            )
        return valor

    def validate_email(self, valor):
        return valor.lower()

    def validate_cidade(self, valor):
        if len(valor) < 2:
            raise serializers.ValidationError(
                "A cidade deve ter pelo menos 2 caracteres."
            )
        return valor


class CuidadoSerializer(serializers.ModelSerializer):
    planta_nome = serializers.CharField(source="planta.nome", read_only=True)
    tipo_display = serializers.CharField(source="get_tipo_display", read_only=True)

    class Meta:
        model = Cuidado
        fields = [
            "id",
            "planta",
            "planta_nome",
            "tipo",
            "tipo_display",
            "data_hora",
            "observacao",
            "quantidade_agua_ml",
        ]
        read_only_fields = ["id", "planta_nome", "tipo_display"]
        extra_kwargs = {
            "planta": {
                "error_messages": {
                    "does_not_exist": "A planta informada (id {pk_value}) não existe.",
                    "incorrect_type": "O id da planta deve ser um número inteiro.",
                    "required": "Informe a planta que recebeu o cuidado.",
                    "null": "Informe a planta que recebeu o cuidado.",
                }
            }
        }

    def validate_data_hora(self, valor):
        if valor > timezone.now() + TOLERANCIA_FUTURO:
            raise serializers.ValidationError(
                "A data e hora do cuidado não pode estar no futuro."
            )
        return valor

    def validate_quantidade_agua_ml(self, valor):
        if valor is not None and (valor < 1 or valor > AGUA_MAXIMA_ML):
            raise serializers.ValidationError(
                f"A quantidade de água deve ser entre 1 e {AGUA_MAXIMA_ML} ml."
            )
        return valor

    def validate(self, dados):
        tipo = dados.get("tipo", getattr(self.instance, "tipo", None))
        planta = dados.get("planta", getattr(self.instance, "planta", None))
        data_hora = dados.get("data_hora", getattr(self.instance, "data_hora", None))
        agua = dados.get(
            "quantidade_agua_ml", getattr(self.instance, "quantidade_agua_ml", None)
        )

        if agua is not None and tipo != Cuidado.Tipo.REGA:
            raise serializers.ValidationError(
                {"quantidade_agua_ml": "A quantidade de água só pode ser informada em cuidados do tipo rega."}
            )

        if planta and data_hora:
            dia_cuidado = timezone.localtime(data_hora).date()
            if dia_cuidado < planta.data_plantio:
                raise serializers.ValidationError(
                    {"data_hora": "O cuidado não pode ser anterior à data de plantio da planta."}
                )
        return dados


class PlantaSerializer(serializers.ModelSerializer):
    precisa_de_rega = serializers.ReadOnlyField()
    especie_id = serializers.PrimaryKeyRelatedField(
        source="especie",
        queryset=Especie.objects.all(),
        required=False,
        allow_null=True,
        error_messages={
            "does_not_exist": "A espécie informada (id {pk_value}) não existe.",
            "incorrect_type": "O id da espécie deve ser um número inteiro.",
        },
    )
    usuario_id = serializers.PrimaryKeyRelatedField(
        source="usuario",
        queryset=Usuario.objects.all(),
        required=False,
        allow_null=True,
        error_messages={
            "does_not_exist": "O usuário informado (id {pk_value}) não existe.",
            "incorrect_type": "O id do usuário deve ser um número inteiro.",
        },
    )

    especie = EspecieSerializer(read_only=True)
    usuario = UsuarioSerializer(read_only=True)

    class Meta:
        model = Planta
        fields = [
            "id",
            "nome",
            "especie_id",
            "especie",
            "usuario_id",
            "usuario",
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
        if valor < REGA_MINIMA_DIAS or valor > REGA_MAXIMA_DIAS:
            raise serializers.ValidationError(
                f"A frequência de rega deve ser entre {REGA_MINIMA_DIAS} e "
                f"{REGA_MAXIMA_DIAS} dias."
            )
        return valor

    def validate_data_plantio(self, valor):
        if valor > timezone.localdate():
            raise serializers.ValidationError(
                "A data de plantio não pode estar no futuro."
            )
        return valor

    def validate_ultima_rega(self, valor):
        if valor and valor > timezone.localdate():
            raise serializers.ValidationError(
                "A data da última rega não pode estar no futuro."
            )
        return valor

    def validate(self, dados):
        data_plantio = dados.get(
            "data_plantio", getattr(self.instance, "data_plantio", None)
        )
        ultima_rega = dados.get(
            "ultima_rega", getattr(self.instance, "ultima_rega", None)
        )
        if ultima_rega and data_plantio and ultima_rega < data_plantio:
            raise serializers.ValidationError(
                {"ultima_rega": "A última rega não pode ser anterior à data de plantio."}
            )
        return dados
