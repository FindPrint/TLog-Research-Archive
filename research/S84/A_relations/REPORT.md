# S84-A : falsification synthétique sur deux flux

V3.3.0 candidate gelée. Protocole avant DEV, modèles et calibration gelés avant HELD, groupe indépendant comme unité statistique. **Aucun gain local ne certifie une cause ni une loi universelle.**

96 groupes DEV, 96 HELD ; 690 modèles, 66240 prédictions HELD. Réserves nulles : 64 groupes ; 48 CAL-négatifs distincts, 12 alias témoins hors scores. Deux canaux × 3 horizons, 4 représentations, 29 valeurs et statuts F3. Toutes les acquisitions incluent l'amorçage (32 points par canal) ; le comparateur fort brut utilise toute l'acquisition. Les vues communes partagent exactement les mêmes emplacements.

## Portes gelées

| Porte | Gain Brier ou résultat | IC95 groupé | p Holm | Passe |
|---|---:|---:|---:|---|
| G1: meso/meso/full/29 vs meso/meso/full/simple | -0.002945 | [-0.037169, 0.031812] | 1.000000 | False |
| G2: meso/meso/triple/29 vs meso/meso/full/29 | 0.012450 | [-0.035932, 0.061471] | 1.000000 | False |
| G3: meso/meso/triple/H8 vs meso/meso/triple/29 | -0.006058 | [-0.018320, 0.006062] | 1.000000 | False |
| G4: micro/macro/pair/29 vs micro/macro/full/29 | 0.036746 | [-0.055608, 0.129860] | 1.000000 | False |
| G5: micro/macro/triple/H8 vs micro/macro/full/simple | -0.039077 | [-0.135975, 0.057054] | 1.000000 | False |
| G6 : nul global | 0/64 ; sup Wilson 0.056624 | — | — | True |
| G7 : opérationnel | TPR 0.281250 vs 0.062500 ; sup Wilson FP 0.149975 | — | — | True |

**2/7 portes**. Marge, IC et Holm tous nécessaires sur G1–G5.

## Détection au méso

| Vue | Simple | +29 | H8 |
|---|---:|---:|---:|
| full | 0.274254 | 0.277199 | 0.275471 |
| raw | 0.241839 | 0.243931 | 0.245349 |
| trend | 0.260431 | 0.233506 | 0.242364 |
| residual | 0.275187 | 0.254100 | 0.248954 |
| pair | 0.271994 | 0.260383 | 0.265708 |
| triple | 0.266819 | 0.264749 | 0.270807 |

H8 : confinement, rugosité, transition, ralentissement, complexité, croissance Lyapunov locale, nul, qualification. Plusieurs observables simples sont dans la baseline, pas de gain fictif par changement de budget. C8 continuité constante dans le banc principal (pas de dispersion). Les familles typées proviennent des shared_source effectives F3, sans moyenne de grandeurs incompatibles.

## Neuf orientations (Brier)

| Source→cible | Full simple | Full +29 | Raw +29 | Pair +29 | Triple H8 | n à risque | Full simple (risque) | Triple H8 (risque) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| micro→micro | 0.166388 | 0.178959 | 0.203444 | 0.181422 | 0.193378 | — | — | — |
| micro→meso | 0.305617 | 0.342742 | 0.332194 | 0.291471 | 0.294110 | 80 | 0.260886 | 0.217448 |
| micro→macro | 0.343058 | 0.418958 | 0.353473 | 0.382212 | 0.390800 | 80 | 0.345475 | 0.384552 |
| meso→micro | 0.141620 | 0.140943 | 0.158898 | 0.154083 | 0.160002 | — | — | — |
| meso→meso | 0.274254 | 0.277199 | 0.243931 | 0.260383 | 0.270807 | — | — | — |
| meso→macro | 0.274940 | 0.349292 | 0.335603 | 0.347389 | 0.355365 | 64 | 0.231547 | 0.325641 |
| macro→micro | 0.124199 | 0.122801 | 0.141853 | 0.159397 | 0.142087 | — | — | — |
| macro→meso | 0.207450 | 0.186270 | 0.177699 | 0.198363 | 0.188421 | — | — | — |
| macro→macro | 0.227973 | 0.203693 | 0.213494 | 0.247871 | 0.245240 | — | — | — |

Seules les orientations vers le futur sont des prédictions prospectives d'état ; les cibles déjà survenues sont conservées. Le sous-groupe à risque, fondé sur la vérité simulée, ne devient pas un oracle de production.

## Interactions, familles et placebos

128 cellules orientées (8×8×2), dont 112 produits numériques estimables. 44 gains positifs descriptifs, gain médian -0.000101 et moyen -0.003343. Les inversions x↔y assignent les familles aux canaux ; il ne s'agit pas d'un test causal. Les 12 partitions placebos de cardinalité H4 identique donnent 10/12 scores meilleurs ou égaux à la partition réelle. Brier réel 0.280724, plage placebo [0.229152, 0.294617]. Aucun p-value de choix de partition après coup.
Chaque champ (29×2 vues) et famille H4/H8/typed a des ablations ajout et retrait en meso→meso. CSV complets ; aucune moyenne entre estimands, aucune sélection a posteriori de meilleur sous-ensemble.

