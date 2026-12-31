# S100-B — Couplage g4, facteur algébrique D, Binder et ξ/L

## Portée et protocole

Ce volet reproduit et cherche à falsifier S99 sur de **nouvelles tailles et nouvelles chaînes** de l'Ising périodique ferromagnétique simulé. Le modèle, le générateur et la convention d'observation sont déclarés dans S100-A; aucun TLog ni des estimateurs du monolithe n'entrent dans la définition de D, du couplage ou des échelles. Une observation Monte Carlo est une observation algorithmique, non un temps physique. Le critère R=4 est conditionnel à l'EDO scalaire et ne remplace pas les conditions de la physique statistique.

Plan R0 critique: D2 les L 24,32,40,48; D3 14,16,20,24; D4 12,14,16,18; D5 8,9,10,11. Les deux petites tailles DEV, troisième CAL, quatrième HELD. 6 chaînes indépendantes par cellule (96 chaînes A), moments groupés par chaîne. Le contrôle D4 L20 est prédéclaré séparément (6 chaînes supplémentaires); ne jamais réapprendre sur L18 ou L20. On exploite uniquement les données synthétiques de A, les tailles et graines sont disjointes de S99. S99 sert à formuler les comparateurs, pas à entraîner sur S100. Les intervalles percentile à 100 réplications de chaînes complètes sont descriptifs, conditionnels à ce modèle et ces tailles. Ils ne représentent ni la variabilité des systèmes ni une erreur de modèle. Toute absence de qualification est conservée et refusée pour le test correspondant; aucune taille/chaîne n'est sélectionnée a posteriori.

La procédure univariée estime les paramètres sur DEV et évalue CAL, puis réajuste selon le plan déclaré DEV+CAL; la réserve n'est jamais utilisée dans l'apprentissage. L'ancre commune est la plus petite taille DEV et son observation y0. Tous les comparateurs évaluent les mêmes tailles en MAE du logarithme. Le modèle Bernoulli marginal à k=0 est comparé à une constante, puissance libre, puissance du logarithme et trois formes de corrections avec plateau (puissance L^−1 ou L^−2, logarithmique). La version signée de a est descriptive. Le flot cross-D impose s et le coefficient quadratique a partagés, et compare R fixé 2,3,4,5, R libre, cubique, exponentiel, k quadratique, R4 avec a_D libres et modèles à comportement séparé par D. On contrôle le rang et les frontières de paramètres. A D fixe, R et s ne sont pas identifiables conjointement. Les portes exigent gain d'au moins 10% contre chacun des comparateurs, et IC95 du gain apparié strictement positif, en plus des conditions d'identifiabilité. Une seule taille réservée par D (deux à D4) reste un test de prédiction fini, pas asymptotique.

## Pourquoi séparer le couplage et ses composantes

La convention retenue est U=1−⟨m⁴⟩/(3⟨m²⟩²), Z=ξ_L/L, g4=3UZ^(−D), avec ξ_L=sqrt(N⟨m²⟩/S(k_min)−1)/(2sin(π/L)). S100-B recalcule les trois quantités à partir des moments de chaîne puis vérifie leurs valeurs contre les agrégats A. La moyenne nécessaire des moments n'est pas une moyenne de dimensions ou d'estimateurs.

Pour chaque D et entre deux échelles:
 
**Δ ln g4 = Δ ln U − D Δ ln Z.**

L'identité est exacte; ses termes sont signés et peuvent s'annuler, de sorte qu'un ratio « part de contribution » est instable lorsque le total tend vers zéro. Nous rapportons directement les deux termes et les intervalles. Introduire des contre-factuels v_r=3U Z^(−r) pour r=0,2,3,4,5 ne crée aucune mesure indépendante : l'exposant de transformation r, explicitement injecté, n'est pas la référence R du flot. Ces transformations ne sont pas de nouveaux couplages physiques. Les gains comparatifs normalisés relativement à la constante de chaque cible sont descriptifs.

