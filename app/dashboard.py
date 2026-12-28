"""Tableau de bord : délinquance enregistrée en Loire-Atlantique (2016-2025).

Lancement depuis la racine du dépôt : streamlit run app/dashboard.py
"""

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# Streamlit lance ce fichier depuis app/ : on ajoute la racine du dépôt
# au chemin de Python pour pouvoir importer le module src/.
RACINE_DEPOT = Path(__file__).resolve().parent.parent
sys.path.append(str(RACINE_DEPOT))

from src.cleaning import charger_donnees_propres
from src.indicators import base_100, comparer_periodes, tableau_delits_annees

SOURCE = "Source : SSMSI, ministère de l'Intérieur, mise à jour du 09/07/2026"
FICHIER_DEPARTEMENTAL = RACINE_DEPOT / "data" / "raw" / "delinquance_departementale.csv"


@st.cache_data
def charger_donnees():
    """Charge les données nettoyées une seule fois.

    Le cache évite de relire le fichier à chaque clic sur un filtre,
    pour que la page s'affiche en moins de 10 secondes (TB-06).
    """
    return charger_donnees_propres()


@st.cache_data
def charger_base_departementale():
    """Charge la base départementale (utilisée par la Q1).

    À remplacer par la fonction de chargement de src/cleaning.py
    quand Mahamane l'aura ajoutée.
    utf-8-sig : retire le caractère invisible du début du fichier.
    decimal="," : les taux sont écrits avec une virgule.
    dtype=str : garde le zéro des codes département et région.
    """
    return pd.read_csv(
        FICHIER_DEPARTEMENTAL,
        sep=None,
        engine="python",
        encoding="utf-8-sig",
        decimal=",",
        dtype={"Code_departement": str, "Code_region": str},
    )


@st.cache_data
def calculer_q1():
    """Calcule une seule fois les tableaux de la Q1 pour la Loire-Atlantique."""
    tableau = tableau_delits_annees(charger_base_departementale())
    return tableau, base_100(tableau), comparer_periodes(tableau)


st.set_page_config(page_title="Délinquance en Loire-Atlantique", layout="wide")

df = charger_donnees()
tableau_q1, base_100_q1, comparaison_q1 = calculer_q1()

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

# Le délit choisi existe-t-il dans la Q1 ? (l'indicateur AFD en est retiré)
delit_dans_q1 = delit in tableau_q1.index

# --- Indicateurs clés (TB-01) ---
kpi_1, kpi_2, kpi_3 = st.columns(3)

# KPI Q1 : moyenne 2021-2025 comparée à 2016-2019, sans 2020 (confinements),
# pour ne pas dépendre d'une seule année exceptionnelle.
if delit_dans_q1:
    evolution = comparaison_q1.loc[delit, "evolution_%"]
    valeur_kpi_1 = f"{evolution:+.1f} %".replace(".", ",")
else:
    valeur_kpi_1 = "non suivi"
kpi_1.metric(
    "Évolution 2016-2019 → 2021-2025",
    valeur_kpi_1,
    help="Moyenne annuelle des faits en Loire-Atlantique. 2020 est exclue "
    "(confinements). Ne dépend pas des filtres Période et Commune.",
)
kpi_2.metric("Écart avec la France", "à venir")
kpi_3.metric("Taux ville / campagne", "à venir")

st.divider()

# --- Graphiques (TB-03, TB-04) : chaque membre branche le sien ---
graphique_1, graphique_2 = st.columns(2)
with graphique_1:
    st.subheader("Évolution du délit depuis 2016")
    if delit_dans_q1:
        # Une ligne par année : l'indice base 100 pour la courbe,
        # le nombre de faits pour l'info-bulle.
        courbe = pd.DataFrame({
            "annee": tableau_q1.columns,
            "nombre": tableau_q1.loc[delit].values,
            "indice": base_100_q1.loc[delit].values.round(0),
        })
        courbe = courbe[courbe["annee"].between(*periode)]

        fig = px.line(
            courbe,
            x="annee",
            y="indice",
            markers=True,
            hover_data={"nombre": True},
            labels={
                "annee": "Année",
                "indice": "Indice (base 100 en 2016)",
                "nombre": "Nombre de faits",
            },
        )
        # Ligne repère à 100 : au-dessus, le délit a augmenté depuis 2016.
        fig.add_hline(y=100, line_dash="dot", line_color="grey")
        # 2020 grisée : les confinements faussent la comparaison.
        if periode[0] <= 2020 <= periode[1]:
            fig.add_vrect(
                x0=2019.5,
                x1=2020.5,
                fillcolor="grey",
                opacity=0.15,
                line_width=0,
                annotation_text="Confinements",
                annotation_position="top left",
            )
        fig.update_layout(height=350, margin={"l": 10, "r": 10, "t": 30, "b": 10})
        st.plotly_chart(fig, use_container_width=True)
        st.caption(
            "Échelle : Loire-Atlantique (le filtre Commune ne s'applique pas à cette vue). "
            + SOURCE
        )
    else:
        st.info(
            "Ce délit n'est pas suivi dans l'évolution : les amendes AFD sont déjà "
            "comptées dans « Usage de stupéfiants », et elles n'existent que depuis 2020."
        )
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