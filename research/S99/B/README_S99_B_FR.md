# S99-B — Mesurer un couplage, tester un flot : duel multitailles Ising 2D à 5D

## Verdict

**Une décroissance logarithmique locale est plausible pour le couplage critique 4D, mais le flot scalaire partagé avec référence 4 n'est pas validé par ce banc.** Le modèle marginal de Bernoulli améliore descriptivement une constante et une puissance libre à D=4, sans surpasser une autre correction logarithmique; l'incertitude par chaînes empêche d'en certifier le gain. Le flot commun fixé à R=4 perd face aux concurrents qui permettent une dépendance plus souple à la dimension. L'estimation de R libre atteint une frontière numérique: aucun nouveau R physique n'est adopté, la théorie et V3.4.2 restent intactes.

## Mesure indépendante et protocole

S99-A fournit les moyennes de moments par chaîne de 48 cellules (D, L, β/βc), soit 192 chaînes indépendantes de Monte-Carlo. Il s'agit d'une simulation physique de l'Ising classique périodique, non d'une mesure de laboratoire. D est connu par construction, sans les estimateurs TLog. La définition de couplage de taille finie est:

- S(0)=N⟨m²⟩, N=L^D et m=M/N;
- ξ_L=[S(0)/S(k_min)−1]^(1/2)/(2 sin(π/L));
- U_L=1−⟨m⁴⟩/(3⟨m²⟩²);
- g4(L)=3(L/ξ_L)^D U_L.

On exploite ici ce couplage adimensionnel, et non T_log ou une dimension estimée par le pipeline. Les moyennes d'ensemble sont celles de moments physiques, pas une moyenne des 29 dimensions. Le calcul B vérifie les g4 d'A indépendamment à partir des moments de toutes les quatre chaînes. Il respecte les portes A de convergence ESS, split-Rhat, résolution du couplage et bootstrap; il refuse une cellule si A la refuse. Trois cellules chaudes non qualifiées: D5 L6, D4 L10, D5 L7, aucune analyse confirmation de la chaleur. Les 48 cellules sont conservées, dont 45 qualifiées par A.

Les tailles sont ordonnées D2 (8,12,16,20), D3 (6,8,10,12), D4 (4,6,8,10), D5 (4,5,6,7). Chaque comparaison utilise exactement la plus petite taille DEV comme point d'ancrage L0, u0. DEV sert au diagnostic CAL; la décision fixée d'avance refit sur DEV+CAL, puis HELD plus grande taille est prédite par le modèle gelé. Aucune taille ni référence ajustée à HELD. Le rééchantillonnage (100 répétitions par analyse admise) tire les chaînes complètes avec remise par cellule, reconstruit les moments et les g4, et conserve les mêmes tirages entre comparateurs pour les différences d'erreur. La MAE en ln u est la métrique principale. Les données simulées ne constituent pas quatre cohortes physiques; il n'y a qu'une taille HELD par D. Les intervalles percentile sont descriptifs, conditionnels au générateur et à ces tailles; ils reflètent les chaînes, pas la variabilité des systèmes ni les erreurs de modèle.

On ne permute pas les D entre trajectoires : tailles, βc et physique changent simultanément, donc la supposée échangeabilité serait invalide. Les trois β/βc=0,97, 1, 1,03 sont analysés séparément. Les prédictions HELD sont sur une taille nouvelle de chaque D, pas sur un D nouveau.

## Test 1 : marginalité à D=4

Le modèle local testé est du/dℓ = k u−a u², ℓ=ln(L/L0); à D=R=4, k=0, la solution est 1/u=1/u0+aℓ. Le coefficient a≥0 est appris sur deux tailles non-ancres DEV/CAL. Contrôles: constante u0, puissance libre u=u0 e^(kℓ), correction logarithmique libre u=u0(ln L/ln L0)^p, ainsi que a signé, le dénominateur devant rester positif sur le domaine déclaré. Résultat réel du banc critique:

| L | ξ_L | g4 | IC95 g4 (A) |
|---:|---:|---:|---:|
|4|2,418|8,82631|[8,303 ; 9,596]|
|6|3,889|6,65950|[6,449 ; 6,815]|
|8|5,194|6,13626|[5,759 ; 6,570]|
|10 (HELD)|6,550|5,91287|[4,952 ; 6,988]|

a=0,07756, IC percentile bootstrap [0,05945 ; 0,09587]; solution positive, coefficient qualifié localement. Les résultats HELD (plus petit MAE log préférable):

| Modèle | critique β/βc=1 | froid β/βc=1,03 |
|---|---:|---:|
| Constante | 0,400606 | 4,056567 |
| Puissance libre | 0,119723 | **0,558410** |
| Marginale Bernoulli a≥0 | 0,086292 | 1,495327 |
| Correction log libre | **0,083520** | 0,824891 |

