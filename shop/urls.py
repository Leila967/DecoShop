from django.urls import path
from . import views

urlpatterns = [
    path("", views.recherche_articles, name="recherche_articles"),
    path("article/<int:pk>/", views.article_detail, name="article_detail"),
]