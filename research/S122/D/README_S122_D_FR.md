# S122-D — Source indépendante : retour projeté et modèles gaussiens sur membranes

## Source, indépendance et limites

[P. E. Jahl et R. Parthasarathy, Biophysical Journal 120, 5513–5520 (2021), DOI 10.1016/j.bpj.2021.11.020](https://doi.org/10.1016/j.bpj.2021.11.020), Materials Science Institute et Department of Physics, University of Oregon. [Article et méthodes](https://pmc.ncbi.nlm.nih.gov/articles/PMC8715235/), [page éditeur](https://www.sciencedirect.com/science/article/pii/S0006349521009899), [code auteur](https://github.com/rplab/HPW_MembraneDiffusion). Source physiquement différente de S121-D (gouttelettes tridimensionnelles du laboratoire Weeks, Emory) et provenant d'un autre laboratoire et d'autres auteurs. Le problème de mesure est lui aussi différent : motion de traceurs ellipsoïdaux en polystyrène fixés sur des vésicules lipidiques synthétiques géantes, observée en fluorescence. Il ne s'agit donc pas d'une réplication du même milieu, rayon, cadence ou mécanisme.

[Supplément officiel direct](https://ars.els-cdn.com/content/image/1-s2.0-S0006349521009899-mmc1.zip) téléchargé HTTP200, 137 752 octets, SHA-256 35a336202c918c298bd0c849e88ebea28da24e30fa3dea7a26061a3ae95e2ded. Les cinq CSV contiennent 50 blocs (9, 10, 13, 7 vésicules nominalement homogènes à chaînes 14, 16, 18 et 20 carbones et 11 vésicules à séparation de phases). 15 803 frames, 80–501 par bloc. L'article indique au plus une microparticule sur chaque vésicule imagée ; les ID de phase correspondent aux vésicules du tableau de résultats (Fig. 2d), les groupes homogènes ont des ID uniques dans leur série. Cela justifie le niveau d'unité GUV observée ; l'indépendance entre lots/préparations n'est pas documentée, donc les incertitudes statistiques sont conditionnelles et non une validation inter-laboratoires au sens strict. Aucun matériau humain ou donnée clinique n'est utilisé.

Licence : archive ouverte sous licence utilisateur Elsevier et copyright Biophysical Society ; l'autorisation de redistribution brute n'est pas présumée. Le dépôt contient seulement les liens, empreintes, recette et agrégats. La copie source n'est incluse ni dans l'archive publique ni dans la sauvegarde transportable.

Les CSV déclarent les positions x et y en pixels et le facteur **0,11 µm/px**, répété dans chaque bloc. Ce facteur est effectivement vérifié numériquement. L'article indique une cadence 20–33 images par seconde, à laquelle le protocole est confronté. La précision de localisation est estimée à 35 nm en position (sur images simulées et non comme une borne garantie) et 0,0044 rad en orientation. La colonne angulaire est **ignorée** : en phase séparée la description CSV l'étiquette à tort « pixels » alors que les fichiers homogènes indiquent radians. Les coefficients de diffusion, viscosités et longueurs effectives déjà inférés dans les CSV sont également ignorés : les utiliser comme cible physique indépendante à partir des mêmes coordonnées serait circulaire.

La surface membranaire réelle est courbe, les coordonnées sont des centres optiques projetés en 2D. Les rayons des GUV et les positions 3D par GUV ne sont pas donnés pour ce test. On ne certifie ni la métrique de déplacement géodésique sur la membrane, ni l'absence de mouvement de la vésicule, ni l'absence de dérive de caméra. Le contrôle porte uniquement sur les coordonnées projetées instrumentales déclarées.

## Protocole et qualification

Avant toute exploitation de valeurs numériques, le ZIP a été inspecté par sa structure (50 blocs, tailles, entêtes, nombre de lignes, description des unités). Le split gelé est ordinal **impair DEV, pair HELD** à l'intérieur de chacun des cinq fichiers : 27 DEV et 23 HELD a priori, sans fenêtre aléatoire et sans fuite d'une GUV entre partitions. Après gel, on parse les tableaux. Garde : colonnes x/y de même longueur, finies, au moins 80 frames, facteur 0,11, identifiants uniques, aucune copie exacte des coordonnées entre blocs, FPS déclarée entre 20 et 33,4 pour tenir compte d'un arrondi du haut de la plage publiée.

**18 refus**, sans calcul de retour ni de transport sur ces blocs : 10 DEV et 8 HELD ont des valeurs explicites de FPS de 18,9 à 19,44, légèrement en dessous de la plage annoncée dans l'article. Cela concerne les 11 blocs de vésicules à séparation de phases et sept autres. Les métadonnées par bloc pourraient être plus précises que le chiffre arrondi de l'article, mais nous ne relâchons pas la porte après examen des résultats. Aucun changement de cadence ni imputation. Ces 18 blocs ne sont pas consommés pour les scores. Les retenus sont **17 DEV et 15 HELD** dans les quatre conditions homogènes ; FPS 30,3 ou 33,0. Les 10 384 frames admissibles (dont 4 765 HELD) fournissent 29 804 paires exactes au total, dont 13 661 HELD, avec recouvrement des origines et dépendance des lags. Ce n'est pas un effectif indépendant de 13 661 expériences : la réserve ne compte que 15 GUV.

Par GUV, division temporelle en deux moitiés disjointes. Lags demandés 0,1/0,2/0,4 s, arrondi au nombre de frames le plus proche conformément à cadence explicite, lags exacts enregistrés. Rayons/seuils 0,22/0,44/0,88 µm. Retour = norme du déplacement d'extrémité ≤ rayon ; pas premier retour ni probabilité asymptotique. Directions signées = dx>r, dx<−r, dy>r, dy<−r. Ces directions sont les axes optiques, non des axes de causalité ni du corps du traceur. Aucune moyenne inter-ancres ni dimension tirée d'un score.

Trois prédictions utilisent uniquement le préfixe de chaque GUV :
1. fréquence empirique directe de l'événement ;
2. référence simple gaussienne isotrope sans dérive avec variance par coordonnée MSD/2 ;
3. gaussienne bivariée avec moyenne de déplacement et covariance centrée estimées au préfixe. Pour le retour disque, intégrale déterministe par loi normale conditionnelle ; pour les queues signées, CDF normales marginales. Refus du modèle complet si covariance mal résolue ou quadrature insuffisante, jamais de bruit ajouté à la covariance pour fabriquer un résultat.
4. comparateur sans adaptation : moyenne des taux empiriques préfixes des DEV de la même composition. Celui-ci ne consulte aucun préfixe HELD.

Les trois premiers modèles prédisent la continuation d'une GUV nouvelle **après observation de son propre préfixe**, pas le résultat d'une GUV entièrement invisible. Le quatrième est la seule prédiction issue des DEV sans adaptation à la GUV réservée. Le score MAE est une moyenne par GUV puis par groupe réservé, à poids uniforme ; comparaisons appariées et bootstrap stratifié par composition (5 000 tirages de GUV entières, IC99% percentile nominal), qui suppose indépendance conditionnelle des GUV d'une composition. Cette incertitude n'est pas garantie entre lots, et les petits nombres par strate réduisent la robustesse ; aucune correction familiale globale et aucune sélection post-hoc. Les rayons sont perturbés de ±0,07 µm pour diagnostiquer la sensibilité instrumentale, sans les appeler des intervalles de certitude sur le vrai retour.

## Résultats réservés

| Comparateur | Retour disque (MAE) | Événements x/y signés (MAE) |
|---|---:|---:|
| Empirique préfixe | .056173 | .039623 |
| Gaussienne isotrope centrée | .073175 | .134736 |
| Gaussienne complète (dérive + covariance) | **.054436** | **.038189** |
| Moyenne DEV composition | .133944 | .127060 |

Les 135 cellules radiales et 540 cellules signées réservées sont de support commun aux quatre comparateurs (15 GUV, 3 lags ×3 rayons, ×4 directions pour signés). Les résultats conditionnels par composition et GUV sont conservés, y compris les scores contraires à l'hypothèse.

Gains de l'empirique sur le comparateur (positif favorise empirique) :

| Cible | Comparateur | Gain MAE | IC99% conditionnel GUV | nb GUV favorables empirique |
|---|---|---:|---|---:|
| Radiale | Isotrope | +.017003 | [−.006947,.039696] | 11/15 |
| Radiale | Complète | −.001737 | [−.006084,.002066] | 7/15 |
| Radiale | Moyenne DEV | +.077772 | [.010587,.150593] | 10/15 |
| Signée | Isotrope | +.095113 | [.052746,.133512] | 13/15 |
| Signée | Complète | **−.001434** | [−.002795,−.000223] | 5/15 |
| Signée | Moyenne DEV | +.087437 | [.048229,.131398] | 11/15 |

La conclusion de S121-D face au gaussien isotrope sur quatre gouttes 3D ne se généralise donc pas automatiquement à ce deuxième milieu : le gain radial empirique n'est pas confirmé contre l'isotrope, et la gaussienne complète est légèrement meilleure, surtout en direction. La composante du MSD préfixe attribuable au déplacement moyen (norme moyenne²/MSD) a médiane .545 chez les HELD (min .091, max .975 sur GUV × lag) : il serait injustifié de comparer uniquement à un modèle sans déplacement moyen. Nous ne savons pas quelle part vient du déplacement réel, du déplacement de la vésicule ou de la caméra. Les pentes log-log du MSD projeté sur cette courte bande sont médianes HELD d'environ 1,448 et 1,487 au préfixe/suffixe ; elles ne prouvent ni superdiffusion intrinsèque ni dimension physique. Ce sont des mesures de transport apparent.

Le meilleur résultat commun est qu'une adaptation aux propres mesures préfixes de la GUV peut être plus utile que transporter une moyenne d'autres GUV de même composition. Une fréquence empirique directe ne remplace pas un comparateur classique bien spécifié. Il faut pouvoir contrôler le support, la direction et la dérive, plutôt que modifier un seuil universel. Aucune valeur de référence 4, aucune nouvelle loi de retour, aucune validation clinique ou adoption monolithique n'en découle.

## Reproduction et contrôle indépendant

Le supplement peut être téléchargé par son URL éditeur (SHA ci-dessus), gardé localement. Exécuter python study.py --source CHEMIN --out results.json, puis faire un deuxième calcul vers replay.json et python independent_check.py --source CHEMIN --replay replay.json. Résultats bit-à-bit identiques : 544 assertions principales, 2 581 contrôles indépendants (CSV offsets structurels séparés, empreintes coordonnées, comptes, MSD, retours et queues, intégrale gaussienne via changement de variable sur y=rayon*sin(theta) au lieu de l'intégration en x, moyenne égale par GUV). Le premier checker indépendant a refusé un mauvais offset de ligne dans le parseur de contrôle ; l'offset commun 19 a ensuite été vérifié sur tous les blocs, sans changement du programme d'étude, des résultats ou du protocole gelé. Certificat de rejeu joint. Aucune source brute dans les ZIP publics ou privés.
