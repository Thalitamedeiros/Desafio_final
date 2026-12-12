from django.contrib import admin
from .models import Especie, Usuario, Planta, Cuidado


@admin.register(Especie)
class EspecieAdmin(admin.ModelAdmin):
    list_display = ("nome_popular", "nome_cientifico", "luminosidade", "rega_recomendada_dias")
    search_fields = ("nome_popular", "nome_cientifico")
    list_filter = ("luminosidade",)


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ("nome", "email", "cidade", "data_cadastro")
    search_fields = ("nome", "email", "cidade")
    list_filter = ("cidade", "data_cadastro")


@admin.register(Planta)
class PlantaAdmin(admin.ModelAdmin):
    list_display = ("nome", "especie", "usuario", "canteiro", "local", "status", "ultima_rega")
    search_fields = ("nome", "canteiro")
    list_filter = ("status", "local", "precisa_sol")


@admin.register(Cuidado)
class CuidadoAdmin(admin.ModelAdmin):
    list_display = ("tipo", "planta", "data_hora", "quantidade_agua_ml")
    search_fields = ("planta__nome", "observacao")
    list_filter = ("tipo", "data_hora")
    list_select_related = ("planta", "planta__especie")
