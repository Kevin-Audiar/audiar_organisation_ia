# Plugin audiar : installation

Plugin Claude Code (version d'exploration). Il contient le skill `projet-type-audiar` (organisation type des projets d'étude Audiar), ses gabarits et scripts, et le contrôle de fin de session. Vue d'ensemble : `reference/espace_travail_ia.html`.

Contrairement à la copie du skill dans `~/.claude/skills`, aucun chemin d'installation n'est à connaître : Claude Code retrouve le plugin lui-même, et les scripts sont appelés par `${CLAUDE_PLUGIN_ROOT}`.

## Prérequis

- Claude Code (application Desktop ou terminal) à jour.
- Python 3.10 ou plus récent, accessible par la commande `python`, sans bibliothèque supplémentaire.
- Facultatif : MarkItDown, pour convertir les guides PDF en Markdown (`pip install markitdown`).

## Installer

Depuis GitHub (le dépôt est le marketplace) :

```
claude plugin marketplace add Kevin-Audiar/audiar_organisation_ia
claude plugin install audiar@audiar-ia
```

Autre possibilité, à partir du dossier partagé :

Le dossier `projet-type-audiar-plugin` est un marketplace local : il contient `.claude-plugin/marketplace.json` et le plugin dans `plugins/audiar/`. Chaque poste l'ajoute avec son propre chemin d'accès au dossier (OneDrive ou copie locale), puis installe le plugin :

```
claude plugin marketplace add "<chemin du dossier projet-type-audiar-plugin>"
claude plugin install audiar@audiar-ia
```

Dans une session, les commandes équivalentes sont `/plugin marketplace add <chemin>` puis `/plugin install audiar@audiar-ia`. Ouvrir ensuite une nouvelle session (ou `/reload-plugins`) : le skill apparaît sous le nom `audiar:projet-type-audiar`.

Avec un marketplace local, le plugin est lu sur place : une modification du dossier est prise en compte au démarrage suivant d'une session, sans réinstaller.

## Mettre à jour

Quand une nouvelle version est publiée (journal : `CHANGELOG.md`) :

```
claude plugin marketplace update audiar-ia
claude plugin update audiar@audiar-ia
```

Redémarrer ensuite Claude Code (nouvelle session). Les projets déjà créés ne sont pas modifiés : `verifier_projet.py` avertit quand leur version est plus ancienne que celle du plugin.

## Essayer sans installer

```
claude --plugin-dir "<chemin du dossier plugins/audiar>"
```

Le plugin n'est chargé que pour cette session. Pour contrôler la structure : `claude plugin validate "<chemin du dossier projet-type-audiar-plugin>"`.

## Vérifier

Lancer `scripts/test_projet_type.py` du plugin avec `python` : il doit afficher `OK`. Puis demander à l'agent : « crée un nouveau projet d'étude avec l'organisation type », ou appeler directement `scripts/creer_projet.py <dossier> --nom "<nom>" --themes theme1,theme2 [--terrain]`.

## Diffuser à toute l'équipe

- Chaque collègue lance les deux commandes ci-dessus avec son propre chemin.
- Pour imposer le plugin à tous les postes, un administrateur peut déclarer le marketplace (`extraKnownMarketplaces`) et activer le plugin (`enabledPlugins`) dans les réglages gérés. À étudier avec le GTIA.
- Si le dossier est synchronisé par OneDrive, vérifier que ses fichiers sont bien téléchargés sur le poste (pas en « fichiers à la demande »).

## Différences avec le skill dans `~/.claude/skills`

- Le contrôle de fin de session vient du plugin (`hooks/hooks.json`) : `creer_projet.py` ne pose plus de `.claude/settings.json` dans le projet. Il reste muet dans un dossier qui n'est pas un projet à l'organisation type.
- Les règles d'`AGENTS.md` ne citent plus de chemin de scripts : l'agent les trouve en invoquant le skill.
- Ne pas activer à la fois ce plugin et le skill `~/.claude/skills/projet-type-audiar` : deux contrôles de fin de session se déclencheraient.
