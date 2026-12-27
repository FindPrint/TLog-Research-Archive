# S70-D — orientations temporelles, acquisition et interactions de classes sur dynamiques contrôlées

**Bilan réservé : 0/4 portes confirmatoires.** Aucune modification du monolithe ni adoption de représentation. Les comparaisons couvrent bien court/intermédiaire/long dans les deux sens (la cible reste toujours FUTURE; pas d'inversion de la flèche du temps et pas d'inférence causale). V3.2.5 R3 e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc intact.

## 1. Protocole prospectif et vérité indépendante

Deux générateurs distincts (dynamique polaire radiale/angulaire et relais cartésien non linéaire), 48 groupes DEV et 48 groupes HELD. Dans chaque phase 2 familles × 4 types de trajectoires × 6 répétitions indépendantes. Aucune consultation de la réserve lors de la définition du protocole ni entraînement après elle. Les catégories nominales de cible sont **confinement imposé, rotation imposée, amplification radiale imposée, transition programmée dans l'horizon**. Elles viennent du coefficient/bascule connus de la dynamique et non d'un estimateur TLog: ne pas les assimiler à C1–C4. Paramètres et métriques du monde latent sont archivés. Un changement de mode peut être programmé mais non encore réalisé au délai considéré; la cible transition n'est donc pas vraie avant l'événement.

Le passé dure 28 s (560 slots à dt=.05 s), l'avenir 16 s. W et H = 4/8/16 s; 18 cellules : neuf avec fenêtres imbriquées au même cutoff, neuf avec fenêtre passée disjointe (4 s récentes, 8 s précédentes, 16 s encore antérieures). Le W court est identique dans les deux plans; compté une seule fois en calcul de batterie, mais figure deux fois pour la moyenne préfixée des deux plans. Les fenêtres disjointes sont plus anciennes pour W moyen/long; l'effet « support » est donc confondu avec la récence, visible et non corrigé par hypothèse. Toutes les cibles sont après t=560; aucune observation future dans les descriptifs. 1 920 assertions de support et vérité recalculée (960 par phase) satisfaites. Deux témoins hors réserve ont exactement le même passé (et bruit capteur) avec des dynamiques forcées différentes après le cutoff : impossibilité d'identifier ces avenirs à partir du passé seul, non preuve générale que tout futur est imprédictible.

A observe x+.40y (gain fixe par groupe + bruit), A2 répète la même projection avec bruit indépendant, B observe y−.10x (autre gain fixe + bruit indépendant). AA2 et AB coûtent chacun 1120 tentatives physiques sur le passé, même cadence et même durée, utilisent 2W lectures par fenêtre. Le nombre de lectures utilisées diffère entre W. Moyenne AB conserve même coût de deux lectures mais perd l'accès séparé aux flux; pas d'addition de grandeurs hétérogènes d'estimateurs. Baselines directes mêmes statistiques simples, covariance, pente radiale/proxy d'incrément croisé pour les deux paires; pas de mesure latente fournie au prédicteur.

1 008 batteries F3 uniques par phase (2 016 total), 29 champs (7/5/6/11; 28 numériques, SpectralRegime catégorielle), m5 tau2, statut par champ conservé. 418 modèles gelés avant HELD : 252 orientations/bras, 32 combinaisons C1–C4, 58 ablations de champ, 56 ablations typed, 8 contrôle cadence, 12 transferts. 19 776 décisions réservées (dont 12 modèles de transfert évalués sur 24 groupes seulement), chacune avec 4 probabilités (79 104 valeurs contrôlées finies et normalisées). Les données brutes, toutes probabilités, types et états non estimables restent inclus. Les algorithmes sont fixés (LR, ET), pas de sélection HELD.

## 2. Les quatre portes gelées

