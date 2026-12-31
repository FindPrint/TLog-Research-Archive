# S30 — Valeur de la prochaine acquisition, replay PULSE réel

## Provenance et domaine
PULSE: Liang, Gao et al., NeurIPS 2026, DOI 10.57967/hf/11314, https://huggingface.co/datasets/velvet-pine-22/PULSE (révision 4317a10eb6bb6b5af2b9512660221b1fe6d451cb), https://scut-hai.github.io/PULSE/. Source publiée CC BY-NC4.0 et restrictions additionnelles (texte inclus). Analyse privée non commerciale de la prédiction de la pression main droite, aucune identification, surveillance ou inférence sensible. 36 fichiers choisis et vérifiés LFS/blob et SHA256; trois fichiers par enregistrement IMU CSV, pression CSV, métadonnées alignement. Fiche décrit l’alignement par timestamps et rééchantillonnage 100Hz, présentation projet mentionne déclenchement partagé; nous ne pouvons établir précisément la méthode de synchronisation physique indépendante. Nous vérifions uniquement la cohérence exacte de la grille livrée. 100Hz = grille resamplée, non fréquence indépendante. Pas de rediffusion des CSV bruts.

Référence indépendante: 25 canaux pression droite R1(g)…R25(g), moyenne temporelle de la somme livrée dans une fenêtre future. Unité g équivalente de la mesure source, pas calibration indépendante en newtons ni diagnostic instrumental. Objectif prédiction observationnelle de ce flux de pression; ni causalité, ni attribution stabilité/criticité/divergence/null. WT0..3 sont unités physiques aux identifiants publiés, pas une localisation anatomique supposée.

## Acquisition masquée et sélection
12 participants distincts, scénario s1, dix centres définis sans label, 120 décisions. Six participants entraînement, deux calibration, quatre réserve. Toutes les politiques voient WT0 et les trois candidats WT1–3 sur 64 points de prévisualisation. Cette prévisualisation coûte quatre canaux à chaque politique. Ensuite un seul candidat est révélé (64 points supplémentaires), ainsi que WT0, toujours disponible. Les autres révélations restent masquées; seuls les labels pression futurs permettent l’évaluation offline de la banque, et l’oracle est inaccessible. Il ne s’agit pas d’une acquisition physique nouvelle exécutée ni d’une preuve de coût électrique équivalent. Aucun label ni canal révélé n’influence le choix; pas de remplacement si révélation absente.

Même modèle aval simple Ridge alpha10 sur log1p(pression), pour chaque candidat, budget égal. Pertes OOF de candidats obtenues par retrait d’un participant entier du train (6×3 plis); aucun ajustement aux réservés. Sélecteurs Ridge alpha10 sur log1p(perte OOF), simple ou profils natifs bruts/ancres/contradictions avec échelles train. C4 indirect = différences d’ancres C1/2/3 avec C4 qualifiée, pas résidu causal, C4 NA préservée. Fixed best choisi en train OOF; random hash déterministe de l’ID; min corr et max sd à partir des previews uniquement. Médiane estimée de perte sur cal fixe décision de rétention. Tous les sélecteurs utilisent le même modèle aval; seule politique de choix change. Pas de 29 ablations ni F1/F2 dans ce banc (objet sélection), quatre diagnostics natifs conservés.

## Résultats réservés
quatre volontaires ×10 =40 décisions réservées. Le nombre exact de labels/decisions disponibles figure ci-dessous.
Intention 40, références connues 40. Candidat fixe train: WT3.
| Politique | MAE g | n | MAE @50% | Décisions cal (connues) | MAE seuil cal |
|---|---:|---:|---:|---:|---:|
| C4_indirect | 68.17892 | 40 | 47.02953 | 18 (18) | 44.50489 |
| anchors | 66.59167 | 40 | 29.42315 | 22 (22) | 31.44557 |
| combined | 78.14587 | 40 | 76.52393 | 8 (8) | 82.91836 |
| fixed | 87.36263 | 40 | 83.84294 | 21 (21) | 80.67291 |
| max_sd | 95.62506 | 40 | 79.95541 | 13 (13) | 65.28822 |
| min_corr | 81.62008 | 40 | 68.07759 | 25 (25) | 81.63468 |
| random | 79.56545 | 40 | 90.28289 | 25 (25) | 81.21826 |
| raw | 77.83186 | 40 | 66.96482 | 11 (11) | 35.25818 |
| simple | 68.74836 | 40 | 53.28557 | 18 (18) | 48.02585 |

WT0 seul (budget inférieur): {'MAE': 75.18427098227316, 'n': 40}. Oracle a posteriori inaccessible: {'MAE': 54.31002995329784, 'n': 40}.
- Combiné vs fixed: gain MAE 9.21677, gain relatif 0.10550, gains participants [33.974369908255696, -15.183681526012602, 17.265721842274, 0.8106531727308951], IC97,5% [-11.185097851326727, 29.797207891760273]; n apparié 40; gate FAIL.
- Combiné vs simple: gain MAE -9.39751, gain relatif -0.13669, gains participants [-11.335151867584395, -16.458538202353065, 0.29296706933532235, -10.089308298085385], IC97,5% [-15.177691618660898, -2.3026017725198544]; n apparié 40; gate FAIL.

Quatre sujets réservés seulement, intervalles de grappes descriptifs, non validation population. Aucune adoption ni conclusion universelle. Les fenêtres d’un même sujet ne sont pas indépendantes.

## Audit
36 fichiers source exacts, extraction des fenêtres et labels exacts. 480 batteries distinctes. Ancres disponibles [480, 480, 480, 321], quatre diagnostics disponibles {'autocorr_lag1': 480, 'sample_en_vs_perm': 468, 'spectral_non_flat': 480, 'time_reversal_asymmetry': 480}. Rejeu natif sélectionné [{'id': 'v1:0', 'phase': 'dev', 'status': 'exact'}, {'id': 'v23:0', 'phase': 'held', 'status': 'exact'}]. Refit complet et prédictions/mesures exacts, poison labels/support reveal et valeurs reveal ne changent aucune sélection. Pas de recalcul intégral supplémentaire des 480 batteries.
- BoxCounting: 480/480
- CorrelationD2: 56/480
- DFA_Dim: 480/480
- FisherInfo: 480/480
- GraphDimension: 480/480
- Higuchi: 480/480
- Hurst: 480/480
- HurstRS_Raw: 480/480
- InformationD1: 480/480
- Katz: 480/480
- LZ76_Witness: 480/480
- LevinaBickel: 480/480
- LocalPCA: 480/480
- MFA_Dim: 204/480
- MaxLyapunov: 204/480
- MultifractalDeltaAlpha: 480/480
- PCAIntrinsic95: 480/480
- PermutationEntropy: 480/480
- Petrosian: 480/480
- SampleEn: 480/480
- Sevcik: 480/480
- SingularityFmax: 480/480
- SpectralBeta: 480/480
- SpectralDimension: 321/480
- SpectralDimensionBruteInfo: 480/480
- SpectralR2: 480/480
- SpectralRegime: 480/480
- TwoNN: 480/480
- VisibilityGraph: 480/480

## Rejouer
python fetch.py pour récupérer les sources vérifiées (réseau), puis python runner.py replay et python audit.py. Dans copie vierge: python runner.py dev 2, python verify_dev.py, python runner.py held 2. Les slices scalaires sélectionnées et hashes sont inclus; aucun CSV complet source.
