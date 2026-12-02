# Suivi des productions

Exemple fictif, sans données réelles. Projet : mobilités domicile-travail. Données : voir `01_data/index_donnees.md`. Mis à jour le 2026-11-10.

Une ligne par rendu de `05_productions` (pas les fichiers de `01_data/traite`). Une section par thème, plus « Synthèses et rendus » pour ce qui croise plusieurs thèmes.

Rangement en miroir de `01_data` : `05_productions/cartes/navettes/flux/2026_11_flux_domicile_travail_v02/` (sous-thème facultatif), `05_productions/dataviz/modes/2026_11_modes_transport_epci_v01/`, `05_productions/tableaux_bord/_synthese/2026_11_mobilites_tdb_v01/` (rendu qui croise plusieurs thèmes).

Chemins : Script depuis `04_code/`, Données et Analyse depuis `01_data/`, Référence depuis la racine du projet ; plusieurs chemins séparés par des virgules ; `manuel` si fait à la main. État : À jour, À modifier, Archivée.

## navettes

| Production | Description | Type | Script | Données | Analyse | Gabarit | Référence | Version | État | Date maj |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026_11_navetteurs_part_epci_v01 | Part des actifs qui travaillent hors de leur intercommunalité | Carte | python/navettes/03_carte_navetteurs.py | traite/navettes/tables/2022_actifs_epci.csv | analyse/navettes/2026_11_navetteurs.md | gabarit_carte | 03_benchmark/mobilite/atlas_navettes_autre_agence.pdf | v01 | À jour | 2026-11-10 |
| 2026_11_flux_domicile_travail_v02 | Principaux flux entre communes, au-dessus du seuil retenu | Carte | python/navettes/04_carte_flux.py | traite/navettes/geo/2022_flux_communes.gpkg | analyse/navettes/2026_11_flux.md | gabarit_carte | 02_methode/regles_methode.md (seuil des flux) | v02 | À jour | 2026-11-10 |

## modes

| Production | Description | Type | Script | Données | Analyse | Gabarit | Référence | Version | État | Date maj |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026_11_modes_transport_epci_v01 | Mode de transport principal par intercommunalité | Graphique | python/modes/05_graphique_modes.py | traite/modes/tables/2022_modes_epci.csv | | gabarit_graphique | | v01 | À modifier | 2026-11-06 |
| 2026_10_modes_transport_commune_v01 | Version par commune, remplacée ; dans 99_archives/ | Graphique | python/modes/05_graphique_modes.py | traite/modes/tables/2022_modes_communes.csv | | gabarit_graphique | | v01 | Archivée | 2026-11-06 |

## Synthèses et rendus

| Production | Description | Type | Script | Données | Analyse | Gabarit | Référence | Version | État | Date maj |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026_11_mobilites_tdb_v01 | Tableau de bord de synthèse, partageable avec les partenaires | Tableau de bord (XLSX) | python/_synthese/07_export_tableau_bord.py | traite/navettes/tables/, traite/modes/tables/ | | | | v01 | À jour | 2026-11-08 |
| 2026_11_note_mobilites_v03 | Note de synthèse, rédaction intermédiaire | Rédaction (DOCX) | manuel | productions ci-dessus | analyse/navettes, analyse/modes | modèle Word Audiar | 02_methode/projet.md | v03 | À modifier | 2026-11-10 |
| 2026_12_copil_mobilites_v01 | Support du comité de pilotage | Présentation (PPTX) | manuel | productions ci-dessus | | modèle PowerPoint Audiar | | v01 | À modifier | 2026-11-10 |