Témoin conditionnel exact, sans données A: si U=U0 et Z=Z0[ln L/ln L0]^(1/4), v_r suit précisément une puissance du logarithme d'exposant −r/4. Pour r=4, 1/v4 = 1/v4(L0)+ln(L/L0)/(v4(L0) ln L0), soit le même flot marginal exact. Une apparence logarithmique sur g4 peut donc être une conséquence de la convention de couplage et du comportement de ses deux composantes. **Il faut tester les composantes elles-mêmes, et non conclure que cette apparence identifie R=4 indépendamment.** L'égalité β/βc ne garantit pas non plus un état de renormalisation apparié; le plan critique seul ne permet pas un appariement indépendant à Z ou à une variable de contrôle commune.

## Résultat primaire : comparaison des modèles mathématiques

96 chaînes et 16 cellules : toutes les cellules A sont qualifiées. 17 analyses univariées (12 D×observables, cinq réexpressions r pour D4) sont exécutables. Leurs 100 bootstraps de chaînes sont valides. **Aucune des 17 portes univariées complètes ne passe**, y compris la porte primaire D4-g4. Le contrôle factoriel et les comparaisons par D restent descriptifs. La porte cross-D ne passe pas non plus.

### Couplage mesuré et variations signées

| D | L0 → HELD | g4(L0) → g4(HELD) | Δ ln U | −D Δ ln Z | Δ ln g4 |
|---:|---|---|---:|---:|---:|
|2|24→48|2,21008→2,24317|−0,00391|+0,01877|+0,01486|
|3|14→24|5,34437→5,36041|+0,00281|+0,00019|+0,00300|
|4|12→18|5,38516→4,91458|−0,05669|−0,03475|−0,09144|
|5|8→11|3,15637→1,93521|−0,05476|−0,43444|−0,48920|

D4: g4 diminue de 8,74% ponctuellement, mais IC95 de Δln g4 [−0,19799; +0,00157] inclut zéro. Le terme Binder est plus important que le terme ξ/L en valeur absolue au point estimé. IC95 Δln U [−0,09988; −0,000067] (borne supérieure très proche de zéro); IC95 −4Δln Z [−0,19561; +0,09294] incertain. Il est donc faux d'attribuer entièrement cette baisse au facteur D; il est aussi impossible de départager solidement les contributions. D5: IC95 total [−0,61116; −0,39481], terme géométrique −5Δln Z [−0,63180; −0,27799] nettement négatif; Binder [−0,14009; +0,03157] incertain. D2: les termes nominaux ont des signes opposés et s'annulent partiellement; D2 et D3 total incertain. Toutes les identités sont vérifiées à erreur absolue <1,9e−16. Voir RESULTS.json pour tous les intervalles.

### Courbes D4 : trois observables, sans agrégation

| L | g4 | U | Z=ξ/L |
|---:|---:|---:|---:|
|12 (DEV)|5,385158|0,365421|0,671706|
|14 (DEV)|5,473323|0,355694|0,664487|
|16 (CAL)|5,045412|0,365210|0,682640|
|18 (HELD)|4,914582|0,345281|0,677566|

L'évolution est non monotone en développement. Les meilleurs modèles de U et Z ne se confondent pas: sur L18, U marginale a une erreur log 0,040213, mais les lois concurrentes sont presque égales; pour Z la correction plateau L^−2 atteint 0,000187 contre 0,008686 marginale (cette dernière est ramenée à constante sur frontière a=0). Ce n'est pas un arbitrage confirmatoire de Z à une unique taille. Les intervalles A de g4 L12/14/16/18 sont respectivement [5,12299;5,66305], [5,18182;5,80732], [4,71751;5,38797] et [4,51019;5,30091]. 

