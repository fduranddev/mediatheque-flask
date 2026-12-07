# CLAUDE.md : mediatheque

Application web personnelle de gestion d'une médiathèque : **livres, CD audio et DVD**.
Backend Flask, base SQLite, templates Jinja2, CSS fait main (HTML5 / CSS3).

## Structure du projet

```text
mediatheque/
├── app.py                 # application Flask : configuration, routes
├── models.py              # modèles de données : Livre, Cd, Dvd
├── instance/
│   └── mediatheque.db     # base SQLite (données réelles, ne pas committer)
├── static/
│   └── css/style.css      # feuille de style unique
└── templates/
    ├── base.html          # squelette commun (head, menu, blocs Jinja)
    ├── index.html         # page d'accueil
    └── liste.html         # liste générique, réutilisée pour livres, CD et DVD
```

## Architecture : comment les fichiers s'articulent

- `models.py` définit les trois modèles `Livre`, `Cd`, `Dvd`.
- `app.py` contient un dictionnaire `TYPES` qui associe chaque type de média (`livre`, `cd`, `dvd`) à son modèle et à ses libellés. Les routes sont **génériques** : elles reçoivent le type en paramètre et s'appuient sur `TYPES`.
- Routes existantes : accueil, liste, ajouter, modifier, supprimer.
- Les templates héritent de `base.html` (`{% extends "base.html" %}`) ; `liste.html` sert pour les trois types de média.
- Les feuilles de style sont servies avec `url_for('static', filename='css/style.css')`.

**Règle d'or : pour ajouter un type de média, on ajoute un modèle dans `models.py` et une entrée dans `TYPES`. On ne duplique pas les routes ni les templates.**

## Commandes

```bash
# Environnement (Ubuntu / WSL)
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Lancer le serveur de développement
flask --app app run --debug
# → http://127.0.0.1:5000
```

## Base de données

- SQLite, fichier `instance/mediatheque.db`.
- Table `livre` : `id, titre, auteur, editeur, annee, isbn, categorie, etagere, lecture, notes`.
- Import prévu depuis `Liste_livres.xlsx` (environ 1 760 lignes) vers la table `livre`.
- **Avant toute modification de schéma ou tout import en masse : sauvegarder la base** (`cp instance/mediatheque.db instance/mediatheque.db.bak`).
- Ne jamais supprimer ni recréer `mediatheque.db` sans accord explicite : elle contient les données réelles.

## Conventions de code

- Python 3, PEP 8, noms de variables et de fonctions en français ou en anglais, mais **cohérents** avec l'existant.
- Interface, messages et commentaires en **français**.
- Requêtes uniquement via l'ORM (pas de SQL concaténé).
- Modifications et suppressions uniquement en **POST** ; après un POST réussi, redirection (Post/Redirect/Get) avec un message `flash`.
- Pas de style en ligne dans les templates : tout passe par `static/css/style.css`.
- HTML sémantique et accessible (`label` pour chaque champ, attributs `alt`, hiérarchie des titres).
- Pas de nouvelle dépendance sans en discuter d'abord.

## Façon de travailler (consignes pour Claude)

1. **Concevoir avant de coder** : pour toute nouvelle fonctionnalité, proposer d'abord un plan court (fichiers touchés, routes, champs) et attendre la validation.
2. **Petits changements** : une fonctionnalité à la fois, en indiquant clairement les fichiers modifiés.
3. **Expliquer** : Fred apprend Flask ; justifier brièvement les choix et commenter le code non évident.
4. **Respecter l'existant** : réutiliser `TYPES`, `base.html` et `liste.html` plutôt que de créer des variantes.
5. **Vérifier** : lancer l'application ou les tests après un changement et indiquer le résultat.
6. Ne pas committer sans demande explicite.

## À faire (backlog)

- [ ] Importer `Liste_livres.xlsx` dans la table `livre`
- [ ] Recherche et filtres (titre, auteur, catégorie, étagère)
- [ ] Pagination de la liste
- [ ] Validation des formulaires et protection CSRF
- [ ] Tests `pytest` sur les routes CRUD
- [ ] `requirements.txt` et `.gitignore`

## Points de vigilance

- `app.run(debug=True)` et la clé secrète par défaut sont réservés au développement.
- `instance/` et `.venv/` ne doivent jamais être versionnés.
- La page `liste.html` est partagée : toute modification doit rester valable pour livres, CD et DVD.
