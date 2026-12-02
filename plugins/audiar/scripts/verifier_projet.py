#!/usr/bin/env python3
"""Vérifie qu'un projet suit l'organisation type Audiar et que ses index sont à jour.

Usage : python verifier_projet.py [racine_du_projet]   (par défaut : dossier courant)
        python verifier_projet.py --hook                 (contrôle de fin de session Claude Code, voir mode_hook)

Sortie : une ligne par problème, puis « N erreur(s), M avertissement(s) ».
Code de retour 1 s'il reste au moins une erreur. Bibliothèque standard seule.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

# Types de rendus de 05_productions ; chacun est rangé en miroir de 01_data : <type>/<theme>/[<sous_theme>/]<production>.
TYPES_PRODUCTION = ("dataviz", "cartes", "tableaux_bord", "redaction_publications", "presentations")
# Arborescence attendue (reprise par creer_projet.py : une seule source).
DOSSIERS = [
    "01_data/brut", "01_data/traite", "01_data/analyse", "01_data/metadonnees",
    "02_methode/cadrage", "03_benchmark",
    "04_code/sql", "04_code/python", "04_code/qgis",
    *[f"05_productions/{t}" for t in TYPES_PRODUCTION],
    "06_pilotage", "99_archives",
]
INDEX = {
    "donnees": "01_data/index_donnees.md",
    "projet": "02_methode/projet.md",
    "regles": "02_methode/regles_methode.md",
    "reflexion": "02_methode/notes_reflexion.md",
    "benchmark": "03_benchmark/_recap_benchmark.xlsx",
    "suivi": "05_productions/suivi_productions.md",
    "pilotage": "06_pilotage/suivi_projet.md",
}
COLONNES_SUIVI = ["Production", "Description", "Type", "Script", "Données", "Analyse",
                  "Gabarit", "Référence", "Version", "État", "Date maj"]
COLONNES_DONNEES = ["Source", "Producteur", "Millésime", "Licence ou convention",
                    "Sensibilité", "Fichiers bruts", "Métadonnées", "Notes d'analyse"]
INDEX_TERRAIN = "01_data/terrain_entretiens/index_terrain_entretiens.md"   # optionnel : seulement si 01_data/terrain_entretiens/ existe
SOUS_DOSSIERS_TERRAIN = ("observations", "entretiens")
COLONNES_TERRAIN = ["Fichier", "Type", "Date", "Interlocuteur (fonction) ou lieu", "Thème", "Contenu", "Sensibilité"]
COLONNES_TACHES = ["Tâche", "Étape", "Statut", "Charge (j)", "Complexité (1 à 3)", "Échéance", "Lien"]
COLONNES_JOURNAL = ["Date", "Événement", "Lien"]
COLONNES_QUESTIONS = ["Question", "Depuis", "Statut", "Réponse ou décision", "Lien"]
COLONNES_DEMANDES = ["Données attendues", "Auprès de", "Demandée le", "Échéance", "Statut", "Lien"]
COLONNES_METHODE = ["Date", "Choix", "Options écartées", "Raison", "Statut"]
STATUTS_TACHES = {"à faire", "en cours", "fait", "abandonné"}
STATUTS_QUESTIONS = {"ouverte", "tranchée"}
STATUTS_DEMANDES = {"attendue", "reçue", "abandonnée"}
STATUTS_METHODE = {"provisoire", "acté", "abandonné"}
A_COMPLETER = "à compléter"          # valeur posée par completer_index.py
SECTION_A_CLASSER = "À classer"      # section du suivi où completer_index.py ajoute les lignes
# Colonne du suivi -> dossier depuis lequel le chemin est écrit.
BASES_CHEMINS = {"Script": "04_code", "Données": "01_data", "Analyse": "01_data", "Référence": ""}
ETATS = {"À jour", "À modifier", "Archivée"}
SENSIBILITES = {"ouverte", "potentiellement sensible"}
SOUS_DOSSIERS_TRAITE = {"tables", "geo"}
# Sous-dossiers du socle de chaque dossier ; 03_benchmark et 06_pilotage sont libres. Le reste est un écart à déclarer.
SOUS_DOSSIERS_SOCLE = {
    "01_data": {"brut", "traite", "analyse", "metadonnees", "terrain_entretiens"},
    "02_methode": {"cadrage"},
    "04_code": {"sql", "python", "qgis"},
    "05_productions": set(TYPES_PRODUCTION),
}
DOSSIERS_RACINE_SOCLE = {"01_data", "02_methode", "03_benchmark", "04_code", "05_productions", "06_pilotage", "99_archives"}
DOSSIERS_TRANSVERSAUX = {"_synthese"}
IGNORES = {".git", ".venv", "venv", "node_modules", "__pycache__", ".claude",
           ".pytest_cache", ".ruff_cache", ".codegraph"}
NOM_THEME = re.compile(r"^[a-z0-9_]{1,20}$")
NOM_PRODUCTION = re.compile(r"^\d{4}_\d{2}_[a-z0-9_]+_v\d{2}$")
LIMITE_CHEMIN = 260
SEUIL_ALERTE_CHEMIN = 240


class Rapport:
    def __init__(self) -> None:
        self.erreurs: list[str] = []
        self.avertissements: list[str] = []

    def erreur(self, message: str) -> None:
        self.erreurs.append(message)

    def avert(self, message: str) -> None:
        self.avertissements.append(message)


def lire(chemin: Path) -> str:
    return chemin.read_text(encoding="utf-8") if chemin.is_file() else ""


def sans_commentaires(texte: str) -> str:
    return re.sub(r"<!--.*?-->", "", texte, flags=re.S)


def cellules(ligne: str) -> list[str]:
    # shortcut: un « | » à l'intérieur d'une cellule n'est pas géré ; l'échapper si besoin un jour.
    return [c.strip() for c in ligne.strip().strip("|").split("|")]


def est_separateur(ligne: list[str]) -> bool:
    return all(re.fullmatch(r":?-{3,}:?", c) for c in ligne)


def tables_markdown(texte: str) -> list[tuple[str | None, list[str], list[dict[str, str]]]]:
    """Renvoie (section, en-têtes, lignes) pour chaque tableau ; section = dernier titre « ## »."""
    sortie, bloc, section = [], [], None

    def fermer() -> None:
        if len(bloc) >= 2 and est_separateur(bloc[1]):
            entetes = bloc[0]
            lignes = [dict(zip(entetes, c + [""] * (len(entetes) - len(c)))) for c in bloc[2:]]
            sortie.append((section, entetes, lignes))
        bloc.clear()

    for ligne in sans_commentaires(texte).splitlines():
        s = ligne.strip()
        if s.startswith("|"):
            bloc.append(cellules(s))
            continue
        fermer()
        m = re.match(r"^##\s+(.+?)\s*$", s)
        if m:
            section = m.group(1)
    fermer()
    return sortie


