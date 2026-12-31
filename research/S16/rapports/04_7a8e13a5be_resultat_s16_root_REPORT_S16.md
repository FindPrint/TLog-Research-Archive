# F25-S16 — Dynamique des contradictions : persistance, transport et interactions
**TLog V2.5.0 expérimental — TagPrint / Zackary Drasse-Ménard**

La théorie et le noyau S15 sont gelés, conservés octet pour octet. Cette nouvelle campagne teste la représentation des relations et leur dynamique, non l'adoption d'une cinquième classe ou la validation universelle de T_log. Les quatre classes SAT/CRIT/DIV/NULL sont conservées. C4 dimension spectrale qualifiée n'est jamais remplacée silencieusement par Hurst ni par un profil de témoins. Les cas N/A sont préservés.

## A. Information d'ordre supérieur — témoin mathématique et statistique
Construction indépendante à k=3 et k=4 variables binaires ±1. L'état de référence est uniforme sur les 2^k vecteurs. Dans l'alternative, probabilité de produit +1 = 0,85 et −1 = 0,15, répartie uniformément au sein des deux parités. La moyenne du produit conjoint passe de 0 à 0,7. **Toutes les marginales propres**, jusqu'à k−1 variables, sont identiques exactement dans les deux lois (énumération avec fractions rationnelles : 18 cellules pour k3, 64 pour k4). Les fréquences observées sur des échantillons finis ne sont pas forcément identiques.

La présence d'une relation à quatre variables n'est pas démontrable à partir de tous les moments ou marginales d'ordre ≤3 seuls. Ce témoin est une construction connue de type parité, non une découverte physique ni une identification des classes C1–C4. Le score conjoint utilise néanmoins les mêmes observations synchrones, sans capteur supplémentaire.

Calibration indépendante de deux scores par k: maximum de |moyenne du produit| des sous-ensembles propres contre |moyenne du produit des k variables|. 512 trajectoires nulles de calibration par ordre, 8 époques ×64 observations, seuil sur maximum de la trajectoire au quantile supérieur 95%, dépassement strict. 256 nouvelles trajectoires par condition et ordre. Changement temporaire aux époques 3–4, durable aux époques 3–7 (indexation de 0 à 7). Seuils figés. Bruit séparé : retournements indépendants de chaque bit à probabilité 0,12.

### Résultats k=4
| Condition | Au moins une alerte, produit complet | Au moins une alerte, ordres propres |
|---|---:|---:|
| Null | 5/256 | 8/256 |
| Relation temporaire | 256/256 | 8/256 |
| Relation durable | 256/256 | 7/256 |
| Temporaire + bruit | 78/256 | 4/256 |
| Durable + bruit | 138/256 | 8/256 |

Pendant la véritable période active, 256/256 détectés pour les deux alternatives sans bruit; sous bruit, 70/256 temporaires et 71/256 durables dans les deux premières époques actives; pour la relation durable bruitée, 97/256 ont une alerte dans les époques 5–7. Après la fin de la relation temporaire sans bruit, seulement 1/256 a encore une alerte, contre 256/256 pour la relation durable. Les quatre variables étant synchrones, la relation recherchée est accessible; le bruit indépendant de chaque bit réduit la moyenne du produit d'un facteur (1−2p)^4 = 0,76^4, et réduit la puissance.

k=3 : 256/256 temporaires et durables sans bruit, contre 10/256 et 4/256 pour les scores d'ordre propre. Avec bruit, produit complet 156/256 et 229/256. Après le pulse, 6/256 vs 256/256 sans bruit.

**Limite d'identifiabilité :** données observées de la relation physique temporaire/durable reproduites byte-identiquement sous un mécanisme corrélé de retournement instrumental de la dernière variable alors que la parité latente reste uniforme. Le résultat est donc une détection de relation conjointe, pas une attribution physique/instrumentale ni une preuve de causalité. L'alias est vérifié par reconstruction explicite et empreintes des données latentes/observées. Les contrôles instrumentaux ne sont pas de nouvelles trajectoires indépendantes; ce sont des paires identiques par construction.

Rejeu 3/3 fichiers à l'octet (brutes compressées, résumé, registre SHA) et preuve d'alias également exacte. Scripts et données intégrés.