Brier multiclasses = somme des quatre erreurs quadratiques, moyenne sur 18 cellules puis par trajectoire. Les 18 cellules corrélées ne sont pas des groupes indépendants. Bootstrap stratifié par famille, 4 000 tirages; p signes appariés unilatéraux, 9 999 tirages et Holm sur quatre duels. Les signes supposent une symétrie pertinente du nul; aucune garantie générale distribution-free. Gate exige simultanément gain ≥5%, IC delta >0, Holm<.05 et gains positifs dans les deux familles.

| Modèle | Comparaison | Brier base | Brier test | Gain | IC95 delta favorable | Holm | Porte |
|---|---|---:|---:|---:|---|---:|---|
| LR | AA2→AB | .373513 | .354972 | +4,96% | [−.01292,+.04966] | .3867 | non |
| ET | AA2→AB | .365303 | .348451 | +4,61% | [−.00203,+.03574] | .1832 | non |
| LR | AB→AB+29 | .354972 | .399105 | −12,43% | [−.07830,−.01068] | .9926 | non |
| ET | AB→AB+29 | .348451 | .344170 | +1,23% | [−.01272,+.02195] | .6432 | non |

La complémentarité physique va localement dans le bon sens, inférieure au gain minimum et incertaine sur les deux familles. LR AB est légèrement moins bon que AA2 en cartésien (delta −.00239) malgré +.03947 en polaire; ET est positif dans les deux. Ajouter les 29 champs dégrade significativement en sens descriptif (IC entièrement négatif) LR, et améliore faiblement ET sans confirmation, avec signe différent entre familles. Aucune assimilation au seuil 4 ou à un nouvel invariant dynamique.

## 3. Toutes orientations — sans choix après réserve

Brier réservé AA2 simple, AB simple, AB+29 (arrondis). N=imbriqué; D=disjoint. Les horizons sont exprimés en secondes. Une cible plus longue comprend davantage de transitions nouvelles, sa difficulté n'est pas identique à celle d'une cible courte.

| Plan | W→H | AA2 LR | AB LR | AB+29 LR | AA2 ET | AB ET | AB+29 ET |
|---|---|---:|---:|---:|---:|---:|---:|
|N|4→4|.316|.242|.264|.263|.236|.222|
|N|4→8|.418|.367|.420|.390|.372|.338|
|N|4→16|.547|.535|.611|.545|.549|.524|
|N|8→4|.238|.217|.199|.198|.198|.181|
|N|8→8|.401|.369|.424|.347|.311|.351|
|N|8→16|.459|.483|.642|.467|.455|.508|
|N|16→4|.225|.194|.176|.192|.175|.184|
|N|16→8|.356|.334|.364|.367|.334|.336|
|N|16→16|.451|.477|.556|.514|.512|.534|
|D|4→4|.316|.242|.264|.263|.236|.222|
|D|4→8|.418|.367|.420|.390|.372|.338|
|D|4→16|.547|.535|.611|.545|.549|.524|
|D|8→4|.222|.197|.203|.228|.190|.180|
|D|8→8|.344|.378|.380|.373|.342|.327|
|D|8→16|.434|.506|.588|.487|.456|.465|
|D|16→4|.217|.196|.168|.185|.190|.182|
|D|16→8|.371|.336|.387|.342|.339|.323|
|D|16→16|.445|.413|.508|.478|.456|.457|

L'effet dépend de l'orientation, du support, du modèle et de la cible. Les gains locaux 16→4 s ne valident pas rétroactivement une règle générale: 8→16 s peut être pire, et le choix DU meilleur résultat a posteriori constituerait une nouvelle hypothèse. Une orientation inverse W→H ne signifie pas que le futur agit sur le passé.

## 4. Les classes de l'outil et les interactions calculées

Macro Brier des 18 cellules :
| Représentation | LR | ET |
|---|---:|---:|
| AA2 simple | .373513 | .365303 |
| AA2+29 | .384102 | .344706 |
| AB simple | .354972 | .348451 |
| AB+29 | .399105 | .344170 |
| AB+29+contrastes | .441549 | .342230 |
| AB moyenne | .388591 | .353680 |
| AB simple+C4 | .395856 | .346450 |

