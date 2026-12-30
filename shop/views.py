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