# Post-mortem : Délinquance enregistrée en Loire-Atlantique

## 1. Rappel de l'objectif

Répondre à la question « Sur quels délits et dans quelles communes concentrer la prévention ? » à partir des données SSMSI 2016-2025, avec un notebook d'analyse, un tableau de bord Streamlit et une restitution orale.

## 2. Chronologie

| Date | Événement |
|---|---|
| 20/11/2026 | Création du dépôt GitHub |
| 24/11/2026 | Compléments au cadrage envoyés au prof (question principale, précision Q4, hypothèses) |
| 25/11/2026 | Branche `develop` par défaut, `develop` et `main` protégées |
| 08/12/2026 | Maquette du dashboard présentée ; le prof demande une carte pour la Q4 |
| 28/12/2026 | Q1 terminée (notebook, fonctions dans `src/indicators.py`, dashboard) |

## 3. Points de friction

**Numéros d'anomalies en double**
- Symptôme : ANO-05 a été utilisé par deux personnes pour deux anomalies différentes.
- Cause : aucune règle pour attribuer les numéros, chacun prenait le suivant de son côté.
- Ajustement : renumérotation (ANO-06 à 08).

**Plusieurs personnes dans le même notebook**
- Symptôme : deux PR modifiaient `01_exploration.ipynb`.
- Cause : un seul notebook prévu pour toute l'équipe.
- Ajustement : un notebook par question.

**Retard en décembre**
- Symptôme : après plusieurs jours sans avancer, difficile de savoir où en était chaque tâche.
- Cause : pas de point d'avancement régulier entre les semaines école.
- Ajustement : message de point d'avancement à toute l'équipe le 28/12.

**Tâches bloquées par d'autres**
- Symptôme : le dashboard attendait la fonction de chargement de la base départementale.
- Cause : les fonctions de chargement n'ont pas été faites en premier, alors que tout le monde en dépend.
- Ajustement : chargement provisoire dans le dashboard, à remplacer par la fonction commune.

**Pièges dans les données découverts tard**
- Symptôme : erreurs de lecture du CSV départemental (caractère invisible, virgules dans les taux, codes sans zéro) et deux lignes « Usage de stupéfiants » (avec et sans AFD).
- Cause : la base départementale n'a pas été explorée au début, seule la base communale l'a été.
- Ajustement : corrections documentées dans `anomalies.md` et `decisions.md`.

## 4. Ce qui a fonctionné

- Organisation Git : `develop` par défaut, branches protégées, une branche par tâche, PR relues avant fusion. `main` n'a jamais été cassée.
- `anomalies.md` et `decisions.md` remplis au fur et à mesure.
- Les relectures de PR ont fait corriger de vrais problèmes (fichier de densité non téléchargé, code non réutilisable, `openpyxl` manquant).
- Vérification des résultats à chaque étape : nombre de lignes attendu, comparaison entre le notebook et les fonctions de `src/`.

## 5. Anomalies de données et de code corrigées

Voir `docs/anomalies.md` (ANO-01 à ANO-08) et les pull requests #28, #29 et #30.

## 6. Enseignements pour le Projet 2

1. Nous explorerons toutes les bases de données avant de nous répartir les questions.
2. Nous fixerons les règles d'équipe dès le premier jour : un notebook par personne, une liste partagée des numéros d'anomalies.
3. Nous ferons un point d'avancement court deux fois par semaine.
4. Nous livrerons en premier les fonctions de chargement des données.