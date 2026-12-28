"""Q3 et H1 : taux médians par type de densité, 44 contre France."""

import pandas as pd

from densite import joindre_densite

# Année affichée : 2025, la dernière année disponible. Les calculs portent
# sur toutes les années (2016-2025).
ANNEE_AFFICHEE = 2025


# 1. Lecture des données
fr = pd.read_parquet("data/raw/delinquance_communale.parquet")



# 2. On garde les lignes qui ont un taux (toutes les années)
fr_ok = fr[fr["taux_pour_mille"].notnull()]

fr_dens = joindre_densite(fr_ok, "CODGEO_2026")
# 4. On retire les communes sans densité (arrondissements de Paris, Lyon, Marseille)
fr_final = fr_dens[fr_dens["LIBDENS_AAV"].notnull()]

print("Lignes après nettoyage :", fr_final.shape[0])

# 5. Q3 : médianes par année et groupe de densité, 44 contre France
fr_44 = fr_final[fr_final["CODGEO_2026"].str.startswith("44")]

mediane_france = fr_final.groupby(["annee", "indicateur", "LIBDENS_AAV"])["taux_pour_mille"].median()
mediane_44 = fr_44.groupby(["annee", "indicateur", "LIBDENS_AAV"])["taux_pour_mille"].median()

ecart = mediane_44.unstack("LIBDENS_AAV") - mediane_france.unstack("LIBDENS_AAV")
print(ecart.xs(ANNEE_AFFICHEE, level="annee").round(2).to_string())

# 6. H1 : urbain contre rural dans le 44, pour chaque année
fr_44 = fr_44.copy()
fr_44["type_commune"] = "rural"
fr_44.loc[fr_44["DENS"] <= 2, "type_commune"] = "urbain"

mediane_type = fr_44.groupby(["annee", "indicateur", "type_commune"])["taux_pour_mille"].median().unstack("type_commune")
mediane_type["urbain_plus_eleve"] = mediane_type["urbain"] > mediane_type["rural"]

print(mediane_type.xs(ANNEE_AFFICHEE, level="annee").round(2).to_string())
print(mediane_type.groupby("annee")["urbain_plus_eleve"].agg(["sum", "count"]))