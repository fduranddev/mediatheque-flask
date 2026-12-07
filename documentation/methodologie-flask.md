# Méthodologie : concevoir une application Flask avant de générer du code

> Principe : **on conçoit sur papier (ou en Markdown), on valide, puis seulement on code.**
> Chaque section ci-dessous produit un livrable à remplir avant de passer à la suivante.

---

## 0. Vue d'ensemble du processus

| Phase | Livrable | Question à laquelle on répond |
|---|---|---|
| 1. Cadrage | Fiche projet + user stories | Que doit faire l'application ? |
| 2. Données | Schéma des tables + choix SQLite/PostgreSQL | Quelles données, où les stocker ? |
| 3. Navigation | Arborescence des menus | Comment l'utilisateur circule-t-il ? |
| 4. Actions | Matrice CRUD par menu (routes) | Quelles actions sur chaque écran ? |
| 5. Interface | Maquettes + choix Tailwind + fond d'écran | À quoi ça ressemble ? |
| 6. Architecture | Arborescence du projet | Où range-t-on le code ? |
| 7. Réalisation | Plan par tranches verticales | Dans quel ordre on construit ? |
| 8. Qualité | Tests + déploiement | Comment on vérifie et on livre ? |

---

## 1. Cadrage du besoin

### Fiche projet (à remplir)

```text
Nom du projet      :
Objectif en 1 phrase :
Utilisateurs       : (moi seul / équipe / public)
Authentification   : (oui / non)
Volume de données  : (dizaines / milliers / millions de lignes)
Hébergement prévu  : (local / VPS / cloud)
```

### User stories

Format : *« En tant que [rôle], je veux [action] afin de [bénéfice]. »*

Exemple (gestion de bibliothèque) :
- En tant qu'utilisateur, je veux ajouter un livre afin de l'inventorier.
- En tant qu'utilisateur, je veux filtrer les livres par catégorie afin de les retrouver vite.
- En tant qu'utilisateur, je veux marquer un livre comme prêté afin de suivre mes prêts.

---

## 2. Base de données : SQLite ou PostgreSQL

| Critère | SQLite | PostgreSQL |
|---|---|---|
| Installation | Aucune (un fichier `.db`) | Serveur à installer ou conteneur Docker |
| Idéal pour | Prototype, apprentissage, appli personnelle | Production, plusieurs utilisateurs |
| Écritures concurrentes | Limitées | Excellentes |
| Types avancés (JSONB, tableaux, recherche plein texte) | Limités | Complets |
| `ALTER TABLE` | Limité (mode batch nécessaire) | Complet |
| Sauvegarde | Copier le fichier | `pg_dump` |

**Règle de décision :**
- Appli perso / apprentissage / démo → **SQLite**.
- Plusieurs utilisateurs simultanés, déploiement serveur, évolutions de schéma fréquentes → **PostgreSQL**.
- Dans le doute : coder avec **SQLAlchemy** et ne changer que `DATABASE_URL`.

```ini
# SQLite
DATABASE_URL=sqlite:///app.db

# PostgreSQL
DATABASE_URL=postgresql+psycopg2://utilisateur:motdepasse@localhost:5432/nom_base
```

### Conception du modèle de données (à remplir avant tout code)

Pour chaque table : nom, colonnes, types, contraintes, relations.

```text
Table : livre
  id            INTEGER   PK
  titre         VARCHAR(200)  NOT NULL
  isbn          VARCHAR(20)   UNIQUE
  annee         INTEGER
  etagere       VARCHAR(50)
  auteur_id     INTEGER   FK -> auteur.id
  categorie_id  INTEGER   FK -> categorie.id
  cree_le       DATETIME  DEFAULT now

Table : auteur
  id, nom, prenom

Table : categorie
  id, libelle
```

Relations : un auteur → plusieurs livres (1-N) ; une catégorie → plusieurs livres (1-N).
Outil de schéma gratuit : <https://dbdiagram.io>.

Points d'attention : clés étrangères, `ON DELETE` (que devient un livre si on supprime son auteur ?), index sur les colonnes filtrées, valeurs uniques.

---

## 3. Les menus (arborescence de navigation)

À dessiner **avant** de créer les templates.

```text
Barre de navigation
├── Accueil            /                  (tableau de bord : compteurs, derniers ajouts)
├── Livres             /livres            (liste + recherche + filtres)
├── Auteurs            /auteurs
├── Catégories         /categories
└── (si authentification)
    ├── Connexion      /connexion
    └── Déconnexion    /deconnexion
```

