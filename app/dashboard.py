"""Tableau de bord : délinquance enregistrée en Loire-Atlantique (2016-2025).

Lancement depuis la racine du dépôt : streamlit run app/dashboard.py
"""

import sys
from pathlib import Path

import streamlit as st

# Streamlit lance ce fichier depuis app/ : on ajoute la racine du dépôt
# au chemin de Python pour pouvoir importer le module src/.
RACINE_DEPOT = Path(__file__).resolve().parent.parent
sys.path.append(str(RACINE_DEPOT))

from src.cleaning import charger_donnees_propres

SOURCE = "Source : SSMSI, ministère de l'Intérieur, mise à jour du 09/07/2026"


@st.cache_data
def charger_donnees():
    """Charge les données nettoyées une seule fois.

    Le cache évite de relire le fichier à chaque clic sur un filtre,
    pour que la page s'affiche en moins de 10 secondes (TB-06).
    """
    return charger_donnees_propres()


st.set_page_config(page_title="Délinquance en Loire-Atlantique", layout="wide")

df = charger_donnees()

# --- En-tête ---
st.caption("Délinquance enregistrée en Loire-Atlantique, 2016-2025")
st.title("Sur quels délits et dans quelles communes concentrer la prévention ?")

# --- Filtres (TB-02) : ils s'appliquent à toutes les vues ---
colonne_periode, colonne_delit, colonne_commune = st.columns(3)

annee_min, annee_max = int(df["annee"].min()), int(df["annee"].max())
with colonne_periode:
    periode = st.slider("Période", annee_min, annee_max, (annee_min, annee_max))

with colonne_delit:
    delit = st.selectbox("Type de délit", sorted(df["indicateur"].unique()))

with colonne_commune:
    communes = ["Toutes les communes", *sorted(df["code_commune"].unique())]
    commune = st.selectbox("Commune", communes)

donnees_filtrees = df[
    df["annee"].between(*periode) & (df["indicateur"] == delit)
]
if commune != "Toutes les communes":
    donnees_filtrees = donnees_filtrees[donnees_filtrees["code_commune"] == commune]

# --- Indicateurs clés (TB-01) : remplacés ensuite par les calculs de src/indicators.py ---
kpi_1, kpi_2, kpi_3 = st.columns(3)
kpi_1.metric("Évolution depuis 2016", "à venir")
kpi_2.metric("Écart avec la France", "à venir")
kpi_3.metric("Taux ville / campagne", "à venir")

st.divider()

# --- Graphiques (TB-03, TB-04) : chaque membre branche le sien ---
graphique_1, graphique_2 = st.columns(2)
with graphique_1:
    st.subheader("Évolution du délit depuis 2016")
    st.info("Courbe à venir (Koura)")
    st.caption(SOURCE)
with graphique_2:
    st.subheader("Écart avec la France, tous délits")
    st.info("Barres horizontales à venir (Bambi)")
    st.caption(SOURCE)

graphique_3, graphique_4 = st.columns(2)
with graphique_3:
    st.subheader("Villes, périurbain et villages")
    st.info("Barres groupées à venir (Bambi)")
    st.caption(SOURCE + " ; grille de densité INSEE")
with graphique_4:
    st.subheader("Où se concentrent les faits")
    st.info("Carte des communes à venir (Coumba)")
    st.caption(SOURCE)

# --- Limites des données (TB-05) ---
st.warning(
    "**Limites.** Il s'agit des faits enregistrés par la police et la gendarmerie, "
    "et non de la délinquance réelle : ils dépendent du dépôt de plainte. "
    "Une partie des valeurs communales n'est pas diffusée (secret statistique), et les "
    "taux des petites communes varient fortement d'une année à l'autre. La hausse de "
    "l'usage de stupéfiants reflète en partie les amendes forfaitaires mises en place en 2020."
)

# --- Export (TB-08, souhaité) et source ---
st.download_button(
    "Exporter les données filtrées en CSV",
    donnees_filtrees.to_csv(index=False).encode("utf-8"),
    file_name="delinquance_44_filtre.csv",
    mime="text/csv",
)
st.caption(SOURCE + " · Licence Ouverte Etalab 2.0")