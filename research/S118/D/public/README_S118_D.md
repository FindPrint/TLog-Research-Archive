# S118-D — Quatre questions historiques, relations axe/cible/contrôle/flux

Banc expérimental **synthétique** exécuté sur la candidate V3.6.0 R2 vérifiée, pas une qualification d'une loi physique. Cette campagne distingue les quatre familles de questions : extrêmes (Q1), transition dynamique (Q2), interactions entre flux et contexte (Q3), changement interne des estimateurs (Q4). Aucune des questions n'est traitée comme équivalente à une autre. Le protocole est gelé avant les calculs ; les 29 champs sont conservés séparément, sans moyenne de dimension ou ordre linéaire C1–C8.

## Contrat d'observation et de séparation

Les 48 groupes indépendants portent chacun sept mondes appariés, ce qui donne 336 mondes. Le partage par groupe (24 DEV, 24 HELD) empêche que deux alias d'une même réalisation soient séparés entre apprentissage et test. Deux flux X et Y, contrôle Z explicitement déclaré, axe temporel de 96 observations et cible latente indépendante de l'entrée du modèle. Deux fenêtres causales disjointes de 48 observations pour chaque flux. Le contexte peut inverser le sens d'une interaction ; la mesure peut imiter un effet physique. Dans chaque groupe, trois couples d'alias ont exactement les mêmes observations de X, Y et Z, mais un mécanisme latent différent : vraie transition AR/instrument, impulsion physique/instrument, interaction physique/instrument. Le témoin NULL n'introduit pas ces effets. Les labels physiques sont réservés pour l'évaluation.

Une seconde observation transversale est générée avec des bruits indépendants sur 48 unités observées simultanément à chaque état. On calcule seulement les statistiques géométriques simples et pentes conditionnelles à partir de ces paires non chronologiques. Le changement observable de dispersion PH est déclaré dans ce support ; on ne prétend pas y avoir inféré un AR temporel. Pas de concaténation d'unités sur un faux axe temporel, ni certification des estimateurs d'ordre temporel sur ce nuage.

Q1 et Q2 disposent de vérités connues séparées : une impulsion isolée ne crée pas en soi une transition persistante. Q3 porte sur l'interaction réellement produite dans le mécanisme ou dans l'instrument. Les six cibles physiques et observables sont évaluées distinctement. Le BASE utilise les statistiques brutes et les pentes conditionnelles de X vers Y **et** Y vers X. Les champs F3 pré/post, leurs changements orientés et les masques de disponibilité sont ajoutés de façon distincte pour les deux flux ; les quatre familles C2/C3/C5/C6 sont testées individuellement et en ensemble complet, ainsi que toutes les combinaisons non vides et les 29 ajouts par champ, sur les mêmes groupes. Le modèle retenu est choisi exclusivement à partir de 8 groupes de calibration DEV, puis réappris sur les 24 groupes DEV ; aucune sélection sur HELD.

C1 confinement/extrêmes, C4 sensibilité temporelle/retour sont des témoins descriptifs, C7 conserve les modèles nuls et les alias, C8 qualifie support et distinction mesure/système. La référence 4 n'est pas testée, aucune dimension physique n'est inférée.

## Bilan numérique des quatre questions

- 1 344 requêtes de batteries, 336 batteries uniques par déduplication exacte des entrées, 38 976 champs demandés. La déduplication évite de considérer les alias comme des preuves indépendantes.
- 144 comparaisons appariées d’alias observent exactement les mêmes statistiques brutes, les mêmes 29 champs et le même support transversal. 48 contrôles de permutation transversale passent (écart max 4,44×10⁻¹⁶), 48 témoins de réponse et de capteur appariés passent.

### Q1/Q2/Q3 — prédiction observée vs identification physique

Brier réservé, plus petit est meilleur. Les modèles sont entraînés et sélectionnés sur DEV uniquement. Le tableau indique BASE temporel, BASE transversal, BASE+29 intégral et la variante sélectionnée à l’avance sur CAL, évaluée ensuite sur HELD. Les 46 variantes évaluées en CAL sont toutes conservées dans le JSON, y compris ajouts individuels et 15 sous-ensembles.

| Cible | Modèle | BASE | Transversal | +29 | Sélection DEV : Brier HELD |
|---|---|---:|---:|---:|---|
| Q1 | ET | 0.07242 | 0.07494 | 0.07260 | C3 : 0.07227 |
| Q1 | LR | 0.08467 | 0.09170 | 0.08089 | C2+C3+C6 : 0.08355 |
| Q1_observed | ET | 0.00384 | 0.01398 | 0.00471 | C3 : 0.00321 |
| Q1_observed | LR | 0.04243 | 0.06577 | 0.01597 | C2+C3+C5+C6 : 0.01597 |
| Q2 | ET | 0.07416 | 0.07263 | 0.07495 | C2+C3+C5 : 0.07472 |
| Q2 | LR | 0.09045 | 0.08146 | 0.08737 | C2 : 0.08305 |
| Q2_observed | ET | 0.01094 | 0.00428 | 0.01373 | C2+C3+C5 : 0.01194 |
| Q2_observed | LR | 0.06530 | 0.02593 | 0.02506 | C2+C3+C6 : 0.02948 |
| Q3 | ET | 0.07264 | 0.07246 | 0.07286 | BASE : 0.07264 |
| Q3 | LR | 0.08108 | 0.07905 | 0.08012 | TRANS_BASE : 0.07905 |
| Q3_observed | ET | 0.00458 | 0.00419 | 0.00620 | C5 : 0.00672 |
| Q3_observed | LR | 0.02262 | 0.02410 | 0.01981 | IND_BoxCounting : 0.02102 |


