# Données du projet

Projet : {{NOM_PROJET}}. Mis à jour le {{DATE}}.

Une section par thème ; le titre de section est le nom exact du sous-dossier dans `brut/`, `traite/`, `analyse/` et `04_code/`. Une ligne par source.

Sensibilité : `ouverte` (open data exploitable) ou `potentiellement sensible` (données fermées ou payantes : demander l'accord de l'utilisateur avant tout traitement).

Fichiers bruts : chemin dans `brut/<theme>/`, ou `PostgreSQL schéma.table` si la donnée n'existe qu'en base, ou `à télécharger` tant qu'elle n'est pas reçue. Métadonnées : `metadonnees/<theme>/` (dictionnaire, guides PDF et leur conversion Markdown, `notes_usage.md`).

<!-- Exemple de ligne :
| Recensement, mobilités professionnelles | Insee | 2022 | Licence ouverte Etalab | ouverte | brut/navettes/rp2022_mobpro.csv | metadonnees/navettes/ | analyse/navettes/2026_11_flux.md |
-->

{{SECTIONS_DONNEES}}