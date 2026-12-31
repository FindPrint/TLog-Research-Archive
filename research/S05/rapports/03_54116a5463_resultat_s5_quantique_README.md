# F25-S5-QREL-01 — observables relationnels et contrôles de marginales

## Rejeu
Dossier S5/quantique : protocol.json, resource_amendment.txt, run.py (original), resume.py (budget amendé), evaluate.py, audit.py. Monolithe frère ../frozen.py SHA verrouillé dans run.py. Fichiers initial_full_attempt.json et initial_full_attempt.npz sont le checkpoint exact du premier système calculé avec six batteries complètes avant révision de budget; le rejeu peut les réutiliser ou générer à partir de zéro seulement les trois cas retenus. La première tentative est documentée dans execution_initial_full.log. 
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    python -u resume.py > execution.log 2>&1
    python evaluate.py
    python audit.py

Le protocole original 720 batteries était trop long (~76s les premières 72 sous ressources partagées); amendement AVANT tout fit et avant held. Les 60 trajectoires et toutes vues simples/jointes restent. Trente cas bruts sont fixés à 3 par système, amplitudes nul/moyen/fort, conditions alternées par index de système dans chaque split. 360 batteries primaires, et 36 initiales hors subset conservées dans le checkpoint. Les comparaisons raw et simples sont refaites sur les mêmes 30 cas; simple 60 séparément. Taille d'apprentissage raw 12 et test 18 sur six systèmes : pilote limité, pas adoption.

## Témoins exacts
Ordre des bases X,Y,Z (le nom historique du champ marginals_ZXY_plus est une coquille). Phi+ et mélange incohérent 00/11 ont mêmes marges de chaque spin et ZZ=1; négativités .5 et 0; XX/YY les séparent. Produit I/2⊗I/2 a mêmes marges, ZZ=0. Plus fort: Bell phase i = (|00>+i|11>)/√2 partage exactement toutes distributions de paires XX,YY,ZZ alignées avec le mélange incohérent, mais négativité .5 vs0. XY permet de séparer cette phase. F(Phi+)=(1+XX−YY+ZZ)/4 >.5 est un témoin suffisant d'entanglement, pas nécessaire/universel. Les probabilités sont analytiques Born et les comptes illustratifs générés par multinomiale, 1024 shots/base.

## Acquisition et cible
Chaque instant: 1024 shots de PAIRE dans chacun des trois circuits XX,YY,ZZ, soit 3072 shots et 6144 bits de résultats, 199680 shots par trace à 65 instants. Les six marginales et trois corrélations découlent exactement des mêmes comptes joints ++,+−,−+,−− (spin0 d'abord); aucune acquisition additionnelle pour le score relationnel. Le contrôle scrambled tire ++ hypergéométriquement conditionnellement aux deux marges positives exactes; équivaut à permuter les bits du second spin entre répétitions de même instant/base, garde les marges ET le budget. Les tables de contingence suffisent pour les observables utilisées; ordre individuel des shots non requis. Les données incluent rho exact de paire (référence simulation, jamais scorer), probabilités Born, comptes paired_ID et scrambled_ID. N'interpréter ni 3 bases alignées ni corrélation comme tomographie complète.

Les nouvelles trajectoires Ising à J,h désordonnés, pulse local et dérive g(t) lisse, système fini: cible primaire max |negativité de paire(t)−négativité(0)|, référence indépendante via transposition partielle de rho exact. Entropie demi-chaîne à 5 checkpoints (normalisée par taille) seconde référence; aucune entropie directement accessible au budget. Les entrées des modèles sont seulement six marges mesurées ± trois corrélations calculées; pas état, paramètres, pulse, ni cible. Régression rétrospective full trace. Fit ridge dev seulement et même shot data, comparaisons appariées systèmes held L8/10/12 disjoints dev L5/7, nouvelles graines. Négativité est un témoin exact d'entanglement de paire à 2 qubits mais pas une mesure universelle d'entanglement multipartite. Les résultats de simple+relation ne doivent pas être attribués à TLog si les corrélations simples suffisent. Le contraste paired vs scrambled examine information de couplage réelle, sans entanglement garanti.

Les six systèmes held sont unités cluster du bootstrap exploratoire. Les multiples recettes et amplitudes d'un système sont corrélées; pas de CI iid. Pas de nouveauté de phase ni hardware, ni validation prospective clinique ou physique.

## Résultats finaux

60/60 traces, reprise deux workers 112s plus premier checkpoint initial 76,6s; 36 held simples, 18 held raw. 360 appels natifs dans subset primaire, 36 additionnels initiaux conservés (396 total exécutés). 
Audit 11 700 tableaux temps×base: marges paired/scrambled exactement égales; 1024 shots/base chacun. RMS excès de corrélation au-dessus du produit des marges 0,12555 paired vs 0,02270 scrambled (fluctuation finie de l'appariement). Recalcul négativité par transpose partielle explicite égal à 0 près; trace rho max erreur 3,98e-10, minimum eigenvalue rho 0, somme probabilités résiduelle 3,33e-16. Norme max 3,98e-10, énergie stationnaire span 6,54e-9. Modifier labels ou features held ne change pas l'ajustement. Systèmes disjoints.

### Négativité — MAE held
| Modèle | Toutes 36 vues | Sous-ensemble brut 18 |
|---|---:|---:|
| simple marges | .007200 | .008632 |
| simple marges + joint paired | .007380 | .006955 |
| simple marges + scramble | .007082 | .008719 |
| signatures brutes marginales | — | .009765 |
| brute marginale + corrélation paire simple | — | .009141 |
| brute marginale + corrélation paire brute | — | .008890 |
| brute marginale + scramble brut | — | .010029 |

Sur toutes les traces, paired vs marge ΔMAE +.000179, IC système [−.001332,+.001422], pas gain. En subset raw, paired simple vs marge simple Δ−.001677, IC [−.003004,−.000192]; +paired simple sur raw marg Δ−.000624, IC [−.000917,−.000434]; raw paired vs raw scrambled Δ−.001138 IC [−.002176,−.000191], mais vs raw marginal seul Δ−.000874 IC [−.002265,+.000165]. Raw paired moins bon que simple paired .006955. Écarts conditionnels sur subset 12 dev/18 held, non confirmés sur ensemble 60, petits clusters. Fit paired appliqué à scrambled (sans réapprendre) donne MAE .014861 sur all60: perturbation de distribution, preuve de sensibilité du modèle à l'association mais pas preuve d'efficacité ni de généralité.

Entropie demi-chaîne : R² négatifs pour toutes architectures et vues (simple all60 −2,03; paired −1,79; scrambled −2,93). Le target indépendant global n'est donc pas correctement estimé sur ces systèmes par ces entrées. Aucune mesure directe de l'entanglement via corrélation ne peut être revendiquée.

Conclusion : les observables relationnels portent une information physique distincte des marges, et les témoins exacts montrent que même trois bases alignées ne donnent pas une identification universelle de la négativité. Ce test conditionnel soutient l'intérêt d'observer les données jointes réellement acquises. Il ne justifie ni les 29 signatures comme supérieures au contraste simple, ni leur interprétation comme cinquième classe ontologique, ni une découverte de phase.
