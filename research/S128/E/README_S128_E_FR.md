# S128-E — Étude réelle espace–temps des proliférations algales
**Verdict : NO-GO pour une validation externe indépendante et pour l'adoption des 29 estimateurs ; étude de cas réelle, à coût scalaire comparable.** La fusion des deux vues ne devance pas la meilleure lecture temporelle ou spatiale simple. Le manque de support commun de calibration, la nature de la cible et le très petit nombre de lac-années empêchent un verdict général.

## Provenance et qualification
Buelo, C. D., Pace, M. L., Carpenter, S. R., Stanley, E. H., Ortiz, D. A., Ha, D. T. (2022), *Evaluating the performance of temporal and spatial early warning statistics of algal blooms*, Ecological Applications 32:e2616, [DOI 10.1002/eap.2616](https://doi.org/10.1002/eap.2616). Archive des auteurs [tvsews v1.0.0](https://github.com/cbuelo/tvsews/releases/tag/v1.0.0), commit 8d7a0fbbee3d8033b42d1e50b629c72af9571c6c. Licence MIT déclarée dans DESCRIPTION et LICENSE.md, copyright 2021 tvsews authors. Les données sont aussi archivées par les auteurs séparément : [temporel EDI](https://doi.org/10.6073/pasta/71a1cec0826f8170577a6090963b80da) et [spatial EDI](https://doi.org/10.6073/pasta/169773df848d273445017e189f1d4214). Nous utilisons uniquement les objets prétraités du dépôt auteur. Aucun objet source, aucune trace, ni résultat individuel par visite dans les deux ZIP ; seulement agrégats, provenance, code original de rejeu. Les six objets téléchargés correspondent aux SHA Git et tailles du tree figé. Le protocole et le monolithe V3.6.4 (d78ab009…a83d) sont gelés avant leur récupération.

1 957 observations quotidiennes, 18 lac-années temporelles, 176 291 points spatiaux, 109 visites dans quatre lac-années. Le jeu temporel inclut 2011, 2013–16, 2018–19 ; le spatial uniquement 2018–19. Les années anciennes ne constituent donc pas une validation conjointe espace–temps. Les deux lacs adjacents, Peter (R) et Paul (L), partagent un environnement ; leurs années et visites dépendantes ne sont pas des cohortes indépendantes. Le système de collecte est un capteur mobile FLAMe (BGA phycocyanine, µg/L) et une sonde fixe (BGA, cellules/mL) : unités et instruments distincts, transport et calibration non validés indépendamment. Les données FLAMe sont déjà corrigées par les auteurs pour la dynamique du capteur (« tau »), et les coordonnées sont temporellement indexées par collecte, pas un espace homogène mesuré instantanément. Le contrôle numérique confirme la date UTC/DOY sur les 176 291 points. Ne pas assimiler l'ordre du bateau à une trajectoire dynamique du système, ni la fluorescence corrigée (qui peut être négative) à une concentration absolue indépendante.

## Cible indépendante et limites
Les métadonnées des auteurs donnent la fertilisation Peter 2019 DOY 161–237 et le début du bloom DOY 201. Sur le canal indépendant de chlorophylle manuelle (extraction + fluorométrie de laboratoire), le premier jour observé au-dessus de 14 µg/L est précisément DOY 201. Ce seuil spécifique de Peter est documenté par Wilkinson et al. (2018), [DOI 10.1002/ecm.1286](https://doi.org/10.1002/ecm.1286). Le même travail propose pour Paul 11,2 µg/L. **Ne pas utiliser le canal Manual_Chl dans les prédicteurs.** La mesure est distincte du BGA prédicteur mais relève du même système et de la même étude, non d'une campagne externe.

Paul 2019 est non fertilisé mais les auteurs déclarent un bloom DOY 180 ; la chlorophylle manuelle ne franchit pas 11,2 µg/L (maximum 8,59). Ce jour n'est pas confirmé par le canal indépendant et ne doit pas être transformé en vérité temporelle indépendante. Sa présence suffit à empêcher de considérer l'année 2019 Paul comme témoin négatif selon le protocole. Les deux 2018 ne comportent pas de bloom déclaré et les chlorophylles maximales observées sont 5,59 et 4,57 µg/L, sous leurs seuils ; ce sont les seules calibrations négatives spatiales–temporelles. Pas de taux de fausses alertes externe mesurable. La cible observée ne mesure pas directement un taux de relaxation, ne confirme aucun mécanisme causal critique et n'établit pas une dimension effective de 4.

## Support commun, coûts et comparaisons
Fenêtres quotidiennes strictement antérieures au jour de la visite, 32 jours complets ; contrôle d'absence de trous, d'imputation ou de lecture future. Points spatiaux valides sélectionnés déterministiquement aux rangs uniformes du parcours, 32 points distincts de localisation et d'horodatage ; ce n'est pas un échantillonnage spatial uniforme. Le mix reçoit 16 jours et 16 points = même coût nominal de 32 lectures scalaires BGA, mais le coût matériel, la durée, l'effort de déplacement et le volume d'archives préexistantes sont différents et non évalués. La sonde et le bateau ne partagent pas la même unité ; fusion sur rangs calibrés et non moyenne physique. Moran I sur quatre voisins les plus proches selon coordonnées locales (projection équirectangulaire), non calcul d'une dimension fractale.

| Lac–année | Visites | temporel32 | spatial32 | commun |
|---|---:|---:|---:|---:|
| Paul 2018 |12|9|4|2|
| Peter 2018 |12|9|4|2|
| Paul 2019 |43|37|42|37|
| Peter 2019 |42|37|40|36|

14/24 visites de calibration échouent faute de 32 points simultanément finis de fluorescence/coordonnées/horodatage ; deux autres échouent par positions dupliquées sur le sous-échantillon. Aucune visite refusée pour doublon de timestamp. Après intersection avec les jours disponibles, il ne reste que quatre visites sur deux lac-années (mêmes dates). Les fenêtres emboîtées et les points spatiaux ne sont pas des réplicats indépendants. Ce résultat limite fortement la calibration ; aucun IC artificiellement précis ni p-valeur.

Seuil maximum par méthode sur les quatre visites CAL (strict >). Le mix prend le maximum des deux rangs empiriques de SD16 et calibre son propre seuil. Zéro alerte CAL par construction ; ce n'est ni une garantie de FPR futur ni une équivalence à la méthode de quickest detection publiée. Aucun ajustement sur 2019. Comparaison sur 16 visites de Peter entre fertilisation et franchissement déclaré ; Paul est montré seulement comme cas secondaire de bloom déclaré non confirmé.

| Indicateur | Peter : alertes/16 et avance (jours) | Paul : alertes/8, avance face à date déclarée (jours) |
|---|---|---|
| SD temporel32 |13 ; 38|6 ; 17|
| SD spatial32 |14 ; 38|1 ; 12|
| Mix SD16+16 |13 ; 38|2 ; 17|
| Lag1 temporel32 |8 ; 38|7 ; 17|
| Pente absolue temporelle32 |14 ; 38|6 ; 17|
| Moyenne temporelle32 |16 ; 38|1 ; 17|
| Moyenne spatiale32 |16 ; 38|8 ; 17|
| Moran I spatial32 |4 ; 33|3 ; 12|

Le premier jour éligible pour le cas Peter, DOY 163, déclenche presque tous les marqueurs. Aucun délai supplémentaire gagné par fusion, ni supériorité sur la moyenne : contraste entre années, non preuve de ralentissement critique. Le nombre élevé d'alertes n'est pas une métrique de bonne prédiction isolée ; les coûts égaux en lectures ne suffisent pas à établir une politique d'acquisition optimale. Paul ne fournit pas de FPR. Un modèle mixte entraîné de classification prospective n'est pas justifié sur ces quatre visites CAL et un seul événement qualifié. Aucune porte d'adoption générale franchie.

## Batteries réelles V3.6.4
30 appels de qualification F3, 870 slots agrégés par taille, lac-année, champ et statut. Les 28 fenêtres de 32 jours sont systématiquement refusées à la préqualification (812 slots), conformément au minimum F3 de 40. Deux fenêtres strictes de 64 jours (Peter DOY 196 et 200, avant bloom) donnent 50 numériques disponibles, 2 catégories et 6 non estimables. Zéro fenêtre 64 éligible en CAL sur les visites communes ; aucun score comparatif avec +29, aucune sélection de famille post hoc. Le trajet géographique irrégulier ne se transforme pas en une série temporelle ou même une série équi-espacée par simple indexation ; aucune batterie spatiale artificielle. Le blocage est une information C8/C9/C10 réelle sur la qualité, l'identifiabilité et le calendrier de l'acquisition.

## Rejeu et intégrité
Environnement Python, rdata 1.1.0, pandas/NumPy, monolithe indiqué par CORE.sha256. Acquisition de source au tree épinglé, données conservées hors des ZIP :
`python fetch_source.py DATA`
`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py --data DATA --core /chemin/TLog_V3_6_4_Universel_Candidate.py --output results.json --detail LOCAL_NOT_FOR_REDISTRIBUTION.json`
`python audit.py --data DATA --result results.json --detail LOCAL_NOT_FOR_REDISTRIBUTION.json --output audit.json`

Les sorties scientifiques et les sorties locales détaillées sont rejouées sans variation d'octet ; voir audit et empreintes du rejeu. Les manifestes ZIP ne contiennent aucune ligne de donnée source ou de résultat par visite. Aucune modification V3.6.4 et aucune généralisation de référence 4.
