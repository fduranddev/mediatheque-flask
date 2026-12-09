-- Correction des catégories mal orthographiées ou en variante (table livre)
BEGIN;

UPDATE livre SET categorie = 'Roman'    WHERE categorie IN ('roman', 'Romain', 'Nathalie');
UPDATE livre SET categorie = 'Histoire' WHERE categorie IN ('Hsitoire', 'Histoire, Relations internationales');
UPDATE livre SET categorie = 'Académie' WHERE categorie = 'académie';
UPDATE livre SET categorie = 'Essai'    WHERE categorie = 'Essais';
UPDATE livre SET categorie = 'Philosophie/Sociologie/Essais' WHERE categorie = 'Philosophie/Sociologie';

COMMIT;

-- Vérification
SELECT categorie, COUNT(*) FROM livre GROUP BY categorie ORDER BY 2 DESC;