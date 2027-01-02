# Journal des anomalies

Source : SSMSI, ministère de l'Intérieur, bases statistiques de la délinquance
enregistrée (data.gouv.fr, Licence Ouverte Etalab 2.0), publication du 09/07/2026
(fichiers produits le 25/06/2026). Périmètre : Loire-Atlantique (44), 2016-2025,
base communale : 31 050 lignes, 207 communes, 15 indicateurs.

## ANO-01 : nom de la colonne du code commune

| Champ | Contenu |
|---|---|
| Colonne(s) | `CODGEO_2026` |
| Description | La notice (juillet 2026) nomme la colonne `CODGEO_2025`, alors que le fichier Parquet produit le 25/06/2026 contient `CODGEO_2026`. |
| Ampleur | Toute la colonne (31 050 lignes, 100 %) |
| Cause probable | Notice non mise à jour après le passage à la géographie communale 2026 |
| Traitement retenu | Signalé. Le nom réel est utilisé, puis renommé en `code_commune` dans `src/cleaning.py` pour ne plus dépendre du millésime. |
| Impact | La jointure avec la grille de densité INSEE (#7) doit utiliser un référentiel en géographie 2026. |

## ANO-02 : valeurs non diffusées (secret statistique)

| Champ | Contenu |
|---|---|
| Colonne(s) | `est_diffuse`, `nombre`, `taux_pour_mille` |
| Description | Valeurs communales non diffusées : `est_diffuse = "ndiff"`, `nombre` et `taux_pour_mille` vides. Pour ces lignes, `complement_info_nombre` et `complement_info_taux` donnent la moyenne des communes non diffusées du département. |
| Ampleur | 16 169 lignes sur 31 050 (52,1 %) |
| Cause probable | Règle SSMSI : diffusion seulement si plus de 5 faits pendant 3 années successives (notice, dictionnaire des variables) |
| Traitement retenu | Conservé et signalé. Aucune imputation commune par commune ; `complement_info_*` n'est pas utilisé comme valeur communale. |
| Impact | La somme des communes sous-estime le total départemental (Q2 : utiliser la base départementale). Les classements de communes (Q4) ne portent que sur les communes diffusées. Effet mesuré par indicateur et par année dans Q5. |

## ANO-03 : changement de nomenclature des violences physiques

| Champ | Contenu |
|---|---|
| Colonne(s) | `indicateur` |
| Description | « Violences physiques intrafamiliales » et « Violences physiques hors cadre familial » remplacent depuis juillet 2025 l'indicateur « coups et blessures volontaires sur personne de 15 ans ou plus ». La série est fournie dès 2016. |
| Ampleur | 2 indicateurs × 207 communes × 10 ans = 4 140 lignes (13,3 %) |
| Cause probable | Changement de nomenclature du SSMSI avec historique recalculé (notice, calendrier des enrichissements, juillet 2025) |
| Traitement retenu | Conservé et signalé. Pas de comparaison avec des chiffres publiés avant juillet 2025 sous l'ancien indicateur. |
| Impact | H2 et Q1 : l'évolution 2016-2025 est comparable dans ce fichier, mais pas avec d'anciennes publications. |

## ANO-04 : indicateur AFD (amendes forfaitaires délictuelles)

| Champ | Contenu |
|---|---|
| Colonne(s) | `indicateur` (« Usage de stupéfiants (AFD) »), `nombre` |
| Description | (a) L'AFD est un sous-ensemble de « Usage de stupéfiants » (notice : « … dont AFD »). (b) De 2016 à 2019, `nombre = 0` pour les 207 communes : la procédure n'existait pas encore, ce ne sont pas des absences de faits. |
| Ampleur | 2 070 lignes AFD (6,7 %), dont 828 faux zéros 2016-2019 (2,7 %) |
| Cause probable | Création et généralisation de l'AFD en 2020 (rupture de série) ; inclusion dans l'indicateur d'usage |
| Traitement retenu | Conservé et signalé. Ne jamais additionner AFD et usage ; analyser l'AFD à partir de 2020 seulement ; zéros 2016-2019 considérés comme « non applicable ». |
| Impact | Q1 : la hausse de l'AFD (218 en 2020, 3 715 en 2025) et une partie de celle de l'usage reflètent un changement de procédure, pas forcément de comportement. Q4 et Q5 : exclure l'AFD 2016-2019. |

## ANO-06 : format des CSV départemental et régional

| Champ | Contenu |
|---|---|
| Colonne(s) | `taux_pour_mille`, `Code_departement`, `Code_region`, et la première colonne de chaque fichier |
| Description | Les deux CSV ne se lisent pas correctement avec les réglages par défaut de pandas : séparateur `;`, virgule décimale (« 0,0078318 »), caractère invisible (BOM) en début de fichier et codes avec zéro initial (« 01 »). |
| Ampleur | Les deux fichiers entiers : 18 180 lignes (départements) et 3 240 lignes (régions), 100 % |
| Cause probable | Export au format français (séparateur `;` et virgule décimale), différent du Parquet communal |
| Traitement retenu | Corrigé à la lecture par `lire_csv_ssmsi()` dans `src/cleaning.py` : `sep=";"`, `decimal=","`, `encoding="utf-8-sig"`, codes lus en texte. Colonnes renommées en `code_departement` et `code_region`. Aucune valeur modifiée ni supprimée. |
| Impact | Q1 et Q2 : charger ces bases avec `charger_base_departementale()` et `charger_base_regionale()`, sinon les taux sont lus comme du texte et « 01 » peut devenir 1. |

## ANO-07 : valeurs aberrantes des taux communaux

| Champ | Contenu |
|---|---|
| Colonne(s) | `taux_pour_mille` |
| Description | Certains taux sont très supérieurs aux autres pour le même indicateur (seuil : Q3 + 1,5 × écart interquartile). Maximums : 104,0 ‰ pour l'usage de stupéfiants à Joué-sur-Erdre (44077) en 2025 et 97,3 ‰ pour les vols sans violence à Clisson (44043) en 2023. Aucune valeur n'est anormalement basse. |
| Ampleur | 412 valeurs sur 10 170 (4,1 %), dans 87 communes sur 207, pour 11 indicateurs. Calcul sur les valeurs diffusées seulement. |
| Cause probable | Taux calculé sur la seule population résidente : il monte vite dans une petite commune ou une commune très fréquentée. À Clisson, l'effet du festival Hellfest est une hypothèse non vérifiée. À Joué-sur-Erdre, la cause est inconnue ; presque tous les faits de 2025 sont des amendes forfaitaires (AFD). |
| Traitement retenu | Signalé et conservé : rien ne montre une erreur de saisie. Aucune valeur supprimée ni modifiée. |
| Limite de la méthode | Pour 4 indicateurs (trafic de stupéfiants, usage de stupéfiants AFD, vols avec armes, vols violents sans arme), Q1 = Q3 = 0 : tout taux non nul serait signalé. Leurs 338 signalements ne sont pas retenus. Les zéros AFD d'avant 2020 sont exclus (ANO-04). |
| Impact | Préférer la médiane à la moyenne des taux communaux. Pour les classements et les cartes, afficher aussi le nombre de faits et la population. |

## ANO-08 : population et logements non actualisés pour les dernières années

| Champ | Contenu |
|---|---|
| Colonnes | `insee_pop`, `insee_pop_millesime`, `insee_log`, `insee_log_millesime`, `taux_pour_mille` |
| Description | Les taux de 2024 et 2025 utilisent la population de 2023. Pour les cambriolages, les taux de 2023 à 2025 utilisent le nombre de logements de 2022. Exemple : `annee` = 2025 et `insee_pop_millesime` = 2023 |
| Ampleur | 6 417 lignes sur 31 050 (20,7 %) : 5 796 pour la population (207 communes × 14 indicateurs × 2 ans) et 621 pour les logements (207 communes × 3 ans) |
| Cause probable | Les chiffres plus récents de l'INSEE n'étaient pas encore disponibles lors de la production de la base |
| Traitement retenu | Conservé et signalé : nous gardons les taux publiés par le SSMSI, sans estimer la population manquante |
| Impact sur l'analyse | Si une commune a gagné des habitants depuis 2023, ses taux de 2024 et 2025 sont légèrement surestimés ; si elle en a perdu, ils sont sous-estimés. À rappeler pour toutes les questions qui utilisent des taux |

## Contrôles réalisés sans anomalie

| Contrôle | Résultat |
|---|---|
| Doublons (commune × année × indicateur) | Aucun |
| Types | Code commune en texte (`string`), zéro initial préservé ; tous les codes font 5 caractères et commencent par 44 |
| Valeurs manquantes | Uniquement celles expliquées par ANO-02 (`nombre`, `taux_pour_mille` vides si `ndiff` ; `complement_info_*` vides si `diff`) |
| Couverture | Grille complète : 207 communes × 10 années (2016-2025) × 15 indicateurs = 31 050 lignes |
| Indicateurs | 15 en base communale sur 18 dans la notice : homicides, tentatives d'homicide et « usage hors AFD » n'existent qu'en bases départementale et régionale |
| Valeurs aberrantes | Contrôlées par la méthode de l'écart interquartile, par indicateur : voir ANO-07 |

## ANO-05 : arrondissements sans type de densité

| Champ | Contenu |
|---|---|
| Colonne(s) | `DENS`, `LIBDENS_AAV` (après jointure avec la grille INSEE) |
| Description | Dans la base communale France entière, les arrondissements de Paris (75101 à 75120), Lyon (69381 à 69389) et Marseille (13201 à 13216) n'ont pas de correspondance dans la grille de densité INSEE : `DENS` et `LIBDENS_AAV` restent vides après la jointure. |
| Ampleur | 45 communes dans la base France (20 + 9 + 16), soit 6 660 lignes avec un taux ; 0 dans le 44 (207 communes sur 207 appariées). |
| Cause probable | La grille INSEE ne décrit que la commune entière (Paris, Lyon, Marseille), alors que le SSMSI diffuse aussi les arrondissements dans sa base communale. |
| Traitement retenu | Signalé et exclu. Le script `src/q3_densite_h1.py` retire les lignes sans densité (`LIBDENS_AAV` vide) avant les médianes. La jointure est faite par `joindre_densite()` (`src/densite.py`) avec `how="left"` et `validate="many_to_one"`, qui garde toutes les lignes de délinquance et empêche les doublons. |
| Impact | Q3 et H1 : ces 45 arrondissements ne sont pas comptés dans les médianes France. Aucun effet sur le 44. La jointure du 44 (#7) a 0 commune sans correspondance. |
## ANO-06 : format des CSV départemental et régional

| Champ | Contenu |
|---|---|
| Colonne(s) | `taux_pour_mille`, `Code_departement`, `Code_region`, et la première colonne de chaque fichier |
| Description | Les deux CSV ne se lisent pas correctement avec les réglages par défaut de pandas : séparateur `;`, virgule décimale (« 0,0078318 »), caractère invisible (BOM) en début de fichier et codes avec zéro initial (« 01 »). |
| Ampleur | Les deux fichiers entiers : 18 180 lignes (départements) et 3 240 lignes (régions), 100 % |
| Cause probable | Export au format français (séparateur `;` et virgule décimale), différent du Parquet communal |
| Traitement retenu | Corrigé à la lecture par `lire_csv_ssmsi()` dans `src/cleaning.py` : `sep=";"`, `decimal=","`, `encoding="utf-8-sig"`, codes lus en texte. Colonnes renommées en `code_departement` et `code_region`. Aucune valeur modifiée ni supprimée. |
| Impact | Q1 et Q2 : charger ces bases avec `charger_base_departementale()` et `charger_base_regionale()`, sinon les taux sont lus comme du texte et « 01 » peut devenir 1. |
