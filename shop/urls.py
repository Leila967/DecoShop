from django.urls import path
from . import views

urlpatterns = [
    path("", views.recherche_articles, name="recherche_articles"),
    path("articles/", views.article_list, name="article_list"),
    path("article/<int:pk>/", views.article_detail, name="article_detail"),
    # F1 : Auth
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    # F8 : Favoris
    path("favoris/", views.favorites_view, name="favorites"),
    path("favoris/toggle/<int:pk>/", views.toggle_favori, name="toggle_favori"),
    # F9 : Historique
    path("historique/", views.history_view, name="history"),
    path("historique/clear/", views.clear_history_view, name="clear_history"),
    path("carte/", views.carte_magasins, name="carte_magasins"),
    path("magasin/<int:magasin_id>/carte/", views.magasin_carte, name="magasin_carte"),
]