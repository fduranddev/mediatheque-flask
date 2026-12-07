from app import app, db, Dvd



DVDS = [
    # (titre, réalisateur, année, durée en minutes, genre)

    ("La Charge héroïque", "John Ford", 1949, 104, "Western"),
    ("La Chevauchée fantastique", "John Ford", 1939, 96, "Western"),
    ("Alamo", "John Wayne", 1960, 0, "Western"),
    ("Rio Grande", "John Ford", 1950, 105, "Western"),
    ("Rio Bravo", "Howard Hawks", 1959, 136, "Western"),
    ("Sacramento", "William C. McGann", 1942, 84, "Western"),
    ("La Mine d'or perdue", "Robert N. Bradbury", 1935, 55, "Western"),
    ("À l'Ouest des montagnes", "Carl Pierson", 1934, 0, "Western"),
    ("L'Ange et le Mauvais Garçon", "James Edward Grant", 1947, 100, "Western"),
    ("Le Premier Rebelle", "William A. Seiter", 1939, 0, "Western"),
    ("Le Territoire sans loi", "Inconnu", 0, 0, "Western"),
    ("Terreur dans la ville", "Inconnu", 0, 0, "Western"),
    ("L'Homme de l'Utah", "Robert N. Bradbury", 1934, 51, "Western"),
    ("Le Cavalier de l'aube", "Inconnu", 0, 0, "Western"),
    ("Panique à Yucca City", "Robert N. Bradbury", 1934, 52, "Western"),
    ("La Ruée sanglante", "Inconnu", 0, 0, "Western"),
    ("Le Bagarreur du Kentucky", "George Waggner", 1949, 0, "Western"),
    ("L'Amazone aux yeux verts", "Inconnu", 0, 0, "Western"),
    ("L'Élixir du docteur Carter", "Inconnu", 0, 0, "Western"),
    ("Le Texan chanceux", "Inconnu", 0, 0, "Western"),
    ("Les Cavaliers du destin", "Robert N. Bradbury", 1933, 54, "Western"),
    ("L'Escadron noir", "Raoul Walsh", 1940, 91, "Western"),
    ("Justice pour l'innocent", "Armand Schaefer", 1933, 53, "Western"),
    ("Sous le soleil d'Arizona", "Harry L. Fraser", 1934, 52, "Western"),
]


with app.app_context():
    db.create_all()  # crée la table si elle n'existe pas
    ajoutes = 0
    modifies = 0
    for titre, realisateur, annee, duree, genre in DVDS:
        dvd = Dvd.query.filter_by(titre=titre).first()
        if dvd is None:
            # nouveau DVD : on l'ajoute
            db.session.add(Dvd(
                titre=titre,
                realisateur=realisateur,
                annee=annee,
                duree=duree,
                genre=genre,
            ))
            ajoutes += 1
        elif not dvd.genre and genre:
            # DVD existant sans genre : on complète uniquement le genre
            dvd.genre = genre
            modifies += 1
    db.session.commit() 
    print(f"{ajoutes} DVD ajoutés, {modifies} genres renseignés")