def sections(texte: str) -> set[str]:
    """Premiers mots des titres « ## » (le nom du thème)."""
    return {m.group(1).strip("`") for m in re.finditer(r"^##\s+(\S+)", sans_commentaires(texte), re.M)}


def chemins(valeur: str):
    """Chemins cités dans une cellule : séparés par des virgules, parenthèse finale ignorée."""
    for morceau in valeur.split(","):
        m = re.sub(r"\s*\(.*?\)\s*$", "", morceau).strip().strip("`").strip()
        if "/" in m or "\\" in m:
            yield m.replace("\\", "/")


def parcourir(racine: Path):
    """Tous les chemins du projet, hors dossiers ignorés."""
    for dossier, sous, fichiers in os.walk(racine):
        sous[:] = [d for d in sous if d not in IGNORES]
        base = Path(dossier)
        for nom in sous + fichiers:
            yield base / nom


def sous_dossiers(chemin: Path) -> list[Path]:
    return sorted(p for p in chemin.iterdir() if p.is_dir()) if chemin.is_dir() else []


def verifier_structure(racine: Path, r: Rapport) -> None:
    for d in DOSSIERS:
        if not (racine / d).is_dir():
            r.erreur(f"dossier manquant : {d}/")
    for nom in ["AGENTS.md", "CLAUDE.md", *INDEX.values()]:
        if not (racine / nom).is_file():
            r.erreur(f"fichier manquant : {nom}")
    if (racine / "CLAUDE.md").is_file() and "@AGENTS.md" not in lire(racine / "CLAUDE.md"):
        r.erreur("CLAUDE.md doit importer AGENTS.md (ligne « @AGENTS.md »)")
    agents = lire(racine / "AGENTS.md")
    if agents:
        for chemin in INDEX.values():
            if chemin not in agents:
                r.avert(f"AGENTS.md : l'index ne cite pas {chemin}")
        if "verifier_projet.py" not in agents:
            r.avert("AGENTS.md : la commande de vérification n'est pas indiquée")
        if not re.search(r"^##\s+Skills", agents, re.M):
            r.avert("AGENTS.md : pas de section « Skills » (skills globaux et skills du projet à utiliser)")
        if (racine / "01_data" / "terrain_entretiens").is_dir() and INDEX_TERRAIN not in agents:
            r.avert(f"AGENTS.md : l'index ne cite pas {INDEX_TERRAIN}")


