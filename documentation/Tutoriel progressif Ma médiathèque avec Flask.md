# Tutoriel progressif : l'application « Ma médiathèque » (Flask)

Ce tutoriel construit pas à pas une application pour gérer vos livres, CD et DVD, de la première route jusqu'à l'ajout et la suppression d'éléments. Chaque étape introduit une seule idée et se teste avant de passer à la suivante.

> Ce tutoriel suit votre application réelle : `base.html` et `app.py` (SQLite, modèles `Livre`, `Cd` et `Dvd`, un seul gabarit `liste.html`).

## Étape 1 – Préparer le projet

Dans un terminal (WSL Ubuntu ou VS Code) :

```bash
mkdir mediatheque && cd mediatheque
python3 -m venv .venv
source .venv/bin/activate
pip install flask flask-sqlalchemy
```

Sous Windows PowerShell, l'activation se fait avec `.venv\Scripts\Activate.ps1`.

Structure visée :

```
mediatheque/
├── app.py
├── models.py
├── instance/
│   └── mediatheque.db
├── static/
│   └── css/
│       └── style.css
└── templates/
    ├── base.html
    ├── index.html
    └── liste.html
```

Le dossier `templates/` est celui où Flask cherche les gabarits, et `static/` celui des fichiers servis tels quels (CSS, images, JS). Ces noms sont imposés par Flask.

## Étape 2 – La première route

Une **route** associe une URL à une fonction Python (une **vue**) qui renvoie la réponse.

```python
from flask import Flask

app = Flask(__name__)

@app.route('/')
def accueil():
    return 'Bonjour, ma médiathèque !'
```

Lancez le serveur de développement :

```bash
flask run --debug
```

Ouvrez http://127.0.0.1:5000. Le mode `--debug` recharge le code à chaque modification et affiche les erreurs détaillées dans le navigateur.

Retenez que le nom de la fonction (`accueil`) devient le **nom de l'endpoint**, celui qu'on utilisera dans `url_for('accueil')`.

## Étape 3 – Renvoyer une page HTML avec un template

Renvoyer du texte ne suffit pas. On utilise `render_template`, qui charge un fichier de `templates/` et le traite avec **Jinja2**.

```python
from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def accueil():
    return render_template('index.html', nom='Fred')
```

Dans `templates/index.html` :

```django-html
<h1>Bienvenue {{ nom }}</h1>
```

Les trois syntaxes de Jinja2 :

- `{{ ... }}` affiche une valeur ;
- `{% ... %}` exécute une instruction (`if`, `for`, `block`...) ;
- `{# ... #}` est un commentaire, non envoyé au navigateur.

Les variables passées à `render_template` (ici `nom`) sont disponibles dans le template.

## Étape 4 – Éviter les répétitions avec `base.html`

Toutes les pages partagent le même squelette (`<head>`, navigation, messages). On le place une seule fois dans `base.html`, avec des **blocs** que chaque page remplit.

Dans `base.html`, deux blocs sont définis : `{% block titre %}` pour le titre de l'onglet et `{% block contenu %}` pour le contenu principal.

Une page enfant `index.html` devient :

```django-html
{% extends 'base.html' %}
{% block titre %}Accueil{% endblock %}
{% block contenu %}
<h1>Ma médiathèque</h1>
<p>Choisissez une section dans le menu.</p>
{% endblock %}
```

Règles à retenir :

- `{% extends %}` doit être la première ligne ;
- tout ce qui est écrit hors d'un `{% block %}` dans une page enfant est ignoré.

À ce stade, la page s'affichera mais le menu échouera avec une `BuildError`, car il appelle `url_for('liste', ...)` et la vue `liste` n'existe pas encore. C'est l'objet de l'étape 6.

## Étape 5 – Les fichiers statiques et `url_for`

Le CSS est chargé dans `base.html` par :

```django-html
<link rel='stylesheet' href='{{ url_for('static', filename='css/style.css') }}'>
```

`url_for('static', filename=...)` génère `/static/css/style.css`. Pourquoi ne pas écrire le chemin directement ? Parce que `url_for` reste correct si l'application est déployée sous un préfixe d'URL, et qu'il évite les fautes de frappe : une vue renommée provoque une erreur claire au lieu d'un lien mort.

Un premier `style.css` pour tester :

```css
body { font-family: 'Bricolage Grotesque', sans-serif; margin: 0; }
.topbar { background: #222; color: #fff; padding: 1rem; }
.topbar a { color: #fff; margin-right: 1rem; }
nav a[aria-current='page'] { text-decoration: underline; }
.page { max-width: 50rem; margin: 2rem auto; padding: 0 1rem; }
.flash { padding: .6rem 1rem; border-radius: .4rem; }
.flash.succes { background: #d9f2dd; }
.flash.erreur { background: #f7d6d6; }
```

