from django.db import models

from datetime import timedelta

from django.core.validators import MinValueValidator

from django.utils import timezone


class Planta(models.Model):
    """Uma planta (ou lote de plantas iguais) cultivada na horta."""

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
    especie = models.CharField("especie", max_length=100)
    canteiro = models.CharField("canteiro", max_length=50)
    local = models.CharField(
        "local", max_length=10, choices=Local.choices, default=Local.INTERNO
    )
    quantidade = models.PositiveIntegerField(
        "quantidade", default=1, validators=[MinValueValidator(1)]
    )
    frequencia_rega_dias = models.PositiveSmallIntegerField(
        "frequencia de rega (dias)", default=2, validators=[MinValueValidator(1)]
    )
    precisa_sol = models.BooleanField("precisa de sol", default=True)
    status = models.CharField(
        "status", max_length=20, choices=Status.choices, default=Status.GERMINANDO
    )
    data_plantio = models.DateField("data de plantio")
    ultima_rega = models.DateField("ultima rega", null=True, blank=True)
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
        """Planta que ainda esta na horta (nao colhida e nao morta)."""
        return self.status not in (self.Status.COLHIDA, self.Status.MORTA)

    @property
    def precisa_de_rega(self):
        """True se a planta esta ativa e a proxima rega ja venceu."""
        if not self.esta_ativa:
            return False
        if self.ultima_rega is None:
            return True
        proxima = self.ultima_rega + timedelta(days=self.frequencia_rega_dias)
        return proxima <= timezone.localdate()

