# S120 — Certificats inverses par question, réseaux signés, métrologie et références conditionnelles

**Auteur de la théorie : TagPrint / FindPrint.** Campagne autorisée le 1er janvier 2027. La formule originale demeure `T_log(n,d)=(d−4)ln(n)`. La V3.6.0 a été conservée à l'octet près ; les travaux de moteur et de recherche sont séparés. Ce dossier ne certifie ni la référence 4 universelle, ni une attribution de classe physique, ni une causalité ou prédiction clinique.

## A — Certificat multi-question dans le même catalogue

[Rapport logiciel A](A/README_S120_A.md). La candidate V3.6.1 est vérifiée à 338/338 autotests intégrés et 22 976 assertions externes de réserve. Le contre-audit externe de 153 385 assertions et 17 contrôles de clarté porte sur le même SHA-256 b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732. Les anciens contrôles S94 (1 581), S95 (418 et 11 natifs), S116 (111 batteries/3 219 champs) et S117 (12 969 assertions) réussissent. Ces contrôles établissent la cohérence logicielle sous les conditions déclarées. La candidate n’est ni une certification physique ni une nouvelle théorie.

L'option expérimentale `certificate_contract` complète la route existante `--inverse-catalog`, également accessible via H8. Elle ne calcule aucune nouvelle dimension et ne remplace pas les 29 champs. Le catalogue fini conserve une borne basse L (témoins robustes exacts) et une borne haute U (hypothèses non réfutées), sans assimiler U à l'ensemble E exact lorsque le budget ou les mesures ne suffisent pas. Il conserve les tuples de labels associés à chaque même hypothèse, au lieu de reconstruire un produit des réponses marginales.

La qualification exige un catalogue complet dans la portée *déclarée*, des observations valides, des prévisions exactes ou des enveloppes externes valides, une faisabilité cartésienne conjointe déclarée, et une déclaration de gel. Le moteur ne vérifie pas que ces hypothèses sont vraies physiquement. Une enveloppe Fast disjointe ne peut exclure qu'en vertu d'une garantie de contenance, tandis qu'une enveloppe chevauchante n'est pas une preuve positive. Les cinq cas logiques sont distingués de l'ancien statut opérationnel de support et du diagnostic Monte-Carlo. MC échantillonne et audite la couverture ; aucun échantillonnage aléatoire n'est une preuve d'existence ou une probabilité a posteriori. Les sorties restent conditionnelles, non causales et non physiques.

[Preuve indépendante de projection et raffinement](README_S120_ROOT_FR.md) : 65 536 configurations, 196 608 projections, 393 216 raffinements, 22 400 unicités conditionnelles avant résolution complète, 19 520 singletons apparents sans témoin. Les projections séparées produisent des couples artificiels dans 18 112 cas. Parmi 225 paires de supports joints, 18 deviennent séparables malgré un recouvrement des deux marginales. La validité d'un contrat interne ne garantit pas l'exhaustivité physique du catalogue.

## B — Réseaux de réponses signées et causalité

[Rapport B](B/README_S120_B.md). 150 mondes appariés, 9 600 requêtes sémantiques, 1 470 batteries F3 uniques ; 29 champs historiques, vues causales de préfixes, familles et combinaisons. Cas amplitude, changement d'ordre à multiensemble constant, autocorrélation ; effets véritables et alias cachés/instrumentaux. Des mesures brutes préservent certains signaux que la normalisation élimine. Sur le flux X multiplié par 2,5, les 116 comparaisons numériques qualifiées ne montrent aucune variation résolue au-delà de 32 ULP (24 indisponibles et cinq comparaisons catégorielles). C'est une invariance du moteur normalisé, non une preuve de dynamique inchangée.

Sous perturbation d'autocorrélation, 48 variations positives et 62 négatives sont résolues sur les positions examinées, alors que les interactions de sens opposés ne sont pas nécessairement indépendantes. Identités Hurst = 2−DFA et dimension spectrale brute = (5−β)/2 : 1 470/1 470. L'égalité du spectre qualifié n'est testable que dans 61/1 470, où les 61 coïncident. Les 174 tests principaux ne franchissent aucune correction Holm (cinq groupes par mécanisme, puissance limitée déclarée). Les gains de famille/estimateur et les cascades ne sont pas confirmés. Aliases observés exactement égaux aux mécanismes directs mais interventions simulées différentes ; ne pas confondre prédiction, association et causalité.

## C — Qualification C8–C10 et coûts d'acquisition

[Rapport C](C/README_S120_C.md). 320 HELD, 64 DEV, 9 216 décisions, 436 842 assertions de contrôle. Rotations légitimes axe fixé / cible, contrôle et flux permutables selon leur contrat : 348 mesures historiques, 1 044 orientations et 348 signes vérifiés. Observation future explicitement refusée.

