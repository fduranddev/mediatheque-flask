git init .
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

## Export de la base de données Sqlite au format livre.csv

```bash
sqlite3 mediatheque.db 
.headers on
.mode csv
.output livres.csv
SELECT * FROM livre;
.output stdout
.quit
```

## ChatGPT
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

CDS = [
    # (titre, artiste, année, label, genre)

    ("Terre Celte", "Gwenaël Kerléo", 1996, "Coop Breizh", "Musique celtique"),
]