import os
import re

from flask import Flask, abort, flash, redirect, render_template, request, send_from_directory, url_for
from sqlalchemy import or_

from models import Cd, Dvd, Livre, db

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///mediatheque.db"
app.config["SECRET_KEY"] = "changez-moi"  # à remplacer avant tout déploiement
db.init_app(app)

# Dossier des fiches de lecture (fichiers PDF), à côté de app.py
FICHES_DIR = os.path.join(app.root_path, "fiches")
os.makedirs(FICHES_DIR, exist_ok=True)

CATEGORIES = [
    "Académie",
    "Anthropologie",
    "Art",
    "Autobiographie",
    "Bande dessinée",
    "Biographie",
    "Classique",
    "Communication",
    "Dictionnaire",
    "Économie",
    "Enquête",
    "Espionnage",
    "Essai",
    "Fantasy",
    "Géopolitique",
    "Histoire",
    "Histoire, Relations internationales",
    "Littérature",
    "Mémoires",
    "Nouvelles",
    "Philosophie",
    "Philosophie/Sociologie",
    "Philosophie/Sociologie/Essais",
    "Politique",
    "Poésie",
    "Psychanalyse",
    "Psychologie",
    "Religion",
    "Reportage",
    "Roman",
    "Roman historique",
    "Récit",
    "Science-fiction",
    "Sciences",
    "Science humaine",
    "Sociologie",
    "Thriller",
    "Théâtre",
    "Témoignage",
]

EDITEURS = [
    "10/18",
    "Actes Sud",
    "Aden",
    "Agone",
    "Albin Michel",
    "Allary Éditions",
    "Almora",
    "Ambroise Dupont",
    "An Here",
    "Archibald Constable",
    "Archipel",
    "Arléa",
    "Armand Colin",
    "Arthaud",
    "Atalante",
    "Au diable vauvert",
    "Aubier",
    "Audibert",
    "Babel",
    "Barrillot et Fils",
    "Baudry",
    "Bayard",
    "Belfond",
    "Belin",
    "Berger-Levrault",
    "Blanche",
    "Bordas",
    "Bragelonne",
    "Bréa",
    "Bréal",
    "Buchet-Chastel",
    "Bureau de la Revue",
    "Cadot",
    "Cahiers de la Quinzaine",
    "Calmann-Lévy",
    "Carnets Nord",
    "Casterman",
    "Cercle du Bibliophile",
    "Cerf",
    "Cerf Nathan",
    "Champ Libre",
    "Champs essais",
    "Chandeigne",
    "Chapman and Hall",
    "Charles Gosselin",
    "Charleston",
    "Charlot",
    "Charpentier",
    "Cherche Midi",
    "Christian Bourgois",
    "Climats",
    "CNRS Éditions",
    "Complexe",
    "Criterion",
    "Dagorno",
    "De Borée",
    "Del Duca",
    "Delga",
    "Delloye",
    "Denoël",
    "Don Quichotte",
    "Dunod Poche",
    "Éditions Beaudelaire",
    "Éditions d'Organisation",
    "Éditions de Fallois",
    "Éditions de l'Archipel",
    "Éditions de l'Aube",
    "Éditions de l'Observatoire",
    "Éditions de l'Officine",
    "Éditions de l'Olivier",
    "Éditions de l'Opportun",
    "Éditions de l'Orme",
    "Éditions de Minuit",
    "Éditions de Vecchi",
    "Éditions Delga",
    "Éditions Demi-Lune",
    "Éditions des régionalismes",
    "Éditions du Palémon",
    "Éditions du Rocher",
    "Éditions du Seuil",
    "Éditions HMH",
    "Éditions Michalon",
    "Éditions Pleins Feux",
    "Éditions sociales",
    "Elsevier",
    "Émile-Paul Frères",
    "Encyclopaedia Universalis",
    "Eyrolles",
    "Fallois",
    "Fasquelle",
    "Fayard",
    "FAYARD/TALLANDIER",
    "Félin",
    "Fellens et Dufour",
    "Finitude",
    "First Éditions",
    "Flammarion",
    "Fleuve Noir",
    "Folio",
    "Folio actuel",
    "Folio Classique",
    "Folio essais",
    "Folio histoire",
    "Folio Junior",
    "France Loisirs",
    "France Loisirs Poche",
    "Gaïa",
    "Galaade",
    "Galilée",
    "Gallimard",
    "Garnier-Flammarion",
    "Gauthier-Villars",
    "Germina",
    "Geste Éditions",
    "Geuthner",
    "GF Flammarion",
    "Glénat",
    "Glénat Fayard",
    "Grasset",
    "Guérin",
    "Hachette",
    "Hachette Littératures",
    "Harlequin",
    "HarperCollins",
    "Hatier",
    "Héloïse d'Ormesson",
    "Heraclès",
    "Hetzel",
    "Hugo Doc",
    "Hugo Poche",
    "InterÉditions",
    "J'ai Lu",
    "Jacinthe Rouge",
    "Jean-Claude Gawsewitch",
    "Jean-Claude Lattès",
    "Joëlle Losfeld",
    "José Corti",
    "Julliard",
    "Karthala",
    "Kero",
    "Kimé",
    "Kra",
    "L'Âge d'Homme",
    "L'Archipel",
    "L'Artilleur",
    "L'Atalante",
    "L'Express",
    "L'Harmattan",
    "L'Observatoire",
    "L'Olivier",
    "L'Opportun",
    "La Découverte",
    "La Dispute",
    "La Goutte d'Or",
    "La Table Ronde",
    "Labor et Fides",
    "Lacroix",
    "Lambert",
    "Larousse",
    "Le grand livre du mois",
    "Le Livre de Poche",
    "Le Monde",
    "Le Serpent à plumes",
    "Le Télégramme",
    "Les Arènes",
    "Les Belles Lettres",
    "Les Échappés",
    "Les Escales",
    "Les impliqués Editeur",
    "Les Liens qui Libèrent",
    "Les Solitaires intempestifs",
    "Levavasseur",
    "LGF / Le Livre de Poche",
    "Librairie de Médicis",
    "Librio",
    "Lieu commun",
    "Mame / Plon",
    "Mame et Delaunay-Vallée",
    "Marabout",
    "Maurice Nadeau",
    "Max Milo",
    "Mercure de France",
    "Métailié",
    "Michel Lafon",
    "Michel Lafon Poche",
    "Michel Lévy frères",
    "Mille et une nuits",
    "Nagel",
    "Nathan",
    "Nil Éditions",
    "Noir sur Blanc",
    "Nouveau Monde",
    "Nouvelle Librairie nationale",
    "Odile Jacob",
    "Odile Jacob poches",
    "OH! Éditions",
    "Olivier Orban",
    "Olizane",
    "Ollendorff",
    "Ouest-France",
    "Pagnerre",
    "Pastorelly",
    "Paulin",
    "Payot",
    "Penguin Books",
    "Perpectives Libres",
    "Perrin",
    "Pétion",
    "Phaidon",
    "Phébus",
    "Philippe Picquier",
    "Philippe Rey",
    "Piccolo",
    "Pierre Lafitte",
    "Piranha",
    "Plon",
    "Pochothèque",
    "Pocket",
    "Pocket Jeunesse",
    "Poulet-Malassis et de Broise",
    "Pour la Science",
    "Presses de l'école normale supérieure",
    "Presses de la Cité",
    "Presses de la Renaissance",
    "Presses de Sciences Po",
    "Presses Pocket",
    "Presses universitaires de Rennes",
    "Presses universitaires de Vincennes",
    "PUF",
    "Pygmalion",
    "Quai Voltaire",
    "Que sais-je ?",
    "Raisons d'agir",
    "Renaissance du Livre",
    "Rieder",
    "Robert Laffont",
    "Rouergue",
    "Rouveyre et Blond",
    "Sélection des amis du livre de Strasbourg",
    "Skira",
    "Slatkine & Cie",
    "Sonatine",
    "Stock",
    "SW Télémaque",
    "Syros",
    "Tallandier",
    "Tel Gallimard",
    "Tempus",
    "Thames & Hudson",
    "Toucan",
    "Tresse et Stock",
    "Verdier",
    "Victor-Havard",
    "Village Mondial",
    "Vrin",
    "XO Éditions",
    "Yoran Embanner",
    "Zones",
]


