# {{NOM_PROJET}}

Point d'entrée du projet pour tout agent (Claude Code, Codex…) et tout collègue. Organisation type Audiar : plugin `audiar`, skill `projet-type-audiar`.

## Projet

- Objet : à compléter (détail dans `02_methode/projet.md`).
- Code projet du programme de travail Audiar : à compléter.
- Périmètre géographique : à compléter (détail dans `02_methode/regles_methode.md`).
- Commanditaire et partenaires : à compléter (lettre de commande dans `02_methode/cadrage/`).
- État au {{DATE}} : projet créé (tâches et journal dans `06_pilotage/suivi_projet.md`).
- Version de l'organisation type : {{VERSION}} (skill `projet-type-audiar`, journal des changements `CHANGELOG.md` du skill).
- Rangement des données : par thème (sujets d'analyse) ou par source : à compléter. Le nom choisi sert de `<theme>` dans tous les dossiers.
- Données de référence dans PostgreSQL : non (sinon, indiquer la base et le schéma).
- Sous-projets : aucun.

## Index

| Fichier | Contenu |
|---|---|
| `01_data/index_donnees.md` | sources par thème : producteur, millésime, licence, sensibilité, métadonnées |
| `02_methode/projet.md` | objet, commande, code projet, contexte |
| `02_methode/regles_methode.md` | périmètre, règles métier, choix de représentation, méthode |
| `02_methode/notes_reflexion.md` | pistes et idées en cours, avec leur statut |
| `03_benchmark/_recap_benchmark.xlsx` | documents repérés ailleurs |
| `05_productions/suivi_productions.md` | rendus du projet et leurs liens vers données, analyses, code, benchmark, méthode |
| `06_pilotage/suivi_projet.md` | tâches et journal du projet |{{INDEX_TERRAIN}}

## Skills

Avant d'appliquer un skill, lire son `SKILL.md`. Skills globaux : installés sur le poste, valables pour tous les projets. Skills du projet : propres à ce projet, dans `.claude/skills/<nom>/SKILL.md`.

| Besoin | Skill | Portée |
|---|---|---|
| Organisation du projet, index, vérification | `projet-type-audiar` | global |

<!-- Ajouter une ligne par skill utile au projet, par exemple :
| Graphiques et cartes à la charte Audiar | `audiar-dataviz` | global |
| Rédaction de l'étude | `audiar_redaction_atlas_etude` | global |
| Procédure propre au projet (gabarit de carte spécifique…) | `<nom>` | projet |
-->

## Écarts à l'organisation type

L'organisation type est une base, pas un carcan. Un dossier ou sous-dossier propre au projet (environnement technique, besoin particulier) se crée quand l'organisation type ne couvre pas le besoin, et se déclare ici : chemin, rôle, index ou suivi éventuel. Les dossiers du socle ne se renomment ni ne se suppriment.

| Chemin | Rôle | Index ou suivi |
|---|---|---|
<!-- Exemple : | `04_code/r/` | scripts R du projet | décrit dans `02_methode/regles_methode.md` | -->

## Règles

1. Toute création, modification, suppression ou archivage met à jour l'index concerné dans la même opération. Puis pré-remplir les index et vérifier (`completer_index.py` puis `verifier_projet.py`, scripts du plugin `audiar`), et corriger les erreurs avant de rendre la main.
   Avec Claude Code, le plugin le fait seul à la fin de chaque réponse : compléter les lignes « à compléter » qu'il signale. Pour le lancer à la main ou sans le plugin : invoquer le skill `projet-type-audiar`, qui donne le chemin des scripts sur ce poste.
2. `06_pilotage/suivi_projet.md` se met à jour à la demande de l'utilisateur ou quand une production passe à « À jour » ou « Archivée », pas à chaque échange. `02_methode/notes_reflexion.md` : écrire à la demande ; une piste retenue passe dans `regles_methode.md` ou devient une tâche.
3. Source « potentiellement sensible » dans `index_donnees.md` (données fermées ou payantes) : demander l'accord de l'utilisateur avant tout traitement.
4. Avant d'exploiter un thème : lire `01_data/metadonnees/<theme>/notes_usage.md`, puis les guides en `.md` plutôt qu'en PDF (revenir au PDF si un tableau converti paraît incohérent). Convertir un nouveau PDF avec `markitdown fichier.pdf -o fichier.md` et garder les deux.
5. `01_data/brut/` et `02_methode/cadrage/` contiennent des fichiers reçus : ne jamais les modifier, renommer ni supprimer. Nouvelle livraison ou nouveau millésime : nouveau fichier avec son millésime dans le nom, l'ancien va dans `99_archives/` après accord de l'utilisateur, la ligne d'`index_donnees.md` est mise à jour.
6. Un même nom de thème (ou de source, selon le rangement choisi), court, relie `01_data/brut`, `traite`, `analyse`, `metadonnees`, `04_code` et `05_productions/<type>`. Le chemin complet reste sous 260 caractères. Code ou rendu qui croise plusieurs thèmes : `04_code/<langage>/_synthese/`, `05_productions/<type>/_synthese/`.
7. `01_data/traite/<theme>/` contient `tables/` (CSV, XLSX) et `geo/` (GPKG, SHP). Ce ne sont pas des productions : ils ne vont pas dans le suivi.
8. `05_productions` est en miroir de `01_data` : `05_productions/<type>/<theme>/<sous_theme>/<production>/`, avec `<type>` parmi `dataviz`, `cartes`, `tableaux_bord`, `redaction_publications`, `presentations`, et `<theme>` le nom du dossier de thème de `01_data`. `<sous_theme>` est libre et facultatif (`<type>/<theme>/<production>/` reste valable) ; un rendu qui croise plusieurs thèmes va dans `<type>/_synthese/<production>/`. Un nouveau rendu va dans `05_productions/<type>/<theme>/<sous_theme>/`, jamais posé directement dans `<type>/`. `dataviz/`, `cartes/`, `tableaux_bord/` se régénèrent par script ; `redaction_publications/` et `presentations/` sont faits à la main, en versions successives.
9. Nommage `AAAA_MM_sujet_vNN` (dossier ou fichier de production), sans accents ni espaces. Une seule version de référence par livrable ; les anciennes vont dans `99_archives/`.
10. Une décision de `06_pilotage` qui change la méthode met aussi à jour `02_methode/regles_methode.md`. La charte graphique est celle de l'Audiar : seuls les choix propres au projet vont dans `regles_methode.md`.
11. `04_code/qgis/` : scripts PyQGIS, modèles, styles `.qml`. Le projet `.qgz` reste à la racine de `01_data/`.
12. Pas de `tmp/` dans le projet. Ne jamais déplacer un fichier sans tableau « ancien chemin, nouveau chemin » validé par l'utilisateur ; ne pas déplacer `.git`, `.claude/`, `.mcp.json`, `CLAUDE.md`, `AGENTS.md`.
13. Si `01_data/terrain_entretiens/` existe (projet avec observations ou entretiens) : observations et entretiens, une ligne par fichier dans `01_data/terrain_entretiens/index_terrain_entretiens.md`. Données de personnes : ne pas traiter un compte rendu nominatif sans accord ; travailler sur une version anonymisée (codes E01, E02…), noms de fichiers sans nom de personne.
14. Ne jamais lire, lister ni écrire sur le disque Z: de l'agence, ni lancer un script qui y accède. Une donnée qui s'y trouve : demander à l'utilisateur de la copier dans `01_data/brut/`.
15. Aucun chiffre sans périmètre, millésime, unité et source, dans une analyse comme dans un rendu. Les précisions propres au projet (périmètre, millésimes, unités) sont dans `02_methode/regles_methode.md`.
16. Fichier reçu d'un partenaire et non décrit par une notice publiée : une fiche `01_data/metadonnees/<theme>/fiche_source.md` (gabarit `fiche_source.md` du skill) avec le contenu réel, les pièges de lecture et le niveau de confiance, citée dans la colonne « Métadonnées » d'`index_donnees.md`. À rédiger avec l'utilisateur.
17. Besoin non couvert par l'organisation type : proposer à l'utilisateur l'emplacement et le rôle du dossier avant de le créer, de préférence comme sous-dossier du dossier existant le plus proche ; après accord, le créer et le déclarer dans la section « Écarts à l'organisation type ». Un dossier de production reste suivi dans `05_productions/suivi_productions.md`. Nouveau dossier à la racine : numéro à partir de 08 (07 est réservé aux sous-projets), avant `99_archives`.