La moyenne AB est ici moins bonne pour les deux modèles, sans preuve de généralité; le S69-E précédent montrait des effets opposés par modèle. Contrastes déterministes, même estimand apparié, aucune nouvelle acquisition: amélioration ET locale vs AB+29, dégradation LR. Ajouter la classe nul C4 seule ne dépasse pas significativement le comparateur; étudier le retrait est aussi nécessaire.

Tous 16 sous-ensembles au central N8→8 s (bit0=C1, bit1=C2, bit2=C3, bit3=C4) :
| Classe(s) ajoutée(s) au simple AB | LR | ET |
|---|---:|---:|
|aucune|.3687|.3105|
|C1|.4012|.3288|
|C2|.3569|.3465|
|C1+C2|.3862|.3380|
|C3|.4085|.3426|
|C1+C3|.4176|.3171|
|C2+C3|.3687|.3450|
|C1+C2+C3|.3870|.3473|
|C4|.4054|.3104|
|C1+C4|.4131|.3180|
|C2+C4|.4168|.3512|
|C1+C2+C4|.4208|.3392|
|C3+C4|.4389|.3278|
|C1+C3+C4|.4387|.3131|
|C2+C3+C4|.4238|.3252|
|C1+C2+C3+C4|.4238|.3515|

C4 présente un Brier ET presque identique au simple; retrait C4 depuis C1234 rend ET .3473 vs .3515, LR .3870 vs .4238. Un contrôle essentiel : ET donne un terme d'interaction C1+C3 `B13-B1-B3+B0 = −.04374`, apparemment favorable par rapport à l'addition des dégradations isolées, pourtant B13=.3171 reste moins bon que B0=.3105. Ce calcul d'interaction n'est pas une quantité informationnelle additionnelle, et la combinaison ne gagne pas sur le comparateur réel. Les six interactions par paire pour chaque modèle sont incluses dans DESCRIPTIVE.json.

Ablations par ajout ET retrait de chaque champ : 9/29 ajouts individuels LR améliorent Brier par rapport à AB simple, 13/29 retraits améliorent la batterie complète. Regroupements par quantité typed : 8/28 ajouts et 13/28 retraits favorables. Les groupes sont 28 (27 singletons et un duo TwoNN/LevinaBickel «conditional_local_intrinsic_dimension»), donc ne représentent pas 28 preuves indépendantes. Hurst issu conditionnellement de DFA, SpectralDimensionBruteInfo=(5−β)/2, SpectralDimension qualifiée partage la même source spectrale, largeur et pic multifractals proviennent du même fit; les dépendances existent même si types différents. Type F3 CorrelationD2 est une pente de corrélation à échelle finie, pas un plateau natif; PCA95 F3 est une fraction de comptes de composantes, pas le compte natif. Ne pas moyenner les grandeurs comme dimensions commensurables, ne pas confondre typed groups et indépendance. Toutes ablations individuelles et typed, y compris résultats négatifs, sont conservées sans choix post-HELD.

Couverture C4 par support principal : 1 440/1 584 champs disponibles dans chacun des N/D, phases pair 1 438/1 584, impair 1 434/1 584. C1–C3 presque entièrement disponibles; exactes exceptions de C1 aux phases pair/impair. Les valeurs manquantes sont conservées avec statut, pas interprétées comme zéro ni exclues silencieusement.

## 5. Décimation et transfert indépendant de famille