| Comparateur g4 | MAE log HELD D4 | MAE log HELD D5 |
|---|---:|---:|
| Constante | 0,091440 | 0,489205 |
| Puissance | **0,029609** | 0,049759 |
| Puissance du log | 0,031828 | 0,036037 |
| Marginale | 0,030746 | **0,005312** |
| Plateau L^−1 | 0,034302 | 0,170768 |
| Plateau L^−2 | 0,039305 | 0,038779 |
| Plateau log | 0,032903 | 0,346720 |

D4 a=0,02866, IC95 [0;0,08448]. Gain marginale contre constante +0,06069 mais IC95 [−0,07951; +0,12338]. Contre puissance le gain nominal est −0,00114, IC95 [−0,00361;+0,03401]. Contre logpower +0,00108, également IC incluant zéro. 0/6 comparaisons passent les exigences de gain et d'incertitude. D5 a=0,63642, IC95 [0,53283;0,77956]; gain contre constante robuste, marginale bien meilleure ponctuellement que puissance, mais uniquement 2/6 comparateurs satisfont les portes conjointes (constante et plateau logarithmique), donc le test complet échoue. **Le modèle marginal fonctionne même beaucoup mieux ponctuellement sur D5 que sur D4:** observer sa forme à taille finie ne peut donc pas identifier la dimension critique 4 par lui-même. La marge D5 n'est pas une preuve d'une marginalité physique. D2 et D3 sont quasiment constants au bruit près.

### Sensibilité au facteur algébrique introduit

Pour D4, comparer le gain marginale contre constante propre à chaque cible (gain fractionnel 1−MAE_marginale/MAE_constante, non une comparaison de pertes absolues entre transformations):

| Exposant formel r | Gain relatif nominal | a IC95 |
|---:|---:|---|
|0 (3U)|29,07%|[0;0,16377]|
|2|52,39%|[0;0,09448]|
|3|60,18%|[0;0,09658]|
|4 (g4 physique déclaré)|66,38%|[0;0,08448]|
|5|71,39%|[0;0,07320]|

Les gains augmentent quand on change seulement le facteur construit r, avec les mêmes deux mesures U,Z. r5 paraît meilleur que r4 sur ce descripteur, mais ne définit aucun couplage physique pour D4. Aucun n'a la porte complète positive, tous les IC95 a incluent zéro et toutes les comparaisons appariées exigées échouent. L'algèbre impose de ne pas choisir R sur ce type de gain.

### Flot partagé 2D–5D

| Modèle | MAE log HELD sur quatre D |
|---|---:|
| Constantes D-spécifiques | 0,149626 |
| R=2 fixe | 0,134293 |
| R=3 fixe | 0,154442 |
| R=4 fixe | 0,167433 |
| R=5 fixe | 0,163633 |
| R libre | 0,132868 |
| Exponentiel partagé | 0,132868 |
| Cubique | 0,132868 |
| Puissances D-spécifiques | 0,031610 |
| Logpowers D-spécifiques | 0,028658 |
| Marginales D-spécifiques | **0,019214** |
| Plateau L^−1 D-spécifique | 0,062754 |
| Plateau L^−2 D-spécifique | 0,030772 |
| Plateau log D-spécifique | 0,106556 |
| R4 avec a_D libres | 0,026149 |
| k quadratique | 0,030633 |

Le flot R4 est **pire que la simple constante par D** ponctuellement; il ne bat aucun des 15 comparateurs selon les portes de gain. Le R libre=2,26533 est descriptif, a=8,04e−19 à la frontière. Sur les 100 rééchantillonnages, **zéro ajustement de R libre identifiable**; les quantiles numériques [2,04373;2,42915] ne constituent pas un IC d'une référence physique qualifiée. Les marginales D-spécifiques ont un écart apparié concurrent−R4 [−0,17665;−0,07865], donc la restriction de flot commun est désavantagée sur ces tailles. La référence 4 n'est pas validée par la restriction d'un unique a,s. Il n'y a pas de nouveau R adopté.