def verifier_ecarts(racine: Path, r: Rapport) -> None:
    """Dossier hors organisation type : permis, mais à déclarer dans la section « Écarts » d'AGENTS.md (avertissement)."""
    agents = sans_commentaires(lire(racine / "AGENTS.md"))
    candidats = [d for d in sous_dossiers(racine)
                 if d.name not in IGNORES and not d.name.startswith(".") and d.name not in DOSSIERS_RACINE_SOCLE
                 and not re.match(r"^07_", d.name)]
    for parent, socle in SOUS_DOSSIERS_SOCLE.items():
        candidats += [d for d in sous_dossiers(racine / parent) if d.name not in socle | IGNORES | DOSSIERS_TRANSVERSAUX
                      and not d.name.startswith(".")]
    for d in candidats:
        rel = d.relative_to(racine).as_posix()
        if rel not in agents:
            r.avert(f"dossier hors organisation type non déclaré dans AGENTS.md (section « Écarts à l'organisation type ») : {rel}/")


def verifier_themes(racine: Path, r: Rapport) -> set[str]:
    data = racine / "01_data"
    par_dossier = {d: {p.name for p in sous_dossiers(data / d)} for d in ("brut", "traite", "analyse", "metadonnees")}
    themes = set().union(*par_dossier.values())
    declares = sections(lire(racine / INDEX["donnees"]))
    for t in sorted(themes):
        if not NOM_THEME.match(t):
            r.avert(f"thème « {t} » : nom attendu en minuscules, chiffres et _, 20 caractères au plus")
        if t not in declares:
            r.erreur(f"thème « {t} » absent de {INDEX['donnees']} (section « ## {t} »)")
        if t not in par_dossier["brut"]:
            r.avert(f"thème « {t} » sans dossier 01_data/brut/{t}/ (source PostgreSQL ? le dire dans {INDEX['donnees']})")
    for t in sorted(declares - themes):
        r.avert(f"thème « {t} » déclaré dans {INDEX['donnees']} sans dossier dans 01_data/")
    for t in sorted(par_dossier["brut"]):
        if not (data / "metadonnees" / t / "notes_usage.md").is_file():
            r.avert(f"thème « {t} » sans 01_data/metadonnees/{t}/notes_usage.md (conseils et limites d'usage)")
    for pdf in (data / "metadonnees").rglob("*.pdf"):
        if not pdf.with_suffix(".md").is_file():
            r.avert(f"{pdf.relative_to(racine).as_posix()} sans version Markdown (markitdown \"{pdf.name}\" -o \"{pdf.stem}.md\")")
    for p in sous_dossiers(data / "traite"):
        for enfant in p.iterdir():
            if not (enfant.is_dir() and enfant.name in SOUS_DOSSIERS_TRAITE):
                r.avert(f"01_data/traite/{p.name}/{enfant.name} : ranger dans tables/ ou geo/")
    for langage in ("python", "sql"):
        for p in sous_dossiers(racine / "04_code" / langage):
            if p.name not in themes | DOSSIERS_TRANSVERSAUX:
                r.avert(f"04_code/{langage}/{p.name}/ ne correspond à aucun thème de 01_data (ni à _synthese)")
    return themes


def themes_donnees(racine: Path) -> set[str]:
    """Thèmes (ou sources) de 01_data : noms des dossiers de brut, traite, analyse et metadonnees."""
    return {p.name for d in ("brut", "traite", "analyse", "metadonnees") for p in sous_dossiers(racine / "01_data" / d)}


