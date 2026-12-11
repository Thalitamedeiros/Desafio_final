
from django.db import models
from datetime import timedelta
from django.core.validators import MinValueValidator
from django.utils import timezone


class Especie(models.Model):

    class Luminosidade(models.TextChoices):
        SOL_PLENO = "sol_pleno", "Sol pleno"
        MEIA_SOMBRA = "meia_sombra", "Meia-sombra"
        SOMBRA = "sombra", "Sombra"

    nome_popular = models.CharField(max_length=80)
    nome_cientifico = models.CharField(max_length=120, unique=True)
    luminosidade = models.CharField(
        max_length=20,
        choices=Luminosidade.choices
    )
    rega_recomendada_dias = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    class Meta:
        ordering = ["nome_popular"]
        verbose_name = "espécie"
        verbose_name_plural = "espécies"

    def __str__(self):
        return self.nome_popular


class Usuario(models.Model):

    nome = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    cidade = models.CharField(max_length=80)
    data_cadastro = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "usuário"
        verbose_name_plural = "usuários"

    def __str__(self):
        return self.nome


class Planta(models.Model):

    class Status(models.TextChoices):
        GERMINANDO = "germinando", "Germinando"
        CRESCENDO = "crescendo", "Crescendo"
        PRONTA_COLHEITA = "pronta_colheita", "Pronta para colheita"
        COLHIDA = "colhida", "Colhida"
        MORTA = "morta", "Morta"

    class Local(models.TextChoices):
        INTERNO = "interno", "Interno"
        EXTERNO = "externo", "Externo"

    nome = models.CharField("nome", max_length=100)

    especie = models.ForeignKey(
        Especie,
        on_delete=models.PROTECT,
        related_name="plantas",
        null=True,
        blank=True
    )

    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        related_name="plantas",
        null=True,
        blank=True
)
    canteiro = models.CharField("canteiro", max_length=50)

    local = models.CharField(
        "local",
        max_length=10,
        choices=Local.choices,
        default=Local.INTERNO
    )

    quantidade = models.PositiveIntegerField(
        "quantidade",
        default=1,
        validators=[MinValueValidator(1)]
    )

    frequencia_rega_dias = models.PositiveSmallIntegerField(
        "frequencia de rega (dias)",
        default=2,
        validators=[MinValueValidator(1)]
    )

    precisa_sol = models.BooleanField("precisa de sol", default=True)

    status = models.CharField(
        "status",
        max_length=20,
        choices=Status.choices,
        default=Status.GERMINANDO
    )

    data_plantio = models.DateField("data de plantio")

    ultima_rega = models.DateField(
        "ultima rega",
        null=True,
        blank=True
    )

    criado_em = models.DateTimeField("criado em", auto_now_add=True)
    atualizado_em = models.DateTimeField("atualizado em", auto_now=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "planta"
        verbose_name_plural = "plantas"

    def __str__(self):
        return f"{self.nome} ({self.especie}) - canteiro {self.canteiro}"

    @property
    def esta_ativa(self):
        return self.status not in (
            self.Status.COLHIDA,
            self.Status.MORTA
        )

    @property
    def precisa_de_rega(self):
        if not self.esta_ativa:
            return False

        if self.ultima_rega is None:
            return True

        proxima = self.ultima_rega + timedelta(
            days=self.frequencia_rega_dias
        )

        return proxima <= timezone.localdate()


class Cuidado(models.Model):

    class Tipo(models.TextChoices):
        REGA = "rega", "Rega"
        ADUBACAO = "adubacao", "Adubação"
        PODA = "poda", "Poda"
        TROCA_VASO = "troca_vaso", "Troca de vaso"

    tipo = models.CharField(
        max_length=20,
        choices=Tipo.choices
    )

    data_hora = models.DateTimeField(default=timezone.now)

    observacao = models.CharField(
        max_length=200,
        blank=True
    )

    quantidade_agua_ml = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    planta = models.ForeignKey(
        Planta,
        on_delete=models.CASCADE,
        related_name="cuidados"
    )

    class Meta:
        ordering = ["-data_hora"]
        verbose_name = "cuidado"
        verbose_name_plural = "cuidados"

    def __str__(self):
        return f"{self.get_tipo_display()} - {self.planta.nome}"

