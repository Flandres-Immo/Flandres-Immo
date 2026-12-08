# Documentation

Comment sont nettoyées les données

## Etapes de nettoyage

- Suppression des en-têtes répétés, puis des doublons exacts sur toutes les
  colonnes du fichier source.
- Conservation des colonnes utiles et retrait des types de locaux configurés.
- Remplacement des valeurs manquantes dans les colonnes texte/code par
  `Non renseigné`; les valeurs numériques manquantes restent vides.
- Conversion des dates et des colonnes numériques avec signalement des valeurs
  invalides.
- Suppression des doublons finaux selon les colonnes conservées. Deux lignes
  qui ne différaient que par une colonne supprimée peuvent ainsi être fusionnées.