Sur chaque paire d'alias binaire (positif physique/négatif instrumental), toute règle déterministe appliquée aux mêmes observations a les mêmes probabilités dans les deux mondes (écart maximal nul observé); un classement exclusif ne peut dépasser 50 % sur cette paire. Le plan comportant sept mondes par groupe et une paire ambiguë pour chaque question physique, la borne inférieure du Brier, même avec une décision optimale dans tous les autres cas, est 1/14 ≈0,07143. Les Brier ET proches de cette borne ne sont pas des échecs d'optimisation : les mesures observationnelles ne contiennent pas l'information nécessaire pour résoudre le mécanisme. Les cibles observables, elles, peuvent être reconnues très nettement (Q1 BASE ET 0,0038 ; Q2 0,0109 ; Q3 0,0046), sans identifier leur origine physique.

La cible-copie interdite donne arithmétiquement Brier 0 (une règle circulaire reproduit sa propre étiquette) ; elle n'entre jamais dans les modèles valides. Le transversal est comparé à budget déclaré ; son excellent score sur Q2 observable ne reconstruit pas le temps, il lit la dispersion transversale qui a été introduite et partagée par le couple d'alias. Il faut déclarer séparément l'observable physique ciblée et le rôle de la mesure.

### Q3 — sens opposés et intervention

Sur les 24 groupes HELD de mécanisme CTX, pente médiane selon le contrôle Z=-1 : −0,8827 et Z=+1 : +0,9175. Pente poolée médiane : +0,1216, qui masque le changement de signe. Le terme d'interaction XZ donne +0,8667, alors que permuter Z donne −0,0996. Ce constat est possible parce que le contexte est déclaré et que la vérité synthétique produit des réponses opposées. Il ne suffit pas d'ordonner deux estimateurs pour prouver une relation.

Le contrôle négatif NULL, en conditionnant sur le collisionneur X+Ystable+bruit, crée une pente médiane −0,4567 contre +0,0067 sans conditionnement, sans mécanisme direct. Sous do(X=±1), les effets observés CTX et I_CTX restent exactement les mêmes (−0,9 et +0,9 selon Z), alors que le monde purement instrumental a un effet physique latent nul. Une intervention indépendante sur le gain du capteur, à bruit commun, enlève la contribution instrumentale mais pas le couplage physique. Le code vérifie ces constructions; elles constituent des témoins contrefactuels synthétiques conditionnels, pas une inférence causale appliquée à des systèmes réels.

### Q4 — vrai changement par champ, contre témoin de réplication du flux

Le proxy historique reproduit une propriété structurelle des exemples archivés ModeFast_Copie 2 de ising 2D-1.py.txt (310–353) et ModeFast_Tlog_Finance.py.txt (332–371) : un effet absolu de Cohen d du flux brut avant/après est reporté aux colonnes d'estimateurs. Ce n'est pas un rejeu des cahiers, ni une preuve que toute version historique procédait toujours ainsi. Un tel score répété ne prouve pas une réponse propre à chaque estimateur. Notre Q4 calcule le delta signé de l'estimateur individuel et seuil .95 DEV NULL par champ et flux ; catégorie et indisponibilité restent distinctes. Il ne s'agit pas d'hystérésis (un vrai test nécessiterait un cycle avec retour du contrôle et une boucle non triviale).

| Monde | ↑ | ↓ | Dans le seuil | Indisponible | Oppositions/48 flux | Désaccord proxy / numériques comparables |
|---|---:|---:|---:|---:|---:|---:|
| CTX | 47 | 54 | 1003 | 240 | 18 | 122/1104 |
| EXT | 68 | 89 | 947 | 240 | 30 | 236/1104 |
| I_CTX | 47 | 54 | 1003 | 240 | 18 | 122/1104 |
| I_EXT | 68 | 89 | 947 | 240 | 30 | 236/1104 |
| I_PH | 78 | 156 | 849 | 261 | 30 | 318/1083 |
| NULL | 45 | 58 | 1001 | 240 | 18 | 184/1104 |
| PH | 78 | 156 | 849 | 261 | 30 | 318/1083 |


Les changements catégoriels (bilans JSON) ne sont ni positifs ni négatifs. PH : 156 baisses et 78 hausses, 30 flux sur 48 avec des réponses opposées. La recopie d'un même effet brut ne peut pas produire cette structure : 318/1 083 classifications numériques diffèrent. Toutefois I_PH reproduit exactement toutes ces mêmes réponses : le désaccord interne ne prouve pas que le système physique a changé. EXT et I_EXT sont eux aussi indiscernables. Même NULL observe 58 baisses, 45 hausses et des oppositions sur 18/48 flux. Le seuil descriptif par champ ne contrôle pas une qualification familiale ou la multiplicité des 29 tests. Ne pas utiliser ces seuils comme alertes physiques. Il est nécessaire de renforcer la qualification C7/C8 et d'acquérir une observation complémentaire indépendamment mesurée.

## Reproduction

Le script prend la candidate V3.6.0 finale R2 et le helper S116-D public, empreintes exactes dans le JSON :

```sh
python run.py --core TLog_V3_6_0_Universel_Candidate.py --s116-code /chemin/S116/D/run.py --output replay.json
cmp result.json replay.json
```

Le fichier privé dérivé contient les données intermédiaires synthétiques et n'est pas nécessaire pour utiliser les agrégats. Aucun changement du monolithe, aucun seuil universel introduit.

Deux exécutions intégrales indépendantes, mêmes graines et environnement, produisent le JSON public et les dérivés privés à l'octet près. Le témoin de déduplication est recalculé dans chaque exécution.