def nom_production(parties: tuple[str, ...], themes: set[str]) -> str:
    """Nom de la production d'un fichier de 05_productions/<type>/, d'après son chemin sous <type>/ (dossiers, puis fichier).

    Premier élément qui suit le nommage AAAA_MM_sujet_vNN (dossier, ou nom du fichier sans extension), à n'importe
    quelle profondeur. À défaut : en miroir (premier dossier = thème ou _synthese), le fichier s'il est posé dans le
    dossier du thème, sinon le dossier qui le contient directement ; à plat (rangement d'avant le miroir), le dossier
    de premier niveau, sinon le fichier.
    """
    elements = [*parties[:-1], Path(parties[-1]).stem]
    for e in elements:
        if NOM_PRODUCTION.match(e):
            return e
    if len(parties) > 1 and parties[0] in themes | DOSSIERS_TRANSVERSAUX:
        return elements[-1] if len(parties) == 2 else elements[-2]
    return elements[0]


def verifier_miroir_productions(racine: Path, r: Rapport, themes: set[str]) -> None:
    """Rendus en miroir de 01_data : 05_productions/<type>/<theme>/[<sous_theme>/]<production>.
    Avertissements seulement : un projet resté à plat (production posée dans <type>/) reste valable."""
    for type_ in TYPES_PRODUCTION:
        for enfant in sous_dossiers(racine / "05_productions" / type_) + sorted(
                f for f in (racine / "05_productions" / type_).glob("*") if f.is_file()):
            rel = enfant.relative_to(racine).as_posix()
            if enfant.name.startswith(("~$", ".")) or (enfant.is_dir() and enfant.name in themes | DOSSIERS_TRANSVERSAUX):
                continue
            if enfant.is_file() or NOM_PRODUCTION.match(enfant.name):
                r.avert(f"{rel} : production posée dans {type_}/ ; la ranger dans 05_productions/{type_}/<theme>/ "
                        "(ou _synthese/ si elle croise plusieurs thèmes)")
            else:
                r.avert(f"{rel}/ : ni un thème de 01_data ni _synthese ; si c'est une production, la ranger dans "
                        f"05_productions/{type_}/<theme>/, sinon nommer ce dossier d'après un thème")


def verifier_index_donnees(racine: Path, r: Rapport) -> None:
    for section, entetes, lignes in tables_markdown(lire(racine / INDEX["donnees"])):
        manquantes = [c for c in COLONNES_DONNEES if c not in entetes]
        if manquantes:
            r.erreur(f"{INDEX['donnees']}, section « {section} » : colonnes manquantes {manquantes}")
            continue
        for ligne in lignes:
            if not any(ligne.values()):
                continue
            valeur = ligne["Sensibilité"].strip("`").lower()
            if valeur not in SENSIBILITES:
                r.erreur(f"{INDEX['donnees']} : source « {ligne['Source']} », sensibilité « {ligne['Sensibilité']} » "
                         "(attendu : ouverte ou potentiellement sensible)")
            elif valeur == "potentiellement sensible" and not ligne["Métadonnées"].strip():
                r.avert(f"{INDEX['donnees']} : source « {ligne['Source']} » sans métadonnées ni fiche "
                        "(modèle gabarits/fiche_source.md, à ranger dans metadonnees/<theme>/)")


def verifier_terrain(racine: Path, r: Rapport) -> None:
    """Terrain optionnel : si 01_data/terrain_entretiens/ existe, son index doit exister et lister chaque fichier."""
    terrain = racine / "01_data" / "terrain_entretiens"
    if not terrain.is_dir():
        return
    index = racine / INDEX_TERRAIN
    if not index.is_file():
        r.erreur(f"fichier manquant : {INDEX_TERRAIN}")
        return
    listes: set[str] = set()
    for section, entetes, lignes in tables_markdown(lire(index)):
        manquantes = [c for c in COLONNES_TERRAIN if c not in entetes]
        if manquantes:
            r.erreur(f"{INDEX_TERRAIN} : colonnes manquantes {manquantes}")
            continue
        for ligne in lignes:
            if not any(ligne.values()):
                continue
            fichier = ligne["Fichier"].strip("`").replace("\\", "/")
            listes.add(fichier)
            if not (terrain / fichier).exists():
                r.avert(f"{INDEX_TERRAIN} : fichier introuvable « {fichier} »")
            if ligne["Sensibilité"].strip("`").lower() not in SENSIBILITES:
                r.erreur(f"{INDEX_TERRAIN} : « {fichier} », sensibilité « {ligne['Sensibilité']} » "
                         "(attendu : ouverte ou potentiellement sensible)")
    for sous in SOUS_DOSSIERS_TERRAIN:
        if not (terrain / sous).is_dir():
            r.avert(f"dossier manquant : 01_data/terrain_entretiens/{sous}/")
            continue
        for f in (terrain / sous).rglob("*"):
            rel = f.relative_to(terrain).as_posix()
            if f.is_file() and rel not in listes:
                r.erreur(f"{rel} absent de {INDEX_TERRAIN} (une ligne par fichier, sensibilité à renseigner)")


