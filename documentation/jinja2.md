# Exercices pour s'entraîner à Jinja2

Oct 21, 2026 · @Fred

Neuf petits exercices pour manipuler Jinja2 sans Flask, directement dans un script Python. Faites chaque exercice avant de lire sa solution.

## Mise en place

Installez Jinja2 (il est déjà présent si Flask est installé) :

```bash
pip install jinja2
```

Créez un fichier `exercices.py` avec ce petit outil. Il affiche le résultat d'un gabarit pour des données choisies :

```python
from jinja2 import Environment

env = Environment()

def rendre(modele, **donnees):
    print(env.from_string(modele).render(**donnees))

rendre('Bonjour {{ nom }} !', nom='Fred')
```

Lancez `python exercices.py`. Vous devez lire `Bonjour Fred !`. Pour chaque exercice, ajoutez le code à la suite du fichier et relancez-le.

Les trois syntaxes à retenir :

- `{{ ... }}` affiche une valeur ;
- `{% ... %}` exécute une instruction (`if`, `for`, `set`, `block`...) ;
- `{# ... #}` est un commentaire, jamais affiché.

## Exercice 1 – Afficher des variables

Données de départ :

```python
livre = {'titre': 'Les Misérables', 'auteur': 'Victor Hugo', 'annee': 1862}
tags = ['roman', 'classique']
```

**Consigne** : affichez exactement `Les Misérables (1862), genre : roman. Il y a 2 tags.` Le premier tag est à l'index 0 et le nombre de tags se calcule avec le filtre `length`.

**Solution**

```python
rendre('''{{ livre.titre }} ({{ livre.annee }}), genre : {{ tags[0] }}. Il y a {{ tags|length }} tags.''', livre=livre, tags=tags)
```

Points à retenir : `livre.titre` et `livre['titre']` sont équivalents, et `tags[0]` lit le premier élément d'une liste. Une variable inconnue s'affiche comme une chaîne vide, sans erreur.

## Exercice 2 – Les filtres

Un **filtre** transforme une valeur : on l'ajoute après une barre verticale, et on peut en enchaîner plusieurs.

**Consigne** : avec `titre='les misérables de victor hugo'`, affichez sur une ligne, séparés par `|` :

1. le titre avec une majuscule à chaque mot ;
2. le titre où les espaces sont remplacés par des tirets ;
3. une variable `editeur` (non fournie) avec la valeur par défaut `inconnu`.

**Solution**

```python
rendre('''{{ titre|title }} | {{ titre|replace(' ', '-') }} | {{ editeur|default('inconnu') }}''', titre='les misérables de victor hugo')
```

Résultat :

```
Les Misérables De Victor Hugo | les-misérables-de-victor-hugo | inconnu
```

**Pour essayer** : testez `upper`, `lower`, `round(2)` sur `3.14159`, `sort` et `join(', ')` sur `['c', 'a', 'b']`, et `truncate(20)` sur `'Un très long titre de livre'` (résultat : `Un très long...`).

## Exercice 3 – Les conditions

**Consigne** : selon une `note`, affichez `Excellent` (4 ou plus), `Moyen` (2 ou plus) ou `Faible`. Testez avec 5, 3 et 1.

**Solution**

```python
modele = '''{% if note >= 4 %}Excellent{% elif note >= 2 %}Moyen{% else %}Faible{% endif %}'''
for n in (5, 3, 1):
    rendre(modele, note=n)
```

Résultat : `Excellent`, `Moyen`, `Faible`, un par ligne.

**Deuxième partie** : vérifier qu'une variable existe et qu'une valeur est dans une liste.

```python
modele = '''{% if isbn is defined %}ISBN : {{ isbn }}{% else %}ISBN non renseigné{% endif %} | {% if 'roman' in tags %}c'est un roman{% endif %}'''
rendre(modele, tags=['roman'])
```

Résultat : `ISBN non renseigné | c'est un roman`. `is defined` est un **test** ; `in` vérifie l'appartenance à une liste.

**Pour essayer** : remplacez le `if` par la forme courte `{{ 'Lu' if lu else 'À lire' }}` avec `lu=True` puis `lu=False`.

