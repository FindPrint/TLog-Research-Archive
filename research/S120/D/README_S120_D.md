# S120-D — Diffusions fractionnaires : 4 est une référence spectrale conditionnelle, pas une dimension spatiale universelle

## Verdict

**Résultat principal :** lorsque la dimension spatiale D et l'exposant de transport z sont distincts, les références spatiales pertinentes sont D=z pour les rencontres synchrones et D=2z pour les intersections entre deux chemins à instants arbitraires. Mais sous la loi de retour déclarée, exprimées en **dimension spectrale** d_s=2D/z, ces deux références deviennent exactement 2 et 4. Cette reformulation est utile à TLog : elle mesure un changement de coordonnée à partir d'une loi physique explicite, pas un déplacement arbitraire du seuil.

Les expériences numériques favorisent ces seuils dépendants de z, particulièrement pour les intersections asynchrones. La cadence, la projection, le regroupement spatial et surtout le domaine fini modifient la portée de l'observation. Aucune expérience sur des données naturelles ou humaines, et aucune universalité de l'équation ni des 29 estimateurs n'est démontrée.

## 1. Loi de transport nouvelle et protocole préfixé

S119 avait considéré le transport diffusif normal z=2. S120-D le généralise à trois valeurs z=1,25 ; 1,5 ; 2, sur le réseau infini Z^D, D=1…5, soit quinze conditions. Pour chaque coordonnée, une marche symétrique de Poisson (taux λ=1/D) est subordonnée à une horloge positive stable indépendante d'indice β=z/2, avec transformée de Laplace E[exp(−sT_Δ)]=exp(−Δ s^β). Pour z=2, l'horloge est déterministe. La méthode de simulation utilise la représentation de Kanter ([Kanter, Annals of Probability 1975](https://doi.org/10.1214/aop/1176996309)). La référence théorique des marches fractionnaires sur des réseaux est décrite notamment dans [Fractional random walk lattice dynamics](https://arxiv.org/abs/1608.08762), avec une construction de générateur éventuellement différente de celle par coordonnées indépendantes utilisée ici.

Il ne s'agit pas d'une diffusion d'ordre temporel inverse avec immobilisations. C'est une marche à sauts longs, symétrique, à incréments indépendants, avec horloge stable directe. Pour z<2, la variance théorique des déplacements est infinie ; nous n'utilisons donc pas de MSD pour mesurer z. Les coordonnées sont entières, l'égalité de sites est testée exactement par comparaison des octets de coordonnées, sans hash approximatif. Un dépassement d'horloge ou d'entier aboutirait à un refus de la paire entière, pas à une troncature. Aucun dépassement détecté.

Protocole gelé avant simulation : `741822685bb01d47ae12e200916f4d667cdfff8140d13336d0db62d7f1e33e94`. Cinq durées physiques N=16,64,256,1024,4096. 128 paires DEV et 256 HELD par condition physique, en 16 blocs indépendants (8/16 paires par bloc), soit 5 760 paires indépendantes au total. Les cinq préfixes sont emboîtés et non indépendants. Les quatre transformations instrumentales utilisent **les mêmes** paires D4,z1,5, pas des paires supplémentaires. 2 048 marcheurs par condition forment une cohorte séparée pour l'estimation de z depuis des quantiles de déplacement. Les rayons 2,4,8,16 de boules entières sont comptés par méthode géométrique indépendante des trajectoires.

## 2. Dérivation : dimensions spatiale, de transport et spectrale

Le symbole unidimensionnel du générateur subordonné est [λ(1−cos k)]^(z/2). Pour petits k, il se comporte comme une constante positive fois |k|^z. L'intégrale de Fourier du noyau de retour en une dimension est donc asymptotiquement proportionnelle à t^(−1/z), par changement d'échelle k→t^(−1/z)k. Les D coordonnées indépendantes donnent p_t(0)~C t^(−D/z).

Définissons indépendamment d_s comme deux fois l'opposé de la pente de ln p_t(0) en fonction de ln t. Pour cette loi, sa limite vaut :

**d_s = 2D/z.**

Deux marcheurs indépendants X et Y, partant à la même origine, sont simulés. On compte directement S(N)=somme_j 1[X(j)=Y(j)] et O(N)=somme_{j,k} 1[X(j)=Y(k)] de 0 à N. La symétrie et l'indépendance donnent Pr[X(j)=Y(k)]=p_(j+k)(0). La somme synchrone pèse chaque durée une fois, tandis que l'asynchrone la pèse, sur la première moitié de la somme, par j+k+1.

- S croît comme N^(1−D/z) sous le seuil D=z ; marginalement comme ln N ; au-dessus sa moyenne converge.
- O croît comme N^(2−D/z) sous D=2z ; marginalement comme ln N ; au-dessus sa moyenne converge.
- En coordonnée spectrale, les mêmes seuils s'écrivent d_s=2 et d_s=4.

Ainsi, dans la zone de croissance en puissance, son logarithme d'échelle est (r_s−d_s)ln N/2, avec r_s=2 ou4 selon la question. Ce lien conditionnel rappelle TLog, avec convention de signe opposée, mais au seuil le terme affine s'annule alors que la croissance marginale en ln N subsiste. Les comptes cumulés ne sont pas les valeurs de TLog : ils ne décroissent jamais chemin par chemin, même si D dépasse sa référence. Il ne s'agit pas d'une loi universelle et la preuve ne permet pas d'assimiler une ancre fractale de série à d_s. Le résultat mathématique est connu dans son principe ; l'intérêt ici est la falsification de références concurrentes à transport variable.

## 3. Duel de références à transport variable

Tous les candidats r spatiaux fixes 1, 1,25, 1,5, 2, 2,5, 3, 4, 5, 6 sont comparés sur la même acquisition. Pour chaque D,z et définition S/O, on ajuste a,b≥0 sur les moyennes DEV aux seules durées16,64,256 dans la forme a+b g(ln(N/16)), où g(u)=expm1(γu)/γ si γ≠0, g(u)=u sinon, γ=(r−D)/z. Les règles dépendant du modèle r=z ou r=2z, une version avec z estimé depuis le rayon médian DEV, une constante et un exposant libre DEV (grille préfixée) sont également comparés. Les valeurs HELD à1024 et4096 appartiennent à des paires indépendantes.

| z | S : meilleur r fixe / MAE log | S : r=z / MAE | O : meilleur r fixe / MAE | O : r=2z / MAE |
|---|---:|---:|---:|---:|
| 1,25 | 1 / 0,0262 | 0,0484 | **2,5 / 0,0875** | 0,0875 |
| 1,5 | **1,5 / 0,0359** | 0,0359 | **3 / 0,0917** | 0,0917 |
| 2 | **2 / 0,0811** | 0,0811 | **4 / 0,0690** | 0,0690 |

La pire exception locale est visible : à z=1,25 pour les rencontres synchrones, r=1 passe devant r=1,25. Il n'y a pas d'identification parfaite à horizon fini. Les performances moyennes équilibrées sur les 15 conditions donnent :

| Règle | S MAE log | O MAE log |
|---|---:|---:|
| Modèle conditionnel : r=z ou r=2z | **0,0551** | **0,0828** |
| Même règle, z estimé indépendamment | 0,0567 | 0,0918 |
| Meilleur r fixe commun (descriptif rétrospectif) | r=1,25 : 0,0760 | r=3 : 0,2971 |
| Exposant libre DEV | 0,0913 | 0,2176 |
| Noyau analytique corrigé (contrôle numérique secondaire, section suivante) | 0,03134 | 0,04996 |

L'observable asynchrone sélectionne donc trois références spatiales distinctes selon z, et l'hypothèse r=2z fait mieux qu'un r fixe commun. Cette comparaison n'est pas une optimisation de r à partir du résultat réservé. Les références de chaque condition, scores individuels et alternatives sont conservés.

## 4. Indépendance du noyau, du transport et mesure du spectral

Le noyau est calculé par quadrature du symbole caractéristique, indépendamment des comptes simulés. Le garde initial, 512 contre 1024 nœuds Gauss–Legendre et tolérance relative 1e−6, a rejeté les cinq noyaux z=1,25 (erreur ~2e−6). L'analyse initiale a échoué car l'agrégateur traitait les résultats refusés comme présents. Le code initial est conservé dans l'archive, et la correction ne fait qu'agréger les noyaux qualifiés, sans changer aucun seuil ni condition.

Une quadrature supplémentaire, avec k=πu^4, régularise le comportement au voisinage du petit vecteur d'onde. Elle conserve le même duo 512/1024 et la même tolérance. Les quinze noyaux passent (écart maximal ~1,05e−13) ; les cinq refus initiaux restent enregistrés, pas transformés silencieusement en succès primaires. Un contrôle indépendant par quadrature adaptative donne un écart relatif maximal <9,89e−14. La comparaison indépendante de la transformée de Laplace du générateur d'horloge a un écart standardisé maximal 1,685 sur ses diagnostics.

Parmi les 180 cellules analytiques corrigées par partition (incluant les vues couplées), 2 DEV et 7 HELD écarts entre moyenne simulée et analytique dépassent trois erreurs standard de bloc, avec maximum HELD 4,419. Cinq de ces écarts HELD proviennent du même S en D2,z1,25 à des préfixes emboîtés ; ils ne sont pas des erreurs indépendantes. Les queues rares et faibles effectifs par condition sont des limites, pas des motifs pour supprimer des cas.

Le z indépendant est calculé sur la pente du rayon médian de la cohorte de 2 048 marcheurs (DEV 16→256), avec quantile 75 en diagnostic complémentaire. Les valeurs ne sont pas ajustées aux collisions et ne servent pas à déplacer r. Exemples : D3,z1,25 donne z_est≈1,233 ; D3,z1,5 ≈1,459 ; D4,z2 ≈2,030. En très basse dimension, la quantification de déplacement à courte échelle biaise le quantile (D1,z2 donne≈1,626), et cela est conservé.

Le spectral fini obtenu par noyau indépendant donne en D3,z1,5 d_s=4,0316 (valeur asymptotique 4) ; D4,z2 donne 4,1012 (valeur asymptotique 4) ; D4,z1,5 donne 5,3918 (valeur asymptotique 5,3333). En revanche, l'estimation **empirique indépendante des retours à l'origine** dans la cohorte de déplacement est rarement possible : avec le critère préfixé de vingt retours à chacune des deux extrémités DEV, seulement 2/15 conditions se qualifient (D1,z1,5 ; D1,z2), et ni D3,z1,5 ni D4,z2. Dans les deux conditions qualifiées : d_s empirique 1,155 et 1,100, contre limites 1,333 et 1. Ces erreurs d'estimation ne doivent pas être dissimulées. L'accord de la loi de retour analytique est une qualification du **modèle connu**, non une mesure spectrale empirique indépendante réussie pour tous les D,z.

Les résultats spectraux secondaires sont conservés avec leurs propres addenda, sans refit de la campagne principale. Le spectral est ici une pente du retour ; la dimension géométrique est un comptage de volumes ; le transport est estimé depuis la taille des déplacements. Les trois quantités ne sont reliées que sous la loi déclarée.

## 5. Domaine fini et observation : quatre garde-fous sur mêmes chemins

D4,z1,5, 256 paires HELD identiques, à durée physique4096 :

| Vue | O asynchrone moyen | Changements stricts par paire |
|---|---:|---:|
| Original espace infini | 2,6250 | référence |
| Projection 2 axes | 329,4688 | 250/256 augmentent |
| Tore 8⁴ (module 8) | 4 110,7070 | 256/256 augmentent |
| Bins de résolution 2 | 7,4961 | 181/256 augmentent |
| Cadence divisée par 4 | 1,0703 | 150/256 diminuent |

Projeter ou regrouper des positions élargit les égalités apparentes ; les augmentations ne sont pas de nouvelles rencontres physiques. La cadence 4 réduit le nombre acquis (4097→1025) à la même durée. Pour l'opérateur binning, le noyau de retour homogène n'est pas qualifié ; aucun duel de référence physique n'est imposé. Sur le tore fini, le retour tend vers 8^−4, donc S est finalement de croissance linéaire et O quadratique, quel que soit le seuil d'espace infini. Le d_s fini sur16→256 vaut déjà≈0,5686, et ne représente pas la dimension topologique4. Les essais de forme d'espace infini sur ce domaine fini sont des diagnostics d'erreur de modèle, pas des prétentions de physique marginale.

## 6. Les 29 champs : test de support, pas devinette de dimension

Quatre trajectoires distinctes par condition physique, plus les quatre projections liées ; deux flux X1 et rayon euclidien ; préfixes256/512, horloge physique de simulation dt=1. Résolution1 déclarée pour coordonnée entière ; résolution du rayon non déclarée. Noyau public V3.6.0 R2 gelé SHA `4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a`. 256 batteries, 7 424 champs : 7 052 numériques disponibles, 256 catégories, 116 non-estimables. Toutes les valeurs typées, métadonnées, support, statut et classe sont archivés ; aucune moyenne inter-ancre. Les séries sont de vraies trajectoires simulées du modèle, mais la qualification C8 ne les transforme pas en mesures des axes cachés.

La projection conserve exactement X1 : 8 batteries et 232/232 entrées identiques entre la condition D4,z1,5 complète et observée en deux coordonnées. En présence d'un tel alias, aucun estimateur du même flux X1 seul ne peut déceler la projection. Les mesures radiales diffèrent mais ne constituent pas automatiquement une reconstruction de toute la dimension. Le résultat conditionnel d_s=2D/z **ne valide aucun des 29 champs comme d_s**. Une telle qualification doit être démontrée pour chaque estimand et support, à part.

## 7. Vérifications, figures et décision

- Tous les résultats originaux et négatifs restent visibles. Aucun seuil, réserve ou modèle caché n'a été modifié pour obtenir 4. Aucun monolithe modifié.
- Rejeu exact des tableaux générés (workers différents), des 256 batteries, des duels et diagnostics spectraux ; les trois SVG sont reproduits à l'octet près sur le même environnement.
- Audit indépendant : 6 414 assertions, 6 080 comparaisons directes de comptes par tuples sur la première paire de chaque bloc et les vues liées, 90 points de quadrature adaptative. Les diagnostics de Laplace sont conservés sans transformer leur erreur Monte Carlo en test d'identité.
- Figures : reference_duel.svg, observation_controls.svg, spectral_transport.svg. Elles montrent les résultats calculés, ne servent pas de prédicteurs.

**Proposition scientifique** : garder les références de TLog comme paramètres d'interface déclarés, non comme étiquettes universelles. La condition précise donnant 4 est un retour compatible avec une dimension spectrale d_s et une interaction asynchrone à deux chemins. Un autre type de rencontre ou un autre observable peut avoir un autre seuil. La métrologie et le contrôle d'acquisition (C8–C10) doivent identifier la géométrie, le transport et le noyau avant la lecture de tension. La dimension spectrale offre un pont théorique rigoureux conditionnel ; l'acquisition réelle et l'estimation indépendante doivent encore être qualifiées. Le seuil 4 général reste non démontré.

## Reproduction

```sh
python generate.py --protocol protocol.json --out pairs.npz --transport transport.npz --receipt receipt.replay.json --workers 2
cmp generation_receipt.json receipt.replay.json
python analyze.py pairs.npz transport.npz --out results.replay.json --private block_means.replay.json
cmp results.json results.replay.json
python spectral_audit.py results.json transport.npz --out spectral.replay.json
cmp spectral_results.json spectral.replay.json
python measure.py transport.npz /path/TLog_V3_6_0_Universel_Candidate.py --out measurements.json --summary measurement.replay.json --workers 2
cmp measurement_summary.json measurement.replay.json
python audit.py pairs.npz transport.npz results.json spectral_results.json measurements.json --out audit.replay.json
cmp audit.json audit.replay.json
python plots.py results.json spectral_results.json figures.replay
sha256sum -c SHA256SUMS
```

Les tableaux générés sont inclus dans l'archive, entièrement synthétiques. Le logiciel utilise Python/NumPy/SciPy, Matplotlib pour les figures, plus dépendances du moteur gelé pour la batterie. Aucun fichier de données personnelles ou source externe n'a été redistribué.
