#!/usr/bin/env python3
"""Crée l'arborescence type d'un projet Audiar et y dépose les gabarits.

Usage :
  python creer_projet.py <dossier> --nom "Nom du projet" --themes emploi,population
  python creer_projet.py <dossier> --completer [--themes nouveau_theme]
      ajoute à un projet existant ce qui manque, sans rien écraser ni déplacer
  chaque thème crée aussi 05_productions/<type>/<theme>/ (5 types de rendus) ; _synthese/ est créé sous chaque type
  option --terrain : crée aussi 01_data/terrain_entretiens/ (observations, entretiens) et son index_terrain_entretiens.md
  option --sous-projet <sujet> : crée aussi un dossier 07_<sujet>/ (numéro libre suivant) avec son LISEZMOI.md

Bibliothèque standard seule.
"""
from __future__ import annotations

import argparse
import datetime
import re
import shutil
import sys
from pathlib import Path

from verifier_projet import (COLONNES_DONNEES, COLONNES_SUIVI, DOSSIERS, INDEX, INDEX_TERRAIN, NOM_THEME,
                             SOUS_DOSSIERS_TERRAIN, TYPES_PRODUCTION)

RACINE_SKILL = Path(__file__).resolve().parent.parent
GABARITS = RACINE_SKILL / "gabarits"
VERIFICATEUR = RACINE_SKILL / "scripts" / "verifier_projet.py"
FICHIERS = {  # chemin dans le projet -> gabarit
    "AGENTS.md": "AGENTS.md",
    "CLAUDE.md": "CLAUDE.md",
    INDEX["donnees"]: "index_donnees.md",
    INDEX["projet"]: "projet.md",
    INDEX["regles"]: "regles_methode.md",
    INDEX["reflexion"]: "notes_reflexion.md",
    INDEX["pilotage"]: "suivi_projet.md",
    INDEX["benchmark"]: "_recap_benchmark.xlsx",
    INDEX["suivi"]: "suivi_productions.md",
}


def tableau_vide(colonnes: list[str]) -> str:
    return "| " + " | ".join(colonnes) + " |\n| " + " | ".join(["---"] * len(colonnes)) + " |\n"


def sections(noms: list[str], colonnes: list[str]) -> str:
    return "\n".join(f"## {n}\n\n{tableau_vide(colonnes)}" for n in noms)


def dossiers_theme(t: str) -> list[str]:
    return [f"01_data/brut/{t}", f"01_data/traite/{t}/tables", f"01_data/traite/{t}/geo",
            f"01_data/analyse/{t}", f"01_data/metadonnees/{t}", f"04_code/python/{t}", f"04_code/sql/{t}",
            *[f"05_productions/{ty}/{t}" for ty in TYPES_PRODUCTION]]  # rendus en miroir de 01_data


