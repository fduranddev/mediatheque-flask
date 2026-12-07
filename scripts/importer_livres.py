"""
Importe Liste_livres.xlsx dans la table `livre` de mediatheque.db (SQLite).

Usage :
    python importer_livres.py Liste_livres.xlsx mediatheque.db
"""
import shutil
import sqlite3
import sys

import pandas as pd

XLSX = sys.argv[1] if len(sys.argv) > 1 else "Liste_livres.xlsx"
DB = sys.argv[2] if len(sys.argv) > 2 else "mediatheque.db"

# Le fichier xlsx n'a pas d'en-tête : colonnes dans l'ordre
# nom | prénom | titre | catégorie | lieu | (colonne annexe)
df = pd.read_excel(XLSX, header=None, dtype=str)
df.columns = ["nom", "prenom", "titre", "categorie", "lieu", "extra"]

# Nettoyage
df = df.dropna(how="all")                                   # lignes vides
df = df[~((df["nom"] == "nom") & (df["prenom"] == "prenom"))]  # en-tête égaré au milieu
df = df.dropna(subset=["titre"])                            # il faut au moins un titre
df = df.apply(lambda c: c.str.strip())
df = df.drop_duplicates()                                   # doublons exacts

# Corrections de catégories (à adapter à votre goût)
CORRECTIONS = {
    "Pholosophie": "Philosophie",
    "economie": "Economie",
    "Essais": "Essai",
    "Philosophie/Sociologie/Essai": "Philosophie/Sociologie/Essais",
}
df["categorie"] = df["categorie"].replace(CORRECTIONS)

# "Benoît" / "Nicolas" sont dans la colonne catégorie pour certaines lignes :
# on les déplace dans notes et on laisse la catégorie vide.
PERSONNES = {"Benoît", "Nicolas"}
est_personne = df["categorie"].isin(PERSONNES)
df["notes"] = None
df.loc[est_personne, "notes"] = df.loc[est_personne, "categorie"]
df.loc[est_personne, "categorie"] = None
# colonne annexe (5 lignes avec "Benoît")
df.loc[df["extra"].notna(), "notes"] = df["extra"]


def nettoyer(v):
    return None if pd.isna(v) else v


lignes = []
for r in df.itertuples():
    auteur = " ".join(x for x in (r.nom, r.prenom) if isinstance(x, str))
    lignes.append((
        r.titre,
        auteur or None,
        None,                 # editeur
        None,                 # annee
        None,                 # isbn
        nettoyer(r.categorie),
        nettoyer(r.lieu),     # etagere  <- "Saint-Maur"
        None,                 # lecture
        nettoyer(r.notes),
    ))

# Sauvegarde de la base avant modification
try:
    shutil.copy(DB, DB + ".bak")
except FileNotFoundError:
    pass

con = sqlite3.connect(DB)
cur = con.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS livre (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    titre     TEXT,
    auteur    TEXT,
    editeur   TEXT,
    annee     INTEGER,
    isbn      TEXT,
    categorie TEXT,
    etagere   TEXT,
    lecture   TEXT,
    notes     TEXT
)""")

# Évite les doublons si on relance le script
existants = set(cur.execute("SELECT titre, auteur FROM livre"))
nouvelles = [l for l in lignes if (l[0], l[1]) not in existants]

cur.executemany(
    """INSERT INTO livre (titre, auteur, editeur, annee, isbn,
                         categorie, etagere, lecture, notes)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
    nouvelles,
)
con.commit()
print(f"{len(nouvelles)} livres importés ({len(lignes) - len(nouvelles)} déjà présents).")
con.close()
