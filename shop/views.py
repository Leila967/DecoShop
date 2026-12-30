from django.shortcuts import get_object_or_404, render
from .models import Article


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