## B. Ising classique : échantillonnage et support réellement séparés
Matrice de transfert exacte pour bandes infinies de largeur périodique finie, W4/W6 développement, W7/W8 réservées. Six flux, 196 scans orientés, 148 fenêtres physiques demandées (144 admissibles × six flux = 864 batteries, 4 supports de bord N/A). Référence Tc≈2,269185 de la limite thermodynamique; ni la bande finie ni le balayage T ne sont une trajectoire dynamique. Erreur énergie/dérivée log valeur propre ≤7,424e−9. Pic Cv W7/8 : écart à Tc 0,01997/0,01997, seuil global natif 0,03520/0,02504, local 0,22886/0,18754.

**Expérience essentielle :** mêmes bornes de température, n25 exactement imbriqué dans n49; grille d49 densifiée avec n et support inchangés.

| Grille même support (held W7/W8) | Transitions | Conflit ancres C1–C3 | Conflit profils 4 classes | Persistance conflit /60 |
|---|---:|---:|---:|---:|
| u49 | 72 | 58 | 71 | 59 |
| u25 | 72 | 58 | 66 | 52 |
| d49 | 72 | 64 | 56 | 34 |

Directions de profils conservées 176/288 u25/u49, 177/288 d49/u49. Pour les ancres disponibles 183/216 et 149/216. Ces comparaisons sont descriptives, fenêtres corrélées. C4 spectrale 0/84 sur les fenêtres u49 réservées autour de Tc; profil C4 des témoins distinct. 20/35 calibrages valides. 15 sous-ensembles et retraits natifs/descriptifs calculés. Sur des courbes loin de Tc, d_rapide 9,73–51,85 et T_log 22,31–186,24; les quatre diagnostics ne valident pas un régime physique.

F1/F2 six cas, B9/9/9 stress off : W4 énergie, n49 d≈0,89965 (SAT) et n25 d≈188,673 (DIV); W8 réservée n49 d≈1,33913 (SAT) et n25 d≈78,2202 (DIV). **Même courbe et même support.** Les deux cas n25 sont refusés par F2 (insufficient_data); n49 deux pas de plateau et deux indéterminés. La décomposition Delta T est vérifiée (erreur ≤5,69e−14); ce changement provient aussi de d et pas du seul logarithme. Même n et support, redistribution de grille : terme dimension médian absolu 93,679, terme ln(n)=0. Une interpolation induisant une erreur physique minime peut modifier un z calibré jusqu'à 6,206, médiane 9,76e−5 sur 226 champs.

Rejeu physique exact; 196 axes recalculés; six sorties seconde exécution exactes, une batterie native recalculée et 863 relues des checkpoints. F1/F2 six calculs, replay indépendant direct d'un cas exact. Toutes preuves conservées. Pas de nouveau régime.

## C. Transport temporel de la cartographie S15 (aucun réajustement)
80 enregistrements appariés dérivés de seulement huit blocs de nouvelles graines (quatre AR1, quatre AR2). 512 points, changement temporaire 192–319 ou durable à partir de 192, mêmes innovations dans un bloc. Coefficients changés (stables avant et après : AR1 .58→.98; AR2 (.5,−.2)→(1.3,−.4) racines .8 et .5), gain ×2,5, bruit de mesure additionnel Student, contrôles stable et instable inchangé. Correction algébrique documentée avant lecture des résultats : l'intervention AR2 est stable, ce n'est pas une bifurcation. 16 paires changement d'amplitude latent vs gain de mesure donnent exactement les mêmes mesures mais des latentes différentes.

Fenêtres n64 et n128, pas64, disponibilité à la dernière mesure. 1 200 vues ; **528 fenêtres distinctes** après déduplication exacte des octets, mapping intégral conservé. Branches hypothèses identiques ne multiplient pas les unités indépendantes. 29 champs + quatre diagnostics, quatre ancres natives et tous les retraits des 29 champs. Les **1 056 modèles directionnels par longueur** sont ceux de S15, SHA d3b196a831ec997db35cf41e5cec4ded0f596fa0acf79bfe77fe1157a3f90e1c, sans calibration nouvelle. 557 568 relations prévues sur les fenêtres distinctes, 472 663 résidus/surprises, 453 859 résidus signés disponibles. En rétablissant le mapping complet : 1 018 770 résidus signés et 33 289 dépassements descriptifs de |z|≥3, dont des réutilisations exactes. C4 spectrale présente sur 192/1 200 vues. Les 16 couples orientés de classes (incluant intra-classe) et 15 sous-ensembles sont tabulés avec supports, signes, nouveautés, disparitions et persistance. Pas de causalité déduite d'une orientation de régression ni de propagation énergétique.

