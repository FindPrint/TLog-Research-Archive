# S92-D — Référence 4 face à une vérité de transition indépendante sur un graphe spatial déclaré

## Résultat principal

Les 18 comparaisons de signe TLog sur D, Levina–Bickel ou TwoNN, avec références 2,3,4,5,8 et calibrée, sont exactement à 50 % sur 600 cas réservés équilibrés. Les 37 références essayées sur DEV étaient déjà entièrement ex æquo. Le mécanisme réel de perte locale de stabilité est identifié par sa valeur propre et sa perturbation mesurée, pas par sa dimension. De plus, deux nouvelles familles démontrent que la perte locale de stabilité et le basin après perturbation finie sont deux vérités différentes. Cela constitue un contre-exemple construit à une assimilation universelle de d−4 à un régime, non une réfutation de la valeur 4 dans ses domaines physiques appropriés.

Source exclusivement synthétique, sans nouvelle mesure physique externe. V3.4.0 R2 intacte. Le gel DEV a été sauvegardé à distance (archive D SHA256 73d26e20b0932709838739082aa870f4d2b565f7d1eb2156408011d8f2ea1498), relu à l'octet près dans l'archive combinée avant GO. Aucune réserve utilisée pour ajuster une référence, un modèle, un seuil nul ou une porte.

## 1. Vérité de transition déclarée indépendamment
Considérons un ordre paramètre scalaire par site sur l'hypercube de D axes et 2^D sommets. Le laplacien négatif du graphe simple possède les valeurs propres −2j, j=0…D. L'interaction déclarée vaut κ/b² avec b=L/L₀. La linéarisation à l'équilibre nul donne :

- pour κ>0, mode uniforme dominant et λ=μ;
- pour κ<0, mode damier dominant et λ=μ−2κD/b².

Le seuil μ_c est 0 dans le premier cas et 2κD/b² dans le second. Le signe de la valeur propre dominante λ est une vérité de stabilité locale calculée indépendamment des séries et des 29 estimateurs. Dans le sous-espace invariant uniforme ou damier, les non-linéarités impaires réduisent le modèle à une amplitude réelle a(t). Le DEV utilise λa−a³; les deux nouvelles familles réservées utilisent λa−a⁵ et λa+a³−a⁵. Seul le mode invariant est effectivement simulé numériquement; il ne s'agit pas d'une simulation expérimentale d'un matériau ou de tous ses modes spatiaux. La dimension D est déclarée comme nombre d'axes du graphe, non comme dimension fractale de la dynamique.

DEV : D impairs 1,3,5,7,9, b=1,25;2;4;8;16; deux signes de κ=±0,35; six valeurs de λ=−0,4;−0,12;−0,025;+0,025;+0,12;+0,4. HELD : D pairs 2,4,6,8,10, nouvelles tailles b=1,5;3;6;12;24 et deux mécanismes nouveaux. Chaque combinaison famille,D,b,κ est un monde : 50 mondes DEV, 100 HELD, six cas de signes équilibrés par monde, soit 300/600 réponses. Les 20 000 rééchantillonnages d'incertitude portent sur les mondes, pas les 600 lignes comme observations indépendantes.

Les deux perturbations initiales .015 et .8 produisent des réponses indépendamment bruitées à 96 instants de pas dt=0,12. Les préfixes micro/méso/macro de 32,64,96 observations sont les mêmes trajectoires tronquées, sans accès au suffixe. Leur durée de support n temporel ne devient ni D ni b. La petite perturbation mesure un taux de croissance/retour local; l'expérience de grande perturbation mesure une réponse de bassin distincte. Les nuages uniformes continus indépendants en [0,1]^D sont des sondes géométriques de cet espace déclaré, pas la mesure de la stabilité ni les coordonnées discrètes du graphe.

## 2. Référence 4, dimension estimée et impossibilité d'identification
Pour une famille/D/b/κ donnés, la géométrie indépendante (D, d_LB, d_TwoNN) est identique pour les trois λ négatifs et les trois λ positifs. L'observation de ces seules grandeurs et de n ou b ne contient pas la variable de contrôle μ. Toute décision déterministe fondée exclusivement sur ce paquet d'observation est donc à 50 % dans ce modèle apparié équilibré. C'est un témoin d'alias exact, pas un problème de choix de seuil.

| Mesure utilisée | r=2 | r=3 | r=4 | r=5 | r=8 | r calibré DEV |
|---|---:|---:|---:|---:|---:|---:|
| D déclaré | 50 % | 50 % | 50 % | 50 % | 50 % | 50 % |
| Levina–Bickel | 50 % | 50 % | 50 % | 50 % | 50 % | 50 % |
| TwoNN | 50 % | 50 % | 50 % | 50 % | 50 % | 50 % |

