{#
    base.html : gabarit de base de « Ma médiathèque ».
    Chaque page (index.html, liste.html) hérite de ce fichier et remplit
    les blocs « titre » et « contenu ».

    Les commentaires Jinja2 ne sont jamais envoyés au navigateur,
    contrairement aux commentaires HTML.
#}
<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
{# Affichage adapté aux mobiles (responsive) #}
<meta name="viewport" content="width=device-width, initial-scale=1">
    {# Titre de l'onglet : le bloc « titre » est remplaçable par chaque page
       (« Accueil » par défaut), le reste du texte est fixe #}
    <title>{% block titre %}Accueil{% endblock %} – Ma médiathèque</title>
    {# Optimisation : ouvre à l'avance la connexion vers Google Fonts #}
    <link rel="preconnect" href="https://fonts.googleapis.com">
    {# Police Bricolage Grotesque (graisses 400, 600, 800).
       display=swap : le texte reste visible pendant le chargement #}
    <link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@400;600;800&display=swap" rel="stylesheet">
    {# Feuille de style du site : static/css/style.css #}
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
{# Section courante, lue dans les paramètres d'URL de la route :
   'livres', 'cds' ou 'dvds' sur les pages de liste, chaîne vide sur l'accueil.
   « request.view_args or {} » évite une erreur quand view_args vaut None
   (par exemple sur une page d'erreur 404). #}
{% set actif = (request.view_args or {}).get('type_', '') %}
{# La section courante sert de classe CSS au <body> :
   on peut styliser chaque section avec body.livres, body.cds, body.dvds #}
<body class="{{ actif }}">
    {# ===== Barre de navigation ===== #}
    <header class="topbar"><div class="topbar-in">
    {# Nom du site, avec lien vers l'accueil #}
    <a class="brand" href="{{ url_for('accueil') }}">Ma médiathèque</a>
        <nav aria-label="Navigation principale">
        {# Lien Accueil : aria-current="page" signale la page courante
           aux lecteurs d'écran (et peut être ciblé en CSS) #}
        <a href="{{ url_for('accueil') }}"{% if request.endpoint == 'accueil' %} aria-current="page"{% endif %}>Accueil</a>
        {# Un lien par section, généré à partir de paires (clé, nom affiché).
           Pour ajouter une section : ajouter une paire ici et une entrée dans TYPES (app.py).
           - class="{{ cle }}" permet de colorer chaque lien
           - url_for('liste', type_=cle) construit /livres, /cds ou /dvds
           - aria-current n'est ajouté que si c'est la section courante #}
        {% for cle, nom in [('livres', 'Livres'), ('cds', 'CD'), ('dvds', 'DVD')] %}
        <a class="{{ cle }}" href="{{ url_for('liste', type_=cle) }}"{% if actif == cle %} aria-current="page"{% endif %}>{{ nom }}</a>
        {% endfor %}
        </nav>
    </div></header>
    {# ===== Contenu principal ===== #}
    <main class="page">
        {# Messages flash : envoyés par flash("texte", "categorie") dans app.py,
           affichés une seule fois sur la page suivante.
           Nécessitent SECRET_KEY dans la configuration de l'application.
           with_categories=true : on récupère des paires (catégorie, message). #}
        {% with messages = get_flashed_messages(with_categories=true) %}
        {# La catégorie devient une classe CSS (flash erreur, flash message...).
           role="status" : le message est annoncé par les lecteurs d'écran. #}
        {% for categorie, message in messages %}<p class="flash {{ categorie }}" role="status">{{ message }}</p>{% endfor %}
        {% endwith %}
        {# Emplacement du contenu propre à chaque page enfant #}
        {% block contenu %}{% endblock %}
    </main>
</body>
</html>
