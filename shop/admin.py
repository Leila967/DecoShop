from django.contrib import admin
from .models import Magasin, Article, Offre


@admin.register(Magasin)
class MagasinAdmin(admin.ModelAdmin):
    list_display = ("nom", "type_magasin", "adresse")
    list_filter = ("type_magasin",)
    search_fields = ("nom", "adresse")


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("nom", "categorie", "piece", "style")
    list_filter = ("categorie", "piece", "style")
    search_fields = ("nom",)


@admin.register(Offre)
class OffreAdmin(admin.ModelAdmin):
    list_display = ("article", "magasin", "prix", "disponibilite", "date_mise_a_jour")
    list_filter = ("magasin", "disponibilite")
    search_fields = ("article__nom", "magasin__nom")