Sous enveloppes nominales, zéro exclusion du vrai mécanisme, zéro faux certificat dans les 32 256 contrôles par question. Avec intervention disponible et plafond 480 unités déclarées (calcul de planification et acquisitions inclus), les politiques fixe/aléatoire/contextuelle/minimax identifient les dynamiques 36/38/31/12 sur 40, à coûts moyens 403,925/380,775/368,825/433,675. L'adaptation n'est donc pas nécessairement préférable. Au plafond 960 le minimax identifie correctement 40/40 nominales, mais sous échange caché du capteur il fournit 25/40 faux singletons et n'en conserve que 15/40 vrais ; au plafond 480 il n'avait aucun faux singleton par abstention. L'amélioration apparente par acquisition supplémentaire est conditionnelle à sa qualité. La cadence, les rôles et les unités doivent rester déclarés ; le budget est une mesure d'opérations, pas une preuve de coût financier ou de vitesse réelle.

## D — Dimension spatiale, transport et dimension spectrale

[Rapport D](D/README_S120_D.md). Sur une diffusion fractionnaire sur grille, D=1…5 et transport z=1,25/1,5/2, 15 conditions et 5 760 paires indépendantes. Le modèle spécifique R=z (rencontres synchrones) ou R=2z (intersections asynchrones) obtient respectivement des MAE log réservées moyennes 0,055141 et 0,082764. La meilleure référence spatiale fixe atteint 0,076005 et 0,297088 ; z estimé par un échantillon de transport indépendant donne 0,056707 et 0,091814. Le résultat synchronique local pour z=1,25 favorise R1 et non R1,25 ; il est conservé. Les noyaux analytiques indépendants sont également de forts comparateurs. La quadrature initiale a refusé z=1,25 et son complément transformé qualifie les 15 conditions à la même tolérance, avec écarts empiriques non nuls conservés.

Sur les mêmes trajectoires D4,z1,5, projection et enveloppement torique changent fortement les croisements observés. 256 batteries distinctes et 7 424 champs typés ; aucune dimension spatiale physique certifiée par les champs. L'estimation indépendante directe de la loi de retour spectral n'est qualifiée que dans 2/15 conditions, malgré l'identité analytique. Ces limites empêchent de proclamer une validation empirique générale de 4.

[Identité analytique indépendante](README_S120_SCALING_FR.md) : une famille de noyaux autosemblables de retour p_t(0)∝t^{-d_s/2} conduit à une référence spectrale R=2m/(k−1) pour le produit de k densités et m temps indépendants comparables. **Deux marches, deux temps : R=4 spectral ; deux marches, un temps : R=2 spectral.** Le log-ratio des intensités en ce cas asynchrone est exactement −½(d_s−4)ln(b). La référence spatiale équivalente dépend de z. Les 90 cas gaussiens (D=1…10, k=2…4 et 1≤m≤k) vérifient à 8,33×10⁻¹⁵ près la relation d'échelle, après qualification numérique R1 ; 2 070 assertions. Ne pas assimiler b (rapport d'échelle) au nombre de mesures n, la dimension spectrale aux 29 champs, ni ces intégrales à toutes les collisions physiques.

## Le spatial est transversal, pas une classe imposée

| Couche | Question pertinente pour le spatial |
|---|---|
| C1 confinement | Bornes, extension, fuite, retour |
| C2 saturation-rugosité | Texture géométrique, surfaces et trajectoires |
| C3 criticité-transition | Géométrie, dimension effective, transition |
| C4 criticité-ralentissement | Temps et longueur de récupération, propagation |
| C5 complexité | Structure multi-échelle, interactions |
| C6 chaos | Instabilité et dynamique spatio-temporelle |
| C7 nuls | Nulls appropriés au support et à la dépendance |
| C8 observabilité | Projection, identifiabilité, reconstruction |
| C9 métrologie (rôle candidat) | Unités, résolution, incertitude, support |
| C10 acquisition (rôle candidat) | Flux supplémentaire, cadence, transfert |

Cette table est une lecture méthodologique : C1–C8 restent l'architecture principale ; C9 et C10 sont des rôles candidats de qualification, pas de nouvelles classes physiques validées. Dimension spatiale D, dimension spectrale d_s, plongement m et nombre de champs restent séparés.

## Contrôle et conservation

Le moteur antérieur, les seuils et familles historiques restent disponibles. Les simulations et scripts ne sont pas intégrés au cœur logiciel. Les rapports négatifs, refus, revisions numériques et audits sont conservés. Les données sont exclusivement synthétiques dans S120, aucune donnée réelle individuelle ou tierce n'a été collectée ; les fichiers de simulation sources et calculs détaillés figurent dans le ZIP de preuves pour reproduction. Aucune extrapolation à un domaine absent.

Voir [contrôles indépendants](INDEPENDENT_REVIEW_FR.md), [rejeu](REPLAY_FR.md), [graphique](comparison.png) et [archives](ASSETS.md).