Même intervalle nominal 8 s, pleine W160 dt .05 vs pair/impair n80 dt .1. Les deux phases ont même nombre de mesures utilisées et durée nominale, pas les mêmes points (décalage .05 s), pas d'anti-aliasing. L'acquisition complète a coût identique; pleine vs phases diffèrent en nombre utilisé. Modèles entraînés séparément sur leur support DEV, pas transfert d'une cadence naïvement. Brier N8→8 :
| Phase | AB LR | AB+29 LR | AB ET | AB+29 ET |
|---|---:|---:|---:|---:|
| pleine | .3687 | .4238 | .3105 | .3515 |
| paire | .3467 | .3755 | .3249 | .3116 |
| impaire | .3545 | .3511 | .3555 | .3316 |

Les phases à même n divergent. Pas preuve qu'une décimation soit supérieure en général, ni que même n suffise à rendre les supports identiques. Le gain local ET avec batterie sur phases n'est pas une nouvelle porte confirmatoire.

Transfert N8→8 entre familles, entraînement sur l'une DEV et évaluation sur l'autre HELD (24 groupes par transfert) :
| Train→test | AA2 LR | AB LR | AB+29 LR | AA2 ET | AB ET | AB+29 ET |
|---|---:|---:|---:|---:|---:|---:|
| cartésien→polaire | .4177 | .2899 | .3365 | .3295 | .3337 | .3733 |
| polaire→cartésien | .5826 | .6397 | .5093 | .3618 | .3710 | .3483 |

Le bénéfice AB+29 se renverse en changeant de famille. Préserver les deux sens; ni réentraîner sur la réserve ni proclamer une classe physique à partir du meilleur seul transfert.

## 6. Contrôles sur vérité dynamique / non-identifiabilité

À H16 s, 12 exemples réservés dans chaque classe nominale: confinement médiane .00422 tours absolus et rayon final/initial 1.0154; rotation 5.5552 tours et ratio 1.0058; amplification .7755 tours et ratio 2.0122. Les transitions ont ratio médian .8744 et 2.0470 tours: elles ne désignent pas une hausse de dimension, de stabilité ou une croissance uniforme. À H4 s la transition est rare (4 groupes); H8 s 8, H16 s 12. Cette fréquence change selon le temps effectivement observé et le calendrier connu.

À N16→16, AB simple détecte 0/12 transitions (LR et ET), AB+29 1/12 LR et 0/12 ET. Ces valeurs sont cohérentes avec un événement randomisé sans précurseur annoncé; le témoin alias même passé / différents futurs montre exactement pourquoi une promesse universelle de prédiction d'une rupture serait injustifiée. Aucune optimisation de seuil postérieure au constat.

**Décision** : pas d'adoption; conserver les effets locaux et l'échec des quatre portes. L'information indépendamment acquise, la représentation calculée, la comparabilité temporelle et la vérité dynamique doivent rester distinctes. Les interactions de pertes ne sont pas une démonstration d'information conditionnelle supplémentaire, et les 29 estimands ne sont pas interchangeables.

Audit métrologique complémentaire, sans réentraînement : 29 232 cellules uniques par phase, classes/types constants pour chaque champ et aucune valeur non manquante portant statut non disponible. DEV 27 196 points numériques, 1 028 non estimables, 1 008 catégories; HELD 27 199 points numériques, 1 025 non estimables, 1 008 catégories. Contrôles de statut et type uniquement, ne démontrent pas indépendance, exactitude géométrique ni validité physique.

## 7. Reproductibilité et conservation
Un rejeu complet DEV puis HELD dans un autre processus, mêmes graines et reconstruction indépendante de tous les modèles (sans désérialisation du gel original), donne **9/9 fichiers identiques à l'octet** : deux bruts, deux tables de champs, deux prédictions, plan modèles, registre typed et résumé HELD. Rejeu numérique local, pas réplication indépendante scientifique. Aucun modèle sérialisé dans le ZIP public; le checkpoint privé DEV conserve le fichier joblib et son empreinte, les scripts permettent la reconstruction. Les SHA du gel PROTOCOL/run et du monolithe demeurent exacts. Aucun autre changement d'estimateur ou seuil.
