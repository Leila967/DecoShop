# DecoShop

**DecoShop** est une application web Django permettant de rechercher, comparer et retrouver des articles de décoration selon la pièce, la catégorie, le style, le type de magasin et le prix.

## Fonctionnalités principales

- **Recherche et filtres avancés** : recherche par mot-clé (au moins 2 caractères), filtrage par pièce, catégorie, style, type de magasin (physique ou en ligne) et prix maximum.
- **Catalogue et tri** : tri des articles par prix croissant/décroissant, ordre alphabétique ou mise à jour la plus récente.
- **Page détail produit** (`/article/<id>/`) : affichage de la photo (`image_url`), de la description, du meilleur prix en DH, du magasin vendeur, de la disponibilité, du lien vers la page produit et d’un lien d’itinéraire Google Maps.
- **Carte des magasins** (`/carte/`) : localisation des magasins physiques et affichage sur la carte.
- **Espace utilisateur** : inscription, connexion, déconnexion.
- **Favoris par pièce** (`/favoris/`) : sauvegarde des articles préférés classés par pièce.
- **Historique des recherches** (`/historique/`) : suivi et suppression des recherches effectuées.
- **Administration Django** (`/admin/`) : gestion des articles, des magasins et des offres (prix, disponibilité, liens).

## Modèles de données

- `Article` : nom, description, pièce, catégorie, style, URL de l’image.
- `Magasin` : nom, type (physique / en ligne), adresse, site web, coordonnées GPS.
- `Offre` : liaison entre un article et un magasin avec le prix, la disponibilité, le lien produit et la date de mise à jour.
- `Favori` : articles sauvegardés par utilisateur et par pièce.
- `HistoriqueRecherche` : historique des recherches par utilisateur.

## Lancer le projet en local

1. Installer les dépendances :
   ```bash
   pip install -r requirements.txt