"""Charte des graphiques du projet (issue #12).

Couleurs et mise en forme communes : chacun les importe au lieu de choisir
les siennes, pour que tous les graphiques restent cohérents.

Règles qui ne se codent pas, à respecter pour chaque graphique :
- un titre qui énonce le constat (« Les cambriolages ont baissé de 20 % »),
  pas seulement « Cambriolages par année » ;
- la source sous le graphique ;
- jamais d'information portée seulement par la couleur : on ajoute des
  étiquettes, un style de trait différent ou une légende écrite ;
- mêmes échelles entre deux graphiques que l'on compare ; pas de 3D ni de
  double axe trompeur.
"""

# Les mêmes couleurs sur tous les graphiques, pour chaque territoire.
COULEUR_44 = "#1F3A8A"  # bleu foncé : la Loire-Atlantique
COULEUR_FRANCE = "#35B779"  # vert (tiré de la palette viridis) : la France
# Gris pour une valeur non publiée (secret statistique) : ce n'est pas un 0.
COULEUR_NON_DIFFUSE = "#BDBDBD"

# Palette pour les catégories (délits, niveaux de densité) : viridis reste
# lisible pour les personnes daltoniennes.
PALETTE = "viridis"


def appliquer_charte(ax, titre, xlabel, ylabel, axe_zero="y"):
    """Applique la mise en forme commune à un graphique Matplotlib.

    Paramètres : ax (axes Matplotlib), titre (str, une phrase qui énonce le
    constat), xlabel et ylabel (str, avec l'unité), axe_zero ("y", "x" ou
    None) pour faire partir cet axe de zéro. Renvoie ax.
    """
    ax.set_title(titre, loc="left", fontsize=12, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    # Un axe qui ne part pas de zéro exagère les écarts entre les barres.
    if axe_zero == "y":
        ax.set_ylim(bottom=0)
    elif axe_zero == "x":
        ax.set_xlim(left=0)
    ax.spines[["top", "right"]].set_visible(False)
    return ax