def fiches_disponibles():
    """Noms des PDF présents dans le dossier fiches/, triés."""
    return sorted(f for f in os.listdir(FICHES_DIR) if f.lower().endswith(".pdf"))


@app.context_processor
def injecter_fiches():
    # rend la variable `fiches` disponible dans tous les templates (liste déroulante)
    return {"fiches": fiches_disponibles()}


def champ(nom, label, type="text", options=None, plein=False):
    return {"nom": nom, "label": label, "type": type, "options": options, "plein": plein}


TYPES = {
    "livres": {
        "model": Livre, "nom": "Livres", "page": "Les livres", "un": "un livre",
        "recherche": ["titre", "auteur", "isbn"],
        "champs": [
            champ("titre", "Titre", plein=True), champ("auteur", "Auteur", plein=True),
            champ("editeur", "Éditeur", "select", EDITEURS, True), champ("annee", "Année", "number"),
            champ("categorie", "Catégorie", "select", CATEGORIES), champ("etagere", "Étagère"),
            champ("isbn", "ISBN-13"),
            champ("proprietaire", "Propriétaire", "select",
                  ["Parents", "Benoît", "Nicolas", "Prêt de Benoît", "Médiathèque Saint-Maur"], True),
            champ("fiche", "Fiche de lecture (PDF)", "fiche", plein=True),
            champ("notes", "Notes", "textarea", plein=True),
        ],
        "colonnes": [("titre", "Titre"), ("auteur", "Auteur"), ("annee", "Année"),
                     ("etagere", "Étagère"), ("isbn", "ISBN-13"), ("proprietaire", "Propriétaire")],
    },
    "cds": {
        "model": Cd, "nom": "CD", "page": "Les CD", "un": "un CD",
        "recherche": ["titre", "artiste"],
        "champs": [
            champ("titre", "Album", plein=True), champ("artiste", "Artiste", plein=True),
            champ("annee", "Année", "number"), champ("label", "Label", plein=True), champ("genre", "Genre"),
            champ("emplacement", "Emplacement"), champ("notes", "Notes", "textarea", plein=True),
        ],
        "colonnes": [("titre", "Album"), ("artiste", "Artiste"), ("annee", "Année"),
                     ("genre", "Genre"), ("emplacement", "Emplacement")],
    },
    "dvds": {
        "model": Dvd, "nom": "DVD", "page": "Les DVD", "un": "un DVD",
        "recherche": ["titre", "realisateur"],
        "champs": [
            champ("titre", "Titre", plein=True), champ("realisateur", "Réalisateur", plein=True),
            champ("annee", "Année", "number"), champ("duree", "Durée (min)", "number"),
            champ("genre", "Genre"), champ("emplacement", "Emplacement"),
            champ("vu", "Déjà vu", "select", ["Non", "Oui"], True),
            champ("notes", "Notes", "textarea", plein=True),
        ],
        "colonnes": [("titre", "Titre"), ("realisateur", "Réalisateur"), ("annee", "Année"),
                     ("duree", "Durée"), ("vu", "Vu")],
    },
}

