# Journal des changements du skill projet-type-audiar

La version courante est dans le fichier `VERSION`. Chaque projet note dans `AGENTS.md` la version avec laquelle il a été créé ; `verifier_projet.py` avertit quand elle diffère de celle du skill installé.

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
