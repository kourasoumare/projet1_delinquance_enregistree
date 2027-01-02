"""H2 : les violences intrafamiliales ont-elles augmenté plus que les autres délits ?"""

import pandas as pd

# 2020 (confinements) est mise à part : on compare avant et après.
ANNEES_AVANT = [2016, 2017, 2018, 2019]
ANNEES_APRES = [2021, 2022, 2023, 2024, 2025]


def calculer_totaux_departement(df):
    """Calcule le total annuel du 44 pour chaque indicateur.

    Paramètre : df (données nettoyées du 44). Renvoie un tableau avec une
    ligne par indicateur et une colonne par année.
    """
    # Comme pour Q4 : la moyenne fournie pour les communes non diffusées
    # sert seulement à retrouver le total du département.
    faits = df["nombre"].fillna(df["complement_info_nombre"])
    return faits.groupby([df["indicateur"], df["annee"]]).sum().unstack("annee")


def calculer_evolutions(df):
    """Compare l'évolution de chaque indicateur, un par un.

    Paramètre : df (données nettoyées du 44). Renvoie un tableau trié du plus
    fort au plus faible, avec la moyenne avant et après 2020 et l'évolution
    en %. On ne compare jamais des volumes entre indicateurs : chacun est
    comparé à lui-même, car les unités de compte diffèrent.
    """
    totaux = calculer_totaux_departement(df)
    resultat = pd.DataFrame(
        {
            "moyenne_avant": totaux[ANNEES_AVANT].mean(axis=1),
            "moyenne_apres": totaux[ANNEES_APRES].mean(axis=1),
        }
    )
    # Un indicateur à zéro avant 2020 (AFD) ne se divise pas : il reste vide.
    base = resultat["moyenne_avant"].where(resultat["moyenne_avant"] > 0)
    resultat["evolution_pct"] = (resultat["moyenne_apres"] / base - 1) * 100
    resultat["rang"] = resultat["evolution_pct"].rank(ascending=False)
    return resultat.sort_values("evolution_pct", ascending=False)