Règles :
- Un menu principal = une entité = un blueprint Flask.
- 5 à 7 entrées maximum.
- Mettre en évidence le menu actif (`request.endpoint` dans Jinja).

---

## 4. Les actions : CRUD par menu

### Matrice CRUD (modèle à dupliquer pour chaque menu)

**Menu : Livres**

| Action | Méthode | URL | Template | Résultat |
|---|---|---|---|---|
| **R**ead (liste) | GET | `/livres` | `livres/liste.html` | Tableau paginé + recherche |
| **R**ead (détail) | GET | `/livres/<id>` | `livres/detail.html` | Fiche d'un livre |
| **C**reate (formulaire) | GET | `/livres/nouveau` | `livres/formulaire.html` | Formulaire vide |
| **C**reate (envoi) | POST | `/livres/nouveau` | — | Enregistre puis redirige vers la liste |
| **U**pdate (formulaire) | GET | `/livres/<id>/modifier` | `livres/formulaire.html` | Formulaire prérempli |
| **U**pdate (envoi) | POST | `/livres/<id>/modifier` | — | Met à jour puis redirige |
| **D**elete | POST | `/livres/<id>/supprimer` | (modale de confirmation) | Supprime puis redirige |

Répéter le même tableau pour **Auteurs** et **Catégories**.

Règles à fixer dès la conception :
- Toute modification passe par **POST** (jamais un `GET` qui supprime).
- Après un POST réussi : **redirection** (pattern Post/Redirect/Get) + message `flash`.
- Validation côté serveur (Flask-WTF) : champs obligatoires, longueurs, unicité.
- Suppression : confirmation obligatoire.

---

## 5. Interface : HTML, Tailwind CSS et fond d'écran

### 5.1 Structure des templates (Jinja2)

```text
templates/
├── base.html              # squelette commun (head, navbar, flash, footer)
├── partials/
│   ├── _navbar.html
│   ├── _flash.html
│   └── _pagination.html
├── accueil.html
└── livres/
    ├── liste.html
    ├── detail.html
    └── formulaire.html    # partagé entre création et modification
```

### 5.2 Installer Tailwind CSS

**Option A, prototype rapide (CDN, aucune installation) :**

```html
<script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
```

**Option B, production (CSS compilé, léger) : CLI autonome ou npm :**

```bash
npm install tailwindcss @tailwindcss/cli
# fichier source : static/src/input.css  →  contient : @import "tailwindcss";
npx @tailwindcss/cli -i ./app/static/src/input.css -o ./app/static/css/styles.css --watch
```

Puis dans `base.html` : `<link rel="stylesheet" href="{{ url_for('static', filename='css/styles.css') }}">`

### 5.3 Squelette `base.html`

```html
<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}Mon application{% endblock %}</title>
  <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
</head>

<body class="min-h-screen bg-cover bg-fixed bg-center text-slate-100"
      style="background-image: url('{{ url_for('static', filename='img/fond.jpg') }}')">

  <!-- Voile sombre pour la lisibilité -->
  <div class="min-h-screen bg-slate-900/70 backdrop-blur-sm">

    {% include "partials/_navbar.html" %}

    <main class="mx-auto max-w-6xl px-4 py-8">
      {% include "partials/_flash.html" %}
      {% block content %}{% endblock %}
    </main>

  </div>
</body>
</html>
```

### 5.4 Composants Tailwind utiles

```html
<!-- Navbar -->
<nav class="bg-slate-900/80 backdrop-blur border-b border-white/10">
  <div class="mx-auto flex max-w-6xl items-center gap-6 px-4 py-3">
    <a href="/" class="text-lg font-bold">📚 MaBibli</a>
    <a href="/livres" class="hover:text-sky-400">Livres</a>
    <a href="/auteurs" class="hover:text-sky-400">Auteurs</a>
    <a href="/categories" class="hover:text-sky-400">Catégories</a>
  </div>
</nav>

<!-- Carte -->
<div class="rounded-2xl bg-white/10 p-6 shadow-xl ring-1 ring-white/20 backdrop-blur">…</div>

<!-- Boutons -->
<a class="rounded-lg bg-sky-500 px-4 py-2 font-medium text-white hover:bg-sky-400">Ajouter</a>
<button class="rounded-lg bg-rose-600 px-3 py-1.5 text-sm text-white hover:bg-rose-500">Supprimer</button>

<!-- Champ de formulaire -->
<input class="w-full rounded-lg border border-white/20 bg-white/10 px-3 py-2
              placeholder-slate-300 focus:outline-none focus:ring-2 focus:ring-sky-400">

<!-- Tableau -->
<table class="w-full overflow-hidden rounded-xl bg-white/10 text-left">
  <thead class="bg-slate-900/60 text-xs uppercase"><tr><th class="px-4 py-3">Titre</th>…</tr></thead>
  <tbody class="divide-y divide-white/10">…</tbody>
</table>
```