## Exercice 4 – Les boucles

Données :

```python
livres = [
    {'titre': 'Dune', 'annee': 1965},
    {'titre': 'Germinal', 'annee': 1885},
    {'titre': 'Ulysse', 'annee': 1922},
]
```

**Consigne** : affichez `1. Dune (1965), 2. Germinal (1885), 3. Ulysse (1922)` : une numérotation, et une virgule entre les éléments mais pas après le dernier.

**Solution**

```python
modele = '''{% for l in livres %}{{ loop.index }}. {{ l.titre }} ({{ l.annee }}){% if not loop.last %}, {% endif %}{% endfor %}'''
rendre(modele, livres=livres)
```

Dans une boucle, `loop.index` compte à partir de 1, et `loop.first` et `loop.last` valent vrai pour le premier et le dernier tour.

**Liste vide** : un bloc `else` s'exécute si la liste est vide.

```python
rendre('''{% for l in livres %}{{ l.titre }}{% else %}Aucun livre{% endfor %}''', livres=[])
```

Résultat : `Aucun livre`.

**Parcourir un dictionnaire** :

```python
rendre('''{% for cle, valeur in livre.items() %}{{ cle }}={{ valeur }} {% endfor %}''', livre={'titre': 'Dune', 'annee': 1965})
```

Résultat : ` titre=Dune annee=1965  `.

## Exercice 5 – Variables et filtres sur les listes

Réutilisez la liste `livres` de l'exercice 4.

**Consigne** : affichez, avec ces quatre gabarits :

1. `3 livres` : le nombre de livres avec un `s` seulement s'il y en a plus d'un ;
2. `Dune / Germinal / Ulysse` : les titres séparés par `/` ;
3. le nombre de livres postérieurs à 1900 ;
4. les titres triés par année.

**Solution**

```python
rendre('''{% set total = livres|length %}{{ total }} livre{{ 's' if total > 1 }}''', livres=livres)
rendre('''{{ livres|map(attribute='titre')|join(' / ') }}''', livres=livres)
rendre('''{{ livres|selectattr('annee', 'gt', 1900)|list|length }}''', livres=livres)
rendre('''{% for l in livres|sort(attribute='annee') %}{{ l.titre }} {% endfor %}''', livres=livres)
```

Résultats : `3 livres`, `Dune / Germinal / Ulysse`, `2`, ` Germinal Ulysse Dune  `.

`set` crée une variable dans le gabarit. `map(attribute=...)` extrait un champ de chaque élément, `selectattr` filtre selon un champ (`gt` signifie « plus grand que »), et `sort(attribute=...)` trie.

## Exercice 6 – Les macros

Une **macro** est une fonction de gabarit : elle évite de répéter un morceau de HTML.

**Consigne** : écrivez une macro `carte(titre, auteur)` qui affiche `[titre - auteur]`, avec `anonyme` comme auteur par défaut. Appelez-la avec et sans auteur.

**Solution**

```python
modele = '''{% macro carte(titre, auteur='anonyme') %}[{{ titre }} - {{ auteur }}]{% endmacro %}{{ carte('Dune', 'Frank Herbert') }} {{ carte('Poème') }}'''
rendre(modele)
```

Résultat : `[Dune - Frank Herbert] [Poème - anonyme]`.

## Exercice 7 – L'échappement HTML

Quand l'échappement automatique est actif, les caractères `<`, `>` et `&` sont transformés pour qu'un texte saisi par un utilisateur ne puisse pas injecter de HTML. Flask l'active pour les fichiers `.html`.

**Consigne** : affichez la même chaîne `<b>gras</b>` d'abord échappée, puis telle quelle.

**Solution**

```python
env_html = Environment(autoescape=True)
print(env_html.from_string('''{{ texte }} | {{ texte|safe }}''').render(texte='<b>gras</b>'))
```

Résultat :

```
&lt;b&gt;gras&lt;/b&gt; | <b>gras</b>
```

Le filtre `safe` désactive l'échappement : ne l'utilisez que sur du contenu dont vous êtes sûr, jamais sur ce que saisit un visiteur.

