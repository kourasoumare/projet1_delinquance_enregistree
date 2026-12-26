"""Jointure de la grille de densité INSEE aux données de délinquance (44)."""

from cleaning import charger_donnees_propres
from densite import joindre_densite

# 1. Lecture des données de délinquance
df = charger_donnees_propres()

# 2. Jointure avec la grille de densité
df_dens = joindre_densite(df, "code_commune")



# 6. Vérifications
print("Lignes et colonnes avant :", df.shape)
print("Lignes et colonnes après :", df_dens.shape)
print("Lignes sans correspondance :", df_dens["LIBDENS_AAV"].isna().sum())

# 7. Sauvegarde (parquet : garde les types, comme le fichier d'origine)
df_dens.to_parquet("data/processed/delinquance_44_avec_densite.parquet", index=False)