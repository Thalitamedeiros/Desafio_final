from django.contrib import admin

from .models import Planta


@admin.register(Planta)
class PlantaAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "nome",
        "especie",
        "canteiro",
        "quantidade",
        "status",
        "sol_pleno",
        "data_plantio",
        "ultima_rega",
    )
    list_filter = ("status", "sol_pleno", "canteiro", "data_plantio")
    search_fields = ("nome", "especie", "canteiro")
    readonly_fields = ("criado_em", "atualizado_em")
    date_hierarchy = "data_plantio"
    list_per_page = 20

