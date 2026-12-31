# S29 — Comparaison de six budgets d’observation sur acquisitions TIC réelles

## Source et limite de l’objet
Chengxu Zuo et al., Transformer IMU Calibrator: Dynamic On-body IMU Calibration for Inertial Motion Capture, SIGGRAPH 2025, https://arxiv.org/html/2506.10580v1 (§5.2 et §5.3), données auteur https://huggingface.co/datasets/ChengxuZuo/TIC_Dataset, révision 64c584cb1463b2a887315f82770fb49c78b4215d ; code auteur https://github.com/ZuoCX1996/TIC. Cinq volontaires, six IMU NOITOM et marqueurs optiques colocalisés suivis par NOKOV, données statiquement calibrées au départ, référence optique reconstruite et synchronisation frame-by-frame déclarée, 60Hz. Horloges et validation indépendante de synchronie non livrées. Aucune licence de données explicite dans la fiche consultée; analyse privée avec hashes, pas de rediffusion intégrale des fichiers source. 10 fichiers acc.pt et acc_gt.pt téléchargés et vérifiés SHA256 LFS, métadonnées de stockage vérifiées sans exécuter pickle. Les formes exactes des cinq sujets concordent avec la fiche.

Objectif : prédire la moyenne future de |norme acc livrée − norme acc_gt optique livrée|, non une preuve de faute instrumentale ou d’état latent. Les unités m/s² sont indiquées par article; la convention gravité exacte entre fichier et papier reste ambiguë, donc aucune soustraction g ni correction par drift/offset. Le module n’observe jamais la référence ni le futur en entrée. La différence de norme est invariante à rotation, mais ne mesure pas l’erreur directionnelle. Les flux corporels complémentaires ne sont PAS des répliques de même grandeur.

## Protocole
120 décisions (12 centres×2 cibles×5 sujets), cinq sujets indépendants : 2 train, 1 calibration, 2 tenus à part; 48 décisions réservées ne sont que deux sujets. Préfixes 64 trames consécutives, futur 64 séparé, pas de compactage ni rééchantillonnage. Les six budgets: own une trace cible; dup deux copies de la trace (aucun capteur supplémentaire); comp une autre trace corporelle simultanée; lag même autre trace mais fenêtre préfixe plus ancienne de128 trames (contrôle causal, pas indépendant); common moyenne des normes des cinq autres capteurs, six capteurs physiques au total (coût distinct: ne pas interpréter comme comparaison égale en acquisition); naive moyenne de deux traces, fusion sans structure. Les modèles utilisent mêmes données pour un budget donné. Ridge alpha10 fixe sur log(1+x), échelles/imputation train uniquement, seuil médiane erreur prévue calibration. Les intervalles issus du quantile empirique90% des résidus calibration sont descriptifs, non garanties. Risque sélectif = désaccord vrai moyen parmi les prévisions d’erreur les plus faibles, pas taux de classification. Le modèle prior est la médiane train; il s’abstient opérationnellement faute de rang propre.

## Résultats réservés
| Budget | Modèle | MAE | RMSE | Désaccord vrai @50% | Désaccord vrai seuil cal | Décisions seuil cal (réf. connues) |
|---|---|---:|---:|---:|---:|---:|
| own | prior | 0.205208 | 0.245996 | 0.528748 | NA | 0 (0)/48 |
| own | simple | 0.141478 | 0.182887 | 0.328661 | 0.385384 | 32 (32)/48 |
| own | raw | 0.206081 | 0.245038 | 0.413191 | 0.415684 | 39 (39)/48 |
| own | anchors | 0.154875 | 0.197942 | 0.363146 | 0.388745 | 34 (34)/48 |
| own | contradictions | 0.214779 | 0.263030 | 0.353807 | 0.356621 | 25 (25)/48 |
| own | combined | 0.221035 | 0.274562 | 0.381686 | 0.403613 | 29 (29)/48 |
| dup | prior | 0.205208 | 0.245996 | 0.528748 | NA | 0 (0)/48 |
| dup | simple | 0.142742 | 0.186543 | 0.343189 | 0.379863 | 32 (32)/48 |
| dup | raw | 0.226780 | 0.275376 | 0.388644 | 0.415684 | 39 (39)/48 |
| dup | anchors | 0.159727 | 0.207288 | 0.386316 | 0.388745 | 34 (34)/48 |
| dup | contradictions | 0.240754 | 0.288415 | 0.352709 | 0.353604 | 26 (26)/48 |
| dup | combined | 0.239012 | 0.296930 | 0.381686 | 0.399764 | 29 (29)/48 |
| comp | prior | 0.205208 | 0.245996 | 0.528748 | NA | 0 (0)/48 |
| comp | simple | 0.160105 | 0.201368 | 0.329793 | 0.345043 | 28 (28)/48 |
| comp | raw | 0.241771 | 0.294898 | 0.364830 | 0.448148 | 32 (32)/48 |
| comp | anchors | 0.202059 | 0.264668 | 0.405562 | 0.386652 | 20 (20)/48 |
| comp | contradictions | 0.207162 | 0.271458 | 0.366168 | 0.379061 | 30 (30)/48 |
| comp | combined | 0.222874 | 0.276029 | 0.392080 | 0.391425 | 28 (28)/48 |
| lag | prior | 0.205208 | 0.245996 | 0.528748 | NA | 0 (0)/48 |
| lag | simple | 0.140951 | 0.194111 | 0.338522 | 0.400478 | 34 (34)/48 |
| lag | raw | 0.236357 | 0.308632 | 0.396472 | 0.436571 | 37 (37)/48 |
| lag | anchors | 0.183233 | 0.229953 | 0.387663 | 0.424654 | 37 (37)/48 |
| lag | contradictions | 0.216372 | 0.277590 | 0.374697 | 0.427492 | 37 (37)/48 |
| lag | combined | 0.239735 | 0.294913 | 0.392146 | 0.416292 | 32 (32)/48 |
| common | prior | 0.205208 | 0.245996 | 0.528748 | NA | 0 (0)/48 |
| common | simple | 0.144578 | 0.182060 | 0.352267 | 0.349141 | 23 (23)/48 |
| common | raw | 0.218934 | 0.285240 | 0.379056 | 0.445918 | 39 (39)/48 |
| common | anchors | 0.170997 | 0.212816 | 0.335980 | 0.407211 | 37 (37)/48 |
| common | contradictions | 0.193137 | 0.249149 | 0.375401 | 0.373429 | 27 (27)/48 |
| common | combined | 0.205695 | 0.264480 | 0.363419 | 0.408557 | 36 (36)/48 |
| naive | prior | 0.205208 | 0.245996 | 0.528748 | NA | 0 (0)/48 |
| naive | simple | 0.149864 | 0.179475 | 0.357393 | 0.371835 | 27 (27)/48 |
| naive | raw | 0.200064 | 0.277772 | 0.417567 | 0.390078 | 28 (28)/48 |
| naive | anchors | 0.144118 | 0.177437 | 0.359818 | 0.370531 | 26 (26)/48 |
| naive | contradictions | 0.240095 | 0.372090 | 0.390369 | 0.406560 | 29 (29)/48 |
| naive | combined | 0.268212 | 0.489027 | 0.407990 | 0.404053 | 25 (25)/48 |

