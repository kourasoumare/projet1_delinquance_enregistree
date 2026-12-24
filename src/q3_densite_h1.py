"""Q3 et H1 : taux médians par type de densité, 44 contre France."""

import pandas as pd

ANNEE = 2024

# 1. Lecture des données
fr = pd.read_parquet("data/raw/delinquance_communale.parquet")
grille = pd.read_excel(
    "data/raw/fichier_diffusion_2026.xlsx",
    sheet_name="Maille communale",
    skiprows=4,
    dtype={"CODGEO": str},
)
grille = grille[["CODGEO", "DENS", "LIBDENS_AAV"]]

# 2. On garde l'année choisie et les lignes qui ont un taux
fr_annee = fr[(fr["annee"] == ANNEE) & (fr["taux_pour_mille"].notnull())]

# 3. Jointure avec la grille de densité
fr_dens = fr_annee.merge(
    grille,
    how="left",
    left_on="CODGEO_2026",
    right_on="CODGEO",
    validate="many_to_one",
)

# 4. On retire les communes sans densité (arrondissements de Paris, Lyon, Marseille)
fr_final = fr_dens[fr_dens["LIBDENS_AAV"].notnull()]

print("Lignes après nettoyage :", fr_final.shape[0])

# 5. Q3 : médianes par groupe de densité, 44 contre France
fr_44 = fr_final[fr_final["CODGEO_2026"].str.startswith("44")]

mediane_france = fr_final.groupby(["indicateur", "LIBDENS_AAV"])["taux_pour_mille"].median()
mediane_44 = fr_44.groupby(["indicateur", "LIBDENS_AAV"])["taux_pour_mille"].median()

ecart = mediane_44.unstack("LIBDENS_AAV") - mediane_france.unstack("LIBDENS_AAV")
print(ecart.round(2).to_string())

# 6. H1 : urbain contre rural dans le 44
fr_44 = fr_44.copy()
fr_44["type_commune"] = "rural"
fr_44.loc[fr_44["DENS"] <= 2, "type_commune"] = "urbain"

mediane_type = fr_44.groupby(["indicateur", "type_commune"])["taux_pour_mille"].median().unstack("type_commune")
mediane_type["urbain_plus_eleve"] = mediane_type["urbain"] > mediane_type["rural"]

print(mediane_type.round(2).to_string())
print(mediane_type["urbain_plus_eleve"].sum(), "délits sur", len(mediane_type))