def verifier_suivi(racine: Path, r: Rapport) -> None:
    suivi = racine / INDEX["suivi"]
    productions: dict[str, str] = {}
    for section, entetes, lignes in tables_markdown(lire(suivi)):
        manquantes = [c for c in COLONNES_SUIVI if c not in entetes]
        if manquantes:
            r.erreur(f"{INDEX['suivi']}, section « {section} » : colonnes manquantes {manquantes}")
            continue
        for ligne in lignes:
            if not any(ligne.values()):
                continue
            nom, etat = ligne["Production"].strip("`"), ligne["État"]
            if etat not in ETATS:
                r.avert(f"suivi : « {nom} », état « {etat} » (attendu : {', '.join(sorted(ETATS))})")
            for n in (x.strip() for x in nom.split("+")):
                productions[n] = etat
                if not NOM_PRODUCTION.match(n):
                    r.avert(f"suivi : « {n} » ne suit pas le nommage AAAA_MM_sujet_vNN")
            if any(v.strip().lower() == A_COMPLETER for v in ligne.values()):
                r.erreur(f"suivi : « {nom} », ligne pré-remplie à compléter (description, script, données)")
                continue
            if section == SECTION_A_CLASSER:
                r.avert(f"suivi : « {nom} » complétée, à déplacer de « {SECTION_A_CLASSER} » vers la section de son thème")
            for colonne, base in BASES_CHEMINS.items():
                for c in chemins(ligne[colonne]):
                    if not ((racine / base / c).exists() or (racine / c).exists()):
                        message = f"suivi : « {nom} », {colonne} introuvable : {c}"
                        (r.avert if etat == "Archivée" else r.erreur)(message)
            # Rendu produit par script : le script et ses données doivent être cités, pas seulement décrits.
            if etat != "Archivée" and ligne["Script"].strip().lower() != "manuel":
                if not list(chemins(ligne["Script"])):
                    r.erreur(f"suivi : « {nom} », Script : chemin dans 04_code ou « manuel » attendu")
                if not list(chemins(ligne["Données"])):
                    r.avert(f"suivi : « {nom} », Données : aucun chemin vers 01_data/traite")

    dossier_prod = racine / "05_productions"
    trouves: set[str] = set()
    for sous in sous_dossiers(dossier_prod):
        for f in sous.rglob("*"):
            if not f.is_file() or f.name.startswith(("~$", ".")):
                continue
            noms = {f.stem} | {p.name for p in f.relative_to(sous).parents if p.name}
            trouves |= noms
            if not noms & productions.keys():
                r.erreur(f"05_productions/{f.relative_to(dossier_prod).as_posix()} absent du suivi des productions")
    if dossier_prod.is_dir():
        for f in dossier_prod.iterdir():
            if f.is_file() and f.name != "suivi_productions.md":
                r.avert(f"05_productions/{f.name} : ranger dans un sous-dossier")
    archives = {f.stem for f in (racine / "99_archives").rglob("*") if f.is_file()}
    for nom, etat in productions.items():
        if etat == "Archivée":
            if nom not in archives:
                r.avert(f"suivi : « {nom} » archivée mais absente de 99_archives/")
        elif nom not in trouves:
            r.avert(f"suivi : « {nom} » listée mais aucun fichier dans 05_productions/")


