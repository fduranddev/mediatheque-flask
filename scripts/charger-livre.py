import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app import app, db, Livre

LIVRES = [
    # (auteur, titre, éditeur, année, genre, proprietaire)
    ("MEIER Christian", "César", "Seuil", 1989, "Histoire", "Nicolas"),
    ("LEMAY Benoit", "Erwin Rommel", "Perrin", 2009, "Histoire", "Nicolas"),
    ("CESAR Jules", "Guerre des Gaules", "Gallimard", 1981, "Histoire", "Nicolas"),
    ("PRICE S. R. F.", "L'Empire", "Fayard", 1984, "Histoire", "Nicolas"),
    ("JACQ Christian", "La Bataille de Kadesh", "XO Éditions", 2019, "Histoire", "Nicolas"),
    ("BERNARD Nicolas", "La Guerre du Pacifique 1941-1943", "Éditions de l'Icône", 2010, "Histoire", "Nicolas"),
    ("BERNARD Nicolas", "La Guerre du Pacifique 1943-1945", "Éditions de l'Icône", 2011, "Histoire", "Nicolas"),
    ("STRAUSS Barry", "La Mort de César", "Fayard", 2016, "Histoire", "Nicolas"),
    ("AUBÉ Pierre", "La Première Croisade", "Fayard", 2001, "Histoire", "Nicolas"),
    ("FRANKOPAN Peter", "La Première Croisade", "Les Belles Lettres", 2013, "Histoire", "Nicolas"),
    ("RONDEAU Benoît", "Le Général Patton", "Perrin", 2011, "Histoire", "Nicolas"),
    ("BRIZAY Bernard", "Le Sac du palais d'Été", "Perrin", 2011, "Histoire", "Nicolas"),
    ("ADAM Jean-Pierre", "Les Éléments originels des géants", "CNRS Éditions", 2015, "Histoire", "Nicolas"),
    (None, "Les Grands Généraux de l'histoire de Rome", "Perrin", 2014, "Histoire", "Nicolas"),
    ("CHURCHILL Winston", "Mémoires de guerre 1919-1941", "Tallandier", 2009, "Histoire", "Nicolas"),
    ("BORDONOVE Georges", "Moi Jules César", "Pygmalion", 1998, "Histoire", "Nicolas"),
    ("PAOLINI Christopher", "Murtagh", "Bayard Jeunesse", 2024, "Fantasy", "Nicolas"),
    ("JACQ Christian", "Ramsès II", "Robert Laffont", 1995, "Histoire", "Nicolas"),
    ("HEATHER Peter", "Rome et les barbares", "Alma Éditeur", 2017, "Histoire", "Nicolas"),
    ("AUBÉ Pierre", "Saladin", "Fayard", 2008, "Histoire", "Nicolas"),
    ("STRAUSS Barry", "Spartacus", "Tallandier", 2010, "Histoire", "Nicolas"),
    ("BEARD Mary", "SPQR", "Perrin", 2016, "Histoire", "Nicolas"),
    ("KERSAUDY François", "Winston Churchill", "Tallandier", 2009, "Histoire", "Nicolas"),
]

with app.app_context():
    ajoutes = 0
    modifies = 0

    for auteur, titre, editeur, annee, categorie, proprietaire in LIVRES:
        query = Livre.query.filter_by(titre=titre)
        if auteur is not None:
            query = query.filter_by(auteur=auteur)
        livre = query.first()

        if livre is None:
            db.session.add(
                Livre(
                    titre=titre,
                    auteur=auteur,
                    editeur=editeur,
                    annee=annee,
                    categorie=categorie,
                    proprietaire=proprietaire,
                )
            )
            ajoutes += 1
        else:
            champ_modifie = False
            if not livre.auteur and auteur:
                livre.auteur = auteur
                champ_modifie = True
            if not livre.editeur and editeur:
                livre.editeur = editeur
                champ_modifie = True
            if not livre.annee and annee:
                livre.annee = annee
                champ_modifie = True
            if not livre.categorie and categorie:
                livre.categorie = categorie
                champ_modifie = True
            if not livre.proprietaire and proprietaire:
                livre.proprietaire = proprietaire
                champ_modifie = True
            if champ_modifie:
                modifies += 1

    db.session.commit()
    print(f"{ajoutes} livre(s) ajouté(s), {modifies} livre(s) mis à jour")