def rendre(texte: str, valeurs: dict[str, str]) -> str:
    for cle, valeur in valeurs.items():
        texte = texte.replace("{{" + cle + "}}", valeur)
    return texte


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("dossier", help="dossier du projet (créé s'il n'existe pas)")
    p.add_argument("--nom", help="nom lisible du projet (défaut : nom du dossier)")
    p.add_argument("--themes", default="", help="thèmes séparés par des virgules : noms courts, minuscules, sans accents")
    p.add_argument("--sous-projet", help="sujet d'un sous-projet à créer en 07_<sujet>/")
    p.add_argument("--terrain", action="store_true", help="projet avec observations ou entretiens : ajouter 01_data/terrain_entretiens/")
    p.add_argument("--completer", action="store_true", help="projet existant : ajouter ce qui manque sans rien écraser")
    a = p.parse_args()

    racine = Path(a.dossier).resolve()
    # Dossier « vide » : seuls des fichiers cachés (.claude/, .git/…), comme à l'ouverture d'une session dans le dossier.
    if racine.exists() and any(not x.name.startswith(".") for x in racine.iterdir()) and not a.completer:
        print(f"Le dossier {racine} n'est pas vide : relancer avec --completer pour ajouter ce qui manque sans rien écraser.")
        return 1
    themes = [t.strip() for t in a.themes.split(",") if t.strip()]
    invalides = [t for t in themes if not NOM_THEME.match(t)]
    if invalides:
        print(f"Thèmes invalides : {', '.join(invalides)} (minuscules, chiffres et _, 20 caractères au plus).")
        return 1
    if a.sous_projet and not NOM_THEME.match(a.sous_projet):
        print("Sujet de sous-projet invalide : minuscules, chiffres et _, 20 caractères au plus.")
        return 1

    nom = a.nom or racine.name
    date = datetime.date.today().isoformat()
    valeurs = {
        "NOM_PROJET": nom,
        "DATE": date,
        "VERSION": (RACINE_SKILL / "VERSION").read_text(encoding="utf-8").strip(),
        "VERIFICATEUR": str(VERIFICATEUR),
        "SECTIONS_DONNEES": sections(themes, COLONNES_DONNEES),
        "SECTIONS_SUIVI": sections(themes + ["Synthèses et rendus"], COLONNES_SUIVI),
    }

    terrain = a.terrain or (racine / "01_data" / "terrain_entretiens").is_dir()
    valeurs["INDEX_TERRAIN"] = (
        f"\n| `{INDEX_TERRAIN}` | observations de terrain et entretiens : date, interlocuteur (fonction), sensibilité |"
    ) if terrain else ""
    crees: list[str] = []
    dossiers_terrain = [f"01_data/terrain_entretiens/{x}" for x in SOUS_DOSSIERS_TERRAIN] if terrain else []
    synthese = [f"05_productions/{ty}/_synthese" for ty in TYPES_PRODUCTION]  # rendus qui croisent plusieurs thèmes
    for d in DOSSIERS + dossiers_terrain + synthese + [x for t in themes for x in dossiers_theme(t)]:
        chemin = racine / d
        if not chemin.exists():
            chemin.mkdir(parents=True)
            crees.append(d + "/")

    rappels: list[str] = []
    for cible, gabarit in FICHIERS.items():
        chemin = racine / cible
        if chemin.exists():
            if themes and cible in (INDEX["donnees"], INDEX["suivi"]):
                rappels.append(f"ajouter à la main dans {cible} une section « ## <theme> » pour chaque nouveau thème")
            continue
        source = GABARITS / gabarit
        if source.suffix == ".md":
            chemin.write_text(rendre(source.read_text(encoding="utf-8"), valeurs), encoding="utf-8", newline="\n")
        else:
            shutil.copyfile(source, chemin)
        crees.append(cible)

    if terrain and not (racine / INDEX_TERRAIN).exists():
        gabarit = (GABARITS / "index_terrain_entretiens.md").read_text(encoding="utf-8")
        (racine / INDEX_TERRAIN).write_text(rendre(gabarit, valeurs), encoding="utf-8", newline="\n")
        crees.append(INDEX_TERRAIN)
        if (racine / "AGENTS.md").exists() and INDEX_TERRAIN not in (racine / "AGENTS.md").read_text(encoding="utf-8"):
            rappels.append(f"ajouter {INDEX_TERRAIN} à l'index d'AGENTS.md")

    gabarit_usage = (GABARITS / "notes_usage.md").read_text(encoding="utf-8")
    for t in themes:
        chemin = racine / "01_data" / "metadonnees" / t / "notes_usage.md"
        if not chemin.exists():
            chemin.write_text(rendre(gabarit_usage, {**valeurs, "THEME": t}), encoding="utf-8", newline="\n")
            crees.append(chemin.relative_to(racine).as_posix())

    if a.sous_projet:
        numero = 7
        while any(racine.glob(f"{numero:02d}_*")):
            numero += 1
        if numero >= 99:
            print("Plus de numéro libre pour un sous-projet (07 à 98).")
            return 1
        dossier = racine / f"{numero:02d}_{a.sous_projet}"
        dossier.mkdir()
        lisezmoi = rendre((GABARITS / "LISEZMOI_sous_projet.md").read_text(encoding="utf-8"),
                          {**valeurs, "SUJET": a.sous_projet})
        (dossier / "LISEZMOI.md").write_text(lisezmoi, encoding="utf-8", newline="\n")
        crees.append(f"{dossier.name}/LISEZMOI.md")
        rappels.append(f"signaler le sous-projet {dossier.name} dans la section « Projet » d'AGENTS.md")

    print(f"Projet : {racine}")
    print(f"{len(crees)} élément(s) créé(s)" + (" :" if crees else "."))
    for c in crees:
        print(f"  {c}")
    for m in dict.fromkeys(rappels):
        print(f"À faire : {m}")
    print(f'Vérifier : python "{VERIFICATEUR}" "{racine}"')
    return 0


if __name__ == "__main__":
    sys.exit(main())