### Persistance et limites
Médiane des fractions d'alertes signées sur les huit blocs, fenêtres n128, disponibles aux échantillons 127,191,255,319,383,447,511 :

| Mécanisme | Avant (191) | Apparition (255) | Pendant (319) | Après pulse (383) | Tardif (511) |
|---|---:|---:|---:|---:|---:|
| Stable | 0,60% | 0,42% | 0,48% | 0,36% | 0,54% |
| Coefficient temporaire | 0,60% | 5,77% | 3,17% | 1,80% | 0,54% |
| Coefficient durable | 0,60% | 5,77% | 3,17% | 6,29% | 7,56% |
| Gain temporaire | 0,60% | 5,71% | 0,48% | 1,86% | 0,54% |
| Gain durable | 0,60% | 5,71% | 0,48% | 0,36% | 0,54% |
| Bruit temporaire | 0,60% | 7,99% | 3,47% | 7,72% | 0,54% |
| Bruit durable | 0,60% | 7,99% | 3,47% | 0,66% | 0,96% |
| Instable inchangé | 10,21% | 15,49% | 17,30% | 20,50% | 29,58% |

**Interprétation :** sur ce banc, à calibrage ancien inchangé, une modification de coefficient durable persiste nettement plus qu'une temporaire. Le simple gain durable ne maintient pas ce profil de contradictions, probablement parce que des estimateurs sont invariants à l'échelle dans une fenêtre de gain uniforme; les médianes n64 du gain et du stable sont identiques à la précision publiée. L'apparition ou la disparition d'un défaut de mesure peut créer un pic tout aussi important qu'une transition physique. Le contrôle instable sans modification de paramètre a le signal le plus persistant : la persistance n'est donc pas une preuve de transition. À n64, les différences sont beaucoup plus faibles (coeff durable tardif 2,65%, temporaire 0,84%, stable 0,84%, instable inchangé 23,89%).

Sur les fenêtres adjacentes n128 dont l'origine est disponible depuis l'échantillon 319, les dépassements du même signe persistent sur 345/21 199 relations signées communes pour coefficient durable, 60/20 260 temporaire, 30/20 040 gain durable, 148/20 040 bruit durable, et 3 435/21 030 pour instable inchangé. Ces comptes ne sont pas des événements IID, ni un test de significativité. La disponibilité varie selon les profils. Le retour sous le seuil et les changements de signe sont conservés pour chaque mécanisme et chaque orientation.

T_log : 560 paires mêmes fins de fenêtre n64/n128, deux inversions strictes de signe, toutes expliquées par le franchissement de 4 de d; erreur max de l'identité de décomposition 3,997e−15. F2 natif 4 cas préspécifiés à B3/3/3, stress actif, quatre pas de plateau (F1 quatre saturation). Les autres F2 approfondis ne sont pas exécutés sur chacune des 528 fenêtres; budget explicitement limité. Le résultat F1 calculé à partir de la même batterie est comparé au mode natif direct lors du rejeu.

## D. Ising quantique : durée physique et durée instrumentale appariées
TFIM ouvert L6/L8 développement, L10/L12 réservées et intensité physique tenue à part; même état fondamental initial g0=1,8. 56 scénarios ×257 instants sur t=0..24, deux bases stationnaire et intra-phase. Impulsion physique t7,5–12 ou soutenue; gain instrumental +25% et bruit additif .12 mêmes durées et mêmes systèmes latents. 24 intégrations latentes effectives, norme ≤6,38e−13 d'erreur, conservation intra-segment énergie ≤1,05e−11, résidu initial ≤1,15e−10. Le retour de H après une impulsion ne ramène pas forcément l'état à celui qu'il aurait sans intervention. Ne pas assimiler une quench à une transition thermodynamique.

3 360 scans physiques orientés, 2 448 évaluables, 912 N/A. 254/254 fenêtres natives uniques, 464/464 mappings; 240 fenêtres principales dont 120 réservées. 4 040/6 720 champs numériques disponibles et 689/960 diagnostics, C4 native 1/120 DEV et 0/120 HELD, profil C4 témoin 92/120 chacun. 4 040 suppressions natives avec ancre recalculée, 185 pertes de support, 639 changements du maximum des contrastes communs; 4 032 retraits de profils exploratoires. Sept voies strictes B3/3/3 stress désactivé, un pré stationnaire gardé non résolu, six résolues pas de plateau. Les différences de valeurs du profil ne sont pas des dimensions physiques.