ROUTE = "<any(livres,cds,dvds):type_>"


ISBN_FORMAT = re.compile(r"(978|979)-\d{10}")  # ex. 978-2259195058


def lire_formulaire(t):
    """Retourne (valeurs, erreurs) ; erreurs est une liste de messages."""
    valeurs = {}
    erreurs = []
    for c in t["champs"]:
        v = request.form.get(c["nom"], "").strip()
        if c["type"] == "number":
            valeurs[c["nom"]] = int(v) if v.isdigit() else None
        elif c["nom"] == "isbn":
            # seul le format 978-2259195058 est accepté ; vide -> NULL
            if v and not ISBN_FORMAT.fullmatch(v):
                erreurs.append("ISBN-13 invalide : le format attendu est 978-2259195058.")
            valeurs["isbn"] = v or None
        else:
            valeurs[c["nom"]] = v
    return valeurs, erreurs


def chercher(t, q):
    modele = t["model"]
    requete = modele.query
    if q:
        requete = requete.filter(or_(*[getattr(modele, n).ilike(f"%{q}%") for n in t["recherche"]]))
    return requete.order_by(modele.titre).all()


@app.route("/")
def accueil():
    return render_template("index.html")


@app.route("/fiches")
def liste_fiches():
    livres = (Livre.query
              .filter(Livre.fiche.isnot(None), Livre.fiche != "")
              .order_by(Livre.auteur, Livre.titre)
              .all())
    return render_template("fiches.html", livres=livres)


@app.route("/livres/<int:id>/fiche")
def fiche(id):
    livre = db.get_or_404(Livre, id)
    nom = os.path.basename(livre.fiche or "")  # basename : pas de ../ possible
    if not nom or not os.path.isfile(os.path.join(FICHES_DIR, nom)):
        abort(404)
    # affiché dans le navigateur (pas de téléchargement forcé)
    return send_from_directory(FICHES_DIR, nom, mimetype="application/pdf")


@app.route(f"/{ROUTE}")
def liste(type_):
    t = TYPES[type_]
    q = request.args.get("q", "").strip()
    return render_template("liste.html", type_=type_, t=t, elements=chercher(t, q), element=None, q=q)


@app.post(f"/{ROUTE}/ajouter")
def ajouter(type_):
    t = TYPES[type_]
    valeurs, erreurs = lire_formulaire(t)
    for e in erreurs:
        flash(e, "erreur")
    if not erreurs and not valeurs["titre"]:
        flash("Le titre est obligatoire.", "erreur")
    elif not erreurs:
        db.session.add(t["model"](**valeurs))
        db.session.commit()
        flash("Enregistré.")
    return redirect(url_for("liste", type_=type_))


@app.route(f"/{ROUTE}/<int:id>/modifier", methods=["GET", "POST"])
def modifier(type_, id):
    t = TYPES[type_]
    element = db.get_or_404(t["model"], id)
    if request.method == "POST":
        valeurs, erreurs = lire_formulaire(t)
        for e in erreurs:
            flash(e, "erreur")
        if not erreurs and not valeurs["titre"]:
            flash("Le titre est obligatoire.", "erreur")
        elif not erreurs:
            for nom, valeur in valeurs.items():
                setattr(element, nom, valeur)
            db.session.commit()
            flash("Enregistré.")
            return redirect(url_for("liste", type_=type_))
    return render_template("liste.html", type_=type_, t=t, elements=chercher(t, ""), element=element, q="")


@app.post(f"/{ROUTE}/<int:id>/supprimer")
def supprimer(type_, id):
    element = db.get_or_404(TYPES[type_]["model"], id)
    db.session.delete(element)
    db.session.commit()
    flash("Supprimé.")
    return redirect(url_for("liste", type_=type_))


with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