### 5.5 Un fond d'écran sympa

**Piste 1, photo libre de droits** (à placer dans `static/img/fond.jpg`, largeur 1920 px, poids < 400 Ko) :
- <https://unsplash.com> : mots-clés `library`, `bookshelf`, `workspace`, `mountain fog`
- <https://www.pexels.com>
- <https://pixabay.com>

**Piste 2, dégradé CSS pur (aucune image, ultra léger) :**

```html
<body class="min-h-screen bg-gradient-to-br from-indigo-900 via-purple-900 to-slate-900 text-slate-100">
```

**Piste 3, dégradé « aurore » animé :**

```css
body {
  background: linear-gradient(-45deg, #1e1b4b, #4c1d95, #0c4a6e, #064e3b);
  background-size: 400% 400%;
  animation: aurore 18s ease infinite;
}
@keyframes aurore {
  0%   { background-position: 0% 50%; }
  50%  { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}
```

**Piste 4, motifs SVG :** <https://heropatterns.com>, <https://www.svgbackgrounds.com>.

Conseils : toujours un **voile sombre** (`bg-slate-900/70`) derrière le contenu pour garder un bon contraste ; vérifier la lisibilité sur mobile.

---

## 6. Architecture du projet

Pattern **Application Factory** + **Blueprints** (un blueprint par menu).

```text
monapp/
├── app/
│   ├── __init__.py          # create_app()
│   ├── extensions.py        # db, migrate, csrf, login_manager
│   ├── models.py            # Livre, Auteur, Categorie
│   ├── forms.py             # formulaires Flask-WTF
│   ├── main/                # blueprint accueil
│   ├── livres/              # blueprint : routes.py (CRUD)
│   ├── auteurs/
│   ├── categories/
│   ├── templates/
│   └── static/
│       ├── css/
│       ├── img/             # fond.jpg, logo
│       └── src/input.css    # source Tailwind
├── migrations/              # Flask-Migrate (Alembic)
├── tests/
├── config.py
├── .env                     # secrets (jamais commité)
├── .gitignore
├── requirements.txt
└── wsgi.py
```

Mise en place :

```bash
python -m venv .venv
source .venv/bin/activate            # Windows : .venv\Scripts\activate
pip install flask flask-sqlalchemy flask-migrate flask-wtf python-dotenv
pip install psycopg2-binary          # uniquement si PostgreSQL
pip freeze > requirements.txt
```

---

## 7. Plan de réalisation (tranches verticales)

Construire **une fonctionnalité complète à la fois**, pas toutes les couches séparément.

- [ ] **Étape 0** : environnement, `git init`, `.gitignore`, `config.py`, factory qui démarre
- [ ] **Étape 1** : `base.html` + navbar + fond d'écran + page d'accueil
- [ ] **Étape 2** : modèle `Categorie` + migration + CRUD complet (le plus simple, sert de modèle)
- [ ] **Étape 3** : modèle `Auteur` + CRUD complet
- [ ] **Étape 4** : modèle `Livre` (clés étrangères) + CRUD complet
- [ ] **Étape 5** : recherche, filtres, pagination
- [ ] **Étape 6** : messages flash, pages d'erreur 404/500, confirmations de suppression
- [ ] **Étape 7** : authentification (si prévue)
- [ ] **Étape 8** : tests `pytest`
- [ ] **Étape 9** : déploiement

Pour chaque étape : modèle → migration → route → template → formulaire → test → **commit**.

Commandes de migration :

```bash
flask --app wsgi db init                    # une seule fois
flask --app wsgi db migrate -m "ajout livre"
flask --app wsgi db upgrade
```

---

## 8. Tests et déploiement (résumé)

- **Tests** : `pytest` + base SQLite en mémoire (`sqlite:///:memory:`) ; tester chaque route CRUD (200, redirection, erreurs de validation).
- **Production** : Gunicorn derrière Nginx/Caddy en HTTPS, `SECRET_KEY` forte en variable d'environnement, `flask db upgrade` à chaque déploiement, sauvegardes de la base.
- **Docker (optionnel)** : `docker-compose` avec un service `web` et un service `postgres`.