def verifier_suivi_projet(racine: Path, r: Rapport) -> None:
    """Forme seulement (colonnes, statuts) : la fraîcheur du suivi n'est pas contrôlée."""
    chemin = INDEX["pilotage"]
    # partie -> (colonnes attendues, colonne de statut, statuts admis, section obligatoire)
    parties = {
        "Tâches": (COLONNES_TACHES, "Statut", STATUTS_TACHES, True),
        "Journal": (COLONNES_JOURNAL, None, set(), True),
        "Questions ouvertes": (COLONNES_QUESTIONS, "Statut", STATUTS_QUESTIONS, False),
        "Demandes de données": (COLONNES_DEMANDES, "Statut", STATUTS_DEMANDES, False),
    }
    vus = set()
    for section, entetes, lignes in tables_markdown(lire(racine / chemin)):
        partie = next((p for p in parties if (section or "").startswith(p)), None)
        if not partie:
            continue
        vus.add(partie)
        attendues, col_statut, statuts, _ = parties[partie]
        manquantes = [c for c in attendues if c not in entetes]
        if manquantes:
            r.erreur(f"{chemin}, {partie} : colonnes manquantes {manquantes}")
            continue
        for ligne in lignes:
            if not any(ligne.values()):
                continue
            nom = ligne[attendues[0]]
            if col_statut and ligne[col_statut].lower() not in statuts:
                r.erreur(f"{chemin} : {partie.lower()} « {nom} », statut « {ligne[col_statut]} » "
                         f"(attendu : {', '.join(sorted(statuts))})")
            if partie == "Tâches" and ligne["Complexité (1 à 3)"] not in {"", "1", "2", "3"}:
                r.avert(f"{chemin} : tâche « {nom} », complexité « {ligne['Complexité (1 à 3)']} » (1, 2 ou 3)")
    if (racine / chemin).is_file():
        for partie, (_, _, _, obligatoire) in parties.items():
            if partie in vus:
                continue
            if obligatoire:
                r.erreur(f"{chemin} : section « ## {partie} » ou son tableau manquant")
            else:
                r.avert(f"{chemin} : section « ## {partie} » absente (ajoutée en version 1.1.0 de l'organisation type)")


def verifier_methode(racine: Path, r: Rapport) -> None:
    """Tableau « Choix de méthode » de regles_methode.md : colonnes et statuts."""
    chemin = INDEX["regles"]
    for section, entetes, lignes in tables_markdown(lire(racine / chemin)):
        if not (section or "").startswith("Choix de méthode"):
            continue
        manquantes = [c for c in COLONNES_METHODE if c not in entetes]
        if manquantes:
            r.avert(f"{chemin}, Choix de méthode : colonnes manquantes {manquantes} (ajoutées en version 1.1.0)")
            return
        for ligne in lignes:
            if any(ligne.values()) and ligne["Statut"].lower() not in STATUTS_METHODE:
                r.erreur(f"{chemin} : choix « {ligne['Choix']} », statut « {ligne['Statut']} » "
                         f"(attendu : {', '.join(sorted(STATUTS_METHODE))})")


def verifier_version(racine: Path, r: Rapport) -> None:
    """Version de l'organisation type notée dans AGENTS.md, comparée à celle du skill installé."""
    fichier = Path(__file__).resolve().parent.parent / "VERSION"
    if not fichier.is_file():
        return
    skill = fichier.read_text(encoding="utf-8").strip()
    m = re.search(r"Version de l'organisation type : ([0-9][0-9.]*)", lire(racine / "AGENTS.md"))
    if not m:
        r.avert("AGENTS.md : version de l'organisation type non indiquée (projet antérieur à la version 1.1.0)")
        return
    projet = m.group(1).rstrip(".")
    nombres = lambda v: tuple(int(x) for x in v.split(".") if x)
    if nombres(projet) < nombres(skill):
        r.avert(f"projet créé avec la version {projet} de l'organisation type, skill installé en {skill} : lire CHANGELOG.md du skill")
    elif nombres(projet) > nombres(skill):
        r.avert(f"projet en version {projet}, skill installé en {skill} : mettre à jour le skill (voir LISEZMOI.md)")