À critique, gain de marginale contre constante (MAE concurrent − MAE marginale) = +0,31431, IC95 apparié [−0,00792 ; 0,52760]. Contre puissance +0,03343 [−0,03351 ; 0,04984]. Contre log libre −0,00277 [−0,00736 ; 0,00707]. **Aucun des trois gains n'est confirmé par le critère gelé** (gain nominal ≥10% et IC strictement positif), malgré a local positif. L'intervalle A sur HELD est large et rend cette conclusion prudente. Froid: la puissance gagne nettement; cette sensibilité montre que confondre les températures est dangereux. À D fixe, aucun R n'est estimable conjointement à s. Le témoin algébrique indépendant confirme que toutes les paires R,s ayant s(R−D) identique produisent rigoureusement le même flot (écart vérifié zéro).

## Test 2 : même flot scalaire sur D=2,3,4,5

Clairement, un couplage adimensionnel de taille finie n'est pas nécessairement l'observable de flot d'une EDO scalaire universelle. Le modèle suppose a,s partagés et k=s(R−D). Toutes les références candidates énumérées ont exactement la même procédure d'apprentissage, les mêmes ancrages et cellules HELD. Des compétiteurs plus flexibles sont des diagnostics d'erreur de forme, pas une preuve de mécanisme. L'erreur long-terme véritable n'est pas observée (seulement extrapolation sur une taille supplémentaire).

| Modèle | MAE log HELD critique | froid |
|---|---:|---:|
| Constante | 0,319220 | 2,709014 |
| Bernoulli R=2 | 0,153046 | 0,526262 |
| Bernoulli R=3 | 0,176109 | 0,560327 |
| Bernoulli R=4 | 0,187106 | 0,908745 |
| Bernoulli R=5 | 0,191045 | 1,182202 |
| Bernoulli R libre | 0,158904 | 0,539642 |
| Flot cubic R libre | 0,158904 | 0,539642 |
| Exponentiel partagé a=0 | 0,158904 | 0,539642 |
| Puissance D-spécifique | 0,102887 | 0,369260 |
| Marginale D-spécifique | 0,061196 | 0,901807 |
| Bernoulli R=4, a_D libres | 0,066598 | 0,830914 |
| k quadratique en D, a partagé | **0,028912** | **0,271775** |

À critique R libre donne 2,41948 et a s'écrase à 7,94e−23 (frontière). Les quantiles bootstrap de R [2,22208 ; 2,56671] sont **des quantiles conditionnels d'ajustements non qualifiés**, pas l'IC d'une nouvelle référence physique. Le coefficient s=0,47388 est descriptif. Avec R4 fixé, le modèle apprend s=0,24302, a=0,11056. R3 et R2 font mieux pour erreur HELD ponctuelle; le meilleur concurrent k quadratique fait nettement mieux ponctuellement mais IC95 du gain n'exclut pas zéro. La marginale D-spécifique obtient une MAE faible, avec différence contre R4 −0,12591 (IC bootstrap [−0,18608 ; −0,00269], modèle à frontière pour a_D2). R4 bat seulement constante de manière qualifiée par critères. Froid R4 atteint la borne s=4; k quadratique et puissance sont significativement meilleurs. R libre à froid 2,08353, a≈0, en frontière, aucune référence qualifiée. La différence de g4 entre L0 selon D et le régime de température ne se résume pas au TLog d'ancres.

Aucune porte principale complète n'est franchie (0/4 analyses exécutées + 2 refus support). Les prétentions universelles restent NON_DEMONTREES. Ce constat n'invalide pas le statut de D=4 dans le modèle φ⁴/Ising, ni le théorème conditionnel sur une EDO spécifiée. Il montre que le choix d'un couplage, sa convention, les tailles finies, l'état thermique et les corrections de flot importent. Le vrai test asymptotique demande plus de tailles/spins et davantage de chaînes, notamment à D4, avec comparaison de lois d'échelle/corrections et si possible analyse à rapport ξ/L fixé. Nous n'avons pas consommé de nouvelle réserve après ce résultat négatif.

## Reproduction et contrôles

Le protocole a été gelé avant HELD, hash 3463f9e99e74feb308b6f830d2cd7aa0d58a4f366f9ad7d217988f0cf754907e. Le script initial est préservé sous duel_pre_adapter.py (le digest de PROTOCOL.sha256 portant sur duel.py avant adaptateur correspond à ce fichier). ADAPTER.md décrit la seule adaptation de normalisation des moments et gate A. Les scores et les 100 tirages par analyse ont été calculés avec Python 3, NumPy 2.3.5, SciPy 1.17.0. Le fichier RESULTS.json contient toutes les sorties CAL/HELD, intervalles, conditions, refus et prédictions. Les deux sources A sont attendues avec les SHA-256 suivants:

- summary.csv: 0ecbb5b3b3d2c412765f4ec711aabe04a7036efd34f4e5a84c257494b22096bd
- aggregate.csv: b5a88631f06348c3f61bfc29ad392dc8e78f772be3731fef6fe1a4bea0cf7968

Reproduire depuis B:

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python duel.py ../A/summary.csv ../A/aggregate.csv REPLAY.json
    cmp RESULTS.json REPLAY.json
    python audit.py ../A/summary.csv ../A/aggregate.csv

Témoin exact marginal et alias en ANALYTIC.json. Audit indépendant: 1 667 assertions de structure, intégrité, métriques, partitions et portes pour 192 chaînes, 48 cellules. Pas d'imports du monolithe, pas de données privées, aucune intégration dans le monolithe. 
