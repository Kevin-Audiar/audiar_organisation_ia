#!/usr/bin/env python3
"""Pré-remplit les index d'un projet à partir de ses dossiers. Ajoute et met à jour, ne supprime jamais.

- thème présent dans 01_data mais absent d'index_donnees.md : ajoute sa section « ## <theme> » ;
- fichier de 05_productions absent du suivi : ajoute une ligne « à compléter » dans la section « ## À classer » ;
- production listée, sans fichier dans 05_productions mais présente dans 99_archives : passe à « Archivée ».

Usage : python completer_index.py [racine_du_projet]   (défaut : dossier courant). Bibliothèque standard seule.
"""
from __future__ import annotations

import argparse
import datetime
import re
import sys
from pathlib import Path

from verifier_projet import (A_COMPLETER, COLONNES_DONNEES, COLONNES_SUIVI, INDEX, SECTION_A_CLASSER, cellules,
                             est_separateur, lire, nom_production, sections, sous_dossiers, tables_markdown,
                             themes_donnees)

TYPES = {"dataviz": "Graphique", "cartes": "Carte", "tableaux_bord": "Tableau de bord",
         "redaction_publications": "Rédaction", "presentations": "Présentation"}
MANUELS = {"redaction_publications", "presentations"}


def tableau_vide(colonnes: list[str]) -> str:
    return "| " + " | ".join(colonnes) + " |\n| " + " | ".join(["---"] * len(colonnes)) + " |\n"


def ligne_tableau(valeurs: list[str]) -> str:
    return "| " + " | ".join(valeurs) + " |\n"


def productions_sur_disque(racine: Path) -> dict[str, str]:
    """Nom de production -> type de 05_productions. Le nom est lu à n'importe quelle profondeur
    (<type>/<theme>/<sous_theme>/<production>/, ou à plat), voir nom_production."""
    trouvees: dict[str, str] = {}
    themes = themes_donnees(racine)
    for sous in sous_dossiers(racine / "05_productions"):
        for f in sorted(sous.rglob("*")):
            if not f.is_file() or f.name.startswith(("~$", ".")):
                continue
            trouvees.setdefault(nom_production(f.relative_to(sous).parts, themes), sous.name)
    return trouvees


def completer_donnees(racine: Path) -> list[str]:
    chemin = racine / INDEX["donnees"]
    if not chemin.is_file():
        return []
    data = racine / "01_data"
    themes = {p.name for d in ("brut", "traite", "analyse", "metadonnees") for p in sous_dossiers(data / d)}
    manquants = sorted(themes - sections(lire(chemin)))
    if manquants:
        texte = lire(chemin).rstrip("\n") + "\n\n" + "\n".join(f"## {t}\n\n{tableau_vide(COLONNES_DONNEES)}" for t in manquants)
        chemin.write_text(texte, encoding="utf-8", newline="\n")
    return [f"{INDEX['donnees']} : section « ## {t} » ajoutée" for t in manquants]


def completer_suivi(racine: Path) -> list[str]:
    chemin = racine / INDEX["suivi"]
    if not chemin.is_file():
        return []
    actions: list[str] = []
    listees = {n.strip(): ligne["État"]
               for _, entetes, lignes in tables_markdown(lire(chemin)) if "Production" in entetes
               for ligne in lignes for n in ligne["Production"].strip("`").split("+") if n.strip()}
    sur_disque = productions_sur_disque(racine)
    archives = {f.stem for f in (racine / "99_archives").rglob("*") if f.is_file()} | \
               {d.name for d in (racine / "99_archives").rglob("*") if d.is_dir()}
    a_archiver = {n for n, etat in listees.items() if etat != "Archivée" and n not in sur_disque and n in archives}
    aujourdhui = datetime.date.today().isoformat()

    # Passage à « Archivée » : réécriture ligne à ligne, le reste du fichier est conservé tel quel.
    lignes = lire(chemin).splitlines(keepends=True)
    entetes: list[str] = []
    for i, brute in enumerate(lignes):
        s = brute.strip()
        if not s.startswith("|"):
            entetes = []
            continue
        c = cellules(s)
        if not entetes:
            entetes = c
            continue
        if est_separateur(c) or "Production" not in entetes or "État" not in entetes:
            continue
        c += [""] * (len(entetes) - len(c))
        noms = {n.strip() for n in c[entetes.index("Production")].strip("`").split("+")}
        if noms & a_archiver:
            c[entetes.index("État")] = "Archivée"
            if "Date maj" in entetes:
                c[entetes.index("Date maj")] = aujourdhui
            lignes[i] = ligne_tableau(c)
            actions.append(f"suivi : « {' + '.join(sorted(noms))} » passée à « Archivée »")
    texte = "".join(lignes)

    nouvelles = []
    for nom, dossier in sorted(sur_disque.items()):
        if nom in listees:
            continue
        version = re.search(r"_(v\d{2})$", nom)
        manuel = dossier in MANUELS
        valeurs = {c: "" for c in COLONNES_SUIVI}
        valeurs.update({"Production": nom, "Description": A_COMPLETER, "Type": TYPES.get(dossier, A_COMPLETER),
                        "Script": "manuel" if manuel else A_COMPLETER, "Données": "" if manuel else A_COMPLETER,
                        "Version": version.group(1) if version else "", "État": "À modifier", "Date maj": aujourdhui})
        nouvelles.append(ligne_tableau([valeurs[c] for c in COLONNES_SUIVI]))
        actions.append(f"suivi : ligne pré-remplie pour « {nom} » (section « {SECTION_A_CLASSER} »)")
    if nouvelles:
        marque = f"## {SECTION_A_CLASSER}\n"
        if marque not in texte:
            texte = texte.rstrip("\n") + f"\n\n{marque}\nLignes pré-remplies : compléter, puis déplacer dans la section du thème.\n\n" \
                    + tableau_vide(COLONNES_SUIVI)
        # Insertion à la fin du tableau de la section « À classer ».
        debut = texte.index(marque)
        suite = texte[debut:]
        fin_tableau = len(suite)
        dans_tableau = False
        for m in re.finditer(r".*\n?", suite):
            ligne = m.group(0)
            if ligne.strip().startswith("|"):
                dans_tableau = True
            elif dans_tableau:
                fin_tableau = m.start()
                break
        suite = suite[:fin_tableau].rstrip("\n") + "\n" + "".join(nouvelles) + suite[fin_tableau:]
        texte = texte[:debut] + suite
    if actions:
        chemin.write_text(texte, encoding="utf-8", newline="\n")
    return actions


def completer(racine: Path) -> list[str]:
    return completer_donnees(racine) + completer_suivi(racine)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("racine", nargs="?", default=".", help="racine du projet (défaut : dossier courant)")
    racine = Path(parser.parse_args().racine).resolve()
    if not (racine / "AGENTS.md").is_file():
        print(f"Pas un projet type (AGENTS.md absent) : {racine}")
        return 1
    actions = completer(racine)
    for a in actions:
        print(a)
    print(f"{len(actions)} modification(s)" + (" : compléter les « à compléter », puis lancer verifier_projet.py." if actions else "."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
