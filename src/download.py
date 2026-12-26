"""Télécharge les bases statistiques de la délinquance enregistrée.

Source : SSMSI, ministère de l'Intérieur, via data.gouv.fr
(Licence Ouverte Etalab 2.0).
À lancer depuis la racine du dépôt : python src/download.py
"""

from datetime import date
from pathlib import Path
from urllib.request import urlretrieve

DOSSIER_RAW = Path("data/raw")
JOURNAL = DOSSIER_RAW / "telechargements.tsv"

URL_BASE = (
    "https://static.data.gouv.fr/resources/"
    "bases-statistiques-communale-departementale-et-regionale-de-la-"
    "delinquance-enregistree-par-la-police-et-la-gendarmerie-nationales/"
)

# Version publiée le 09/07/2026 (données 2016-2025, géographie 2026).
SOURCES = {
    "delinquance_communale.parquet": URL_BASE + "20260709-120017/"
    "donnee-comm-data.gouv-parquet-2025-geographie2026-produit-le2026-06-25.parquet",
    "delinquance_departementale.csv": URL_BASE + "20260709-120038/"
    "donnee-dep-data.gouv-2025-geographie2026-produit-le2026-06-25.csv",
    "delinquance_regionale.csv": URL_BASE + "20260709-120055/"
    "donnee-reg-data.gouv-2025-geographie2026-produit-le2026-06-25.csv",
    "metadonnees_ssmsi.pdf": URL_BASE + "20260709-120136/"
    "fichier-metadonnees-data-gouv-geographie-delinquance-juillet2026.pdf",
       # Grille communale de densité (source : INSEE).
    "fichier_diffusion_2026.xlsx": "https://www.insee.fr/fr/statistiques/fichier/8571524/fichier_diffusion_2026.xlsx",
}


def telecharger_fichier(url, destination, forcer=False):
    """Télécharge un fichier, sauf s'il est déjà présent.

    Paramètres : url (str), destination (Path),
    forcer (bool) pour retélécharger même si le fichier existe.
    Renvoie le chemin du fichier.
    """
    if destination.exists() and not forcer:
        # La base communale est volumineuse : on évite de la
        # retélécharger à chaque lancement.
        print(f"Déjà présent, ignoré : {destination}")
        return destination

    destination.parent.mkdir(parents=True, exist_ok=True)
    print(f"Téléchargement : {destination.name}")
    urlretrieve(url, destination)

    # La licence Etalab impose de citer la source et sa date :
    # on garde une trace de l'URL et du jour du téléchargement.
    with open(JOURNAL, "a", encoding="utf-8") as journal:
        journal.write(f"{destination.name}\t{url}\t{date.today()}\n")
    return destination


def main():
    """Télécharge toutes les sources listées dans SOURCES."""
    for nom_fichier, url in SOURCES.items():
        telecharger_fichier(url, DOSSIER_RAW / nom_fichier)


if __name__ == "__main__":
    main()