def verifier_fichiers(racine: Path, r: Rapport) -> None:
    proteges = [racine / "01_data" / "brut", racine / "01_data" / "metadonnees", racine / "02_methode" / "cadrage",
                racine / "03_benchmark", racine / "99_archives"]
    for p in parcourir(racine):
        longueur = len(str(p.resolve()))
        if longueur >= LIMITE_CHEMIN:
            r.erreur(f"chemin de {longueur} caractères (limite Windows {LIMITE_CHEMIN}) : {p.relative_to(racine).as_posix()}")
        elif longueur > SEUIL_ALERTE_CHEMIN:
            r.avert(f"chemin de {longueur} caractères, proche de la limite : {p.relative_to(racine).as_posix()}")
        if p.is_dir() and p.name.lower() in {"tmp", "temp"}:
            r.erreur(f"dossier jetable dans le projet : {p.relative_to(racine).as_posix()}/")
        if any(p.is_relative_to(x) for x in proteges):
            continue  # documents reçus : noms d'origine conservés
        if " " in p.name or not p.name.isascii():
            r.avert(f"nom avec espace ou accent : {p.relative_to(racine).as_posix()}")
    for f in (racine / "04_code").rglob("*.qgz"):
        r.avert(f"projet QGIS dans 04_code : {f.relative_to(racine).as_posix()} (le placer à la racine de 01_data/)")


def verifier(racine: Path) -> Rapport:
    r = Rapport()
    verifier_structure(racine, r)
    themes = verifier_themes(racine, r)
    verifier_index_donnees(racine, r)
    verifier_terrain(racine, r)
    verifier_ecarts(racine, r)
    verifier_methode(racine, r)
    verifier_version(racine, r)
    verifier_suivi(racine, r)
    verifier_miroir_productions(racine, r, themes)
    verifier_suivi_projet(racine, r)
    verifier_fichiers(racine, r)
    return r


def mode_hook() -> int:
    """Contrôle de fin de session (hook « Stop » du plugin audiar, voir hooks/hooks.json).

    Pré-remplit les index, puis vérifie. Silencieux si tout est en ordre. Sinon : code 2, les erreurs partent
    sur stderr et Claude Code les renvoie à l'agent, qui corrige avant de terminer. Au second passage
    (stop_hook_active), on laisse terminer et on prévient l'utilisateur, pour ne jamais boucler.
    """
    import json
    for flux in (sys.stdout, sys.stderr):
        flux.reconfigure(encoding="utf-8")
    try:
        entree = json.loads(sys.stdin.read() or "{}")
    except (ValueError, OSError):
        entree = {}
    racine = Path(os.environ.get("CLAUDE_PROJECT_DIR") or entree.get("cwd") or ".").resolve()
    # Le hook du plugin tourne dans tous les projets : rester muet hors d'un projet à l'organisation type.
    if not ((racine / "AGENTS.md").is_file() and (racine / "01_data").is_dir() and (racine / "05_productions").is_dir()):
        return 0
    from completer_index import completer  # import tardif : completer_index importe ce module
    actions = completer(racine)
    r = verifier(racine)
    if not r.erreurs:
        if actions:
            print(json.dumps({"systemMessage": "Index pré-remplis : " + " ; ".join(actions)}, ensure_ascii=False))
        return 0
    if entree.get("stop_hook_active"):
        print(json.dumps({"systemMessage": f"Projet : {len(r.erreurs)} erreur(s) non corrigée(s), "
                                            "lancer verifier_projet.py pour le détail."}, ensure_ascii=False))
        return 0
    lignes = ["Vérification du projet (skill projet-type-audiar) : corriger avant de terminer."]
    lignes += [f"Index pré-remplis : {a}" for a in actions]
    lignes += [f"ERREUR : {m}" for m in r.erreurs]
    print("\n".join(lignes), file=sys.stderr)
    return 2


def main() -> int:
    if "--hook" in sys.argv:
        return mode_hook()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("racine", nargs="?", default=".", help="racine du projet (défaut : dossier courant)")
    racine = Path(parser.parse_args().racine).resolve()
    if not racine.is_dir():
        print(f"Dossier introuvable : {racine}")
        return 1
    r = verifier(racine)
    for m in r.erreurs:
        print(f"ERREUR : {m}")
    for m in r.avertissements:
        print(f"AVERTISSEMENT : {m}")
    print(f"{len(r.erreurs)} erreur(s), {len(r.avertissements)} avertissement(s)")
    return 1 if r.erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
