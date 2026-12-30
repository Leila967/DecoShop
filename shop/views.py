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
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import F, Max, Min, Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import RegisterForm
from .models import Article, Favori, HistoriqueRecherche


# --- F1 : Inscription, Connexion, Déconnexion ---
def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("article_list")
    else:
        form = RegisterForm()
    return render(request, "shop/register.html", {"form": form})


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect("article_list")
    else:
        form = AuthenticationForm()
    return render(request, "shop/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("article_list")


# --- F7 : Liste + Recherche + Enregistrement Historique (F9) + Tri ---
def article_list(request):
    q = request.GET.get("q", "").strip()
    piece = request.GET.get("piece", "").strip()
    categorie = request.GET.get("categorie", "").strip()
    tri = request.GET.get("tri", "prix_asc")

    articles = Article.objects.annotate(
        prix_min=Min("offres__prix"),
        derniere_maj=Max("offres__date_mise_a_jour"),
    )

    if q:
        articles = articles.filter(Q(nom__icontains=q) | Q(description__icontains=q))
    if piece:
        articles = articles.filter(piece=piece)
    if categorie:
        articles = articles.filter(categorie=categorie)

    # Enregistrer la recherche dans l'historique si l'utilisateur est connecté
    if request.user.is_authenticated and (q or piece or categorie):
        HistoriqueRecherche.objects.create(
            utilisateur=request.user,
            requete=q or "(filtre)",
            piece=piece or None,
            categorie=categorie or None,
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
            "q": q,
        },
    )


def article_detail(request, pk):
    article = get_object_or_404(Article, pk=pk)
    offres = article.offres.select_related("magasin").all()
    meilleure_offre = offres.first()
    est_favori = False
    if request.user.is_authenticated:
        est_favori = Favori.objects.filter(
            utilisateur=request.user, article=article
        ).exists()

    return render(
        request,
        "shop/detail.html",
        {
            "article": article,
            "offres": offres,
            "meilleure_offre": meilleure_offre,
            "est_favori": est_favori,
        },
    )


# --- F8 : Favoris par pièce ---
@login_required(login_url="login")
def toggle_favori(request, pk):
    article = get_object_or_404(Article, pk=pk)
    piece = request.POST.get("piece", article.piece)
    favori, created = Favori.objects.get_or_create(
        utilisateur=request.user,
        article=article,
        piece=piece,
    )
    if not created:
        favori.delete()
    return redirect(request.META.get("HTTP_REFERER", "favorites"))


@login_required(login_url="login")
def favorites_view(request):
    favoris = Favori.objects.filter(utilisateur=request.user).select_related("article")
    favoris_par_piece = {}
    for fav in favoris:
        label_piece = fav.get_piece_display()
        favoris_par_piece.setdefault(label_piece, []).append(fav)

    return render(
        request,
        "shop/favorites.html",
        {"favoris_par_piece": favoris_par_piece},
    )


# --- F9 : Historique des recherches ---
@login_required(login_url="login")
def history_view(request):
    historique = HistoriqueRecherche.objects.filter(utilisateur=request.user)
    return render(request, "shop/history.html", {"historique": historique})


@login_required(login_url="login")
def clear_history_view(request):
    if request.method == "POST":
        HistoriqueRecherche.objects.filter(utilisateur=request.user).delete()
    return redirect("history")
def carte_magasins(request):
    magasins = list(
        Magasin.objects.filter(
            type_magasin="physique",
            latitude__isnull=False,
            longitude__isnull=False,
        ).values("id", "nom", "adresse", "site_web", "latitude", "longitude")
    )
    return render(
        request,
        "shop/carte_itineraire.html",
        {
            "magasins": magasins,
        },
    )


def magasin_carte(request, magasin_id):
    magasin = get_object_or_404(Magasin, id=magasin_id)
    magasins = list(
        Magasin.objects.filter(
            type_magasin="physique",
            latitude__isnull=False,
            longitude__isnull=False,
        ).values("id", "nom", "adresse", "site_web", "latitude", "longitude")
    )
    return render(
        request,
        "shop/carte_itineraire.html",
        {
            "magasin_selectionne": magasin,
            "magasins": magasins,
        },
    )