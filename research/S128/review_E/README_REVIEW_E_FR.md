# Contre-audit agrégé S128-E — étude lacustre
Périmètre : protocole, scripts, provenance et agrégats uniquement. Aucun objet RData source, aucun point individuel de mesure, aucun profil ni résultat détaillé par visite n'a été lu. Aucun recalcul de métrique depuis les points ni ajustement indépendant. **325 contrôles agrégés réussis** après contrôle des deux archives finales. Le rapport technique interne compte 176 852 assertions ; cette somme est confirmée, ce ne sont pas autant de nouveaux contrôles de notre part.

## Archives
Liste blanche exacte avant lecture : 12 membres publics, 15 privés ; CRC et 25 empreintes de manifestes conformes. Les 12 éléments publics sont identiques dans la sauvegarde privée, résultats et audit agrégés du rejeu identiques. Aucune trace ni résultat détaillé par visite dans les deux ZIP. SHA public ee72045135c59a87bfea189aacb2472f2f29b5a6dac23d88af6f7ef453abf2bc ; privé 7b261bb4a0e38c867d98f89959d6f11ab4fb140238c8d15758e641c4f0157964.

## Cohérence et provenance
Les deux empreintes de gel et la référence V3.6.4 sont conformes. Les tailles et SHA-256 enregistrés pour six sources correspondent au manifeste épinglé (métadonnées de preuve uniquement). Somme des inventaires : 1957 observations temporelles, 18 lac-années; 176291 points spatiaux répartis sur quatre lac-années et 109 visites. Les sommes et bornes par lac-année sont cohérentes. La source indique MIT via son manifeste de provenance et une attribution aux auteurs; aucune republication des données brutes n'est nécessaire. Ce contre-audit ne re-télécharge ni ne relit ces mesures.

Le protocole impose 32 jours calendaires complets, strictement antérieurs au jour de la visite, plus 16 jours pour la lecture mixte. Le code vérifie séquence journalière, données finies et nombre de jours avant de calculer ; le spatial utilise les points valides de la même visite, rangs régulièrement espacés dans l'ordre d'horodatage, vérifie l'absence de doublons temporels et positions sélectionnées distinctes. Ceci ne rend pas l'échantillonnage spatial uniforme ni le parcours une série temporelle du système. Le coût préfixé de 32 scalaires dans chacune des vues ou mixte 16+16 n'établit pas équivalence de coût matériel/temps d'acquisition. Les instruments/unité distincts ne sont pas fusionnés numériquement ; le mix fusionne les rangs de SD.

## Seuils, support et événement
2+2 visites communes dans les deux lac-années 2018, quatre CAL seulement; 37+36 visites communes 2019. Les dates de CAL ne sont pas déduites des lignes individuelles dans notre contre-audit. Le code ajuste le maximum de chaque méthode sur ces quatre visites, puis alerte strictement au-dessus du seuil. Aucune information de l'événement ni de 2019 n'est utilisée pour calculer le seuil. Les seuils SD et pente absolue sont non négatifs, lag1 dans [−1;1], mix .875 est cohérent avec le rang milieu de quatre CAL. Zéro alerte CAL par construction, jamais une garantie statistique. Les 8 méthodes ont les mêmes 4 visites de calibration et (par cas) les mêmes nombres de visites test. Les comptes d'alertes, premières dates, fenêtres d'évaluation et avances sont cohérents avec les métadonnées agrégées ; nous ne prétendons pas reconstruire numériquement les seuils depuis des données point par point.

**Aucun négatif extérieur en 2019.** R : fertilisation DOY161, événement déclaré DOY201, premier dépassement chlorophylle manuelle du seuil contextuel 14 concordant avec 201. L : non fertilisé mais bloom déclaré DOY180, absence de premier franchissement chlorophylle indépendante au seuil contextuel 11.2. Cela interdit à la fois de confirmer la date par ce canal et de requalifier L comme négatif simplement parce qu'il n'est pas fertilisé. Les deux cas ne doivent pas être mis en commun pour estimer l'exactitude ni la spécificité. 2018 sans événement déclaré ni dépassement qualifié demeure calibration uniquement, deux lac-années proches. Pas de groupe négatif HELD, taux externe de fausse alerte absent explicitement. La mesure chlorophylle manuelle est utilisée pour qualifier la cible, pas comme variable prédictive.

| Lecture | R : alertes /16, avance | L : alertes/8, avance face date déclarée |
|---|---:|---:|
| SD temporel32 |13, 38j|6, 17j|
| SD spatial32 |14, 38j|1, 12j|
| mixte SD16+16 |13, 38j|2, 17j|

La fusion ne devance pas le meilleur délai. Les moyennes simples égalent aussi le premier délai dans R ; plus d'alertes n'est pas automatiquement meilleure détection en l'absence de négatif indépendant. Un seul cas qualifié et des visites dépendantes imposent un NO-GO de validation générale. Le support spatial/temporal et l'absence de preuve négative sont rapportés sans inventer un FPR.

## Estimations F3
30 demandes ×29 = 870 slots : 28 demandes à 32 jours, refusés intégralement, 2 demandes à 64 jours seulement dans R 2019. 812 REFUSED_PREFLIGHT, 50 AVAILABLE_POINT, 2 AVAILABLE_CATEGORY, 6 NON_ESTIMABLE. Les fréquences agrégées par champ/échelle se somment exactement ; il n'existe pas de score calibré comparatif des 29 à 64 jours en CAL (0 support). Il ne faut donc pas appeler ces refus un échec scientifique des estimateurs, mais un constat d'inadéquation du support commun pour les méthodes demandées. Aucune analyse artificiellement temporelle du parcours spatial. 
   
## Décision
Les chiffres agrégés et la logique de calcul supportent une étude de cas descriptive réelle, pas une détection prospective externe ni une preuve de causalité, référence 4 ou criticité physique. La qualification d'une observation et celle du mécanisme restent distinctes. Aucun code E modifié.
