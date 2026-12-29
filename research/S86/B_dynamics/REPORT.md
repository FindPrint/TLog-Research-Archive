# S86-B — Atlas dynamique linéaire/non linéaire : de D=1 à D=10

## Périmètre, protocole et indépendance
Le monolithe V3.3.0 candidat reste intact et est vérifié par SHA-256 (84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3). Le gel distant du ZIP pré-HELD a été confirmé avant ouverture : 52bf23f803f28be061f29a6faf87967cc8ef3ab9d00393e86e2d3fa204bd5218. Les deux partitions comprennent 267 groupes, chacun croisant deux vues scalaires de budget égal et trois longueurs de fenêtre. Les supports, états, et vérités de mécanisme sont fixés par les équations et jamais calculés par les 29 estimateurs. Par partition : 1 602 batteries principales, 456 batteries nulles et 105 batteries de sensibilité au plongement, soit 2 163 batteries, 4 326 au total. Les différents supports et vues d'un groupe sont interdépendants. DEV et HELD ont des graines indépendantes, des matrices linéaires couplées, des variantes des non-linéarités tanh/arctan, des multiplicateurs de tore et des taux distincts; ils ne représentent pas des domaines expérimentaux réels indépendants.
## Ce que représentent les axes
- C1 : bornage strict du système latent (différent de stabilité stochastique).
- C2 : saturation de réponse entrée-sortie, mesurée indépendamment par g'(3)/g'(0), non par la rugosité d'une courbe.
- C3 : franchissement du gain de bifurcation du squelette non bruité pendant la fenêtre (pas une preuve que l'état mesuré a basculé).
- C4 : ralentissement du squelette fixe stable, rayon spectral proche de 1; ne pas le confondre avec criticité de phase.
- C5 : coexistence de deux types de modes dans le produit torique (proxy de complexité, pas définition générale).
- C6 : expansion compacte idéale dans un modèle de tore, à distinguer de l'échappement exponentiel linéaire non borné.
- C7 : modèles nuls propres au support et au temps, permutation ou IAAFT approximatif. 
- C8 : observabilité, indépendant de la réalité du régime : une coordonnée peut masquer l'expansion d'autres coordonnées.

C1–C6 ne constituent ni un ordre linéaire ni une liste de catégories exclusives. Les modèles de prédiction sont appris séparément pour huit cibles opérationnelles (dont escape). Les cibles non applicables sont exclues par le protocole, pas reclassées après calcul. D est la dimension de l'espace d'état déclaré, égale au support invariant idéal lorsqu'il existe (gaussien à bruit non dégénéré, tore continu, systèmes à bruit tronqué par non-linéarité); la transition et l'escape n'ont pas de support invariant déclaré. Les dimensions estimées sur un signal scalaire reconstruit, avec m=6 par défaut, ne sont pas la même grandeur. Les trajectoires de tore sont des discrétisations modulaires entières des cartes continues : mathématiquement périodiques à précision finie, elles évitent l'effondrement binaire des suites flottantes; l'exposant de chaos est une vérité du modèle continu idéalisé et non une mesure prouvée de la suite finie.

### Incohérence préexistante détectée pendant relecture du code gelé
Pour D=1, np.linspace(.81,1,1) renvoie .81, et les 3 groupes linslow de chaque partition ont donc un rayon spectral DEV=.79785 et HELD=.78975, et non ≥.975. Le label générateur slow=1 est incompatible avec le seuil déclaré. Le protocole et les données gelés ne sont **pas corrigés rétrospectivement**. Le bilan principal est celui du gel; G2/G3/G8 incluent sa limite C4. L'analyse supplémentaire explicitement post-HELD retire uniquement ces trois groupes dans chaque partition et réapplique les mêmes modèles fixes, sans aucune modification des portes ni adoption fondée sur cette analyse.

### Limites structurelles avant lecture des scores
Le bornage strict ne peut pas être établi d'un échantillon temporel fini sans hypothèse de support. À D fixé, le comportement stable, saturant, lent, oscillatoire ou expansif dépend des équations et de l'observation. Une classe C5 opérationnelle par coexistence de deux dynamiques ne mesure pas une « complexité universelle ». La statistique Brier des modèles supervisés évalue l'exploitation de l'information dans un modèle simple, non l'identifiabilité de la loi physique. L'ablation des 29 champs est conditionnée à la base simple; les familles H4 et H8 ont une pondération normalisée des composantes distinctes et aucune dimension moyenne n'est créée. La baseline nommée `dimension_only` dans le JSON inclut les huit statistiques simples plus le D connu (oracle déclaré, non accessible automatiquement). Les portes C7 n'ont que quatre groupes par famille et ne peuvent établir un taux opérationnel de faux positifs de 5 %. 

## Résultats principaux gelés
**2/8 portes PASS : G1 et G4.** Les 29 champs et H8 projeté produisent chacun un gain confirmé sur trois cibles seulement : borne dure, expansion torique idéale, franchissement déclaré. Ce n’est pas une validation globale des classes.

| Cible | Simple | +29 | H4 | H8 projection | Typé | +29 gain et IC conservateur |
|---|---:|---:|---:|---:|---:|---|
| bounded | 0.14102 | 0.11155 | 0.11293 | 0.11348 | 0.11219 | +0.02947 [+0.01953;+0.03861] |
| chaos | 0.19956 | 0.13509 | 0.13709 | 0.13849 | 0.13713 | +0.06446 [+0.02715;+0.10118] |
| complexity | 0.23422 | 0.24642 | 0.25013 | 0.25624 | 0.25123 | -0.01220 [-0.03923;+0.01269] |
| escape | 0.00042 | 0.00337 | 0.00335 | 0.00323 | 0.00338 | -0.00295 [-0.00971;+0.00057] |
| rotation | 0.23775 | 0.28195 | 0.28710 | 0.29700 | 0.29013 | -0.04420 [-0.07562;-0.01065] |
| saturation | 0.08958 | 0.07830 | 0.07746 | 0.07572 | 0.07543 | +0.01128 [-0.00341;+0.02692] |
| slow | 0.01876 | 0.01669 | 0.01563 | 0.01739 | 0.01539 | +0.00207 [-0.00694;+0.01016] |
| transition | 0.07714 | 0.00351 | 0.00314 | 0.00379 | 0.00286 | +0.07364 [+0.05905;+0.08944] |

Rotation se dégrade significativement avec 29 champs à la vue mélangée; complexité et ralentissement ne gagnent pas. Escape est très bien distingué par les comparateurs simples. Le gain local de C3 est marqué, mais ce témoin est le franchissement du contrôle au cours de la fenêtre, pas une transition physique démontrée.

### Acquisition scalaire à budget égal : axe isolé vs projection
| Cible | axe1 +29 | projection +29 |
|---|---:|---:|
| bounded | 0.04093 | 0.11155 |
| chaos | 0.17362 | 0.13509 |
| complexity | 0.17001 | 0.24642 |
| escape | 0.00067 | 0.00337 |
| rotation | 0.01079 | 0.28195 |
| saturation | 0.02111 | 0.07830 |
| slow | 0.01258 | 0.01669 |
| transition | 0.00945 | 0.00351 |

Les 81/81 paires exactes axe1 rotation/rotation+expansion cachée possèdent signal et 29 champs identiques malgré des vérités d'expansion opposées. Pour une paire équilibrée, toute prédiction commune p vérifie (p²+(1−p)²)/2≥0,25; l'erreur binaire minimale est 50%. Ce résultat ne dépend pas du modèle logistique. La performance moyenne chaos est inférieure à 0,25 car elle comprend également les trajectoires pleinement expansives, distinctes de ces paires. La projection scalaire mélangée améliore l'axe chaos (−0,03853 de Brier), mais détériore nettement la rotation, la coexistence et le bornage. Un capteur qui aide un axe peut en cacher un autre.

### Neuf transferts entre horizons
Gain Brier simple − +29; positif préférable, non un effet causal.

| Cible | 128->128 | 128->256 | 128->64 | 256->128 | 256->256 | 256->64 | 64->128 | 64->256 | 64->64 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bounded | +0.0295 | +0.0165 | +0.0008 | +0.0220 | +0.0290 | -0.0069 | +0.0034 | +0.0194 | -0.0063 |
| chaos | +0.0645 | +0.0762 | +0.0467 | +0.0194 | +0.0314 | -0.0290 | +0.0963 | +0.1052 | +0.0725 |
| complexity | -0.0122 | -0.0164 | +0.0066 | -0.0235 | -0.0268 | +0.0182 | +0.0106 | +0.0049 | +0.0177 |
| escape | -0.0029 | -0.0028 | -0.0031 | -0.0030 | -0.0027 | -0.0029 | -0.0011 | +0.0006 | -0.0030 |
| rotation | -0.0442 | -0.0535 | -0.0268 | -0.0395 | -0.0687 | -0.0076 | +0.0618 | +0.0612 | +0.0405 |
| saturation | +0.0113 | +0.0216 | -0.0439 | +0.0058 | +0.0342 | -0.0854 | +0.0103 | +0.0090 | -0.0083 |
| slow | +0.0021 | +0.0036 | -0.0001 | -0.0004 | +0.0042 | -0.0016 | -0.0025 | +0.0015 | -0.0008 |
| transition | +0.0736 | +0.0348 | NA | +0.0898 | +0.0482 | NA | NA | NA | NA |

Les 29 champs satisfont le gain minimal dans 5/9 orientations borne dure, 8/9 chaos et 4/4 transition admissible; seulement 3 cibles, G8 échoue. Il n’y a pas neuf cohortes indépendantes.

### Ablations conservées, sans sélection postérieure
Le JSON contient les ablations individuelles, par H4/H8 projection et familles de sources typées, ajout et retrait (toutes les cibles). Voici le meilleur ajout descriptif par cible; il ne constitue pas un nouveau modèle gelé ni une preuve de contribution.

| Cible | Nombre de duels | Meilleur ajout (Brier) |
|---|---:|---|
| bounded | 122 | H4/add/C4 0.11487 |
| chaos | 122 | H8_projection/add/C5 0.14789 |
| complexity | 122 | H4/add/C4 0.20959 |
| escape | 122 | H4/add/C2 0.00019 |
| rotation | 122 | field/add/CorrelationD2 0.21025 |
| saturation | 122 | H4/add/C2 0.07072 |
| slow | 122 | H4/add/C2 0.01731 |
| transition | 122 | H4/add/C2 0.00888 |

## Métrologie de D et référence 4
Sur les 207 groupes à support invariant déclaré (projection n=128, HELD), chaque estimand a sa propre sortie; comparaison conditionnelle à D idéal, sans les déclarer interchangeables.

| Estimand | Disponible / total | MAE vs D | Sens >4 vs D>4 discordant |
|---|---:|---:|---:|
| CorrelationD2 | 207/207 | 2.64748 | 84/207 |
| InformationD1 | 207/207 | 2.72934 | 94/207 |
| LevinaBickel | 207/207 | 2.30874 | 69/207 |
| TwoNN | 205/207 | 2.58724 | 73/205 |
Ridge D (non mesure directe) : base simple MAE 2,26969; +29 MAE 2,17332. Une estimation scalaire ne reconstruit pas automatiquement la dimension latente.

À D=4 et projection n=128, médianes dans les modes à support déclaré :

| Mode | TwoNN | Levina–Bickel | CorrelationD2 | InformationD1 |
|---|---:|---:|---:|---:|
| linfast | 5.6960 | 5.3488 | 4.2625 | 4.2231 |
| linslow | 7.2292 | 5.5520 | 4.2439 | 3.7312 |
| saturation | 5.5271 | 4.9841 | 4.3167 | 4.0141 |
| near | 7.2826 | 4.6120 | 3.7325 | 3.6197 |
| rotation | 2.1304 | 3.5058 | 4.0378 | 3.8336 |
| expanding | 5.4555 | 5.2409 | 4.2425 | 4.3068 |
| mixed | 5.1325 | 5.0833 | 4.3046 | 4.3367 |

À données exactement inchangées, faire varier m entre 2,4,6,8 fait traverser strictement 4 à Levina–Bickel dans 30/35 groupes comparables (85,7 %) et à TwoNN dans 29/34 (85,3 %). Ce phénomène est instrumental. Les portes G5 et G6 échouent : aucune validation de 4 ni de correspondance SAT/CRIT/DIV.

## C7/C8 : nul et qualification
19 substituts par témoin et famille nulle, 4 groupes par mode. Nombre de rejets sur nombre estimable (rang bilatéral exact de résolution 0,05 sous échangeabilité; IAAFT approximatif) :

| Nul / mécanisme | TwoNN | Levina–Bickel | D2 | D1 |
|---|---:|---:|---:|---:|
| iaaft/expanding | 0/4 | 1/4 | 0/4 | 0/4 |
| iaaft/linfast | 0/4 | 0/4 | 0/4 | 1/4 |
| iaaft/rotation | 1/3 | 2/4 | 2/4 | 2/4 |
| perm/expanding | 1/4 | 0/4 | 0/4 | 0/4 |
| perm/linfast | 0/4 | 0/4 | 1/4 | 1/4 |
| perm/rotation | 1/3 | 2/4 | 2/4 | 1/4 |

Sur les 228 IAAFT, erreur spectrale relative médiane 0,00941, maximum 0,03588; permutation médiane 0,19590. InformationD1 rejette encore 1/4 témoin linfast IAAFT, G7 échoue. Inversement les cartes expansives sont rarement rejetées avec ces témoins; rejet du nul ne prouve ni chaos ni absence de chaos.

## Portes gelées
- G1: PASS.
- G2: FAIL.
- G3: FAIL.
- G4: PASS.
- G5: FAIL.
- G6: FAIL.
- G7: FAIL.
- G8: FAIL.

Aucune nouvelle classification physique universelle ni intégration automatique au monolithe. La meilleure piste est de choisir des observables complémentaires en fonction de l’axe à identifier et de garder la possibilité de déclarer le régime non identifiable. Plutôt que déplacer 4, distinguer systématiquement D, d estimé, m, type de réponse, support, et paramètres de contrôle.

## Sensibilité POST-HELD : groupes D1 incohérents
Retrait uniquement des 3 groupes linslow à D=1 dans DEV et 3 HELD, mêmes algorithmes et hyperparamètres, évaluation du ralentissement au méso projection. Aucun seuil, porte ni résultat frozen n'est modifié.
| Modèle | Brier gelé | Brier après retrait |
|---|---:|---:|
| Simple | 0,018755 | 0,017082 |
| +29 | 0,016686 | 0,017168 |
| H4 | 0,015629 | 0,015900 |
| H8 projeté | 0,017390 | 0,017511 |
| Typé | 0,015390 | 0,015213 |

Le faible avantage local des 29 champs n'est plus présent après le retrait. Cette analyse exploratoire ne remplace pas un futur banc correctement préenregistré. Le fichier postheld_sensitivity.json préserve les six groupes concernés et leurs rayons indépendants. 

### Statuts et disponibilité
Les 1 602 batteries principales HELD préservent les 46 458 statuts/champs : 42 098 AVAILABLE_POINT, 194 AVAILABLE_ZERO, 1 602 AVAILABLE_CATEGORY, 2 564 NON_ESTIMABLE. DEV : 41 555 AVAILABLE_POINT, 200 AVAILABLE_ZERO, 1 602 AVAILABLE_CATEGORY, 3 101 NON_ESTIMABLE. Les quatre estimands ont une couverture élevée sur projection méso mais des erreurs fortes envers D; être calculable ne signifie pas être physiquement identifiable. L'ensemble des 4 326 batteries (principales, nulles et sensibilité) représente 125 454 champs avec qualification conservée.

L'audit indépendant post-HELD (`independent_checks.py`) vérifie longueur, D déclaré, partitions, 29 champs, conformité valeur/statut, couverture exacte des 6 vues, rayon spectral par valeurs propres matricielles, batteries nulles et plongements : **107 508 assertions élémentaires conformes**, plus les six incohérences C4 connues, détectées explicitement. Il ne valide aucune loi physique.

## Reproductibilité informatique
Rejeu complet depuis répertoire vierge, mêmes versions et deux workers : DEV et HELD régénérés, modèle et ablations recalculés, figures et sensibilité POST-HELD reproduites. 10/10 fichiers comparés sont strictement identiques (REPLAY.txt). Cela ne constitue pas une nouvelle réserve scientifique. Le ZIP inclut le pré-gel vérifié avant HELD et les fichiers originaux, l'audit séparé et les limites; le moteur reste externe, seul son SHA-256 exact est admis.
