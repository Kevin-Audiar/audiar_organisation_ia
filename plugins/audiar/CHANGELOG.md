# Journal des changements du skill projet-type-audiar

La version courante est dans le fichier `VERSION`. Chaque projet note dans `AGENTS.md` la version avec laquelle il a été créé ; `verifier_projet.py` avertit quand elle diffère de celle du skill installé.

## 2.3.1 (décembre 2026)

- `completer_index.py` : en miroir, un rendu au nom hors règle est rattaché au dossier qui le contient directement, pas au sous-thème ; tests ajoutés pour `_synthese` et ce cas.

## 2.3.0 (décembre 2026)

- Rendus en miroir de `01_data` : `05_productions/<type>/<theme>/<sous_theme>/<production>/`, avec `<type>` parmi `dataviz`, `cartes`, `tableaux_bord`, `redaction_publications`, `presentations`. Le niveau `<sous_theme>` est libre et facultatif ; un rendu qui croise plusieurs thèmes va dans `<type>/_synthese/`. `creer_projet.py` crée `<type>/<theme>/` pour chaque thème et `<type>/_synthese/` ; avec `--completer`, il ne déplace rien.
- `verifier_projet.py` avertit (jamais d'erreur : les projets à plat restent valables) d'une production posée directement dans `05_productions/<type>/` et d'un dossier de ce niveau qui n'est ni un thème de `01_data` ni `_synthese`.
- `completer_index.py` lit le nom de la production à n'importe quelle profondeur (premier dossier ou fichier au nommage `AAAA_MM_sujet_vNN`) : il ne crée plus de ligne « à compléter » au nom du thème ou du sous-thème. Une telle ligne déjà présente se supprime à la main.
- Projets existants : rien n'est déplacé ; proposer le rangement en miroir dans un tableau « ancien chemin, nouveau chemin ».

## 2.2.0 (novembre 2026)

- Rangement des données au choix : l'entretien de démarrage demande s'il faut ranger les données par thème (sujet d'analyse, plusieurs sources par dossier) ou par source, en proposant les noms de dossiers déduits des réponses. Le choix est noté dans la section « Projet » d'`AGENTS.md` ; par défaut, par thème.

## 2.1.1 (novembre 2026)

- Démarrage dans le dossier du projet : si la session est ouverte dans un dossier vide (ou ne contenant que des fichiers cachés comme `.claude/`), c'est le dossier du projet ; l'agent ne le demande pas et n'invite plus à rouvrir une session. `creer_projet.py` accepte un tel dossier.

## 2.1.0 (novembre 2026)

- Entretien de démarrage : à la création, l'agent pose en un message au plus huit questions (objet, commanditaire, territoire, données, productions, terrain…), déduit les thèmes, crée le projet et remplit aussitôt `AGENTS.md`, `projet.md`, `regles_methode.md`, `index_donnees.md` et `suivi_projet.md`, sans redemander d'accord ; ce qui n'est pas connu reste « à compléter ».
- L'agent ne demande plus s'il faut un sous-projet ou un dossier terrain : terrain selon la réponse sur les entretiens.
- Après la création, l'agent invite à ouvrir une session dans le dossier du projet : le contrôle de fin de réponse vérifie le dossier de la session.

## 2.0.0 (novembre 2026, exploration)

- Empaquetage en plugin Claude Code `audiar` (marketplace local `audiar-ia`) : chemin des scripts fourni par `${CLAUDE_PLUGIN_ROOT}`, plus de chemin d'installation fixe.
- Contrôle de fin de session dans `hooks/hooks.json` : `creer_projet.py` ne pose plus `.claude/settings.json` ; le hook reste muet hors d'un projet à l'organisation type.
- Les règles d'`AGENTS.md` ne citent plus de chemin de scripts.
- Souplesse : section « Écarts à l'organisation type » dans `AGENTS.md` (dossiers propres au projet, à déclarer), règle 17 (proposer, faire valider, créer, déclarer), section « Adapter l'organisation à un projet » du skill. Le vérificateur avertit, sans bloquer, d'un dossier non déclaré.
- Pour le reste, contenu des gabarits et des scripts de contrôle inchangé par rapport à la 1.1.0.

## 1.1.0 (novembre 2026)

- Dossier facultatif `01_data/terrain_entretiens/` (observations, entretiens) et son index ; option `--terrain` de `creer_projet.py`.
- Section « Skills » dans `AGENTS.md` : skills globaux et skills du projet.
- Tableau « Choix de méthode » de `regles_methode.md` : colonnes « Options écartées » et « Statut ».
- `suivi_projet.md` : sections « Questions ouvertes » et « Demandes de données ».
- Modèle `gabarits/fiche_source.md` pour les fichiers reçus d'un partenaire ; avertissement si une source sensible n'a pas de métadonnées.
- Règles d'`AGENTS.md` : fichiers reçus non modifiables, disque Z de l'agence interdit, traçabilité des chiffres.
- Numéro de version du skill noté dans chaque projet.

Projets créés avant la 1.1.0 : le vérificateur avertit (sections ou colonnes absentes) sans bloquer ; ajouter à la main ce qui manque, ou lancer `creer_projet.py <dossier> --completer`.

## 1.0.0 (novembre 2026)

Première version : arborescence, index par dossier, suivi des productions, contrôle automatique de fin de session.
