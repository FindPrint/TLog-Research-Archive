# S129 — Frontière physique, dimension spectrale et ralentissement critique

2 janvier 2027. Protocole en quatre volets autorisé après S128, plus deux
contrôles mathématiques/documentaires complémentaires. **V3.6.4 gelée**
(SHA-256 d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d).
Aucune modification du noyau ni de la théorie originale, aucune promotion
de C9–C10. Les simulations sont numériques, pas des observations
physiques de laboratoire.

## Résumé des résultats

### A — Ising, échelle physique
184 nouvelles chaînes de Wolff (278 528 observations), géométries spatiales D2–D5, 62 cellules
incluant pilotes et confirmations d'appariement d'état. Sur les 22 cellules
au point critique nominal, 20 sont qualifiées; D4 L=16 ne l'est pas
(ESS insuffisant). Sur L14/16, comparaisons descriptives : erreur de
log-susceptibilité .05775 correction logarithmique contre .10179
puissance libre et .13030 L². Intervalle du gain incluant zéro et
une taille non qualifiée : **aucune conclusion confirmatoire**.
Couplage g4: MAE log décroissant .02385, puissance libre .11424,
constant .35227, saturation .06059; IC contre puissance incluant zéro.
Au contrôle de ξ/L indépendamment confirmé, D4 L8→14 :
ξ/L .63857→.65685, g4 6.77448→5.43168 (variation descriptive IC
[-2.07048,-.73995]); deux tailles ne départagent pas log et puissance.
D5 échoue à l'appariement d'état; D6 non calculé. Aucune porte G1–G3.
Le temps de Wolff n'est pas une dynamique physique. Les observables
χ0, ξ/L, U et g4 sont calculées à partir de configurations communes,
et g4=3U/(ξ/L)^D : elles ne constituent pas quatre preuves indépendantes.
Voir A.

### B — Frontière spectrale conditionnelle
Sur les 33 cellules réservées de bandes de temps, 12 qualifiées et
21 refus conservés. Dans les 8 cellules qualifiées où l’exposant de masse géométrique
et dimension de retour diffèrent, la prédiction spectrale bat la masse
(8/8; MAE .003918 contre .412989 sur le panel qualifié; puissance libre
DEV .046496, constante .792725). Ici D_H est l’exposant de croissance de masse de la métrique
de graphe (pas la dimension de Hausdorff stricte du graphe discret).
Dans la limite infinie, le premier moment du retour
distingue trois régimes : peigne produit D_H=4, d_s=3 divergence en
puissance; peigne produit + ligne D_H=5,d_s=4 marginal logarithmique;
peigne triple D_H=6,d_s=4.5 moment fini. Marche fractionnaire sur
une ligne, D_H=1, ordre 1/4, d_s=4 marginal; ordre 1/5 refusé par
la garde de taille. La frontière 4 est celle du premier moment de
retour spectral sous ces hypothèses, pas un seuil universel de dimension
géométrique. Sur un graphe fini conservatif, le mode stationnaire rend
le moment intégral divergent : les gardes restreignent le régime mesuré
avant ce plateau. Pour l'ordre de moment k, la frontière est 2(k+1).
Voir B.

### C — 29 estimateurs, géométrie et acquisition
96 mondes appariés par 32 groupes en R0 puis R1, 576 requêtes
de batteries/16 704 champs par version, 29 conservés individuellement,
15 sous-ensembles de familles; alias exact de D pour la première
projection (96 paires) tandis que le rang spatial direct/2 identifie
D (64/64). Les mesures de voisinage directes ordonnent hi>lo
(32/32 chacune, LB et TwoNN). R0 : très fort gain apparent (LR .00223
vs .04449 et ET .00271 vs .06457) mais défaut du générateur
EXP (modulo 2^31−1, période artificielle 31). **R0 conservé, interprétation
du chaos invalidée.** R1, correction documentée après lecture de R0,
avec nouvelles graines et période >256 vérifiée (le changement de graines
ne permet pas de décomposer quantitativement l’effet du seul modulus) : BASE LR/ET
.12502/.12273, +29 .17654/.11085. Gain local ET .01188
IC95 [.00449,.01881] ; LR se dégrade. Sélection CAL de familles
ne donne pas de gain commun. Avec deux vues FIRST+MIX_HI, 58
champs bruts distincts .02568/.00849 contre profils signés
.03603/.01118 : les signes ne sont pas la cause du gain.
Un comparateur scalaire post-hoc orienté .06536/.08963 bat +29
seuls; un test mécaniste ciblé de récurrence sur FIRST seul identifie
les générateurs de ce banc (96/96), non universel. Ces diagnostics
supplémentaires sont exploratoires. La qualité et la nature de
l'acquisition sont décisives, et aucun résultat ne démontre que
la dimension fractale prédise universellement le mécanisme. À m=6,
TwoNN médian ROT/EXP/IID vaut 3.738/6.004/5.737 pour des D appariés;
122 dépassements TwoNN et 10 LB restent visibles sans clipping.
24/27 champs numériques qualifiés par le maximum de huit contrastes
CAL IID atteignent ≥5/6 des cas HELD de D connu; ce n’est pas un
IC individuel et le transfert n’est pas garanti. Voir C.

