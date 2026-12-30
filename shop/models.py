from django.contrib.auth.models import User
from django.db import models


class Magasin(models.Model):
    TYPE_CHOICES = [
        ("physique", "Magasin physique"),
        ("en_ligne", "Magasin en ligne"),
    ]

    nom = models.CharField(max_length=150)
    type_magasin = models.CharField(max_length=20, choices=TYPE_CHOICES)
    adresse = models.CharField(max_length=255, blank=True, null=True)
    site_web = models.URLField(blank=True, null=True)
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)

    def __str__(self):
        return f"{self.nom} ({self.get_type_magasin_display()})"


class Article(models.Model):
    PIECE_CHOICES = [
        ("salon", "Salon"),
        ("salon_marocain", "Salon Marocain"),
        ("chambre", "Chambre"),
        ("cuisine", "Cuisine"),
        ("salle_de_bain", "Salle de bain"),
    ]
    CATEGORIE_CHOICES = [
        ("luminaires", "Luminaires"),
        ("textiles", "Textiles"),
        ("vases", "Vases"),
        ("cadres", "Cadres"),
        ("miroirs", "Miroirs"),
    ]
    STYLE_CHOICES = [
        ("moderne", "Moderne"),
        ("boheme", "Bohème"),
        ("classique", "Classique"),
    ]

    nom = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    piece = models.CharField(max_length=30, choices=PIECE_CHOICES)
    categorie = models.CharField(max_length=30, choices=CATEGORIE_CHOICES)
    style = models.CharField(max_length=30, choices=STYLE_CHOICES)
    image_url = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.nom


class Offre(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="offres")
    magasin = models.ForeignKey(Magasin, on_delete=models.CASCADE, related_name="offres")
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    disponibilite = models.CharField(max_length=50, default="En stock")
    lien_produit = models.URLField(blank=True, null=True)
    date_mise_a_jour = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["prix"]

    def __str__(self):
        return f"{self.article.nom} - {self.magasin.nom} : {self.prix} DH"
class Favori(models.Model):
    utilisateur = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="favoris"
    )
    article = models.ForeignKey(
        Article, on_delete=models.CASCADE, related_name="favoris"
    )
    piece = models.CharField(max_length=30, choices=Article.PIECE_CHOICES)
    date_ajout = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("utilisateur", "article", "piece")

    def __str__(self):
        return f"{self.utilisateur.username} - {self.article.nom} ({self.get_piece_display()})"


class HistoriqueRecherche(models.Model):
    utilisateur = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="historique_recherches"
    )
    requete = models.CharField(max_length=255)
    piece = models.CharField(max_length=30, blank=True, null=True)
    categorie = models.CharField(max_length=30, blank=True, null=True)
    date_recherche = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_recherche"]

    def __str__(self):
        return f"{self.utilisateur.username} : {self.requete}"