Les sélecteurs `body.livres`, `.livres`, `.flash.succes` correspondent aux classes que `base.html` génère dynamiquement.

## Étape 6 – Une route unique pour livres, CD et DVD

Votre `app.py` évite trois vues quasi identiques : une seule vue reçoit le type dans l'URL, grâce à un convertisseur `any`.

```python
ROUTE = "<any(livres,cds,dvds):type_>"

@app.route(f"/{ROUTE}")
def liste(type_):
    t = TYPES[type_]
    q = request.args.get("q", "").strip()
    return render_template("liste.html", type_=type_, t=t,
                           elements=chercher(t, q), element=None, q=q)
```

- `<any(livres,cds,dvds):type_>` n'accepte que ces trois valeurs. `/nimporte-quoi` renvoie donc une erreur 404 automatiquement, sans `abort(404)` : c'est pourquoi `TYPES[type_]` est sans risque.
- `ROUTE` est un texte réutilisé dans un f-string. Il produit `/<type_>`, `/<type_>/ajouter`, `/<type_>/<int:id>/modifier` et `/<type_>/<int:id>/supprimer`.
- `url_for('liste', type_='cds')` génère `/cds`. C'est ce que fait la boucle de navigation de `base.html`.
- Toutes ces routes ont un paramètre `type_` : `base.html` le relit avec `request.view_args` pour mettre en évidence la section courante, y compris sur les pages de modification.

La page d'accueil reste une route simple : `@app.route('/')` sur la vue `accueil`, qui renvoie `index.html`.

Voici un `templates/index.html` minimal, qui hérite de `base.html` :

```django-html
{% extends 'base.html' %}

{% block titre %}Accueil{% endblock %}

{% block contenu %}
<h1>Ma médiathèque</h1>
<p>Choisissez une section :</p>
<ul>
  <li><a href='{{ url_for('liste', type_='livres') }}'>Mes livres</a></li>
  <li><a href='{{ url_for('liste', type_='cds') }}'>Mes CD</a></li>
  <li><a href='{{ url_for('liste', type_='dvds') }}'>Mes DVD</a></li>
</ul>
{% endblock %}
```

Sans ce fichier, la page `/` affiche une erreur `TemplateNotFound: index.html`, alors que `/livres`, `/cds` et `/dvds` fonctionnent.

## Étape 7 – Les modèles et la base SQLite

Votre `app.py` importe `Cd`, `Dvd`, `Livre` et `db` depuis un fichier `models.py`. Ce fichier ne faisait pas partie de l'envoi : l'exemple ci-dessous est une illustration cohérente avec les champs de `app.py`, à comparer avec le vôtre.

```python
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Livre(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    auteur = db.Column(db.String(120))
    editeur = db.Column(db.String(120))
    annee = db.Column(db.Integer)
    isbn = db.Column(db.String(20))
    categorie = db.Column(db.String(80))
    etagere = db.Column(db.String(40))
    lecture = db.Column(db.String(20))
    notes = db.Column(db.Text)
```

`Cd` et `Dvd` sont construits de la même façon, avec leurs propres colonnes.

Ce qui compte :

- `db = SQLAlchemy()` est créé dans `models.py`, puis relié à l'application dans `app.py` par `db.init_app(app)`. Cela évite un import circulaire entre les deux fichiers.
- **Les noms de colonnes doivent correspondre aux noms des champs** de `TYPES` (étape 8) : l'application fait `Livre(**valeurs)` et `getattr(modele, 'titre')`.
- La base est configurée par `app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mediatheque.db'`. Avec Flask-SQLAlchemy 3, le fichier est créé dans le dossier `instance/`.
- `db.create_all()`, appelé au bas de `app.py` dans `app.app_context()`, crée les tables manquantes. Il ne modifie pas une table existante : si vous ajoutez une colonne, supprimez le fichier `.db` en phase de développement ou utilisez Flask-Migrate.
- `SECRET_KEY` est nécessaire pour que `flash()` fonctionne, car les messages sont stockés dans la session.

## Étape 8 – Un dictionnaire `TYPES` qui décrit chaque section

C'est l'idée centrale de votre application : plutôt que d'écrire trois formulaires et trois tableaux, `TYPES` décrit chaque section par des données, et un seul gabarit les affiche.

