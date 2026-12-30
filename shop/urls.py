from django.urls import path
from . import views

urlpatterns = [
from django.urls import path
from . import views

urlpatterns = [
    path("", views.recherche_articles, name="recherche_articles"),
    path("articles/", views.article_list, name="article_list"),
    path("article/<int:pk>/", views.article_detail, name="article_detail"),
]
    path("article/<int:pk>/", views.article_detail, name="article_detail"),
]