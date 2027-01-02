# S123-D — Repère physique simultané : contrôle négatif par fiduciaires

**Statut : aucune des deux portes descriptives primaires ne passe.** Un autre objet physique n'est pas automatiquement une meilleure acquisition. Son gain dépend du mouvement commun à annuler par rapport à son bruit et sa disponibilité. 112 cellules refusées, 48 qualifiées, V3.6.1 inchangée.

## Source et qualification

Martens, Turkowyd et Endesfelder, 2022, [Frontiers in Bioinformatics, DOI 10.3389/fbinf.2021.817254](https://doi.org/10.3389/fbinf.2021.817254), module 4a : expérience réelle d'ARN polymérase d'E. coli avec marqueurs fiduciaires fluorescents. Les auteurs décrivent l'introduction de marqueurs stables permettant de suivre la dérive du champ. Le [dépôt public SMLMComputational](https://github.com/Endesfelder-Lab/SMLMComputational) est lié par l'article (GPL-3.0). Source épinglée commit 4aed21a08e9b43a5d049d5524b7692f7ad7bc96d, Data/Ecoli_RNAP_fiducials_RAPIDSTORM.txt, SHA-256 875b1f6c5a87750998b1b2f766ba43fcb222c8ed6d1771b7a2519280927559b3, 7 937 558 octets, 280 885 localisations, trames 0–12995. Métadonnées : X,Y en nm, trame entière, amplitude en A/D count ; cadence nominale 16,67 Hz d'après article, sans horloge individuelle indépendante. Seuls scripts propres et agrégats sont archivés ici, jamais la table originale.

Le repère est une autre particule physique présumée immobile, **pas une seconde caméra** ni une mesure externe de position vraie. Les identités candidates proviennent du suivi de la continuité et luminosité DEV, pas d'identifiants vérité fournis. Le déplacement nul attendu du marqueur ancré est un contrôle négatif conditionnel. Adhérence, absence de rotation/dérive différentielle et origine physique ou instrumentale du mouvement ne sont pas démontrées indépendamment. Les localisations intermittentes des protéines ne sont pas des trajectoires individuelles continues ; nous ne les transformons pas en telles trajectoires. Aucun résultat sur ces protéines, la dimension physique ou une loi universelle.

Prospect non consommé : [RV Meteor LIMRAD94, DOI 10.25326/164](https://doi.org/10.25326/164), [schéma](https://howto.eurec4a.eu/meteor_cloudradar.html). Données corrigées dérivées du même radar ; disponibilité et alignement de la navigation brute Seapath indépendante non établis. La [politique EUREC4A](https://eurec4a.eu/data-simulations/data) demande coordination des usages prévus et interdit redistribution. Aucun contact, aucune donnée numérique EUREC4A consommée, aucun score.

## Protocole gelé avant HELD

DEV : trames 0–2499, intensité initiale >100000 A/D, suivi >50000, plus proches voisins mutuels de la dernière position qualifiée à <300 nm, aucune interpolation. Ordre par X de départ ; couverture DEV ≥99%, saut adjacent médian ≤30 nm, séparation ≥1000 nm. Douze candidats satisfont tous les critères (100% DEV et saut médian 8,63–14,17 nm) ; quatre triplets disjoints [cible, repère, validateur] assignés avant réserve. Dix blocs chronologiques de 1000 trames entre 2500 et 12499, fin 12500–12995 non exploitée. Un seul film, pas des cohortes indépendantes. Couverture HELD de chacun des douze marqueurs ≥95% par bloc, puis ≥80% des couples communs par cellule. Toutes les lectures utilisent le même support qualifié.

Pour D_X(t,h)=X(t+h)−X(t) et D_R le déplacement du repère :
- brut D_X ; 2 localisations ;
- résiduel DEV D_X−h v_DEV, v_DEV fixé par régression sur préfixe ; 2 observations contemporaines, comparateur descriptif ;
- répétition cible [D_X(t,h)+D_X(t−1,h)]/2 ; 4 localisations distinctes (h≥2), pas de futur au-delà de t+h ;
- relatif simultané D_X−D_R ; 4 localisations ;
- nul décalé D_X−D_R(t−120,h) ; 4 localisations, déphasage fixé avant réserve ;
- troisième particule D_X−D_V ; diagnostic sans optimisation, 4 localisations.

Le coût est un nombre de localisations vectorielles 2D, non le prix réel de l'instrument ni une indépendance des mesures. Caméra partagée, plusieurs marqueurs acquis dans la même image. Les couples se chevauchent ; le score macro moyenne les RMSE par triplet dans chaque bloc, puis les blocs qualifiés, sans traiter les couples comme des unités indépendantes.

Portes descriptives préfixées pour h=60 et h=240 : quatre triplets qualifiés dans les dix blocs, RMSE macro relatif <70% de la répétition cible et meilleur dans au moins 7/10 blocs. Aucun changement à la suite des résultats.

## Résultats primaires

**3/10 blocs qualifiés, 48/160 cellules triplet × h × bloc, 112 refusées.** Couverture minimale des douze marqueurs par bloc : 1,1,1,.849,.02,0,0,0,0,0. Deux portes primaires échouées ; tableau descriptif des trois blocs effectivement qualifiés. Aucun score des sept blocs refusés.

| h trames (~s) | Brut RMSE nm | Résiduel DEV | Répétition cible | Relatif | Nul décalé | Troisième |
|---|---:|---:|---:|---:|---:|---:|
| 2 (.120) | 14.173 | 14.173 | 10.083 | 19.365 | 19.304 | 22.203 |
| 10 (.600) | 14.429 | 14.414 | 10.432 | 19.548 | 19.745 | 22.367 |
| 60 (3.599) | 16.677 | 16.190 | 13.365 | 19.827 | 21.996 | 22.845 |
| 240 (14.397) | 25.195 | 19.789 | 23.109 | 20.019 | 24.775 | 23.734 |

À 2/10/60 trames, le relatif est moins performant que la répétition à coût égal dans 3/3 blocs ; à 240 trames meilleur dans 2/3 blocs, gain macro 13,37%, insuffisant pour la porte de 30%. Le nul décalé est moins bon que la référence synchrone à h=60,240 dans 3/3 blocs qualifiés. La correction linéaire DEV à 240 trames donne même 19,789 nm (relatif 20,019), sans coût égal ni affirmation de supériorité. Le repère supplémentaire n'est donc pas utile par définition.

## Diagnostic exploratoire séparé : pourquoi l'effet varie avec l'échelle

Ce diagnostic est formulé **après** la sortie primaire. Il réutilise les cellules admises et les indicateurs de disponibilité, sans nouveau filtrage, sans réqualification et sans score de cellule refusée.

Par algèbre exacte, MSE_rel=MSE_X+MSE_R−2 E(D_X·D_R). Le dernier terme quantifie l'annulation dans cette observation sans supposer les erreurs indépendantes. Le moment quadratique de la référence mesure son coût en erreur de déplacement. Pour la répétition, MSE_rep=(MSE_X+MSE_Xprev+2 E(D_X·D_Xprev))/4. Recalcul avec implémentation cKDTree indépendante. Moyennes de MSE sur douze cellules qualifiées par h, **distinctes** du carré de la moyenne des RMSE ci-dessus :

| h | MSE cible (nm²) | MSE repère | 2 E produit scalaire (annulation) | MSE relatif | MSE répétition |
|---|---:|---:|---:|---:|---:|
| 2 | 209.62 | 175.51 | 0.46 | 384.66 | 106.49 |
| 10 | 218.55 | 184.36 | 10.93 | 391.98 | 115.76 |
| 60 | 289.34 | 245.23 | 130.59 | 403.98 | 186.04 |
| 240 | 649.99 | 622.53 | 862.29 | 410.23 | 548.39 |

Aux petites échelles, le coût en erreur du repère dépasse le mouvement commun qu'il annule. À la plus longue échelle, la situation s'inverse localement. La corrélation centrée directionnelle moyenne des déplacements cible–repère passe de .003 à .355 et la part du carré de la moyenne du déplacement brut dans le MSD brut moyen par cellule passe de .00013 à .479. Distinction signal commun et précision du repère ; aucune attribution caméra, support, milieu ou mouvement réel.

Diagnostic de couverture C9 : candidat de rang 2, médiane DEV ~173573 A/D ; médianes parmi observations admises dans les premiers blocs 125578,107526,79125,61333,51152. Première absence en trame 6012, bloc 3 ; bloc 4 (6500–7499) 980/1000 trames présentent une localisation proche de la dernière position mais sous le seuil de 50000, seulement 20 observations admises ; plus aucune observation admise à partir du bloc 5. Rangs 4,5,8,9 ont aussi des absences tardives. Compatible avec une perte de luminosité ou une autre cause de qualité de localisation ; pas une preuve de photoblanchiment. Une localisation voisine n'est pas nécessairement la même particule. Aucun seuil abaissé. C9 doit déclarer la disponibilité dynamique au lieu d'inventer une référence manquante.

## Conclusion / rejeu

C8 : absence d'attribution du mouvement absolu indépendante de la caméra. C9 : précision et disponibilité dépendent de l'échelle ; un repère ajoute une erreur susceptible de dépasser son gain d'annulation. C10 : comparer le repère simultané et la redondance à coût égal avec contrôle déphasé ; gain local non confirmatoire. Une seule acquisition qualifiée partiellement, aucun statut universel. V3.6.1 inchangée, pas de référence 4 démontrée.

Télécharger le fichier exact via le lien épinglé dans protocol.json en respectant provenance ; vérifier SHA puis exécuter depuis ce dossier :

    python study.py --source /chemin/Ecoli_RNAP_fiducials_RAPIDSTORM.txt --output resultat_rejeu.json
    cmp resultat_rejeu.json results.json
    python audit.py --source /chemin/Ecoli_RNAP_fiducials_RAPIDSTORM.txt --result results.json --out audit_rejeu.json
    cmp audit_rejeu.json audit.json

Les données originales ne sont pas présentes. Dérivés agrégés : aucune coordonnée ni localisation par trame. Contrôle par rejeux exacts, scripts primaire et audit distincts.
