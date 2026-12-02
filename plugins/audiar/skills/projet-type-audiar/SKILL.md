---
name: projet-type-audiar
description: Organisation type des projets d'étude Audiar (01_data à 99_archives, un index par dossier, suivi des productions). À utiliser pour créer un nouveau projet, ranger ou restructurer un dossier d'étude, ou maintenir ses index et vérifier sa cohérence après une création, une modification, une suppression ou un archivage de fichier.
---

# Projet type Audiar

Crée, range et maintient un projet d'étude selon l'organisation type Audiar. Les règles vivent dans l'`AGENTS.md` de chaque projet (gabarit `gabarits/AGENTS.md`) ; ce skill dit comment les appliquer.

## Emplacements

Ce skill fait partie du plugin `audiar` (marketplace `audiar-ia`). Les scripts et gabarits sont dans le dossier du plugin, qui est `${CLAUDE_PLUGIN_ROOT}` sur ce poste : utiliser ce chemin tel quel dans les commandes (il est substitué au chargement du skill).

- Installation du plugin et test : `${CLAUDE_PLUGIN_ROOT}/LISEZMOI.md`. Aucun chemin d'installation à connaître : le plugin est trouvé par Claude Code, quel que soit le poste.
- Scripts : `${CLAUDE_PLUGIN_ROOT}/scripts/` : `creer_projet.py`, `completer_index.py`, `verifier_projet.py`, `test_projet_type.py`. Toujours les appeler dans le plugin, jamais les copier dans un projet.
- Vue d'ensemble illustrée : `${CLAUDE_PLUGIN_ROOT}/reference/espace_travail_ia.html`. Exemple rempli : `${CLAUDE_PLUGIN_ROOT}/reference/exemple_suivi_productions.md`. Gabarits : `${CLAUDE_PLUGIN_ROOT}/gabarits/`.

## Arborescence

```
<projet>/
  AGENTS.md  CLAUDE.md (@AGENTS.md)
  01_data/            <projet>.qgz ; index_donnees.md ; brut/<theme>/ ; traite/<theme>/tables|geo/ ;
                      analyse/<theme>/ ; metadonnees/<theme>/ (notes_usage.md, guides PDF + .md, dictionnaires)
                      terrain_entretiens/ (optionnel) : observations/ entretiens/ index_terrain_entretiens.md
  02_methode/         projet.md ; regles_methode.md ; notes_reflexion.md ; cadrage/
  03_benchmark/       _recap_benchmark.xlsx ; <sous-thème>/
  04_code/            sql/<theme>/ ; python/<theme>/ ; python/_synthese/ ; qgis/
  05_productions/     suivi_productions.md ; <type>/<theme>/<sous_theme>/<production>/ ; <type>/_synthese/
                      <type> = dataviz cartes tableaux_bord redaction_publications presentations
  06_pilotage/        suivi_projet.md (tâches et journal)
  07_<sujet>/ (optionnel)        99_archives/
```

`01_data/brut/` et `02_methode/cadrage/` : fichiers reçus, jamais modifiés ni supprimés ; nouveau millésime = nouveau fichier, ancien en `99_archives/` après accord.

`01_data/terrain_entretiens/` : projets avec observations de terrain, relevés ou entretiens (`creer_projet.py --terrain`). Une ligne par fichier dans `index_terrain_entretiens.md` : date, interlocuteur (fonction, pas le nom), thème, sensibilité. Comptes rendus nominatifs = « potentiellement sensible » : accord de l'utilisateur, puis version anonymisée (codes E01, E02…) ; fichiers nommés `AAAA_MM_JJ_code`, jamais par nom de personne.

`02_methode/cadrage/` : documents reçus qui s'imposent à l'étude (lettre de commande du partenaire, fiche projet Audiar, extrait du programme de travail avec le code projet, cahier des charges, documents de planification, textes réglementaires). `03_benchmark/` : ce que d'autres ont fait.

