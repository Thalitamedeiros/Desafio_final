from django.contrib import admin
from .models import Especie, Usuario, Cuidado


@admin.register(Especie)
class EspecieAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "nome_popular",
        "nome_cientifico",
        "luminosidade",
        "rega_recomendada_dias",
    )
    list_filter = ("luminosidade",)
    search_fields = ("nome_popular", "nome_cientifico")
    ordering = ("nome_popular",)


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "nome",
        "email",
        "cidade",
        "data_cadastro",
    )
    list_filter = ("cidade",)
    search_fields = ("nome", "email", "cidade")
    ordering = ("nome",)


@admin.register(Cuidado)
class CuidadoAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "tipo",
        "planta",
        "data_hora",
        "quantidade_agua_ml",
    )
    list_filter = ("tipo", "data_hora")
    search_fields = ("planta__nome", "observacao")
    ordering = ("-data_hora",)


