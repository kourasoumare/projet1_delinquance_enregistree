"""Jointure avec la grille de densité INSEE."""

import pandas as pd

FICHIER_GRILLE = "data/raw/fichier_diffusion_2026.xlsx"


def joindre_densite(df, colonne_code):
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