"""Jointure avec la grille de densité INSEE."""

import pandas as pd

FICHIER_GRILLE = "data/raw/fichier_diffusion_2026.xlsx"


def joindre_densite(df, colonne_code):
    """Ajoute le type de densité INSEE à chaque commune de df.

    Paramètres : df (DataFrame de délinquance), colonne_code (str,
    nom de la colonne qui contient le code commune dans df).
    Renvoie df avec trois colonnes en plus : CODGEO, DENS et LIBDENS_AAV.
    Les communes absentes de la grille ont des valeurs vides.
    """
    grille = pd.read_excel(
        FICHIER_GRILLE,
        sheet_name="Maille communale",
        skiprows=4,
        dtype={"CODGEO": str},
    )
    grille = grille[["CODGEO", "DENS", "LIBDENS_AAV"]]

    return df.merge(
        grille,
        how="left",
        left_on=colonne_code,
        right_on="CODGEO",
        validate="many_to_one",
    )