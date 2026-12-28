# S82-A — Calibration autonome par flot scalaire, protocole gelé R0

## Question et portée

Est-il possible de calibrer conjointement c, d_c et a sous un contrat dynamique défini, puis d'inférer une dimension déclarée indépendamment sur de nouveaux groupes? Le pilote S81 a déjà confirmé l'algèbre sur son propre générateur; S82-A utilise **de nouvelles graines/stimuli**, plusieurs références et des familles hors modèle. Il est un banc de simulation synthétique, jamais une mesure physique réelle. L'outil universel V3.2.7 reste intact.

Hypothèse conditionnelle : du/dℓ = [c(d_c − D) − a u]u, ℓ=ln(b), u>0, c>0. T_obs=−ln(u/u0) implique D_dyn=d_c+(T_obs'−a u)/c. À forte courbure, ne pas remplacer T_obs par le TLog canonique. Le modèle exact est 1/u(ℓ) = exp(−kℓ)/u0+a(1−exp(−kℓ))/k, k=c(d_c−D); à k=0, 1/u=1/u0+aℓ. Le modèle est ajusté sur log(u) observé, non sur la dérivée bruitée. Dimension, référence et coefficient ne sont pas identifiables avec seulement une dimension connue et un flot, puisque k reste invariant sur une ligne de paramètres. Plusieurs valeurs distinctes de D et de u0 sont nécessaires, sans garantir à elles seules la bonne spécification.

## Générateur et partitions

Chaque groupe est une nouvelle réalisation indépendante : valeur D déclarée, u0 uniforme, mesures bruitées en log de chaque point, deux mesures d'ancre indépendantes dont la moyenne des logs estime log(u0). Le générateur intègre directement l'ODE de log(u), par solve_ivp DOP853 et des tolérances 1e-11/1e-12. Le modèle ajusté utilise une solution fermée indépendante. Les mesures d'ancre et les six échelles sont séparées; les six échelles sont corrélées au sein du groupe et ne comptent pas comme six réplications indépendantes. Ni d estimé ni un T_log fabriqué à partir du D déclaré ne sont injectés comme prior.

- F4 scalaire: c=.82,d_c=4,a=.40; F335 scalaire: c=.77,d_c=3.35,a=.32. Ajustement séparé par interaction déclarée, pas de référence commune forcée.
- F_CUBIC: F4 plus le terme −0.85 u² dans dln(u)/dℓ. F_MULTI: F4 plus −1.1 v, avec v initial uniforme [.08,.40] et dv/dℓ=v(.58−.55v−.42u). F_NULL: constant u; aucune relation à D. Ces trois familles apparaissent uniquement sur HELD, comme témoins de domaine inconnu et falsification; elles reçoivent le fit F4 uniquement pour éprouver l'abstention, et non pour l'adoption.
- Bruit log-normal σ=.018 par observation; DEV/CAL/HELD indépendants, graines respectives 830211, 830212, 830213. DEV D={2.4,3.2,4.4,5.2}, 12 groupes/niveau et famille, u0∈[.08,.40], ℓ={.25,.52,.92,1.40,1.80,2.20}. CAL D={2.7,3.6,4.6,4.9}, 12/niveau, u0∈[.09,.38], ℓ={.22,.49,.85,1.26,1.62,2.00}. HELD D={2.55,3.0,3.8,4.1,4.7,5.05}, 16/niveau, u0∈[.07,.42], ℓ={.16,.39,.74,1.14,1.48,2.00}; HELD extra D={1.9,5.7}, 12/niveau, u0∈[.06,.45] pour les deux familles scalaires, hors plage de D; non admissible, score descriptif sans réentraînement. 
- 96 DEV, 96 CAL, 480 HELD interpolation +48 extrapolation. Trajectoires CAL/HELD scellées avant consultation de leurs résultats via ce protocole/seed; CAL est utilisée uniquement pour déterminer les enveloppes, HELD jamais pour ajustement ni seuil. L'ancre mesurée et les quatre premières échelles de CAL/HELD permettent l'inférence D; les deux dernières servent à une prédiction prospective et au témoin de modèle. Les valeurs D déclarées restent nécessaires pour la validation, jamais fournies à l'inverse.

## Comparateurs et qualification

Modèle principal scalaire libre (c,d_c,a) par famille déclarée, ajusté par moindres carrés sur DEV en poids égal par groupe. Cinq modèles fixes r={2,3,4,5,8} ajustent c,a sur les mêmes données, sans terme d'interception redondant; pentes bornées c∈[.02,3], références libres d_c∈[1.5,7], a∈[0,4]. Les bornes ne constituent pas une preuve; tout plan non identifiant ou fit libre en bordure est signalé. Le plus proche rival fixe incorrect de DEV est choisi sans consulter HELD. Un modèle linéaire libre en log(u/u0) (c,d_c) avec a=0 et un modèle par groupe de pente locale (fit sur quatre échelles) sont comparés. Le modèle constant est également reporté. On conserve tous les scores, y compris les cas de limite et d'abstention. 

Incertitude : 199 bootstraps de groupes DEV stratifiés par D (rééchantillonnage dans chaque niveau, pas de pseudo-réplication), graines 830214 et 830215; IC95 percentiles et nombre des ajustements invalides. Intervalles d'inversion : calibration split conformal group-level de |D_hat−D_vrai| sur CAL (quantile rang ceil(.95*(N+1))) et enveloppe des deux résidus prédictifs maximum (quantile rang ceil(.95*(N+1))), rapportés séparément. Ne pas interpréter ces couvertures comme garantie sous changement de distribution. Support : prédiction de D hors [min(D_DEV), max(D_DEV)] et ancre hors [min(u0 observé DEV)*.9,max(u0 observé DEV)*1.1] déclarées hors support. Inversion minimisée sur intervalle D∈[1.5,6.2], refus des limites numériques. Cas hors modèle étiquetés non admissibles par contrat même si leurs résidus passent; le test des faux accords est conduit aveuglément à cette étiquette, comme stress de C7/C8. Aucun présupposé que le résidu suffit pour détecter un couplage latent. Les observations sont supposées indépendantes conditionnellement au groupe; l'erreur d'ancre n'est pas explicitement intégrée dans une vraisemblance errors-in-variables, donc les intervalles de calibration sont évalués plutôt que certifiés.

## Portes préfixées (familles déclarées, réserves nouvelles)

G1 : pour F4 et F335, erreur |d_c ajustée−vérité| ≤.12, IC95 bootstrap contient la vérité, largeur ≤.35, ≥95% des bootstraps valides, et Jacobien numérique du fit libre condition ≤1e5. Deux familles doivent satisfaire tous les sous-critères.

G2 : pour les deux familles, MAE HELD (interpolation) de D inverse ≤.10, couverture de l'enveloppe CAL d'au moins 90%, admissibilité (support ET prédiction prospective) d'au moins 80%. La MAE est comptée sur tous les groupes, pas seulement les admis. Deux familles doivent satisfaire tous les sous-critères.

G3 : pour chaque famille, le modèle libre prédit les six log(u) HELD avec D déclaré mieux que le rival fixe incorrect choisi sur DEV. Gain MAE apparié de groupes ≥.02, IC95 bootstrap 10 000 (graine 830216/17) strictement positif et test de permutation des signes 19 999, Holm conjoint à deux tests à 5%. Le modèle fixe correct F4 et tous les autres comparateurs, dont a=0, sont reportés séparément: aucun critère ne requiert de battre un modèle correctement spécifié par construction.

G4 : au moins 80% des 96 groupes de chaque famille F_CUBIC, F_MULTI, F_NULL doivent être rejetés par support ou enveloppe prédictive F4 avant de lire l'étiquette (stress général d'adéquation). Échec d'une famille → aucune revendication de détecteur universel.