### D — Dynamique, contrôle et acquisition
68 groupes, trois topologies périodiques, 3 552 requêtes F3
(1 592 calculs uniques, 103 008 champs sémantiques). Le contrôle
physique λ et la longueur ℓ=√κ/λ varient séparément; pulse
indépendant mesure λ, κ et ℓ sous le modèle déclaré, non utilisé
comme feature. À budget de 128 lectures, temporel BASE Brier
LR/ET .382632/.371860 et mixte .166861/.180957 sur HELD;
une seule porte conjointe, transfert D3 .501197/.312661 →
.194883/.318996 (LR seul confirme). MIX+29 .197918/.173320
sur HELD et .248980/.333900 en transfert; signes
.220827/.180322 et .270881/.326711. Pas d'avantage conjoint. Analyse des quatre epochs, pas prédiction prospective.
3/12 comparaisons individuelles positives selon critères gelés.
Sous le contrat q=λ, les covariances spatiales ne distinguent
pas PRE et GEOM_ONLY, ni CANCEL et NULL; plafond espace seul
4/6 dans ce banc. Le changement d'horloge caché masque
intégralement le ralentissement : 2 784 champs post-
ralentissement strictement identiques au nul. Déclarer le pas
physique ne change pas ces 29 sorties historiques, exprimées
par point ou sans dimension. Même NULL traverse 4 pour CorrelationD2
(8/24) et InformationD1 (12/24), ce qui invalide une lecture
automatique de franchissement. Voir D.

### E — Identité de réponse / fluctuations
Pour un OU symétrique stable A=K+λI, la trace moyenne des moments
d'impulsion satisfait R₀=tr(A⁻¹)/N, R₁=tr(A⁻²)/N=−∂λ R₀.
Pour bruit isotrope de covariance instantanée 2qI, q fixe,
V/q=R₀ et −∂λ V/q=R₁. Avec une redistribution du même budget de bruit,
les rapports V/V_isotrope et dérivée/dérivée_isotrope changent.
Avec A et 2A et Q respectivement 2A et 4A, la covariance
stationnaire est la même, mais le premier moment de réponse varie
d'un facteur 4. 60 graphes distincts; exact 3150 assertions et
1305 comparaisons indépendantes. C4 dépend de la déclaration d'une
intervention et du bruit qualifié (C7–C10), pas de d=4 en soi.
Voir E.

### F — Vérification externe rétrospective
Source primaire J. J. Ruiz-Lorenzo (2024), DOI
[10.5488/cmp.27.33604](https://doi.org/10.5488/cmp.27.33604),
tableau 2 de 28 valeurs des zéros de Lee–Yang, licence CC BY 4.0.
Sur les deux plus grandes tailles (L=48,64) d'un ajustement aux 5
petites tailles déjà publiées, erreur logarithmique moyenne descriptive :
L^-3 .081726, correction marginale fixe .014789, puissance libre .012951,
logarithme libre .003379, log avec correction finie .004734.
Le logarithme libre réduit l'erreur relative à la puissance libre
d'environ 74%, mais le coefficient asymptotique fixe .25 ne gagne pas
le duel agrégé. Les racines ne sont pas indépendantes; la covariance
n'est pas fournie. Ce volet est rétrospectif, non prospectif ni mesure
de laboratoire. Il ne varie pas D=4. Le résultat étaye la nécessité
de distinguer terme canonique et flot marginal dans cette classe.
Voir F.

## Interprétation

- La référence 4 apparaît mathématiquement dans des familles bien
  définies et peut correspondre à des objets différents (dimension
  spatiale autour d'une interaction φ⁴; dimension spectrale d'un
  moment de transport). Ni l'une ni l'autre n'est automatiquement la
  dimension d'un estimateur d'un signal scalaire.
- À dimension et échelle déclarées, TLog conserve son rôle de log-ratio
  canonique. Un terme marginal à D=4 peut être non nul quand TLog
  canonique est nul. Une référence commune doit être démontrée sous
  hypothèses explicites, sans recalage circulaire.
- Conserver les 29 champs individuels, leurs familles et signes. Ne
  pas confondre géométrie, support, mécanisme, transport, cadence,
  résolution, acquisition et déduction causale.
- Aucun changement d'architecture ou promotion automatique. Les
  résultats négatifs, non qualifiés et corrections restent archivés.

## Références de contexte

- Lv et al., étude du scaling à la dimension critique supérieure
  des modèles O(n), [arXiv:1909.10347](https://arxiv.org/abs/1909.10347).
- Li et al., logarithmic finite-size scaling Ising 4D,
  [DOI 10.1103/PhysRevE.110.064139](https://doi.org/10.1103/PhysRevE.110.064139).
- Ruiz-Lorenzo, zéros de Lee–Yang, [DOI](https://doi.org/10.5488/cmp.27.33604).
- Article sur les estimations sous-gaussiennes pour marches
  fortement récurrentes, [DOI 10.1002/cpa.20091](https://doi.org/10.1002/cpa.20091).
- Théorie linéaire des signatures spatiales du ralentissement critique,
  [DOI 10.1103/PhysRevResearch.6.023228](https://doi.org/10.1103/PhysRevResearch.6.023228).

## Audits et intégrité

585 222 assertions arithmétiques et logicielles comptabilisées (chevauchements, pas essais scientifiques indépendants). Les contre-audits AB/F, C et D sont conservés avec leurs scripts, limites et résultats. Les rejoués ciblés d’A et tous les fichiers scientifiques principaux de B, C, D, E et F sont conformes dans cet environnement. Les ZIP publics n’incluent aucun enregistrement individuel ni secret ; F contient uniquement la table agrégée attribuée CC BY 4.0. V3.6.4 reste inchangée.