`05_productions/` : rendus rangés en miroir de `01_data`, `05_productions/<type>/<theme>/<sous_theme>/<production>/`. `<type>` : `dataviz`, `cartes`, `tableaux_bord`, `redaction_publications` ou `presentations`. `<theme>` : le même nom que dans `01_data`. `<sous_theme>` : libre et facultatif (`<type>/<theme>/<production>/` reste valable), nom court pour tenir sous 260 caractères. Rendu qui croise plusieurs thèmes : `<type>/_synthese/<production>/`. La production se nomme `AAAA_MM_sujet_vNN` (dossier ou fichier). Exemple : `05_productions/dataviz/accueil_etudiants/logement_etudiant/2026_12_loyer_median_t1_metropoles_2023_v01/`.
**Consigne : un nouveau rendu va dans `05_productions/<type>/<theme>/<sous_theme>/`, en miroir de `01_data`, jamais posé directement dans `<type>/`.** Les projets plus anciens, à plat, restent valables (avertissement seulement) : ne déplacer leurs rendus qu'après validation d'un tableau « ancien chemin, nouveau chemin ».

## Créer un projet

1. Entretien de démarrage. Poser en un seul message, sans autre préalable, au plus neuf questions :
   - nom du projet (proposer un nom court si l'utilisateur n'en donne pas). Le dossier du projet est celui où la session est ouverte, s'il est vide ou ne contient que des fichiers cachés : ne pas le demander. Sinon seulement, demander où créer le projet ;
   - objet de l'étude et question principale ;
   - pour qui : commanditaire, partenaires, destinataires ; code projet du programme de travail ;
   - territoire et période étudiés ;
   - données prévues : sources connues, données à demander à des partenaires ;
   - productions attendues (note, atlas, cartes, tableau de bord, présentation) et échéances ;
   - entretiens ou observations de terrain prévus (oui : option `--terrain`) ;
   - rangement des données : par thème (sujet d'analyse : `emploi` réunit Urssaf et GIP-MDS, `entreprises` contient Sirene) ou par source (`urssaf`, `gip_mds`, `sirene`). Proposer les deux noms de dossiers déduits des réponses, pour que l'utilisateur choisisse ;
   - autre chose à savoir (contraintes, documents de cadrage déjà reçus).
   Selon le rangement choisi, les dossiers de données portent un nom de thème ou de source (minuscules, chiffres, `_`, 20 caractères au plus) ; dans la suite, `<theme>` désigne ce nom. Noter le choix dans la section « Projet » d'`AGENTS.md`. Sans réponse, ranger par thème. Ne pas demander s'il faut un sous-projet ou un dossier terrain, ni annoncer ce qui n'a pas été créé : terrain selon la réponse, sous-projet seulement si les réponses le suggèrent.
2. Lancer `python "${CLAUDE_PLUGIN_ROOT}/scripts/creer_projet.py" "<dossier>" --nom "<nom>" --themes a,b [--sous-projet sujet] [--terrain]`. Il crée aussi, pour chaque thème, `05_productions/<type>/<theme>/` (cinq types) et `05_productions/<type>/_synthese/`.
3. Remplir aussitôt, sans redemander d'accord, à partir des réponses : section « Projet » d'`AGENTS.md` (résumé court : objet, code projet, commanditaire, périmètre) ; `02_methode/projet.md` (commande, contexte, livrables, destinataires) ; `02_methode/regles_methode.md` (périmètre géographique et temporel) ; `01_data/index_donnees.md` (une ligne par source connue, avec sa sensibilité) ; `06_pilotage/suivi_projet.md` (premières tâches et échéances, demandes de données, questions ouvertes). Ce qui n'est pas connu reste « à compléter ». Proposer ensuite la section « Skills » d'`AGENTS.md` d'après les productions attendues.
4. Lancer `python "${CLAUDE_PLUGIN_ROOT}/scripts/verifier_projet.py" "<dossier>"` : 0 erreur attendue.
5. Si le projet a été créé ailleurs que dans le dossier de la session : dire à l'utilisateur d'ouvrir une nouvelle session Claude Code dans le dossier du projet pour y travailler : c'est là qu'`AGENTS.md` est lu et que le contrôle de fin de réponse s'applique. Le contrôle vérifie le dossier dans lequel la session est ouverte, pas un projet créé ailleurs depuis cette session.

Le plugin fournit aussi un contrôle de fin de session (hook « Stop » de Claude Code, `hooks/hooks.json`) qui, à la fin de chaque réponse de l'agent, lance `completer_index.py` puis la vérification. Il ne pose rien dans le projet. Silencieux si tout est en ordre, et dans tout dossier qui n'est pas un projet à l'organisation type ; sinon les erreurs reviennent à l'agent, qui corrige avant de rendre la main ; au second passage, il laisse finir et prévient l'utilisateur.

## Questions, demandes, fiches, version

- `06_pilotage/suivi_projet.md` : sections « Questions ouvertes » (statut ouverte ou tranchée) et « Demandes de données » (attendue, reçue, abandonnée). Une demande reçue passe dans `index_donnees.md`.
- `02_methode/regles_methode.md`, tableau « Choix de méthode » : colonnes « Options écartées » et « Statut » (provisoire, acté, abandonné).
- Fichier reçu d'un partenaire sans notice : `01_data/metadonnees/<theme>/fiche_source.md`, d'après `gabarits/fiche_source.md` (contenu réel, pièges de lecture, niveau de confiance) ; à rédiger avec l'utilisateur ; l'avertir si une source sensible n'a pas de métadonnées.
- `AGENTS.md` note la version de l'organisation type du projet. Fichiers `VERSION` et `CHANGELOG.md` du skill : après toute évolution des gabarits ou des scripts, augmenter la version et ajouter une entrée au journal.

## Adapter l'organisation à un projet

L'organisation type vise la plupart des études ; elle n'est pas figée. Quand un besoin n'est pas couvert (environnement technique d'un logiciel, enquête, données d'un type particulier…) :

1. Chercher d'abord un emplacement dans l'existant : sous-dossier du dossier le plus proche (`04_code/r/`, `01_data/raster/`…), plutôt qu'un dossier à la racine.
2. Proposer à l'utilisateur le chemin et le rôle, attendre son accord, puis créer.
3. Déclarer l'écart dans la section « Écarts à l'organisation type » d'`AGENTS.md` (chemin, rôle, index ou suivi). Sans cela, `verifier_projet.py` avertit, sans bloquer.
4. Un nouveau dossier racine prend un numéro à partir de 08, avant `99_archives` (07 est réservé aux sous-projets). Ne jamais renommer ni supprimer un dossier du socle.
5. Un dossier qui contient des rendus reste suivi dans `suivi_productions.md` ; un dossier de données reçues reste en lecture seule et décrit dans `index_donnees.md`.
6. Sous-thème de `05_productions/<type>/<theme>/` : niveau libre et facultatif, nom court, sans accent ni espace, qui suit le découpage du thème dans `01_data` (par exemple `logement_etudiant`). Le créer avec le rendu, sans accord préalable ni déclaration : ce n'est pas un écart.

Un écart qui revient dans plusieurs projets est un signal : le signaler à l'utilisateur pour qu'il envisage de l'intégrer au socle.

## Skills du projet

`AGENTS.md` contient une section « Skills » : un tableau besoin, skill, portée (`global` ou `projet`). Elle route l'agent vers les skills globaux installés sur le poste (valables pour tous les projets) et vers les skills propres au projet. Un skill propre au projet se range dans `.claude/skills/<nom>/SKILL.md` et sert à une procédure répétée qui lui est spécifique ; une règle ou un choix d'étude va dans `regles_methode.md`, pas dans un skill. Autre agent que Claude Code : citer le chemin du `SKILL.md` dans le tableau.

## Ranger un dossier existant

1. Lister l'existant. Proposer un tableau « ancien chemin, nouveau chemin ». Ne rien déplacer avant validation de l'utilisateur.
2. `creer_projet.py "<dossier>" --completer --themes ... [--terrain]` ajoute ce qui manque sans rien écraser.
3. Déplacer, puis corriger les chemins en dur : scripts, `AGENTS.md`, projet `.qgz`, requêtes SQL, raccourcis. Rendus à plat dans `05_productions/<type>/` : les proposer en miroir (`<type>/<theme>/<sous_theme>/`) dans le même tableau.
4. Remplir les index, lancer la vérification.

Ne jamais déplacer `.git`, `.claude/`, `.mcp.json`, `CLAUDE.md`, `AGENTS.md`.

## Maintenir

Après toute création, modification, suppression ou archivage, dans la même opération :

| Changement | Index à mettre à jour |
|---|---|
| Source ou thème de données | `01_data/index_donnees.md` (section `## <theme>`) |
| Production de `05_productions` | `05_productions/suivi_productions.md` ; le rendu est rangé dans `05_productions/<type>/<theme>/<sous_theme>/` |
| Document de benchmark | `03_benchmark/_recap_benchmark.xlsx` |
| Entretien, observation, relevé de terrain | `01_data/terrain_entretiens/index_terrain_entretiens.md` |
| Décision qui change la méthode | `02_methode/regles_methode.md` |
| Fichier archivé | sa ligne passe à « Archivée », fichier dans `99_archives/` |
| Métadonnées ou guide reçu | `01_data/metadonnees/<theme>/`, PDF converti en `.md`, colonne Métadonnées d'`index_donnees.md` |

Ces deux fichiers ne suivent pas cette règle :
- `06_pilotage/suivi_projet.md` : à la demande (« fais le point ») ou quand une production passe à « À jour » ou « Archivée ». Pas à chaque échange. Une tâche « fait » ajoute une ligne au journal.
- `02_methode/notes_reflexion.md` : à la demande. Une piste retenue passe dans `regles_methode.md` ou devient une tâche.

Puis lancer `completer_index.py` (ajoute les sections de thème et les lignes de production manquantes, marquées « à compléter » dans une section « À classer », et passe à « Archivée » les productions déplacées dans `99_archives`), compléter ces lignes et les ranger dans la section de leur thème, lancer `verifier_projet.py`, corriger les erreurs, dire à l'utilisateur ce qui reste en avertissement. Avec Claude Code, le contrôle de fin de session lance ces deux scripts seul.

## Ce que vérifie `verifier_projet.py`

- Erreurs : dossier ou index manquant ; `CLAUDE.md` sans `@AGENTS.md` ; thème de `01_data` absent d'`index_donnees.md` ; sensibilité autre que `ouverte` ou `potentiellement sensible` ; colonne manquante dans un index ; chemin du suivi introuvable ; rendu sans chemin de script (ni « manuel ») ; fichier de `05_productions` absent du suivi ; statut de tâche invalide ou section Tâches ou Journal manquante dans `suivi_projet.md` ; ligne « à compléter » dans le suivi ; chemin de 260 caractères ou plus ; dossier `tmp/` ; avec `01_data/terrain_entretiens/` : `index_terrain_entretiens.md` absent, fichier de `terrain/` non listé, sensibilité invalide.
- Avertissements : nom hors règle (thème, production, espace, accent) ; fichier en vrac dans `traite/<theme>/` ou `05_productions/` ; production posée directement dans `05_productions/<type>/` (à ranger dans `<type>/<theme>/` ou `<type>/_synthese/`) ; dossier de `05_productions/<type>/` qui n'est ni un thème de `01_data` ni `_synthese` ; dossier de code sans thème ; production listée sans fichier ; rendu par script sans chemin de données ; thème sans `notes_usage.md` ; source sensible sans métadonnées ; section « Questions ouvertes » ou « Demandes de données » absente ; version de l'organisation type différente de celle du skill ; `AGENTS.md` sans section « Skills » ; PDF de métadonnées sans `.md` ; `.qgz` dans `04_code`.

## Pièges

- Avant d'exploiter un thème : lire `metadonnees/<theme>/notes_usage.md`, puis les guides en `.md` plutôt qu'en PDF (moins de jetons) ; revenir au PDF si un tableau converti paraît incohérent. Conversion : `markitdown guide.pdf -o guide.md` (si MarkItDown est installé), garder les deux.
- `notes_usage.md` est rédigé par l'utilisateur : proposer un ajout, ne pas l'écrire sans accord.
- Pas de fichier de charte graphique dans le projet : la charte est celle de l'Audiar. Seuls les choix propres au projet vont dans `regles_methode.md`, section « Choix de représentation ».
- Les CSV et couches de `traite` ne sont pas des productions : pas de ligne dans le suivi.
- Graphique, carte ou tableau de bord : le script qui le génère existe dans `04_code` et la colonne Données cite les fichiers de `traite`. Pas de rendu de ce type fait à la main.
- Colonne Gabarit : texte libre, non vérifié. Nom du gabarit de graphique ou de carte utilisé (skill `audiar-dataviz` ou module du projet), ou modèle Office Audiar pour une rédaction ou une présentation.
- Source « potentiellement sensible » : demander l'accord de l'utilisateur avant de l'ouvrir ou de la traiter.
- Thème sans dossier `brut` (données dans PostgreSQL) : le dire dans `index_donnees.md`, avec la base et le schéma.
- Après une modification d'un script du skill : `python scripts/test_projet_type.py` doit afficher `OK`.