G5 : 24/24 groupes extrapolation par famille doivent être non admissibles par **D inversée** ou son intervalle qui sort du support DEV; comptage séparé du statut basé sur vérité externe, pas de crédit au détecteur pour une valeur vraie cachée. Aucun réajustement. 

G6 : contrôles mathématiques et logiciels : aliases D→D+δ,d_c→d_c+δ; c,d_c non identifiables à D fixe et plusieurs étalons requis; marginalité; conversion u→s*u,a→a/s et inversion inchangées; solution exacte vs intégrateur indépendant; refus invalides; bornes et dimension constante. Tous exigés.

Gates conjonctives six. Aucune promesse d'intégration : même 6/6 confirmerait uniquement ces générateurs; conditions physiques, comparaison géométrique et validité du contrat doivent être établies ailleurs. Les quatre derniers critères peuvent échouer malgré bonne calibration scalaire, et ces échecs doivent être préservés.

## Reproductibilité et publication
- Python NumPy SciPy, déterminisme threads BLAS=1, JSON strict et ordre stable; protocol et script gelés avant DEV, code revérifié sur HELD. Fit/CAL puis SHA256 et archive privée de gel avant GO parent. Après ouverture, ni seuil ni générateur ne sont modifiés. Rejeu DEV/CAL/HELD et vérification indépendante des agrégats. Chaque réalisation synthétique est redistribuable; aucune donnée humaine ni mesure tierce.
