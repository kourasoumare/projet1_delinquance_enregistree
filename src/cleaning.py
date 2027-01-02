"""Nettoie la base communale SSMSI et la restreint à la Loire-Atlantique.

À lancer depuis la racine du dépôt : python src/cleaning.py
Les autres membres chargent ensuite les données avec charger_donnees_propres().
"""

from pathlib import Path

import pandas as pd

FICHIER_BRUT = Path("data/raw/delinquance_communale.parquet")
FICHIER_PROPRE = Path("data/processed/delinquance_44.parquet")
FICHIER_DEP = Path("data/raw/delinquance_departementale.csv")
FICHIER_REG = Path("data/raw/delinquance_regionale.csv")

def charger_brut_44(chemin=FICHIER_BRUT):
    """Lit la base communale brute en ne gardant que les communes du 44.

    Le filtre est appliqué pendant la lecture : seules ~31 000 lignes
    sur 5 millions arrivent en mémoire (exigence ET-05, 8 Go de RAM).
    Renvoie un DataFrame.
    """
    return pd.read_parquet(
        chemin,
        filters=[("CODGEO_2026", ">=", "44000"), ("CODGEO_2026", "<", "45000")],
    )


def nettoyer(df):
    """Renomme et type les colonnes, sans supprimer ni modifier de valeurs.

    Paramètre : df, la base brute du 44. Renvoie une copie nettoyée.
    """
    df = df.copy()
    # Un nom stable : le millésime (2026) changera à la prochaine mise à
    # jour du SSMSI, et on ne veut pas modifier tout le code à ce moment-là.
    df = df.rename(columns={"CODGEO_2026": "code_commune"})
    # Texte simple plutôt que catégories : les groupby se comportent
    # de façon plus prévisible pour toute l'équipe.
    df["indicateur"] = df["indicateur"].astype(str)
    df["unite_de_compte"] = df["unite_de_compte"].astype(str)
    return df


def verifier(df):
    """Contrôle la cohérence des données nettoyées ; s'arrête en cas d'écart."""
    codes = df["code_commune"]
    assert codes.str.len().eq(5).all(), "Code commune sans 5 caractères"
    assert codes.str.startswith("44").all(), "Commune hors Loire-Atlantique"
    cle = ["code_commune", "annee", "indicateur"]
    assert not df.duplicated(cle).any(), "Doublon commune × année × indicateur"
    # Notice SSMSI : nombre est vide si et seulement si la valeur est
    # non diffusée (secret statistique).
    non_diffuse = df["est_diffuse"] == "ndiff"
    coherent = df["nombre"].isna() == non_diffuse
    assert coherent.all(), "nombre incohérent avec est_diffuse"


def charger_donnees_propres(chemin=FICHIER_PROPRE):
    """Charge les données nettoyées du 44 (fonction commune à l'équipe)."""
    return pd.read_parquet(chemin)


def lire_csv_ssmsi(chemin, colonnes_codes):
    """Lit un CSV SSMSI (départemental ou régional) avec le bon format.

    Paramètres : chemin (Path), colonnes_codes (liste des colonnes de codes
    géographiques à garder en texte). Renvoie un DataFrame.
    """
    df = pd.read_csv(
        chemin,
        sep=";",
        decimal=",",  # les taux sont écrits « 0,0078 »
        encoding="utf-8-sig",  # retire le caractère invisible du début
        dtype={colonne: str for colonne in colonnes_codes},  # garde « 01 »
    )
    df["indicateur"] = df["indicateur"].astype(str)
    df["unite_de_compte"] = df["unite_de_compte"].astype(str)
    return df


def charger_base_departementale(chemin=FICHIER_DEP):
    """Charge la base départementale (tous les départements, 2016-2025)."""
    df = lire_csv_ssmsi(chemin, ["Code_departement", "Code_region"])
    # Mêmes noms en minuscules que code_commune, pour toute l'équipe.
    df = df.rename(
        columns={"Code_departement": "code_departement", "Code_region": "code_region"}
    )
    cle = ["code_departement", "annee", "indicateur"]
    assert not df.duplicated(cle).any(), "Doublon département × année × indicateur"
    return df


def charger_base_regionale(chemin=FICHIER_REG):
    """Charge la base régionale (toutes les régions, 2016-2025)."""
    df = lire_csv_ssmsi(chemin, ["Code_region"])
    df = df.rename(columns={"Code_region": "code_region"})
    cle = ["code_region", "annee", "indicateur"]
    assert not df.duplicated(cle).any(), "Doublon région × année × indicateur"
    return df


def main():
    """Produit data/processed/delinquance_44.parquet depuis la base brute."""
    df = nettoyer(charger_brut_44())
    verifier(df)
    FICHIER_PROPRE.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(FICHIER_PROPRE, index=False)
    print(f"Enregistré : {FICHIER_PROPRE} ({df.shape[0]} lignes, {df.shape[1]} colonnes)")


if __name__ == "__main__":
    main()