```python
def champ(nom, label, type="text", options=None, plein=False):
    return {"nom": nom, "label": label, "type": type, "options": options, "plein": plein}

TYPES = {
    "livres": {
        "model": Livre, "nom": "Livres", "page": "Mes livres", "un": "un livre",
        "recherche": ["titre", "auteur"],
        "champs": [
            champ("titre", "Titre", plein=True),
            champ("annee", "Année", "number"),
            champ("lecture", "Lecture", "select", ["À lire", "En cours", "Lu"], True),
            # ...
        ],
        "colonnes": [("titre", "Titre"), ("auteur", "Auteur"), ("annee", "Année")],
    },
    # "cds": {...}, "dvds": {...}
}
```

Chaque clé a un rôle précis :

| Clé | Rôle |
| --- | --- |
| `model` | classe SQLAlchemy utilisée pour lire et écrire |
| `nom`, `page`, `un` | libellés : menu, titre de page, « ajouter un livre » |
| `recherche` | colonnes interrogées par la barre de recherche |
| `champs` | champs du formulaire : nom, libellé, type (`text`, `number`, `select`, `textarea`), options, `plein` (largeur pleine) |
| `colonnes` | colonnes affichées dans le tableau |

La fonction `champ()` est un petit helper qui évite de répéter les clés du dictionnaire à chaque champ.

Dans `liste.html`, une boucle sur `t.champs` génère le formulaire. Voici une esquisse du principe, à comparer avec votre vrai gabarit :

```django-html
{% for c in t.champs %}
  <label>{{ c.label }}
    {% if c.type == 'select' %}
      <select name='{{ c.nom }}'>
        {% for o in c.options %}<option>{{ o }}</option>{% endfor %}
      </select>
    {% elif c.type == 'textarea' %}
      <textarea name='{{ c.nom }}'></textarea>
    {% else %}
      <input type='{{ c.type }}' name='{{ c.nom }}'>
    {% endif %}
  </label>
{% endfor %}
```

L'avantage : ajouter un champ revient à ajouter une colonne au modèle et une ligne `champ(...)` dans `TYPES`, sans toucher aux vues ni au gabarit.

## Étape 9 – Afficher la liste et chercher

La recherche est regroupée dans une fonction, que la vue `liste` appelle avec le texte saisi.

```python
from sqlalchemy import or_

def chercher(t, q):
    modele = t["model"]
    requete = modele.query
    if q:
        requete = requete.filter(
            or_(*[getattr(modele, n).ilike(f"%{q}%") for n in t["recherche"]])
        )
    return requete.order_by(modele.titre).all()
```

Ce qu'elle fait, ligne par ligne :

- `request.args.get('q', '')` (dans la vue) lit le paramètre `?q=...` de l'URL. Un formulaire de recherche en méthode GET suffit à l'alimenter.
- `modele.query` démarre une requête sur la table du modèle choisi.
- `getattr(modele, n)` retrouve la colonne à partir de son nom dans `t['recherche']` (`titre`, `auteur`...).
- `.ilike(f'%{q}%')` cherche le texte n'importe où dans la valeur, sans tenir compte de la casse.
- `or_(*[...])` combine les colonnes : une ligne est retenue si **l'une** d'elles correspond. Sans texte de recherche, aucun filtre n'est appliqué.
- `.order_by(modele.titre).all()` trie par titre et renvoie la liste.

La vue transmet ensuite à `liste.html` : le type, le dictionnaire `t`, la liste `elements`, `q` pour réafficher la recherche, et `element=None`. Ce dernier paramètre sert à l'étape suivante : quand il contient un objet, la même page affiche le formulaire de modification.

## Étape 10 – Ajouter, modifier, supprimer

Trois routes modifient les données. Elles partagent la fonction qui lit le formulaire.

```python
def lire_formulaire(t):
    valeurs = {}
    for c in t["champs"]:
        v = request.form.get(c["nom"], "").strip()
        if c["type"] == "number":
            valeurs[c["nom"]] = int(v) if v.isdigit() else None
        else:
            valeurs[c["nom"]] = v
    return valeurs
```

Elle parcourt les champs décrits dans `TYPES`, nettoie chaque valeur avec `strip()` et convertit en entier les champs `number` (une valeur vide ou invalide devient `None`).

**Ajouter** (`@app.post`, donc POST uniquement : le formulaire est déjà dans `liste.html`) :

```python
@app.post(f"/{ROUTE}/ajouter")
def ajouter(type_):
    t = TYPES[type_]
    valeurs = lire_formulaire(t)
    if not valeurs["titre"]:
        flash("Le titre est obligatoire.", "erreur")
    else:
        db.session.add(t["model"](**valeurs))
        db.session.commit()
        flash("Enregistré.")
    return redirect(url_for("liste", type_=type_))
```