Sur les bases intra-phase réservées, médiane absolue des différences de profils par rapport à une trace baseline appariée (16 valeurs flux×classe×taille, non IID) :

| Condition | Pendant | Post | Tardif |
|---|---:|---:|---:|
| Impulsion physique | .342 | .262 | .084 |
| Physique soutenu | .342 | .330 | .147 |
| Gain temporaire | 0 | 0 | 0 |
| Gain soutenu | ~0 | ~0 | ~0 |
| Bruit temporaire | .882 | 0 | 0 |
| Bruit soutenu | .882 | 1.082 | 1.073 |

Le gain multiplicatif réel dans l'instrument ne déclenche pratiquement aucune différence de profil (maximum ≈8e−15). Le bruit artificiel produit des divergences plus fortes et durables que la modification de l'état latent dans ce banc. La persistance ne localise donc pas à elle seule une structure physique. Sur baseline stationnaire, la comparaison de profils est indisponible (pas zéro). Les comparateurs simples d'amplitude, appariés et non appariés, et résidu du gain atteignent déjà AUROC 1 sur physique vs instrument, pour les conditions de ce banc synthétique. Il n'y a pas de marge pour démontrer une supériorité de la batterie; un stress secondaire plus difficile a été préparé mais non exécuté. Pas de nouvelle phase, ni DQPT ni intrication démontrée.

Audit physique et mutation held PASS; 21/21 fenêtres et 4 scénarios/240 axes rejoués exactement, dérivés SHA identiques; correction sémantique d'export N/A documentée et rejouée, pas de modification des calculs. Le replay ne recalcule pas les 254 fenêtres ni toutes les simulations.

### Audit du transport
Les deux partitions exécutées couvrent 528/528 clés distinctes : checkpoint principal 380, partition terminale 168, 20 doublons recalculés identiques. Arrêt explicite code130 du premier calcul redondant au checkpoint, aucune tâche restante grâce à la couverture complète de la partition secondaire. 557 568 relations recalculées depuis les profils préservés et modèle S15 identiques, 61 248 recompositions d'ancres leave-one-out exactes. 20 profils natifs distincts recalculés et F1 directe identique. 1 200 mutations suffixes après frontière de disponibilité ne changent pas les octets de la fenêtre accessible. Données des huit blocs régénérées exactes, seize alias vérifiés. Résumés et deux dérivés directionnels/Tlog rejoués à l'identique. Le rejeu cache ne constitue pas le recalcul natif de toutes les 528 batteries.
Les quatre sorties F2 du transport ont également été recalculées indépendamment et sont identiques à l'octet; preuve `transport/final_resultats/f2_replay.json`. Ce rejeu exact à petit budget valide la reproductibilité numérique, pas la puissance confirmatoire.

## E. Test indépendant de fiabilité par horizons
96 cas indépendants (36 entraînement, 12 calibration, 48 réservés dont 24 défauts A instrumentaux) quatre familles, deux familles entièrement réservées. 12 rôles avec perturbations temporaires (une époque) et durables (trois époques), dérive et instabilité inchangée. Quatre époques disjointes n64, deux capteurs synchrones, 800 batteries natives dont quatre paires d'ambiguïté. Trois horizons de score disponibles après les préfixes 2, 3, 4 époques, alignement connu (pas localisation aveugle d'une rupture), aucune lecture de l'avenir dans un modèle de préfixe. Défaut A injecté, pas stabilité. Calibrage et modèles scellés après développement; reprise de 3 à 5 workers pour calcul réservé, verrou byte-identique non réécrit. 8/8/81 variantes par horizon (dont final toutes les 15 combinaisons, 29 ajouts, 29 retraits, C4 indirecte, d/T, interactions 3/4 classes et signatures temporelles), mêmes capteurs/données, comparateurs simples dotés des mêmes possibilités temporelles.

| Brier (plus bas = mieux) | Après onset | Deuxième époque post | Troisième époque post |
|---|---:|---:|---:|
| Référence simple | .168473 | .164742 | .168704 |
| Profil brut complet | .293739 | .312816 | .311332 |
| Contradictions temporelles | .409126 | .378833 | .288386 |
| Profil brut + contradictions | .434685 | .389683 | .292480 |