Les 37 valeurs de grille de 1 à 10 par pas 0,25 donnent toutes 50 % DEV pour chacune des trois mesures; conserver 4 est la règle d'ex æquo préétablie, pas une estimation confirmée. Les 18 portes prévues (≥60 % et IC du gain vs hasard strictement positif) échouent avec gain et IC exactement nuls. La référence spatiale exacte D4 rend T_log=(4−4)ln(b)=0 et T_log=(4−4)ln(n)=0 pour toute taille/effectif, tandis que la valeur propre peut être négative, nulle ou positive selon μ et κ. Exemple à D4, b3, κ=−0,35 : μ_c=−0,31111 et λ dominante=0 au contrôle critique. À D4 et κ positif, le seuil est au contraire μ=0 sans changer la dimension.

La métrologie indépendante ne répare pas cette non-identifiabilité:

| Générateur géométrique HELD | LB MAE | TwoNN MAE |
|---|---:|---:|
| 256 points | 0,97242 | 1,15079 |
| 512 points | 0,74107 | 0,75864 |

À D4/n512 LB moyen 3,75743, TwoNN 3,65375, tandis qu'à D10 ils valent 8,36061 et 8,33417. Ces biais de mesure géométrique n'informent pas le signe de λ. Le nombre n=64 du capteur temporel, n=512 du nuage et le rapport b ne sont pas interchangeables.

## 3. Réponse indépendante et transfert vers les nouveaux mécanismes
Le comparateur physique déclaré utilisant μ,κ,D,b et l'équation propre retrouve 600/600 vérités. Ce succès est une cohérence mathématique du mécanisme; le comparateur n'est pas universel.

| Méthode réservée | Micro n32 | Méso n64 | Macro n96 |
|---|---:|---:|---:|
| Signe de croissance mesuré sur la petite perturbation | 598/600 | 600/600 | 600/600 |
| Ridge entraînée DEV sur les descripteurs des deux réponses, cible locale | 350/600 | 450/600 | 450/600 |
| Ridge entraînée DEV, cible de basin après perturbation .8 | 450/600 | 550/600 | 550/600 |

Le classificateur entraîné, plus complexe, utilise les signatures de grande perturbation liées à la forme non linéaire DEV; il généralise mal vers les formes nouvelles même lorsque le taux local mesuré est suffisant. Dans la famille subcritique, la cible locale et la cible d'attraction après perturbation finie divergent dans 100/300 cas (les deux λ négatifs −0,12 et −0,025 ont coexistence de branches). Pour −1/4<λ<0, le seuil instable positif vaut sqrt((1−sqrt(1+4λ))/2); la perturbation .8 dépasse ce seuil et converge vers une branche non nulle alors que l'origine demeure localement stable. La cible de basin est une vérité d'attracteur asymptotique déclarée, pas la simple amplitude terminale finie; la classification l'estime. En méso/macro, Ridge retrouve 300/300 bassins subcritiques mais seulement 200/300 stabilités locales. En quintique, les deux cibles coïncident et Ridge reconnaît 250/300. Ainsi, “stabilité”, “saturation/confinement”, “divergence locale” et “transition après perturbation” ne sont pas des synonymes et peuvent coexister différemment.

## 4. Signatures H8 distinctes sur les quatre régions de λ
Valeurs médianes HELD macro, descripteurs bruts; sans fusion ni moyenne inter-ancres.

| Axe / observable | Stable éloigné | Stable proche | Instable proche | Instable éloigné |
|---|---:|---:|---:|---:|
| C1, grande réponse terminale | 0,08278 | 0,65191 | 0,71540 | 0,92049 |
| C2, rugosité relative | 0,03168 | 0,02349 | 0,02394 | 0,02986 |
| C3, géométrie indépendante LB | 5,25839 | 5,25839 | 5,25839 | 5,25839 |
| C4, taux signé de retour/croissance | −0,25964 | −0,02527 | +0,02545 | +0,26066 |
| C5, entropie ordinale | 0,64191 | 0,98399 | 0,98655 | 0,67924 |
| C6, fraction d'instabilité locale vraie | 0 | 0 | 1 | 1 |

C4 (ralentissement/accélération mesurable) répond localement au changement d'échelle temporelle de récupération, et C1/C2/C5 réagissent partiellement à la structure et à la proximité mais ne donnent pas un signe universel. C3 ne voit pas la transition dans les mesures géométriques indépendantes, comme attendu. C6 : une instabilité locale positive est précisément définie mais **n'est pas une preuve de chaos** dans cette amplitude autonome scalaire. Les noms C1–C6 ci-dessus sont des axes candidats H8, pas une attribution physique établie par les familles historiques de 29 champs. C7 et C8 restent des couches de qualification séparées.

## 5. C7/C8 : modèles nuls, biais caché, impossibilité
Le seuil union C7 = 0,01725878 est gelé à partir du maximum de taux estimé à travers les trois préfixes sur les nuls neutre et stable DEV; aucune recalibration sur les deux nouvelles familles.