### Deux contrastes primaires gelés
- comp|combined vs comp|simple: gain MAE par sujet [-0.08485434356247697, -0.04068400870750451], moyenne -0.06276917613499074, intervalle97,5% descriptif [-0.08485434356247697, -0.04068400870750451]; 48 fenêtres appariées, gate FAIL. Deux sujets seulement: aucun résultat confirmatoire population, aucune adoption.
- comp|simple vs dup|simple: gain MAE par sujet [-0.023266013826083537, -0.011460193730463546], moyenne -0.01736310377827354, intervalle97,5% descriptif [-0.023266013826083537, -0.011460193730463546]; 48 fenêtres appariées, gate FAIL. Deux sujets seulement: aucun résultat confirmatoire population, aucune adoption.

15 sous-ensembles, 29 additions/retraits de champs pour le budget complémentaire sont conservés dans results.json (analyse descriptive, aucun choix post-test). C4 qualifié = ancre de dimension spectrale physique uniquement. Témoins spectraux bruts restent séparés; aucune moyenne inter-ancre. Aucune interprétation de classe physique, F1/F2 non testés. Le n fixe ne justifie pas d’indépendance informationnelle de T_log; pas de comparaison Tlog ici.

## Support et rejeu
Source 10/10 SHA, extraction/slices/références exactes au rejeu. 600 fenêtres natives distinctes, disponibilité C1–C4 [600, 600, 600, 333], diagnostics {'autocorr_lag1': 600, 'sample_en_vs_perm': 582, 'spectral_non_flat': 600, 'time_reversal_asymmetry': 600}. Sélection de deux batteries natives j0 c0 dev/held recalculées: [{'id': 's1:0:0', 'phase': 'dev', 'status': 'exact'}, {'id': 's4:0:0', 'phase': 'held', 'status': 'exact'}]. Rejeu exact des fits, scores/mesures depuis caches, labels poison exacts. Pas de recalcul intégral natif supplémentaire. Les champs indisponibles sont conservés NA.

- BoxCounting: 600/600
- CorrelationD2: 59/600
- DFA_Dim: 600/600
- FisherInfo: 600/600
- GraphDimension: 600/600
- Higuchi: 600/600
- Hurst: 600/600
- HurstRS_Raw: 600/600
- InformationD1: 600/600
- Katz: 600/600
- LZ76_Witness: 600/600
- LevinaBickel: 600/600
- LocalPCA: 600/600
- MFA_Dim: 321/600
- MaxLyapunov: 321/600
- MultifractalDeltaAlpha: 600/600
- PCAIntrinsic95: 600/600
- PermutationEntropy: 600/600
- Petrosian: 600/600
- SampleEn: 600/600
- Sevcik: 600/600
- SingularityFmax: 600/600
- SpectralBeta: 600/600
- SpectralDimension: 333/600
- SpectralDimensionBruteInfo: 600/600
- SpectralR2: 600/600
- SpectralRegime: 600/600
- TwoNN: 600/600
- VisibilityGraph: 600/600

## Rejouer
Dossier source non dupliqué. python fetch.py récupère les 10 fichiers LFS vérifiés (réseau nécessaire), puis python runner.py replay et python audit.py. Refaire de zéro dans une copie avec checkpoints vides: python runner.py dev 2, verrouiller LOCK, python runner.py held 2, replay et audit. Aucune sélection sur test. Les slices scalaires nécessaires à l’audit et référence sont incluses, pas l’archive brute.
