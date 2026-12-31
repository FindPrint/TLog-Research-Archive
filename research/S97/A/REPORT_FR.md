# S97-A — Sélection adaptative des familles et signatures orientées multi-échelles

## Résultat
**2 portes sur 8 franchies, aucune adoption.** Les deux portes favorables correspondent à battre les 29 champs seuls. La sélection conditionnelle ne choisit pas une famille différente du meilleur choix global : C4 (ici ralentissement/descripteurs de variance et corrélation dans H8, non l'ancienne classe nulle historique). Il n'y a donc absolument aucun gain propre à l'adaptation. Les comparateurs directs utilisant la série brute restent meilleurs.

## Contrat et dimensions du banc
104 mondes indépendants appariés (16 DEV, 24 CAL, 64 HELD, amendement R1 pré-réserve documenté), deux étiquettes par monde, deux flux de bruit différent. Aux temps 144, 192, 240, 288, trois tailles de fenêtre 48/96/144, axe temporel entier et résolution .01. 4 992 vues de batteries F3 à 29 champs (144 768 entrées, duplications appariées et cache préfixe compris), dont 3 072 vues / 89 088 champs HELD. Toutes les valeurs, statuts et catégories sont conservés, jamais moyennés entre estimateurs. Aucun aperçu du suffixe : observation [:end] seulement, préfixe nul/physique identique. L'événement synthétique affecte le flux 0 puis le flux 1 après 24/48 pas ; nuisance additive commune aux deux étiquettes. Formes non linéaires HELD différentes de DEV/CAL. La qualité instrumentale (bruit déclaré avant événement, deux strates) peut sélectionner une famille ; elle est une hypothèse de laboratoire, pas un contexte physique universel. Les dates sont observées après événement, donc aucun avantage précoce ou prédiction avant événement revendiqué.

L'amendement a porté la réserve initiale de 36 à 64 mondes avant ouverture ; 0 FP/36 ne pouvait mathématiquement pas satisfaire la borne CP95 de 5 %. Tous les 36 mondes initiaux sont toujours présents ; R0 archivée, DEV/CAL identiques, aucun seuil ni modèle ajusté. Les répétitions et fenêtres d'un même monde ne sont pas considérées comme des individus indépendants.

## Brier HELD (inférieur = meilleur)
| Modèle | RAW | 29 | SIGN | FIXED (C4) | ADAPT (C4) |
|---|---:|---:|---:|---:|---:|
| LR | .028027 | .284353 | .275501 | .082961 | .082961 |
| ET | .067472 | .207202 | .230271 | .078546 | .078546 |

Gain ADAPT vs 29 : LR +.201392, IC99 apparié [.144894,.261138] ; ET +.128656, IC99 [.104842,.152082]. Gain nul vs FIXED ; ADAPT vs RAW LR −.054933, IC99 [−.102414,−.014872] ; ET −.011073, IC99 [−.024898,.001958]. La sélection CAL choisit C4 dans chaque strate et au niveau global, pour LR et ET. Le Brier agrège les erreurs prédictives, jamais les dimensions.

Au seuil CAL maximum nul par monde : ADAPT LR 5/64 faux groupes (borne CP95 15,73 %), 58/64 vraies détections ; ET 12/64 (28,60 %), 63/64 détections. Ni l'un ni l'autre n'atteint les exigences C7 globales. RAW a également des fausses alertes. C7 conditionnel n'est pas garantie de transfert.

## Atlas descriptif signé
10 752 profils numériques par champ/fenêtre/groupe-étiquette ; 265 paires de flux présentent des dépassements qualifiés sur les deux flux, dont 226 pour les changements physiques. Ces 226 paires ne sont pas indépendantes : 104 détectent flux0 d'abord, 35 flux1 d'abord et 87 simultanément. Le flux 0 est causalement affecté en premier par construction, mais l'ordre d'alerte n'est pas une mesure fiable de la propagation. Zéro signes opposés parmi les 226 paires qualifiées, bien que la perturbation physique de certains groupes présente une polarité différente. L'écart signé d'un estimateur n'est pas le signe de la perturbation. Tous les 64 groupes nuls présentent une alerte au moins pour un champ/fenêtre/flux : la calibration marginale par maxima de champ ne suffit pas à la multiplicité jointe. Ne pas déclencher de cascade automatique sur cette base.

SpectralRegime conservé séparément comme indicatrice catégorielle : 768 profils (384 nuls et 384 physiques), changements de statut/catégorie par rapport au préfixe respectivement 177 et 171. Pas de signe numérique pour une catégorie.
Analyse exploratoire des strates HELD : RAW LR .0122/.0439 et C4 LR .1243/.0416 ; RAW ET .0693/.0656 et C4 ET .0917/.0654. Les modestes avantages C4 dans la strate 1 n'étaient pas des tests préfixés, et ne justifient ni modification des modèles ni adaptation opérationnelle.

## Reproduction
Conserver le monolithe V3.4.2 (SHA dans run.py) sous s95/root/deliver/. Depuis ce dossier s97/A : vérifier FREEZE.sha256 ; `S97_WORKERS=1 python run.py replay` puis `python audit.py`, et `python descriptive.py` pour les deux atlas descriptifs. Ne pas réexécuter preheld dans le dossier scellé. Le ZIP R0 préheld contient la version d'origine, le manifeste et les partitions avant amendement. Aucun autre flux, aucun modèle sérialisé, aucune donnée individuelle, aucun rapport de causalité, de criticité physique ou de validation de 4. Les tests de qualification C8 décrivent seulement les paramètres déclarés.
