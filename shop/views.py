from django.db.models import F, Max, Min
from django.shortcuts import get_object_or_404, render
from .models import Article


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