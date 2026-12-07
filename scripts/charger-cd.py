from app import app, db, Cd


CDS = [
    ("Les Marquises - CD 7", "Jacques Brel", 1977, "Barclay", "Chanson française"),
    ("Troubadour", "J.J. Cale", 1976, "Shelter Records", "Blues, Rock"),
    ("Greatest Hits", "ZZ Top", 1992, "Warner Bros. Records", "Blues rock"),
    ("Quinze ans d'amour", "Jacques Brel", 1988, "Barclay", "Chanson française"),
    ("Chemin de brume", "Gwenaël Kerléo", 2000, "Coop Breizh", "Musique celtique"),
    ("Nature irlandaise", "Ted Scotto", None, None, "Musique irlandaise"),
    ("Les plus grandes douleurs", "Djam", None, None, None),
    ("Mind in 70's Pants", "Amyssis", None, None, "Musique électronique"),
    ("Blacc Hollywood", "Wiz Khalifa", 2014, "Atlantic Records", "Hip-hop, Rap"),
    ("Idylle", "Meghan", None, None, "Pop"),
    ("Back to the Disco - Le meilleur de la Disco (3 CD)", "Artistes divers", None, None, "Disco"),
    ("Irish Favourites (FG119)", "Artistes divers", None, None, "Musique irlandaise"),
    ("El Sikuri del Silencio", "Alaya", None, None, "Musique bolivienne, Andine"),
    ("Greek Dances - The Best Folk and Popular Dances", "Artistes divers", None, None, "Musique grecque"),
    ("Les Enfoirés font leur cinéma", "Les Enfoirés", 2009, "RCA", "Variété française, Live"),
    ("Dans l'œil des Enfoirés", "Les Enfoirés", 2011, "RCA", "Variété française, Live"),
    ("La Crise de nerfs !", "Les Enfoirés", 2010, "RCA", "Variété française, Live"),
    ("Le Secret des Enfoirés", "Les Enfoirés", 2008, "RCA", "Variété française, Live"),
    ("Le Village des Enfoirés", "Les Enfoirés", 2006, "RCA", "Variété française, Live"),
    ("La Caravane des Enfoirés", "Les Enfoirés", 2007, "RCA", "Variété française, Live"),
]

with app.app_context():
    db.create_all()

    ajoutes = 0
    modifies = 0

    for titre, artiste, annee, label, genre in CDS:

        cd = Cd.query.filter_by(
            titre=titre,
            artiste=artiste
        ).first()

        if cd is None:
            db.session.add(Cd(
                titre=titre,
                artiste=artiste,
                annee=annee,
                label=label,
                genre=genre,
            ))
            ajoutes += 1

        elif not cd.genre and genre:
            cd.genre = genre
            modifies += 1

    db.session.commit()

    print(f"{ajoutes} CD ajoutés, {modifies} genres renseignés")