## Exercice 8 – L'héritage de templates

C'est le mécanisme de votre `base.html`. Ici, les gabarits sont définis dans un dictionnaire pour rester dans un seul fichier.

**Consigne** : créez un `base.html` avec les blocs `titre` (valeur par défaut `Accueil`) et `contenu`, puis un `liste.html` qui l'hérite, donne le titre `Livres` et affiche une liste `<ul>` de titres.

**Solution**

```python
from jinja2 import DictLoader

env2 = Environment(loader=DictLoader({
    'base.html': '''<title>{% block titre %}Accueil{% endblock %}</title>
<main>{% block contenu %}{% endblock %}</main>''',
    'liste.html': '''{% extends 'base.html' %}
{% block titre %}Livres{% endblock %}
{% block contenu %}<ul>{% for l in livres %}<li>{{ l }}</li>{% endfor %}</ul>{% endblock %}''',
}))
print(env2.get_template('liste.html').render(livres=['Dune', 'Ulysse']))
```

Résultat :

```
<title>Livres</title>
<main><ul><li>Dune</li><li>Ulysse</li></ul></main>
```

**Pour essayer** : dans `liste.html`, remplacez le bloc titre par `{% block titre %}{{ super() }} - Livres{% endblock %}`. `super()` reprend le contenu du bloc parent : vous obtenez `<title>Accueil - Livres</title>`.

`{% include 'fichier.html' %}` est l'autre outil de réutilisation : il insère un morceau de page à l'endroit voulu (un pied de page, par exemple), alors que `extends` définit le squelette complet.

## Exercice 9 – Mini-projet : un tableau de livres

Rassemblez tout : une boucle, un filtre, une alternance de classes et un cas liste vide.

**Consigne** : avec `livres = [{'titre': 'dune', 'annee': 1965}, {'titre': 'germinal', 'annee': 1885}]`, produisez un tableau HTML. Chaque titre commence par une majuscule, et les lignes ont tour à tour la classe `pair` et `impair`. Si la liste est vide, affichez une ligne `Aucun livre`.

**Solution**

```python
env3 = Environment(trim_blocks=True, lstrip_blocks=True)
modele = '''<table>
{% for l in livres %}
  <tr class='{{ loop.cycle('pair', 'impair') }}'><td>{{ l.titre|title }}</td><td>{{ l.annee }}</td></tr>
{% else %}
  <tr><td>Aucun livre</td></tr>
{% endfor %}
</table>'''
print(env3.from_string(modele).render(livres=[{'titre': 'dune', 'annee': 1965}, {'titre': 'germinal', 'annee': 1885}]))
```

Résultat :

```
<table>
  <tr class='pair'><td>Dune</td><td>1965</td></tr>
  <tr class='impair'><td>Germinal</td><td>1885</td></tr>
</table>
```

Les options `trim_blocks` et `lstrip_blocks` suppriment les lignes vides laissées par les balises `{% ... %}`. Essayez ensuite avec `livres=[]`.

## Aide-mémoire

- **Afficher** : `{{ variable }}`, `{{ dico.cle }}`, `{{ liste[0] }}`.
- **Filtres** : `{{ x|upper }}`, `|lower`, `|title`, `|length`, `|default('...')`, `|join(', ')`, `|sort`, `|map(attribute='...')`, `|safe`.
- **Conditions** : `{% if %}`, `{% elif %}`, `{% else %}`, `{% endif %}`, avec `is defined`, `in`, `not`.
- **Boucles** : `{% for x in liste %}`, `loop.index`, `loop.first`, `loop.last`, `loop.cycle(...)`, bloc `{% else %}` si vide.
- **Variables** : `{% set nom = valeur %}`.
- **Macros** : `{% macro nom(arg) %}...{% endmacro %}`.
- **Réutilisation** : `{% extends %}`, `{% block %}`, `super()`, `{% include %}`.
- **Commentaire** : `{# ... #}`.

Pour retrouver ces notions dans une vraie application, reprenez le tutoriel sur « Ma médiathèque » : `base.html` (héritage, boucle, tests, messages flash) et `liste.html` (boucles, filtres, macros possibles).
