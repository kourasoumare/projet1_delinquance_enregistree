"""Jointure de la grille de densité INSEE aux données de délinquance (44)."""

import pandas as pd

# 1. Lecture des données de délinquance
df = pd.read_parquet("data/processed/delinquance_44.parquet")

# 2. Lecture de la grille INSEE (onglet des communes, 4 lignes de titre à sauter)
grille = pd.read_excel(
    "data/raw/fichier_diffusion_2026.xlsx",
    sheet_name="Maille communale",
    skiprows=4,
    dtype={"CODGEO": str},
)

# 3. On ne garde que la Loire-Atlantique (codes qui commencent par 44)
grille_44 = grille[grille["CODGEO"].str.startswith("44")]

# 4. On ne garde que les colonnes utiles
grille_44 = grille_44[["CODGEO", "LIBDENS_AAV", "DENS"]]

# 5. Jointure : on garde toutes les lignes de délinquance
df_dens = df.merge(
    grille_44,
    how="left",
    left_on="code_commune",
    right_on="CODGEO",
)

# 6. Vérifications
print("Lignes et colonnes avant :", df.shape)
print("Lignes et colonnes après :", df_dens.shape)
print("Lignes sans correspondance :", df_dens["LIBDENS_AAV"].isna().sum())

# 7. Sauvegarde (parquet : garde les types, comme le fichier d'origine)
df_dens.to_parquet("data/processed/delinquance_44_avec_densite.parquet", index=False)