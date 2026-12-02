# audiar_organisation_ia

Organisation type des projets d'étude de l'Audiar conduits avec un agent IA : arborescence, index, suivi des productions et contrôle automatique, empaquetés en plugin Claude Code.

> **Statut : travail expérimental.** Cette organisation n'est pas adoptée officiellement par l'Audiar. Elle sert de base de discussion et d'essai. Le plugin n'a pas encore été observé en session réelle (voir « Limites »).

## Contenu

- `.claude-plugin/marketplace.json` : marketplace `audiar-ia`.
- `plugins/audiar/` : le plugin `audiar`.
  - `skills/projet-type-audiar/` : le skill (créer, ranger, maintenir un projet d'étude).
  - `hooks/hooks.json` : contrôle de fin de réponse, qui complète les index et signale les écarts.
  - `scripts/` : création, complétion des index, vérification et test (Python, bibliothèque standard).
  - `gabarits/` : fichiers types copiés dans chaque nouveau projet (`AGENTS.md`, index, fiches).
  - `reference/` : page de présentation de l'organisation (`espace_travail_ia.html`) et exemple de suivi des productions.

L'organisation est une base : un projet peut ajouter ses propres dossiers, à condition de les déclarer dans `AGENTS.md`.

Les rendus de `05_productions` sont rangés en miroir de `01_data` : `05_productions/<type>/<theme>/<sous_theme>/<production>/` (sous-thème facultatif, `<type>/_synthese/` pour un rendu qui croise plusieurs thèmes).

## Installation (Claude Code)

Prérequis : Claude Code à jour, Python 3.10 ou plus récent (commande `python`).

```
claude plugin marketplace add Kevin-Audiar/audiar_organisation_ia
claude plugin install audiar@audiar-ia
```

Dans une session, les commandes équivalentes sont `/plugin marketplace add Kevin-Audiar/audiar_organisation_ia` puis `/plugin install audiar@audiar-ia`. Ouvrir ensuite une nouvelle session : le skill `projet-type-audiar` est disponible.

Pour essayer sans installer, après avoir cloné le dépôt : `claude --plugin-dir "<chemin du clone>/plugins/audiar"`.

## Mise à jour

Pour récupérer une nouvelle version du plugin (journal des changements : `plugins/audiar/CHANGELOG.md`) :

```
claude plugin marketplace update audiar-ia
claude plugin update audiar@audiar-ia
```

Redémarrer ensuite Claude Code (nouvelle session). Les projets déjà créés ne sont pas modifiés.

## Utilisation

Créer un dossier vide pour le projet, ouvrir une session Claude Code dans ce dossier, puis demander à l'agent : « crée un nouveau projet d'étude avec l'organisation type dans ce dossier ». Il pose d'abord quelques questions sur le projet (objet, commanditaire, territoire, données, productions attendues), puis crée l'arborescence et remplit les premiers fichiers. Ouvrir ensuite une session Claude Code dans le dossier du projet : c'est là qu'`AGENTS.md` est lu et que le contrôle de fin de réponse s'applique. Le détail est dans `plugins/audiar/LISEZMOI.md` et `plugins/audiar/skills/projet-type-audiar/SKILL.md`. La page `plugins/audiar/reference/espace_travail_ia.html` présente l'organisation (à ouvrir dans un navigateur).

## Limites

- Le contrôle de fin de réponse (hook), le nom du skill dans la liste et le comportement dans l'application Desktop n'ont pas été observés en session réelle.
- Conçu pour Windows et Claude Code. Les scripts n'utilisent que la bibliothèque standard de Python.
- Ne pas activer en même temps une copie du skill dans `~/.claude/skills` : le contrôle se déclencherait deux fois.

## Licence

Tous droits réservés, usage interne à l'Audiar. Voir `LICENSE`.
