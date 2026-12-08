import pandas as pd

# ---------- 1. Chargement ----------
FICHIER = "data/raw/delinquance_departementale.csv"

df = pd.read_csv(
    FICHIER,
    sep=";",
    decimal=",",
    dtype={"Code_departement": str, "Code_region": str},
)

colonnes = ["nombre", "insee_pop", "insee_log"]
cle = ["indicateur", "annee"]

# ---------- 2. Totaux par territoire ----------
dp_44 = df[df["Code_departement"] == "44"].groupby(cle)[colonnes].sum()
region_44 = df[df["Code_region"] == "52"].groupby(cle)[colonnes].sum()  # pas encore utilisé
france = df.groupby(cle)[colonnes].sum()

# ---------- 3. Taux pour 1000 ----------
# base = habitants, sauf pour les cambriolages (logements)
taux_44 = dp_44.reset_index()
taux_44["base"] = taux_44["insee_pop"]
taux_44.loc[taux_44["indicateur"] == "Cambriolages de logement", "base"] = taux_44["insee_log"]
taux_44["taux"] = taux_44["nombre"] / taux_44["base"] * 1000

taux_france = france.reset_index()
taux_france["base"] = taux_france["insee_pop"]
taux_france.loc[taux_france["indicateur"] == "Cambriolages de logement", "base"] = taux_france["insee_log"]
taux_france["taux"] = taux_france["nombre"] / taux_france["base"] * 1000

#4. Écart du 44 avec la France (en %) ----------
t44 = taux_44.set_index(cle)["taux"]
tfrance = taux_france.set_index(cle)["taux"]

ecart = (t44 / tfrance - 1) * 100


# Classement des délits pour 2024 (du plus au-dessus de la France au plus en dessous)
classement = ecart.xs(2024, level="annee").sort_values(ascending=False)
print(classement)

# Toutes les années côte à côte
tableau = ecart.unstack("annee")
print(tableau.round(1))

