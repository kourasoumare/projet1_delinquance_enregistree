"""Calculs des indicateurs, utilisés par le notebook et par le dashboard."""

import pandas as pd

# Indicateur retiré de la Q1 : ses faits sont déjà comptés dans
# "Usage de stupéfiants", et il vaut 0 avant 2020 (la procédure n'existait pas).
INDICATEUR_AFD = "Usage de stupéfiants (AFD)"

# Périodes comparées. 2020 est exclue à cause des confinements.
ANNEES_AVANT = (2016, 2017, 2018, 2019)
ANNEES_APRES = (2021, 2022, 2023, 2024, 2025)


def tableau_delits_annees(dep, code_departement="44"):
    """Renvoie un tableau avec une ligne par délit et une colonne par année.

    dep : la base départementale, chargée avec charger_base_departementale().
    code_departement : le département choisi, en texte ("44" par défaut).
    Les cases contiennent le nombre de faits enregistrés.
    """
    dep_choisi = dep[dep["code_departement"] == code_departement]
    dep_choisi = dep_choisi[dep_choisi["indicateur"] != INDICATEUR_AFD]

    return dep_choisi.pivot_table(
        index="indicateur",
        columns="annee",
        values="nombre",
        aggfunc="sum",
    )


def base_100(tableau, annee_reference=2016):
    """Met chaque délit en base 100 : l'année de référence vaut 100.

    Permet de comparer des délits qui n'ont pas le même volume.
    Exemple : 120 veut dire +20 % par rapport à l'année de référence.
    """
    return tableau.div(tableau[annee_reference], axis=0) * 100


def comparer_periodes(tableau, annees_avant=ANNEES_AVANT, annees_apres=ANNEES_APRES):
    """Compare la moyenne annuelle de deux périodes, pour chaque délit.

    Renvoie les deux moyennes et l'évolution en %, de la plus forte hausse
    à la plus forte baisse.
    """
    avant = tableau[list(annees_avant)].mean(axis=1)
    apres = tableau[list(annees_apres)].mean(axis=1)

    comparaison = pd.DataFrame({
        "moyenne_avant": avant.round(0),
        "moyenne_apres": apres.round(0),
        "evolution_%": ((apres - avant) / avant * 100).round(1),
    })

    return comparaison.sort_values("evolution_%", ascending=False)