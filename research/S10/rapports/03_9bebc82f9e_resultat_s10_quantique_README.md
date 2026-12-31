# S10-QACQ-RYDBERG-01 — Choix d'une observation complémentaire

## Données et limites

Rejeu indépendant de l'extraction S9 sur l'archive Source Data originale Zhang et al., *Probing quantum floating phases in Rydberg atom arrays*, Nature Communications 16, 712 (2025), https://doi.org/10.1038/s41467-025-55947-2, licence article CC BY-NC-ND 4.0. Archive d'origine intacte, SHA7803b3c91199dd10b5e023f1d106dcf72f437d5227bbd74a738fd5c34f47c59e. Aucun pickle arbitraire : le lecteur S9 vérifié mappe les globals autorisés vers objets inertes, reconstruit les tableaux explicitement; aucune classe d'origine importée. 11 acquisitions valides (L21,33,45; alpha 2.1/2.35/2.45/2.7), 9 997 tirs dans les fichiers valides, 5 674 complètement SORTED=1. L45/alpha2.35 exclu (groupes dupliqués, S9). Aucun axe temps; débit et coûts matériels réels non mesurés. On masque hors ligne les mesures des sites non choisis dans le tir, et prédit un bit de lecture tenu à part, qui ne mesure pas directement l'état quantique. Ni intrication, ni nouvelle phase, ni causalité revendiquées.

Protocole gelé avant exécution SHA 940bcfd89b7e0f2f6694eb230f5fc9d466118dfb94a74411eae38b96dff4fede. Toutes les partitions 70/30 à l'intérieur des acquisitions reprennent les graines S9; les unités d'acquisition entre fichiers sont traitées séparément. Chaque cible est un site inconnu; ses autres bits possibles sont les contrôles. Choix fait sur apprentissage seulement. Pour un bit, comparer site fixe, plus proche, plus éloigné, plus grande information mutuelle train (MI), plus petite NLL train leave-one-out (LOO). Pour deux, proche2, fixe2, LOO2 (premier LOO puis complément conditionnel LOO), redondant2 (même premier puis cible volontairement redondante avec ce premier via MI). Marginal ne consomme aucun bit; les comparaisons équitables en nombre de bits sont faites au sein d'une politique 1 ou 2. Tous les scores calculés sur les mêmes lignes réservées, lissage Jeffreys (0.5 par issue). MI Jeffreys sur table jointe et LOO train par retrait d'un seul comptage. Le coût temporel, le coût d'acquisition et le coût d'un capteur matériel ne sont pas évalués.

## Résultats: NLL moyenne par fichier (plus bas meilleur)

| Modèle | Within 11 acquisitions | Transfer taille 7 fichiers | Transfer réglage 2 fichiers |
|---|---:|---:|---:|
| Marginal | .51506 | .61222 | .63924 |
| Fixe1 | .51714 | .56815 | .58709 |
| Proche1 | .41295 | .51940 | .54857 |
| Éloigné1 | .51752 | .59513 | .64373 |
| MI1 | .36984 | .48669 | .58382 |
| LOO1 | .36998 | .48669 | .58382 |
| Fixe2 | .50601 | .54156 | .57148 |
| Proche2 | .27989 | .37281 | .39170 |
| LOO2 complémentaire | .27134 | .35332 | .39507 |
| Redondant2 | .35132 | .45107 | .45706 |

Within : MI1 bat proche1 10/11 fichiers (−.04311 NLL moyenne); LOO1 −.04297. LOO2 bat proche2 8/11 (−.00855, écarts −.06956 à +.12692), redondant2 11/11 (−.07998). Proche2 bat proche1 11/11 (−.13306) avec budget doublé : donc comparaison de quantité descriptive, pas avantage à budget égal.

Transferts hors fichier : apprendre le fichier L21 au même alpha, tester sur un fichier L33/L45 entier, 7 acquisitions réservées. Panneau central de 8 barreaux à 2 jambes=16 sites, coordonnées relatives normalisées vérifiées à 1e−4, correspondance de position relative et pas d'identité physique absolue. MI1 bat proche1 4/7 (−.03271), LOO2 bat proche2 4/7 (−.01949) et redondant2 7/7 (−.09775). Changement de réglage: L21 alpha2.1+2.7 train pooled, alpha2.35/2.45 entièrement réservés. Proche1 bat MI1/LOO1 2/2 (+.03525 de désavantage MI); proche2 légèrement meilleur que LOO2 (+.00337 de désavantage LOO2, 1/2 gagné par LOO2), mais LOO2 bat redondant2 2/2. Apprendre le meilleur site ne généralise donc pas automatiquement lorsque le réglage change. Pas d'IC universel, acquisitions peu nombreuses et dépendances intra-fichier. Les quantiles/intervales de sites ne seraient pas des réplications indépendantes.

## Orientations et ablations

50 908 paires orientées A→B et B→A, hors diagonale (archives matricielles incluent la diagonale structurelle pour facilité de rejeu, non utilisée par scores). 29 364 gains NLL >0, moyenne égale fichier +.013574; moyenne |gain(A→B)−gain(B→A)|=.000401. La majorité des relations n'indique pas un sens causal : l'information mutuelle est symétrique et les écarts de scores orientés dépendent entre autres des marges/lissage. Les tables de contingence transposées et les effectifs sont vérifiés.
Leave-one target : recalcul exact de moyenne après exclusion de chaque cible, sans réapprentissage. Leave-one control : pour chaque méthode 1 bit, supprimer chaque candidat du choix, re-sélection selon rang train fixé; moyenne des changements par site supprimé et changements par cible conservés. Dégradation maximale par file (moyenne des pires sites): proche1 +.006439, MI1 +.004543, LOO1 +.004558. Les ablations évaluent la robustesse à indisponibilité d'un candidat, pas des interventions physiques. Les politiques deux bits sont des contrastes complémentaire vs redondante, pas une exhaustive suppression de chaque combinaison triple.

## Traçabilité

Depuis S10/quantique (source originale input/source.zip, lecteur S9 input/s9_reader.py, ../frozen.py hash3cea5e30ed7829dfae186cb9a135c045a3ba99938f9b6aaa7c48677acb093664):
```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -u run.py > execution.log
python -u audit.py > audit.log
```
`results.json`: décisions, NLL/Brier par site, ablations, IDs des tirs retenus train/hold, listes des fichiers distincts. `all_orientations.npz`: matrices complètes par job, dimensions contrôle×cible×issue contrôle×issue cible pour train/hold, NLL marg/conditionnel, train MI/LOO; diagonales non scores. Audit PASS : toutes matrices et NLL rejouées exactement (écart zéro), mutation de la réserve ne change aucun choix, contrôle direct d'ablation, transferts fichiers distincts. Pas de batterie native TLog ni de théorie ajoutée : test d'acquisition relationnelle. La source intacte existe déjà dans le monolithe S9 si le monolithe S10 la déduplique au niveau payload; on peut la réutiliser à l'emplacement prévu.
