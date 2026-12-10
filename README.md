git init . (La premièere fois)
git add .
git commit -m "premier commit"
git branch -M main
git remote add origin https://github.com/fduranddev/mediatheque-flask.git
git push -u origin main

git config --global user.name "Frédéric Durand"
git config --global user.email "fduranddev@gmail.com"

git remote add origin https://github.com/fduranddev/mediatheque-flask.git
git branch -M main
git push -u origin main


```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask --app app run --debug
```

## ***Export de la base de données Sqlite au format livre.csv***

```bash
sqlite3 mediatheque.db 
.headers on
.mode csv
.output livres.csv
SELECT * FROM livre;
.output stdout
.quit
```

## ***ChatGPT***

```bash
/fiche-de-lecture Orwell, 1984

/livre_auteur
CAMUS, Albert, L'Étranger
ORWELL, George, 1984
ARENDT, Hannah, Les Origines du totalitarisme

LIVRES = [
    ("CAMUS Albert", "L'Étranger", "Folio", 1972, "Roman"),
    ("ORWELL George", "1984", "Gallimard", 1950, "Roman"),
    ("ARENDT Hannah", "Les Origines du totalitarisme", "Gallimard", 2002, "Philosophie"),
]

/liste_dvds
La bataille de Gaulle: L'Age de fer
La bataille de Gaulle: J'écris ton nom

DVDS = [
    # (titre, réalisateur, année, durée en minutes, genre)

    ("La Bataille de Gaulle : L'Âge de fer", "Antonin Baudry", 2026, 159, "Drame historique, guerre"),
    ("La Bataille de Gaulle : J'écris ton nom", "Antonin Baudry", 2026, 160, "Drame historique, guerre"),
]

/cd_chanteur Artiste, Titre du CD
/cd_chanteur Gwenaël Kerléo, Terre Celte
```

```python
CDS = [
    # (titre, artiste, année, label, genre)

    ("Terre Celte", "Gwenaël Kerléo", 1996, "Coop Breizh", "Musique celtique"),
]

```

# ***Requêtes utiles***

```sql
SELECT auteur, titre
FROM livre
ORDER BY auteur ASC, titre ASC;

SELECT realisateur, titre
FROM dvd
ORDER BY realisateur ASC, titre ASC;

SELECT artiste, titre
FROM cd
ORDER BY artiste ASC, titre ASC;

SELECT titre
FROM livre
WHERE proprietaire IS NULL ORDER by titre;

# Détection des doublons

SELECT titre, auteur, COUNT(*) AS occurrences
FROM livre
GROUP BY titre, auteur
HAVING COUNT(*) > 1;

╭──────────────────────────────┬─────────────────┬─────────────╮
│            titre             │     auteur      │ occurrences │
╞══════════════════════════════╪═════════════════╪═════════════╡
│ Anna Karénine                │ TOLSTOÏ Léon    │           2 │
│ Balzac                       │ ZWEIG Stefan    │           2 │
│ Du bonheur                   │ LENOIR Frédéric │           2 │
│ L'élégance du hérisson       │ BARBERY Muriel  │           2 │
│ Le Peuple d'en bas           │ LONDON Jack     │           2 │
│ Le lambeau                   │ LANCON Philippe │           2 │
│ Les Misérables               │ HUGO Victor     │           2 │
│ Pensées pour moi-même        │ AURELE Marc     │           2 │
│ Résister                     │ SAQUE Salomé    │           2 │
│ Sauve-toi, la vie t'appelle  │ CYRULNIK Boris  │           2 │
│ Soumission à l'autorité      │ MILGRAM Stanley │           2 │
│ Un peu, beaucoup, à la folie │ MORIARTY Liane  │           2 │
╰──────────────────────────────┴─────────────────┴─────────────╯
```

## ***Sauvegarde***

- **1ère méthode:**

```sql
.backup sauvegardes/mediatheque_backup.db
```

- **2ème méthode:**
  
```sql
VACUUM INTO 'sauvegardes/mediatheque_2027_12_09.db';
```

- **3ème méthode:**
  
```sql
.output sauvegardes/mediatheque_dump.sql
.dump
.output

.sh dir sauvegardes/
mediatheque_2027_12_09.db  mediatheque_dump.sql
mediatheque_backup.db
```

## ***Restauration***

```sql
.restore sauvegardes/mediatheque_backup.db
PRAGMA integrity_check;
╭─────────────────╮
│ integrity_check │
╞═════════════════╡
│ ok              │
╰─────────────────╯
SELECT COUNT(*) FROM livre;
╭──────────╮
│ COUNT(*) │
╞══════════╡
│     2108 │
╰──────────╯
sqlite3 from_dump.db
SQLite version 3.55.0 2026-12-07 14:18:39
Enter ".help" for usage hints.

.read sauvegardes/mediatheque_dump.sql
PRAGMA integrity_check;
╭─────────────────╮
│ integrity_check │
╞═════════════════╡
│ ok              │
╰─────────────────╯
SELECT COUNT(*) FROM livre;
╭──────────╮
│ COUNT(*) │
╞══════════╡
│     2108 │
╰──────────╯
```

## ***Générateur de code barre***

ALTER TABLE livre ADD COLUMN code_barre_svg VARCHAR(255);
SQLite-3.54 mediatheque.db-> UPDATE livre
SET code_barre_svg = 'codes_barres/9782021097825.svg'
WHERE isbn = '978-2021097825';