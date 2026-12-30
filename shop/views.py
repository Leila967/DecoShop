from django.db.models import Q
from django.db.models import F, Max, Min
from django.shortcuts import get_object_or_404, render
from .models import Article, Magasin


def recherche_articles(request):
    query = request.GET.get("q", "").strip()
    piece = request.GET.get("piece", "")
    categorie = request.GET.get("categorie", "")
    style = request.GET.get("style", "")
    type_magasin = request.GET.get("type_magasin", "")
    prix_max = request.GET.get("prix_max", "").strip()

    message = None
    articles = Article.objects.prefetch_related("offres__magasin").all()

    # RG1 : au moins 2 caractères si une recherche est saisie
    if 0 < len(query) < 2:
        message = "Veuillez saisir au moins 2 caractères pour lancer la recherche (RG1)."
        articles = Article.objects.none()
    else:
        if query:
            articles = articles.filter(
                Q(nom__icontains=query) | Q(description__icontains=query)
            )
        if piece:
            articles = articles.filter(piece=piece)
        if categorie:
            articles = articles.filter(categorie=categorie)
        if style:
            articles = articles.filter(style=style)
        if type_magasin:
            articles = articles.filter(offres__magasin__type_magasin=type_magasin)
        if prix_max:
            try:
                articles = articles.filter(offres__prix__lte=float(prix_max))
            except ValueError:
                pass

        articles = articles.distinct()

    # Préparer la meilleure offre (la moins chère, car triées par prix croissant)
    resultats = []
    for article in articles:
        meilleure_offre = article.offres.first()
        resultats.append(
            {
                "article": article,
                "meilleure_offre": meilleure_offre,
                "nb_offres": article.offres.count(),
            }
        )

    return render(
        request,
        "shop/recherche.html",
        {
            "resultats": resultats,
            "query": query,
            "piece": piece,
            "categorie": categorie,
            "style": style,
            "type_magasin": type_magasin,
            "prix_max": prix_max,
            "message": message,
            "piece_choices": Article.PIECE_CHOICES,
            "categorie_choices": Article.CATEGORIE_CHOICES,
            "style_choices": Article.STYLE_CHOICES,
            "type_choices": Magasin.TYPE_CHOICES,

        },
    )


def article_list(request):
    tri = request.GET.get("tri", "prix_asc")

    articles = Article.objects.annotate(
        prix_min=Min("offres__prix"),
        derniere_maj=Max("offres__date_mise_a_jour"),
    )

    if tri == "prix_asc":
        articles = articles.order_by(F("prix_min").asc(nulls_last=True))
    elif tri == "prix_desc":
        articles = articles.order_by(F("prix_min").desc(nulls_last=True))
    elif tri == "nom_asc":
        articles = articles.order_by("nom")
    elif tri == "nom_desc":
        articles = articles.order_by("-nom")
    elif tri == "recent":
        articles = articles.order_by(F("derniere_maj").desc(nulls_last=True))

    return render(
        request,
        "shop/liste_articles.html",
        {
            "articles": articles,
            "tri": tri,
        },
    )


def article_detail(request, pk):
    article = get_object_or_404(Article, pk=pk)
    offres = article.offres.select_related("magasin").all()  # déjà triées par prix croissant
    meilleure_offre = offres.first()

    return render(
        request,
        "shop/detail.html",
        {
            "article": article,
            "offres": offres,
            "meilleure_offre": meilleure_offre,
        },
    )