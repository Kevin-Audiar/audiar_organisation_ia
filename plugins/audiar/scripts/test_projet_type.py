#!/usr/bin/env python3
"""Test des scripts du skill : python test_projet_type.py (affiche OK, sinon AssertionError)."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ICI = Path(__file__).resolve().parent
CREER, VERIFIER = ICI / "creer_projet.py", ICI / "verifier_projet.py"
ENTETE = ("| Production | Description | Type | Script | Données | Analyse | Gabarit | Référence | Version | État | Date maj |\n"
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")


def lancer(*args, entree="", projet_claude=None):
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    if projet_claude:
        env["CLAUDE_PROJECT_DIR"] = str(projet_claude)
    r = subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, encoding="utf-8",
                       env=env, input=entree)
    return r.returncode, r.stdout + r.stderr


with tempfile.TemporaryDirectory() as d:
    projet = Path(d) / "etude_test"

    # 1. Un projet neuf passe la vérification.
    code, sortie = lancer(CREER, projet, "--nom", "Étude test", "--themes", "navettes,modes", "--sous-projet", "veille")
    assert code == 0, sortie
    assert (projet / "07_veille" / "LISEZMOI.md").is_file(), sortie
    code, sortie = lancer(VERIFIER, projet)
    assert code == 0, sortie
    assert not (projet / ".claude/settings.json").exists()  # le hook vient du plugin, pas du projet
    autre = Path(d) / "autre_depot"  # dépôt ordinaire avec un AGENTS.md : le hook du plugin reste muet
    autre.mkdir()
    (autre / "AGENTS.md").write_text("autre", encoding="utf-8")
    code, sortie = lancer(VERIFIER, "--hook", entree='{"stop_hook_active": false}', projet_claude=autre)
    assert code == 0 and sortie == "", sortie
    code, sortie = lancer(VERIFIER, "--hook", entree='{"stop_hook_active": false}', projet_claude=projet)
    assert code == 0 and sortie == "", sortie  # projet en ordre : silence

    # 2. Une production complète et bien reliée passe aussi.
    (projet / "04_code/python/navettes/03_carte.py").write_text("", encoding="utf-8")
    (projet / "01_data/traite/navettes/tables/2022_actifs.csv").write_text("", encoding="utf-8")
    (projet / "05_productions/cartes/2026_11_carte_navettes_v01.png").write_bytes(b"")
    suivi = projet / "05_productions/suivi_productions.md"
    texte = suivi.read_text(encoding="utf-8")
    ligne_ok = ("| 2026_11_carte_navettes_v01 | Carte test | Carte | python/navettes/03_carte.py | "
                "traite/navettes/tables/2022_actifs.csv | | gabarit_carte | 02_methode/regles_methode.md (seuil) "
                "| v01 | À jour | 2026-11-10 |\n")
    suivi.write_text(texte.replace("## navettes\n\n" + ENTETE, "## navettes\n\n" + ENTETE + ligne_ok), encoding="utf-8")
    code, sortie = lancer(VERIFIER, projet)
    assert code == 0, sortie

    # 3. Script introuvable, production non listée, thème non déclaré, sensibilité invalide : erreurs.
    suivi.write_text(suivi.read_text(encoding="utf-8") + "\n## essai\n\n" + ENTETE +
                     "| 2026_11_graphique_test_v01 | test | Graphique | python/navettes/absent.py | | | | | v01 | À jour | 2026-11-10 |\n"
                     "| 2026_11_sans_script_v01 | test | Graphique | à faire | | | | | v01 | À jour | 2026-11-10 |\n",
                     encoding="utf-8")
    (projet / "05_productions/dataviz/2026_11_orphelin_v01.png").write_bytes(b"")
    (projet / "01_data/brut/emploi").mkdir()
    donnees = projet / "01_data/index_donnees.md"
    entete_donnees = ("| Source | Producteur | Millésime | Licence ou convention | Sensibilité | Fichiers bruts | Métadonnées "
                      "| Notes d'analyse |\n| --- | --- | --- | --- | --- | --- | --- | --- |\n")
    donnees.write_text(donnees.read_text(encoding="utf-8").replace(
        "## modes\n\n" + entete_donnees,
        "## modes\n\n" + entete_donnees + "| Enquête | Bureau | 2024 | convention | secret | | | |\n"), encoding="utf-8")
    (projet / "01_data/metadonnees/modes/guide.pdf").write_bytes(b"")
    pilotage = projet / "06_pilotage/suivi_projet.md"
    pilotage.write_text(pilotage.read_text(encoding="utf-8").replace("| Cadrage | à faire |", "| Cadrage | bientôt |"),
                        encoding="utf-8")
    code, sortie = lancer(VERIFIER, projet)
    assert code == 1, sortie
    for attendu in ("absent.py", "2026_11_orphelin_v01", "« emploi » absent", "sensibilité « secret »",
                    "Script : chemin dans 04_code", "statut « bientôt »", "guide.pdf sans version Markdown"):
        assert attendu in sortie, (attendu, sortie)

    # 4. Contrôle de fin de session : bloque une fois (code 2, erreurs renvoyées à l'agent), puis laisse finir.
    code, sortie = lancer(VERIFIER, "--hook", entree='{"stop_hook_active": false}', projet_claude=projet)
    assert code == 2 and "ERREUR" in sortie, sortie
    assert "2026_11_orphelin_v01 | à compléter | Graphique" in suivi.read_text(encoding="utf-8")  # pré-rempli
    code, sortie = lancer(VERIFIER, "--hook", entree='{"stop_hook_active": true}', projet_claude=projet)
    assert code == 0 and "systemMessage" in sortie, sortie

    # 5. Une production déplacée dans 99_archives passe à « Archivée ».
    (projet / "99_archives/2026_11").mkdir()
    (projet / "05_productions/cartes/2026_11_carte_navettes_v01.png").rename(
        projet / "99_archives/2026_11/2026_11_carte_navettes_v01.png")
    code, sortie = lancer(ICI / "completer_index.py", projet)
    assert code == 0 and "passée à « Archivée »" in sortie, sortie
    assert "| 2026_11_carte_navettes_v01 | Carte test | Carte |" in suivi.read_text(encoding="utf-8")
    assert "| Archivée |" in suivi.read_text(encoding="utf-8")

    # 6. --completer n'écrase rien ; un dossier non vide est refusé sans --completer.
    agents = projet / "AGENTS.md"
    agents.write_text("modifié", encoding="utf-8")
    code, sortie = lancer(CREER, projet, "--completer", "--themes", "emploi")
    assert code == 0 and agents.read_text(encoding="utf-8") == "modifié", sortie
    assert (projet / "01_data/traite/emploi/geo").is_dir(), sortie
    assert (projet / "01_data/metadonnees/emploi/notes_usage.md").is_file(), sortie
    code, sortie = lancer(CREER, projet)
    assert code == 1, sortie

    # 7. Terrain optionnel : --terrain crée dossiers et index ; fichier non listé ou sensibilité invalide : erreurs.
    t = Path(d) / "etude_terrain"
    code, sortie = lancer(CREER, t, "--nom", "Étude terrain", "--themes", "habitat", "--terrain")
    assert code == 0 and (t / "01_data/terrain_entretiens/entretiens").is_dir(), sortie
    assert "index_terrain_entretiens.md" in (t / "AGENTS.md").read_text(encoding="utf-8")
    assert "## Skills" in (t / "AGENTS.md").read_text(encoding="utf-8")
    code, sortie = lancer(VERIFIER, t)
    assert code == 0 and "avertissement" in sortie and "Skills" not in sortie, sortie
    (t / "01_data/terrain_entretiens/entretiens/2026_11_18_E01.md").write_text("compte rendu", encoding="utf-8")
    code, sortie = lancer(VERIFIER, t)
    assert code == 1 and "entretiens/2026_11_18_E01.md absent de" in sortie, sortie
    index = t / "01_data/terrain_entretiens/index_terrain_entretiens.md"
    index.write_text(index.read_text(encoding="utf-8") +
                     "| entretiens/2026_11_18_E01.md | entretien | 2026-11-18 | directeur d'un centre social | habitat | test | secret |\n",
                     encoding="utf-8")
    code, sortie = lancer(VERIFIER, t)
    assert code == 1 and "sensibilité « secret »" in sortie, sortie
    index.write_text(index.read_text(encoding="utf-8").replace("| secret |", "| potentiellement sensible |"), encoding="utf-8")
    code, sortie = lancer(VERIFIER, t)
    assert code == 0, sortie

    NL = chr(10)
    # 8. Version, choix de méthode, questions, demandes, fiche source.
    v = Path(d) / "etude_v"
    code, sortie = lancer(CREER, v, "--nom", "Étude v", "--themes", "loyers")
    assert code == 0, sortie
    code, sortie = lancer(VERIFIER, v)
    assert code == 0 and "version de l'organisation type" not in sortie, sortie
    agents_v = v / "AGENTS.md"
    version = (ICI.parent / "VERSION").read_text(encoding="utf-8").strip()
    assert f"Version de l'organisation type : {version}" in agents_v.read_text(encoding="utf-8")
    agents_v.write_text(agents_v.read_text(encoding="utf-8").replace(
        f"Version de l'organisation type : {version}", "Version de l'organisation type : 0.9.0"), encoding="utf-8")
    code, sortie = lancer(VERIFIER, v)
    assert code == 0 and "créé avec la version 0.9.0" in sortie, sortie
    regles = v / "02_methode/regles_methode.md"
    regles.write_text(regles.read_text(encoding="utf-8").replace("| acté |", "| fini |"), encoding="utf-8")
    pilotage_v = v / "06_pilotage/suivi_projet.md"
    texte = pilotage_v.read_text(encoding="utf-8")
    texte = texte.replace("| Question | Depuis | Statut | Réponse ou décision | Lien |" + NL + "| --- | --- | --- | --- | --- |",
                          "| Question | Depuis | Statut | Réponse ou décision | Lien |" + NL + "| --- | --- | --- | --- | --- |" + NL +
                          "| Quel périmètre ? | 2026-11-20 | en suspens | | |")
    texte = texte.replace("| Données attendues | Auprès de | Demandée le | Échéance | Statut | Lien |" + NL + "| --- | --- | --- | --- | --- | --- |",
                          "| Données attendues | Auprès de | Demandée le | Échéance | Statut | Lien |" + NL + "| --- | --- | --- | --- | --- | --- |" + NL +
                          "| Loyers 2024 | observatoire local | 2026-11-20 | | oubliée | |")
    pilotage_v.write_text(texte, encoding="utf-8")
    donnees_v = v / "01_data/index_donnees.md"
    entete_d = ("| Source | Producteur | Millésime | Licence ou convention | Sensibilité | Fichiers bruts | Métadonnées "
                "| Notes d'analyse |" + NL + "| --- | --- | --- | --- | --- | --- | --- | --- |" + NL)
    donnees_v.write_text(donnees_v.read_text(encoding="utf-8").replace(
        "## loyers" + NL + NL + entete_d, "## loyers" + NL + NL + entete_d +
        "| Loyers observatoire | Observatoire local | 2024 | convention | potentiellement sensible | brut/loyers/l.csv | | |" + NL), encoding="utf-8")
    code, sortie = lancer(VERIFIER, v)
    assert code == 1, sortie
    for attendu in ("choix « Organisation type Audiar », statut « fini »", "question",  "statut « en suspens »",
                    "statut « oubliée »", "« Loyers observatoire » sans métadonnées"):
        assert attendu in sortie, (attendu, sortie)

    # 9. Écarts à l'organisation type : dossier propre au projet permis, avertissement tant qu'il n'est pas déclaré.
    e = Path(d) / "etude_ecarts"
    code, sortie = lancer(CREER, e, "--nom", "Étude écarts", "--themes", "a")
    assert code == 0, sortie
    for dossier in ("08_environnement", "04_code/r", "01_data/raster", "ressources"):
        (e / dossier).mkdir(parents=True)
    (e / "07_veille").mkdir()  # sous-projet : jamais un écart
    code, sortie = lancer(VERIFIER, e)
    assert code == 0, sortie
    for attendu in ("08_environnement/", "04_code/r/", "01_data/raster/", "ressources/"):
        assert f"non déclaré dans AGENTS.md (section « Écarts à l'organisation type ») : {attendu}" in sortie, (attendu, sortie)
    assert "07_veille" not in sortie, sortie
    agents_e = e / "AGENTS.md"
    agents_e.write_text(agents_e.read_text(encoding="utf-8") + "| `08_environnement/` | env | – |" + NL + "| `04_code/r/` | R | – |" + NL +
                        "| `01_data/raster/` | rasters | – |" + NL + "| `ressources/` | divers | – |" + NL, encoding="utf-8")
    code, sortie = lancer(VERIFIER, e)
    assert code == 0 and "non déclaré" not in sortie, sortie

    # 10. Rendus en miroir de 01_data : 05_productions/<type>/<theme>/[<sous_theme>/]<production> ; le rangement à plat
    # (projets existants) reste valable, avec un avertissement.
    m = Path(d) / "etude_miroir"
    code, sortie = lancer(CREER, m, "--nom", "Étude miroir", "--themes", "navettes,modes")
    assert code == 0, sortie
    for type_ in ("dataviz", "cartes", "tableaux_bord", "redaction_publications", "presentations"):
        for sous in ("navettes", "modes", "_synthese"):
            assert (m / "05_productions" / type_ / sous).is_dir(), (type_, sous)
    code, sortie = lancer(VERIFIER, m)
    assert code == 0 and "05_productions" not in sortie, sortie  # projet neuf : aucun avertissement sur les rendus
    (m / "04_code/python/navettes/03_carte.py").write_text("", encoding="utf-8")
    (m / "01_data/traite/navettes/tables/2022_actifs.csv").write_text("", encoding="utf-8")

    def ligne_suivi(nom):
        return (f"| {nom} | Carte test | Carte | python/navettes/03_carte.py | traite/navettes/tables/2022_actifs.csv "
                "| | gabarit_carte | | v01 | À jour | 2026-12-01 |" + NL)

    miroir = m / "05_productions/cartes/navettes/flux/2026_12_miroir_v01"  # <type>/<theme>/<sous_theme>/<production>/
    miroir.mkdir(parents=True)
    (miroir / "carte.png").write_bytes(b"")
    (m / "05_productions/cartes/navettes/2026_12_sans_sous_theme_v01.png").write_bytes(b"")  # niveau sous-thème facultatif
    (m / "05_productions/cartes/2026_12_plat_v01.png").write_bytes(b"")  # ancien rangement, à plat
    (m / "05_productions/cartes/inconnu").mkdir()  # ni un thème ni _synthese
    (m / "05_productions/cartes/inconnu/2026_12_autre_v01.png").write_bytes(b"")
    suivi_m = m / "05_productions/suivi_productions.md"
    noms = ("2026_12_miroir_v01", "2026_12_sans_sous_theme_v01", "2026_12_plat_v01", "2026_12_autre_v01")
    suivi_m.write_text(suivi_m.read_text(encoding="utf-8").replace(
        "## navettes" + NL + NL + ENTETE, "## navettes" + NL + NL + ENTETE + "".join(ligne_suivi(n) for n in noms)), encoding="utf-8")
    code, sortie = lancer(VERIFIER, m)
    assert code == 0 and "ERREUR" not in sortie, sortie  # le rangement à plat ne casse rien : avertissements seulement
    assert "05_productions/cartes/2026_12_plat_v01.png : production posée dans cartes/" in sortie, sortie
    assert "05_productions/cartes/inconnu/ : ni un thème de 01_data ni _synthese" in sortie, sortie
    assert "miroir" not in sortie and "sans_sous_theme" not in sortie, sortie  # rangés dans un thème : rien à signaler
    # Une production non listée, enfouie sous <type>/<theme>/<sous_theme>/, est reconnue sous son nom (pas celui du thème).
    profond = m / "05_productions/dataviz/modes/logement/2026_12_nouveau_v01"
    profond.mkdir(parents=True)
    (profond / "graphique.png").write_bytes(b"")
    code, sortie = lancer(VERIFIER, m)
    assert code == 1 and "05_productions/dataviz/modes/logement/2026_12_nouveau_v01/graphique.png absent du suivi" in sortie, sortie
    code, sortie = lancer(ICI / "completer_index.py", m)
    assert code == 0 and "« 2026_12_nouveau_v01 »" in sortie, sortie
    texte = suivi_m.read_text(encoding="utf-8")
    assert "| 2026_12_nouveau_v01 | à compléter | Graphique |" in texte and "| modes |" not in texte and "| logement |" not in texte
    # Rendu qui croise plusieurs thèmes : <type>/_synthese/<production>/ ; nom hors règle : le dossier qui contient le fichier.
    synthese = m / "05_productions/tableaux_bord/_synthese/2026_12_synthese_v01"
    synthese.mkdir(parents=True)
    (synthese / "tdb.xlsx").write_bytes(b"")
    libre = m / "05_productions/presentations/navettes/copil/support_libre"  # hors nommage : <sous_theme>/<dossier>/fichier
    libre.mkdir(parents=True)
    (libre / "support.pptx").write_bytes(b"")
    code, sortie = lancer(ICI / "completer_index.py", m)
    assert code == 0 and "« 2026_12_synthese_v01 »" in sortie and "« support_libre »" in sortie, sortie
    assert "« copil »" not in sortie and "« navettes »" not in sortie and "« _synthese »" not in sortie, sortie
    texte = suivi_m.read_text(encoding="utf-8")
    assert "| 2026_12_synthese_v01 | à compléter | Tableau de bord |" in texte, texte
    assert "| support_libre | à compléter | Présentation | manuel |" in texte, texte
    code, sortie = lancer(VERIFIER, m)
    assert code == 1 and sortie.count("ligne pré-remplie à compléter") == 3, sortie  # nouveau, synthese, support_libre : pas de faux thème
    code, sortie = lancer(ICI / "completer_index.py", m)
    assert code == 0 and "0 modification" in sortie, sortie  # idempotent
    # --completer ne déplace rien : le rendu à plat reste où il est.
    code, sortie = lancer(CREER, m, "--completer", "--themes", "emploi")
    assert code == 0 and (m / "05_productions/cartes/2026_12_plat_v01.png").is_file(), sortie
    assert (m / "05_productions/cartes/emploi").is_dir(), sortie

print("OK")