L'ajout de la dynamique des contradictions rapproche le profil enrichi du profil brut au dernier horizon, mais le contraste prescrit reste non concluant : Delta Brier combiné − brut = −0,018852, IC97,5% [−0,125004 ; +0,089182]. Le contraste combiné − simple = +0,123776, IC97,5% [+0,001314 ; +0,239555], défavorable. Aucun critère principal d'adoption satisfait. Au dernier horizon, seuils gelés : référence 7 erreurs / 27 décisions, brut 13/31, combiné 12/31; à couverture égale rétrospective 24 décisions, 7, 10, 9 erreurs respectivement. La persistance permet parfois de mieux représenter un profil complexe, mais elle n'établit pas de valeur prédictive supplémentaire face à la référence.

C4 indirecte Brier .267332 final (8/24 égal), C1–C3 .265704 (8/24). d et T à n64 fixe : scores pratiquement identiques aux trois horizons (écart maximal ≈9,5e−11), inversion numérique de formule ≤4,44e−16. Le modèle d/T à dernier horizon Brier .157346, 5 erreurs/24 à couverture égale, comparé .168704 et 7/24 pour base, léger signal exploratoire à confirmer indépendamment, pas test principal ni preuve d'un effet supplémentaire du logarithme. Quatre paires d'ambiguïté physique/gain commun rigoureusement identiques en mesures, vérités opposées et scores identiques pour tous modèles et horizons; erreur minimale 50% pour décision binaire déterministe sur ces paires équilibrées.

Le banc est synthétique, petit et à familles tenues à part; ne pas le convertir en détecteur universel. La classe de référence témoin n'est pas l'ancre spectrale physique. Toutes indisponibilités et ablations sont conservées.
Six des 29 ajouts individuels améliorent localement Brier par rapport à la base (meilleur LocalPCA −0,03070), trois des 29 retraits améliorent par rapport au combiné (meilleur retrait SpectralDimension −0,03635). Ce sont des comparaisons exploratoires multiples, ni sélection ni adoption. Brier par durée temporaire/durable base .18070/.22235, combiné .30669/.28961; contrôles .00461→.26412, indiquant un problème de transfert. Rejeu cache des 100 dossiers, 800 batteries et 97 modèles par horizons (8+8+81), fits/seuils/scores/métriques exacts, régénération brute, empoisonnement de vérité held et mutation des suffixes aux horizons 1/2 exacts, ambiguïtés exactes. Pas de second recalcul des 800 batteries.

## F. Décision scientifique
1. Le témoin d'ordre quatre démontre mathématiquement et numériquement qu'une relation conjointe peut rester invisible à tous les ordres inférieurs. Il justifie des interactions synchronisées explicites (pas une addition de quatre résumés), mais ne prouve pas une correspondance avec C1–C4 ni une découverte physique.
2. Le transport S15→S16 sans recalibrage confirme descriptivement que la durée des contradictions est informative sur certains changements de coefficient. La persistance n'est ni nécessaire ni suffisante pour reconnaître une transition. Des artefacts de mesure, une instabilité inchangée ou une simple grille d'observation peuvent produire des profils semblables; un changement de gain peut être invisible.
3. Les modèles enrichis demeurent inférieurs à la référence simple sur le test indépendant. Aucun seuil, pondération, nouvelle classe, détecteur ou effet du facteur logarithmique adopté.
4. La couche relationnelle reste utile comme loupe exploratoire, avec supports, disponibilité, direction, durée et incertitude. Elle n'ajoute pas par elle-même de nouvelle information conditionnellement au registre complet qui la définit. La représentation de l'ordre supérieur peut rendre observable une information que les résumés marginaux perdent.
5. Prochaine étape recommandée : avant de continuer à augmenter les combinaisons, réaliser un banc d'interventions à vérité indépendante : capteurs complémentaires synchronisés, action instrumentale connue, mesure indépendante de la dynamique, contrôle de la grille et du temps physique. Pré-geler une mesure conjointe de résidus (incluant interactions d'ordre supérieur, persistence et calibration), tester sa valeur au-delà des profils bruts et des contrôles simples avec budget égal. Examiner séparément le petit signal exploratoire d/T, sans supposer le logarithme utile et sans modifier S16. Une vraie validation empirique indépendante est plus informative qu'une nouvelle optimisation de ce banc.
6. Les quatre classes et les 29 champs historiques sont préservés; C4 spectrale n'est jamais imputée. Tous résultats positifs, négatifs, absents, codes, calibrages et preuves sont dans le monolithe unique. Aucune publication externe.