| Nul réservé | Alertes sans correction | Wilson supérieur | Porte FPR ≤10 % |
|---|---:|---:|---|
| Neutre λ=0 | 3/100 | 8,45 % | PASSE |
| Stable λ=−0,08 | 0/100 | 3,70 % | PASSE |
| Stable + dérive de gain cachée g=0,18 | 100/100 | 100 % | ÉCHEC |
| Dernier cas, gain indépendant connu et corrigé | 0/100 | 3,70 % | PASSE conditionnelle |

Sur les vraies perturbations réservées, la puissance union vaut 300/300, faux positifs 0/300 parmi les λ négatifs sans dérive. Ce sont des résultats conditionnels au modèle et à la qualification instrumentale, pas une alerte universelle. Quand le gain du capteur varie selon exp(g t), le taux linéarisé observable devient λ+g. Le témoin numérique exact à 1,4×10⁻¹⁷ près compare λ=−0,08,g=0,18 à λ=0,10,g=0 : traces linéarisées indiscernables, mais stabilité opposée. C8 devrait refuser une orientation de gain ou horloge déclarée inconnue et demander une mesure indépendante; il ne peut pas détecter automatiquement un biais caché indiscernable. Ce refus est ici un contrat recommandé, pas une porte C8 opérationnelle du monolithe testée sur capteurs réels. Le gain connu a été soustrait en contrôle conditionnel, jamais estimé à partir des mêmes observations.

## 6. Les 29 champs ciblés et ablations historiques
Le sous-banc n64 comporte 10 cas DEV et 20 cas HELD (λ±0,12, 5 D, b2 puis b3, signe de couplage alterné D; deux familles HELD). Les 29 champs natifs et F3 sont réellement calculés sur la petite perturbation. Les 28 valeurs numériques et leurs masques alimentent les classificateurs; la catégorie spectrale est omise. Les champs non estimables restent absents et l'imputation est une opération d'apprentissage gelée, pas une estimation physique. Sur les 580 champs réservés par moteur, natif : 525 numériques disponibles, 20 catégories, 35 non estimables; F3 : 521, 20, 39. Les comparaisons des 29 seuls et du simple n'ont pas exactement la même acquisition (le simple reçoit aussi la grande perturbation); la comparaison primaire est joint contre simple, avec les mêmes sources acquises, non pure contre joint.

| Représentation | Exactitude HELD | Gain vs simple | IC95 par monde |
|---|---:|---:|---:|
| Simple | 15/20 (75 %) | — | — |
| Natif seul | 18/20 (90 %) | +15 pp | [0;30] pp |
| F3 seul | 13/20 (65 %) | −10 pp | [−30;15] pp |
| Simple+natif | 15/20 | 0 pp | [0;0] |
| Simple+F3 | 15/20 | 0 pp | [0;0] |
| Chacune des ablations F3 historiques C1–C4 | 15/20 | 0 pp | [0;0] |

Aucune porte positive prédéfinie (gain≥5 pp et borne inférieure strictement positive); aucun gain joint répliqué. Le gain natif seul est un signal local à examiner sur de nouvelles familles, avec IC incluant zéro et comparaison d'acquisition différente. Le sous-banc est petit; son meilleur contrôle physique direct reste la pente mesurée. Les scores du modèle réduit ne constituent pas des diagnostics de chaos/criticité ni une validation des familles H8. L'ajout d'axes numériques dérivés du même flux ne constitue pas une nouvelle acquisition.

## Conclusion
La référence universelle ne peut être attribuée par calibration si les variables pertinentes sont indiscernables. La dimension 4 peut être critique pour un mécanisme physique précis, mais une dimension seule ne décide pas du seuil de transition ici. La perte locale de stabilité, l'ampleur après perturbation, et l'instabilité d'un instrument sont des phénomènes séparés. Les prochaines validations doivent comparer des mécanismes réellement observés avec leurs paramètres indépendants, mesurer ou intervenir sur les biais de capteur, et tester séparément proximité de seuil et bassins, sans forcer les signes ni déplacer silencieusement 4. Aucun changement du monolithe ni adoption scientifique recommandé par ce banc synthétique seul.

## Intégrité et reproduction
Les 132 contrôles indépendants d'intégrité, de vérité analytique, d'arithmétique, de qualification et de rejeu passent. Les dix fichiers JSON de DEV et HELD sont régénérés à l'octet près : données temporelles, nuages, seuils, modèles, résultats, et les matrices complètes de batteries ciblées. Le premier script d'audit avait omis le dénominateur de la demi-largeur Wilson; cette simple erreur du contrôle indépendant a été corrigée. Le calcul de Wilson du protocole gelé et l'ensemble des valeurs et portes historiques étaient déjà corrects et sont restés inchangés. Les avertissements de moyenne sur colonnes intégralement manquantes du classificateur ciblé n'ont pas modifié le résultat : ces colonnes reçoivent un masque et sont ensuite éliminées comme constantes sur DEV. Le fonctionnement est conservé pour reproduction. Aucun changement du moteur.