## Limite physique centrale

La simulation reproduit les observations 2D/3D à faible variation de g4, D4 à décroissance nominale plus faible et D5 à décroissance nette. Cela ne contredit pas la pertinence de la dimension critique supérieure de l'Ising/φ⁴. Le couplage de volume fini et le choix de βc, l'état, les tailles, la définition de Z et les corrections à l'échelle peuvent expliquer des comportements semblables sans une loi universelle de la forme étudiée. Le prochain test fondamental doit distinguer l'orientation du flot en longueur, l'appariement de l'état par une variable physique indépendante et les observables de couplage qui ne réutilisent pas simplement les mêmes moments. Ces données ne permettent pas une prédiction de ruptures ou de dynamiques réelles. Aucun changement au monolithe.

## Extension D4 L20 : conservation du refus

Le plan supplémentaire a été gelé avant les mesures, six autres chaînes indépendantes. Valeurs descriptives reconstruite/confirmée par A: g4=4,314236, IC95 [4,047875;4,649646], Binder=0,348392 [0,323929;0,369896], ξ/L=0,701571 [0,690711;0,712832]. Cependant le minimum d'ESS de la cellule est 24,902545 (<30), même si Rhat max=1,03664. **La cellule L20 est NON_QUALIFIÉE**, et les huit cibles g4, U, Z et cinq pseudo-exposants sont NON_ESTIMABLE_SUPPORT dans le contrôle à deux tailles réservées. On n'exécute aucun score confirmatoire sur L20 ni une porte combinée L18/L20; aucun nouveau modèle n'est choisi. Les valeurs descriptives ne compensent pas la porte de convergence. Le plan primaire L18, q16/16 et résultats ci-dessus inchangés. C'est un refus scientifique honnête et non une preuve que le second témoin aurait validé le modèle.

## Reproductibilité

La source primaire est le volet **S100-A** sous conventions et plan documentés; S99-A/PLAN.csv est uniquement utilisé pour vérifier disjonction tailles et graines. Les hashes exacts figurent dans RESULTS.json et EXTENSION.json. Utiliser l'arborescence de campagne côte-à-côte depuis la racine (avec A, extension et ancien plan présents):

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python s100/B/analyze.py s100/A/PLAN.csv s100/A/summary.csv s100/A/aggregate.csv s99/A/PLAN.csv s100/B/REPLAY.json
    cmp s100/B/RESULTS.json s100/B/REPLAY.json
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python s100/B/extension.py s100/A s100/A/extension_D4_L20 s100/B/EXTENSION_REPLAY.json
    cmp s100/B/EXTENSION.json s100/B/EXTENSION_REPLAY.json
    python s100/B/audit.py s100/A s99/A/PLAN.csv s100/A/extension_D4_L20

Protocole primaire SHA256 6abba6278263c362d50272d87d6e3b8a9711dbfb4a324273f8bb5a6f907ef1cf; extension scellée indépendamment SHA256 1a0b93f344a65aef727a7ecc648d7e3ded3d9199f9a0c9c91747003cdaf1dbc0. Rejeu primaire RESULTS.json exact SHA256 78d2bda7046bcda941de6a87ff2a42756f70c506eccbd2eae3845fdd47cdc874; extension également identique. ANALYTIC.json confirme solution marginale sur fixture indépendante (a=.4 retrouvé à 6,2e−11); ANALYTIC_FACTOR.json démontre les identités conditionnelles d'exposants, sans mesures. L'audit initial est conservé sous audit_pre_extension_refusal.py, le témoin d'extension refusée ajoute uniquement des contrôles de hash/qualifications/refus, pas des seuils ou modifications d'analyse. Python SciPy/NumPy, aucun import du monolithe. Toutes les observations, portes, modèles, CAL/HELD et échecs sont dans les JSON. Pas de données humaines ni sources privées.