- `t['model'](**valeurs)` crée un `Livre`, un `Cd` ou un `Dvd` à partir du dictionnaire : d'où la correspondance obligatoire entre champs et colonnes.
- Dans tous les cas, la route se termine par un `redirect` vers la liste (motif **Post/Redirect/Get**) : recharger la page n'envoie pas le formulaire une seconde fois.

**Modifier** utilise la même page `liste.html` :

```python
@app.route(f"/{ROUTE}/<int:id>/modifier", methods=["GET", "POST"])
def modifier(type_, id):
    t = TYPES[type_]
    element = db.get_or_404(t["model"], id)
    if request.method == "POST":
        valeurs = lire_formulaire(t)
        if not valeurs["titre"]:
            flash("Le titre est obligatoire.", "erreur")
        else:
            for nom, valeur in valeurs.items():
                setattr(element, nom, valeur)
            db.session.commit()
            flash("Enregistré.")
            return redirect(url_for("liste", type_=type_))
    return render_template("liste.html", type_=type_, t=t,
                           elements=chercher(t, ""), element=element, q="")
```

- `db.get_or_404` charge l'objet ou renvoie une erreur 404 s'il n'existe pas.
- En GET, on affiche la liste avec `element=element` : le gabarit peut préremplir le formulaire et pointer son `action` vers la modification.
- En POST, `setattr` met à jour chaque attribut, puis `commit()` enregistre. SQLAlchemy suit les changements de l'objet : pas besoin de `add()`.

**Supprimer**, uniquement en POST, jamais par un simple lien :

```python
@app.post(f"/{ROUTE}/<int:id>/supprimer")
def supprimer(type_, id):
    element = db.get_or_404(TYPES[type_]["model"], id)
    db.session.delete(element)
    db.session.commit()
    flash("Supprimé.")
    return redirect(url_for("liste", type_=type_))
```

`<int:id>` convertit le paramètre en entier et refuse les valeurs non numériques.

## Étape 11 – Points d'attention et pistes d'amélioration

Quelques points relevés dans `app.py`, du plus important au plus anecdotique :

1. **Clé secrète en dur** : `SECRET_KEY = 'changez-moi'` convient en développement. Pour un déploiement, lisez-la dans une variable d'environnement (`os.environ['SECRET_KEY']`).
2. **Pas de protection CSRF** : un site tiers peut envoyer un POST à votre place. Flask-WTF et son `CSRFProtect` ajoutent un jeton aux formulaires, y compris ceux de suppression.
3. **Catégorie des messages flash** : `flash('Enregistré.')` utilise la catégorie par défaut `message`, donc `base.html` produit la classe `flash message`. Dans le CSS de l'étape 5, la classe `.flash.succes` ne s'appliquera pas : écrivez `.flash.message`, ou passez `'succes'` en second argument.
4. **Listes déroulantes non contrôlées** : `lire_formulaire` accepte n'importe quelle valeur pour `lecture` ou `vu`. Il faudrait vérifier qu'elle figure dans `options`.
5. **Saisie perdue à la modification** : si le titre est vide, la page est réaffichée avec les valeurs d'origine, pas celles tapées.
6. **`debug=True` en dur** : à retirer en production.
7. **API `Model.query`** : elle fonctionne mais est considérée comme ancienne dans Flask-SQLAlchemy 3. L'écriture moderne est `db.session.execute(db.select(Livre))`.

Pour aller plus loin, dans un ordre de difficulté croissante :

- trier le tableau en cliquant sur une colonne (paramètre `?tri=`) ;
- paginer la liste avec `db.paginate()` ;
- exporter en CSV ;
- ajouter une couverture ou une pochette (téléversement dans `static/`) ;
- découper en *blueprint* et fonction `create_app()`.

## Résumé du parcours

| Étape | Notion |
| --- | --- |
| 1 | Projet, environnement virtuel, structure |
| 2 | Route et vue |
| 3 | `render_template` et Jinja2 |
| 4 | Héritage de templates (`base.html`) |
| 5 | Fichiers statiques et `url_for` |
| 6 | Route unique avec le convertisseur `any` |
| 7 | Modèles SQLAlchemy et base SQLite |
| 8 | Dictionnaire `TYPES` : une description pour chaque section |
| 9 | Lecture et recherche (`ilike`, `or_`) |
| 10 | Ajout, modification, suppression, Post/Redirect/Get |
| 11 | Sécurité, validation et pistes d'amélioration |
