# S72-D — Référence de dimension aux transitions du contrôle

## Statut, gel et données
V3.2.5 R3 exact SHA-256 e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc. Aucun changement du monolithe ni de la théorie. Source, protocole et code scellés avant DEV, calibrages et modèles scellés avant HELD. Le checkpoint DEV complet (6 775 485 octets, SHA a9738a5d77323b50eb7b63aa048126da0956a46ebdfa61b60f4d63b1ed495814) et le gel initial (SHA 8731e48a…) ont été sauvegardés dans le checkpoint privé de la campagne, puis relus à l'octet par le responsable avant autorisation de calculer la réserve. Aucun lien privé dans cette diffusion. 48 groupes DEV, 48 HELD, SeedSequence namespace7294001 disjoint par rôle; pas de réserve réutilisée. Expérience entièrement **synthétique**, non une mesure d'une transition physique réelle ni une validation de phase thermodynamique.

## 1. Contrôle connu et passage dynamique
Systèmes DEV saddle-node (disparition de branche stable), pitchfork cubique (perte de stabilité de l'équilibre zéro), nouveaux mécanismes HELD transcritique positif (échange de stabilité) et logistique (flip de stabilité à r=3). Les normal forms continus sont intégrés par carte Euler dt=.125 et le squelette discret a le même seuil local a=0; la carte logistique a r=3+a. Perturbations de processus faibles et limites de simulation déclarées : absorption du saddle après échappement, positivité transcritique, clipping logistique. Le seuil a=0 est celui du squelette déterministe gelé, **pas** une prétention de seuil de stabilité universel de la dynamique bruitée et pilotée.

L est ici q, nombre de coordonnées/modèles latents sous un même contrôle, tailles q2/4 DEV et q3/5 HELD; ce n'est ni un nombre d'observations ni une dimension fractale mesurée. Les composantes partagent a(t), donc elles ne sont pas des groupes indépendants. DEUX lectures scalaires par slot : A un observable d'ordre simple déclaré propre au système (moyenne, RMS ou variation absolue logistique), B projection aléatoire de l'état. Leur coût identique est un contrat de simulation (une lecture scalaire chacun), non un audit d'un appareil physique. Les modèles ne voient ni famille, ni état latent, ni paramètres futurs, ni étiquettes. La base physique utilise le contrôle a(t) passé, q déclaré, pente passée et caractéristiques simples des deux capteurs, catégories et masques des champs. Base simple sans contrôle/q séparée.

Coupure t=512, contrôle initialement croissant vers a=0, après t=576 la pente future change par facteur .5,1 ou2, non fournie au modèle. La première traversée vraie de a=0 est calculée indépendamment des estimateurs. Le passage dynamique, physiquement défini dans chaque modèle (échappement saddle-node, amplitude pitchfork/transcritique, oscillation logistique confirmée quatre ticks), est calculé à partir des latents, pas des 29 champs. La date de confirmation logistique est causale au sens de la disponibilité temporelle des quatre ticks, non preuve d'intervention causale. Passage peut être avant/après crossing, ou absent à fin de simulation. Les cibles prospectives sont [512,512+h), h64/128/256; une fenêtre terminée à t512 ne contient pas le futur. Le passage observé avant cutoff rend uniquement l'endpoint prospectif passage non défini pour ce groupe. Les durées et le pas sont des ticks déclarés du modèle, le temps continu vaut .125 par tick hors carte logistique; ne pas comparer leurs unités physiques comme identiques.

## 2. Mesure et critères préfixés
Trois fenêtres principales de largeur 128/256/512 ticks, stride2, n64/128/256, croisées aux trois horizons : neuf orientations passé→futur. Quatre compléments (w256 stride1, w256 stride4, w128 stride1, w512 stride4) séparent n, largeur et cadence. Comparateurs principaux utilisent la même vue/deux flux à budget égal dans la vue, pas entre vues. Les observations répétées d'un groupe ne sont pas des réplications indépendantes. 
29 champs F3 qualifiés individuellement, classe, type/unité, valeurs, supports, catégorie et refus conservés. Calibration de dispersion par champ et flux exclusivement DEV, pas d'alignement numérique à 4 ni moyenne physique de grandeurs hétérogènes. Les médianes sont un prétraitement d'apprentissage avec indicatrice de disponibilité, non une imputation de dimension physique. L'ancien C4 reste tel quel. H5 candidate de S71-C (5/4/7/3/10 champs) testée comme seule hypothèse de pondération d'entrée (curve, geometry, complexity, trois témoins chaos, null/qualification); H4/H5 partagent exactement 25 champs numériques distincts après retrait Hurst, SpectralDimensionBruteInfo, SpectralDimension. Même somme carrée des poids nominaux des blocs (normalisation nombre groupes et colonnes), les variances effectives et espaces d'entrée peuvent cependant différer. S29 complet inclut les aliases, catégories/masques inclus dans toutes bases physiques. Même df pénalisé cible4 par sortie ridge, intercept libre, pas égalité complète de capacités dans tous les espaces. Le changement de poids de représentation ne crée pas d'observation. C5 n'est pas une phase, divergence n'est pas assimilée au chaos.
Estimands géométriques TwoNN et Levina–Bickel seulement pour la recherche de référence, chacun par flux, aucune mise à l'échelle par z-score qui forcerait d=4. r_free dérivé de la médiane autour du vrai crossing DEV (diagnostic rétrospectif séparé) : LB A4,57684, B4,90946; TwoNN A5,92345, B5,53207. Ces nombres appris sont spécifiques à ces deux mesures et capteurs, pas une référence universelle. Réserve prospective n'utilise pas les estimateurs calculés après cutoff.
P1 29 vs simple+physique, P2 H5 vs H4, P3 r4 logarithme du n brut vs tous concurrents r2/r8/ref libre et taille/forme alternatives et d seul pour passage dynamique. Gain≥.01, IC>0, NLL non dégradée, gains non négatifs par famille, couverture≥90%, Holm sur trois tests (intersection tous duels P3). P4 équivalence autour du vrai crossing de d−4 : intervalle bootstrap entièrement dans ±.25 simultanément pour huit cellules estimand×flux×famille HELD (n≥10). r_free même test descriptif, pas substitution à P4; pas de conclusion d'équivalence par simple non-rejet.

**Limite importante connue avant HELD :** 48/48 DEV à risque, mais aucun passage dynamique positif h64. Les 148 représentations de ce sous-endpoint sont refusées (étiquette DEV unique), h128 et h256 restent ajustables. Le score primaire neuf orientations requiert les trois horizons et ne peut donc pas être entièrement estimé. On conserve cette porte comme échec/non estimable, sans changer la cible ni reconstruire une réserve après coup. Les cibles de crossing et les horizons valides h128/h256 sont calculés séparément, résultats secondaires. Un addendum gelé avant HELD corrige dans un diagnostic séparé une convention d'un tick du comparateur analytique prolongement de pente (origine 512 plutôt que 511); le code principal est maintenu, aucune porte ni modèle modifiés.

## 3. Résultats prospectifs et vérités de réserve
96 groupes (48/48), 1 344 batteries prospectives appariées + 288 rétrospectives =1 632 batteries, 47 328 objets des 29 champs, 7 448 contrôles indépendants d'indices, étiquettes, premier passage et supports. 344 ajustements DEV valides (296 modèles de passage h128/h256 et 48 modèles crossing), 148 refus à h64 préservés. 116 592 probabilités réservées calculées, hors 432 valeurs du diagnostic entier secondaire. Elles ne sont pas autant de groupes indépendants. 48/48 groupes HELD à risque à t512.

| Famille HELD | Cross h64/128/256 (sur24) | Passage h64/128/256 (sur24) | Délai passage−cross, ticks |
|---|---|---|---|
| Logistique | 6/14/22 | 4/11/18 | médiane 40,5 (18–80) |
| Transcritique | 6/14/22 | 0/0/8 | médiane 182 (120–309 parmi passages observés) |

Crossing est une vérité de contrôle connue, le passage dynamique arrive plus tard dans ces réalisations. Trois trajectoires transcritiques n'ont aucun passage observé jusqu'à fin (censure); pas de conclusion sur le futur infini. Le HELD transcritique comporte 8 048 clips à la borne basse positive sur environ 98 208 mises à jour scalaires (8,2%), qui peuvent influer sur les dynamiques et observations; la contrainte est préfixée, aucune exclusion après observation. La logistique n'a aucun clip. DEV saddle 72 nouveaux franchissements d'absorption, DEV pitchfork deux censures. Les labels crossing h64/128/256 sont 12/28/44 dans chaque split. Le passage h64 distingue la réserve (4 événements) du DEV (0), ce qui illustre l'importance du support des étiquettes; un modèle qui refuse en DEV ne doit pas être réentraîné sur les quatre positifs de réserve pour sauver une porte.

**P1–P3 non estimables sur leur score préfixé des neuf orientations : échec/refus, et non une comparaison numérique déclarée nulle.** Les horizons 128/256 sont des diagnostics secondaires (même fit et comparateur, trois fenêtres priorisées) :
| Brier passage (moyenne groupe sur trois fenêtres) | h128 | h256 |
|---|---:|---:|
| Simple sans contrôle | .224940 | .233374 |
| Base physique | .199088 | .174289 |
| Base+29 | .214738 | .225339 |
| H4 25 pondérés | .200948 | .178724 |
| H5 25 pondérés | .200771 | .178623 |
| Base+d seul | .198436 | .182794 |
| Base+T4 log(n brut) | .197937 | .181263 |
| Base+T2 log(n brut) | .197449 | .180421 |
| Base+T8 log(n brut) | .198951 | .182384 |
| Base+Tfree log(n brut) | .198073 | .182079 |
| Base+T4 log(L) | .198608 | .180933 |
| Base+T4 log(n_eff proxy) | .198353 | .176572 |
| Base+(d−4) n | .196916 | .180032 |
| Base+(d−4) sqrt(n) | .197618 | .180137 |
| Base+(d−4) saturation(n) | .197462 | .180047 |

Le T4 logarithmique n'est pas le meilleur concurrent h128, et il perd contre la base simple physique à h256. Aucune amélioration générale de la référence 4 ni du logarithme. H5 légèrement meilleur que H4, mais dégrade tous deux la base, sans seuil d'adoption. Ajouter les 29 dégrade. Les ablations individuelles restent descriptives : h128 16/29 ajouts réduisent localement le Brier de la base et 8/29 retraits réduisent l'erreur de +29; h256 0/29 ajouts et 24/29 retraits améliorent les comparateurs respectifs. Ne pas sélectionner le champ gagnant après réserve. Le modèle de champ catégoriel a la catégorie déjà dans la base : ajouter/retirer sa seule variable numérique n'est pas un test distinct de catégorie. Toutes orientations et représentations conservées.

Contrôle positif futur crossing, comparaison secondaire des neuf orientations complètes :
| Représentation | Brier crossing | NLL |
|---|---:|---:|
| Simple | .170406 | .512184 |
| Base physique | .101828 | .334605 |
| +29 | .148581 | .456049 |
| H4 poids | .105329 | .344336 |
| H5 poids | .105273 | .344184 |
| d seul | .109031 | .355311 |
| r4 log(n) | .107633 | .351276 |
| r2 log(n) | .106924 | .349203 |
| r8 log(n) | .108714 | .354306 |
| rfree log(n) | .108296 | .353170 |
| r4 log(L) | .108025 | .352778 |
| r4 log(n_eff proxy) | .105299 | .344507 |
| r4 linéaire | .106804 | .348513 |
| r4 racine | .106808 | .348742 |
| r4 saturation | .106722 | .348508 |
| Prolongement analytique passé | .100598 | .480943 |

Aucune variante 29, 4/5 ou facteurs ne bat la base physique apprise en Brier crossing. Le prolongement analytique actuel prédit parfois mieux le crossing (Brier légèrement meilleur) mais NLL nettement dégradée, notamment après changement de pente futur; 30/144 vues à chaque horizon refus de pente, représentées par .5 et non décision certaine. Les 432 prédictions du diagnostic entier secondaire et du comparateur original se révèlent ici identiques. Conserver les deux calculs; on ne peut connaître une intervention future absente des observations. Aucune affirmation de causalité ou d'alerte réelle.

## 4. Le seuil 4 émerge-t-il au vrai crossing ? Non dans ce banc
Rétro comparaison préfixée : 24 HELD groupes (12 dans chaque famille), deux capteurs, fenêtres centrées sur le vrai a-crossing et estimands séparés. Chacune des huit cellules a 12 valeurs disponibles. Test d'équivalence ±.25 (intervalle du biais moyen d−r entièrement dans la bande). 
| Famille | Flux | Estimand | Moyenne d au crossing | IC95 écart d−4 | r_free DEV |
|---|---|---|---:|---|---:|
| Logistique | A | TwoNN | 5,7524 | [1,1847;2,3500] |5,9235|
| Logistique | A | LB |5,3444|[.8885;1,8282]|4,5768|
| Logistique | B | TwoNN |5,6915|[.8210;2,6001]|5,5321|
| Logistique | B | LB |5,1571|[.8004;1,5059]|4,9095|
| Transcritique | A | TwoNN |5,6355|[1,1380;2,1237]|5,9235|
| Transcritique | A | LB |5,4026|[1,0059;1,7755]|4,5768|
| Transcritique | B | TwoNN |5,9835|[1,5210;2,4996]|5,5321|
| Transcritique | B | LB |5,5279|[1,2015;1,8737]|4,9095|

**P4 échoue : 0/8 cellules équivalentes à 4, et même les bornes inférieures de tous les IC d−4 sont supérieures à +.8.** Ce n'est pas seulement une absence de puissance pour détecter un petit écart dans ce banc : ces estimations au seuil construit sont clairement au-dessus de 4 pour les supports considérés. Les quatre r_free apprises exclusivement DEV ne passent non plus aucune des huit cellules (IC hors ±.25 en partie ou totalement). Référence libre ne devient donc pas une dimension commune transférée. Aucune qualification universelle d'un seuil fondée sur des estimateurs différents. 
Les paires avant→autour du vrai crossing changent de signe près de 4 dans 8/96 cas seulement; autour→après dans 15/96 (96 paires dépendantes de 24 groupes). Le contrôle physique opère une transition connue, que le signe ne suit pas systématiquement. Les moyennes F3 de d sont des estimateurs dans un espace de plongement partiel et bruité, non D=q ni une dimension de phase de la transition. Il ne faut ni les réaligner à 4 ni remplacer les mesures par une moyenne entre estimateurs incompatibles.

## 5. Paramètres n, r, d, L, fenêtre, cadence, poids
Sur 8 064 cellules HELD (paires de facteurs, champs et flux; non réalisations indépendantes), à d,r fixés aucun signe ne change en multipliant n ou L par .5/2, en substituant n_eff proxy ou L à n, en modifiant un poids positif, ou en passant à [ln n]^.5/2. Ce proxy n_eff est une somme des autocorrélations positives jusqu'à lag20 ou premier nonpositif, **pas** un estimateur de taille indépendante certifié, notamment sous non-stationnarité. Tous les domaines numériques restent valides ici; si n≤1 le contrat source refuserait. Le facteur exact de différence (d−r)ln 2 reproduit à 4,44e−15. En multipliant d ou r par .5/2, 2 679 cellules changent de signe dans chacun des tests; modifier d×q ou r÷q est équivalent sur signe q>0, pas sur magnitude. Le poids scalaire positif ne crée pas un nouvel observable; il est distinct de la fenêtre w et d'une normalisation relative des groupes de champs.
Supports réellement différents, à mêmes données génératrices : autour de r4, cadence doublée à durée fixe change 0/48 signes dans chaque flux/estimand; cadence divisée par2 change TwoNN 2/48 et 3/48, LB 0; durée doublée à n égal change ici 0/48 pour les deux, durée divisée par2 à n égal change TwoNN A 1/48. Ces faibles taux ne valident pas une invariance numérique et sont cohérents avec des valeurs fréquemment loin du seuil. Une manipulation de formule n'est pas une nouvelle mesure. Le facteur futur de pente du contrôle (.5/1/2) est réellement distinct des paramètres w,n, mais les groupes ont des états indépendants, il ne s'agit pas d'un test causal apparié de la même trajectoire.

## 6. Disponibilité et conclusion
Sur 672 batteries prospectives HELD, SpectralDimension 0/672 disponible (conserver refus), MaxLyapunov 480/672, MFA_Dim 662/672; deux estimateurs géométriques disponibles 672/672 sans qualification physique automatique. La catégorie spectrale reste non numérique; toute classe nulle est une qualification/témoin, pas un régime. Les masques sont présents dans la base, les comparaisons ne remesurent pas les mêmes observations comme indépendantes. 
**0/4 portes : trois composites passage non estimables et une équivalence directe au vrai crossing réfutée dans ce banc.** Les transitions paramétriques sont confirmées indépendamment des champs par construction, mais elles ne font pas émerger une référence commune 4. Les signaux, supports, géométries, contrôles et passages dynamiques conditionnent les estimateurs et la prédictibilité. Les 29 et H5 ne démontrent pas ici de gain universel, ni de nouvelle classe, ni de causalité. Le prochain test éventuel devrait garantir avant réserve la présence de passages précoces et tardifs dans le développement, avec mécanismes physiques indépendants et comparateurs directs, sans réparer la présente réserve. La force de cette conclusion ne dépasse pas les familles et supports examinés. Aucun changement de la formule ou du monolithe.

## Rejeu et preuve
Rejeu complet avec 1 vs 2 workers pour DEV, 2 vs 1 pour HELD et BLAS1 : **tous les 13 fichiers scientifiques reproduits à l'octet près**, mêmes graines, modèles numériques JSON, valeurs, statuts et résultats (REPLAY.json). Il ne s'agit pas de nouvelles réalisations. Les données synthétiques sont incluses, aucun pickle et aucun autre monolithe dans le ZIP. Reproduction depuis ce dossier avec SOURCE chemin du monolithe exact :
```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONHASHSEED=0
sha256sum -c FREEZE.sha256
sha256sum -c FREEZE_ADDENDUM.sha256
python run.py --source "$SOURCE" --out reproduced --stage DEV --workers 1
python run.py --source "$SOURCE" --out reproduced --stage HELD --workers 2
python analytic_control.py reproduced
python summarize.py reproduced
for f in primary/*.json; do cmp "$f" "reproduced/${f#primary/}"; done
```
