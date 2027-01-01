"""Q4 : les faits sont-ils concentrés dans quelques communes du 44 ?"""


def calculer_parts_communes(df, indicateur, annee):
    """Calcule, pour un délit et une année, la part des faits et de la population
    de chaque commune du département.

    Paramètres : df (données nettoyées du 44), indicateur (str), annee (int).
    Renvoie un DataFrame d'une ligne par commune. part_faits est vide (NaN)
    pour les communes non diffusées : on ne connaît pas leur valeur réelle.
    """
    communes = df[(df["indicateur"] == indicateur) & (df["annee"] == annee)].copy()
    # Les communes non diffusées n'ont pas de valeur propre, mais la base donne
    # la moyenne de leur groupe : elle sert seulement à retrouver le total du 44.
    total_faits = communes["nombre"].fillna(communes["complement_info_nombre"]).sum()
    total_population = communes["insee_pop"].sum()

    communes["diffuse"] = communes["est_diffuse"] == "diff"
    communes["part_faits"] = communes["nombre"] / total_faits
    communes["part_population"] = communes["insee_pop"] / total_population
    return communes[
        ["code_commune", "diffuse", "nombre", "insee_pop", "part_faits", "part_population"]
    ]


def resumer_concentration(parts, nb_communes=5):
    """Résume la part des faits et de la population des premières communes.

    Paramètres : parts (résultat de calculer_parts_communes), nb_communes (int).
    Renvoie un dictionnaire avec les codes des communes, leur part des faits
    et leur part de population.
    """
    premieres = parts[parts["diffuse"]].nlargest(nb_communes, "nombre")
    return {
        "communes": premieres["code_commune"].tolist(),
        "part_faits": premieres["part_faits"].sum(),
        "part_population": premieres["part_population"].sum(),
    }