---

## 9. Documentations utiles

### Flask et écosystème
| Sujet | Lien |
|---|---|
| Flask (officiel) | <https://flask.palletsprojects.com> |
| Tutoriel officiel Flask | <https://flask.palletsprojects.com/tutorial/> |
| Jinja2 (templates) | <https://jinja.palletsprojects.com> |
| Flask-SQLAlchemy | <https://flask-sqlalchemy.readthedocs.io> |
| SQLAlchemy 2.x | <https://docs.sqlalchemy.org> |
| Flask-Migrate | <https://flask-migrate.readthedocs.io> |
| Alembic | <https://alembic.sqlalchemy.org> |
| Flask-WTF (formulaires, CSRF) | <https://flask-wtf.readthedocs.io> |
| Flask-Login | <https://flask-login.readthedocs.io> |
| Werkzeug (hachage de mots de passe) | <https://werkzeug.palletsprojects.com> |
| Gunicorn | <https://docs.gunicorn.org> |
| pytest | <https://docs.pytest.org> |

### Bases de données
| Sujet | Lien |
|---|---|
| SQLite | <https://www.sqlite.org/docs.html> |
| PostgreSQL | <https://www.postgresql.org/docs/> |
| Schéma de BDD en ligne | <https://dbdiagram.io> |
| Client graphique PostgreSQL | pgAdmin <https://www.pgadmin.org> |
| Client graphique SQLite | DB Browser for SQLite <https://sqlitebrowser.org> |

### Interface
| Sujet | Lien |
|---|---|
| Tailwind CSS | <https://tailwindcss.com/docs> |
| Installation Tailwind (CLI) | <https://tailwindcss.com/docs/installation> |
| Composants Tailwind gratuits | <https://flowbite.com>, <https://daisyui.com>, <https://tailwindui.com> |
| Icônes | <https://heroicons.com>, <https://lucide.dev> |
| Polices | <https://fonts.google.com> |
| Palettes de couleurs | <https://coolors.co> |

### Apprendre
| Sujet | Lien |
|---|---|
| Flask Mega-Tutorial (Miguel Grinberg) | <https://blog.miguelgrinberg.com> |
| Real Python, Flask | <https://realpython.com/tutorials/flask/> |
| OWASP Top 10 (sécurité web) | <https://owasp.org/www-project-top-ten/> |

---

## 10. Sécurité : check-list minimale

- [ ] `SECRET_KEY` en variable d'environnement, `.env` dans `.gitignore`
- [ ] Protection CSRF sur tous les formulaires (Flask-WTF)
- [ ] Mots de passe hachés (`generate_password_hash`)
- [ ] Requêtes via l'ORM uniquement (pas de SQL concaténé)
- [ ] Validation côté serveur de toutes les entrées
- [ ] `debug=False` en production
- [ ] HTTPS en production

---

## 11. Modèle de demande pour générer le code (après validation de la conception)

Une fois les sections 1 à 6 remplies, on peut donner ce prompt :

```text
Génère le projet Flask suivant, étape par étape, en commençant par l'étape 0.

Base de données : [SQLite | PostgreSQL] via Flask-SQLAlchemy + Flask-Migrate
Modèle de données : [coller la section 2]
Menus : [coller la section 3]
Matrice CRUD : [coller la section 4]
Interface : Jinja2 + Tailwind CSS [CDN | CLI], fond d'écran : [piste choisie]
Architecture : [coller la section 6]

Contraintes : application factory, un blueprint par menu, Flask-WTF pour les
formulaires, messages flash, pagination à 10 lignes, textes en français.
Livre uniquement le code de l'étape demandée, puis attends ma validation.
```

---

## 12. Fiche de conception vierge (à copier pour chaque projet)

```text
PROJET : ____________________

[1] Objectif : ____________________
    User stories :
      - ____________________
      - ____________________

[2] Base de données : SQLite / PostgreSQL   (raison : __________)
    Tables :
      - ____________ (colonnes : ____________)
      - ____________ (colonnes : ____________)
    Relations : ____________________

[3] Menus :
      - ____________  →  URL : ______
      - ____________  →  URL : ______

[4] CRUD :   Menu : ________   [ ] Liste  [ ] Détail  [ ] Créer  [ ] Modifier  [ ] Supprimer

[5] Interface : Tailwind (CDN / CLI) — fond : ____________ — couleur principale : ______

[6] Authentification : oui / non
[7] Déploiement : local / serveur ______
```