## C7, C8 et alias

Sur 256 groupes IID nouveaux pour le contrôle causal croissant 16→64, variances empiriques 0.975680, 1.128285. Variances attendues analytiques 1.275000, 1.063988, ratio 1.198322. L'amorçage peut créer une différence de variance sans changement physique. Témoin indépendant des scores d'efficacité, non extrapolable aux axes irréguliers ou modèles robustes.
Les 12 paires alias ont observations identiques, vérités méso opposées et toutes prédictions identiques. Aucune fonction déterministe de ces observations ne peut résoudre le mécanisme pour les deux mondes ; erreur équilibrée minimax 50 %. Les diagnostics gap/suffixe sont structurels, pas groupes HELD. Une sensibilité observée à une dérivée n'est pas un capteur indépendant.

Inventaire descriptif : 56/2303 inversions du signe d−4 entre brut commun et tendance/résidu pour TwoNN et LevinaBickel, à n fixe. Ni validation de 4, ni observation d'un régime physique.

## Reprise et limites

Le monolithe n'est pas inclus dans les données de campagne : [V3.3.0 candidate](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s83-controlled-detrending-v33-evidence/TLog_V3_3_0_Universel_Candidate.py). Vérifier PRE_DEV.sha256 et PREHELD.sha256 ; exécuter python run.py dev --mono /chemin/TLog_V3_3_0_Universel_Candidate.py --out dev_replay --jobs 2 ; puis python run.py held --mono /chemin/... --fit-dir dev_replay --out held_replay --jobs 2. Comparer JSON gzip. Audit : python audit.py dev held --out audit_replay.json. Versions environnement dans dev/environment.json. Groupe synthétique, support déclaré sans résolution physique, estimands F3 non certifiés, un modèle linéaire régularisé et produits standardisés, familles négatives explicitement construites. Nul global valable pour mélange calibration, pas toutes les dynamiques.
Aucune donnée tierce et aucune conclusion de calibration physique D. Résultats et contre-exemples négatifs conservés.

![Scores et marges](report/S84_A_scores.png)

# Lecture complémentaire, sans modifier les critères
- L'amorçage 16→64 prédit analytiquement une variance initiale 1,198322 fois plus élevée avec bruit IID unitaire. Les deux groupes de répétitions disponibles (DEV et HELD 256 trajectoires chacun, définis avant HELD) **ne reproduisent pas la direction attendue empiriquement** : ratios 0,965697 (DEV), 0,864747 (HELD). L'audit indépendant startup_audit.py reconstruisant les résidus à partir des coefficients affines et graines déjà fixées confirme les 1 024 valeurs individuelles V3.3.0 à moins de 9e−16. La différence relève ici d'une fluctuation finie (le premier échantillon held est même en dehors de l'intervalle marginal de fluctuations à 95 % sous la loi gaussienne), pas d'une validation empirique de l'espérance. Aucune nouvelle graine utilisée pour réparer ce témoin. Les formules analytiques et les résultats observés restent séparés.
- Les 128 cellules relationnelles sont 64 designs non ordonnés, 2 orientations par design (constat préHELD). Les produits commutatifs ne transforment pas l'association en causalité, et les orientations redondantes ne sont pas 128 répétitions indépendantes.
- La comparaison H8 est limitée à ce témoin : C8 continuity ne varie pas dans le banc principal; les masques d'indisponibilité des champs sont distincts. Une catégorie spectrale hors des catégories observées au DEV n'apporte pas de colonne active; aucune abstention opérationnelle universelle n'est revendiquée.
- G6 nul global et G7 opérationnel sont franchis (0/64 faux positifs nuls et TPR 28,125 % pour triple29, FPR Wilson supérieur 0,149975). Ils ne transforment pas les cinq échecs Brier en preuve d'utilité générale; les seuils de G7 sont propres au mélange du banc.
- La portée de G5 est strictement l'analyse sur l'état futur des groupes à risque identifié par vérité synthétique, pas un mécanisme de filtrage utilisant la vérité en production.
- G7 compare la TPR à full/simple et borne la FPR de la candidate ; ce n'est pas une exigence de diminution relative des faux positifs. En effet le triple29 passe de 2/32 à 9/32 TP, mais également de 1/64 à 4/64 FP. Triple H8 : 10/32 TP, 8/64 FP (sup Wilson 0,227746). Le brut commun simple livre Brier 0,241839 et 0/64 FP. Le modèle triple simple a Brier 0,266819 ; l'ajout isolé C7 donne 0,288759, C8 0,265356. Descriptif seulement, aucun nouveau critère.

Les pièces de gel et le rejeu sont listés dans PREHELD.sha256 et replay_summary.json.
