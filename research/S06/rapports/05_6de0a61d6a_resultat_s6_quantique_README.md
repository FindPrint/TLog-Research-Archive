# F25-S6-QTOMO-01 — Mesure relationnelle à budget égal

**Simulation exacte de chaînes quantiques finies, pas de banc matériel.** Protocole gelé avant collecte, SHA-256 `949e44edb362602ad83c4bc7adaba1cf3f009d10488d92dcadc6c7e140ea2eaa`. 16 systèmes tirés indépendamment: 6 développement L5–7, 10 réserve L8–12. 96 évolutions (60 réserve), chaque système 2 conditions (stationnaire/dérive), 3 amplitudes de perturbation locale (0, .15, .48). 65 dates, Δt=.125. H périodique désordonné. Vraie matrice réduite de deux spins, négativité de la transposée partielle comme référence indépendante; la dynamique reste identique sous rotation locale virtuelle à la lecture, Rz(π/2) sur spin0. Ce sont deux vues contre-factuelles, pas un changement d'intrication.

## Mesure et méthode

Chaque alternative possède exactement 3078 tirs **de paires**, 6156 bits de résultat, par date et vue; 200070 tirs/trace/vue/politique. 3 bases XX,YY,ZZ ×1026; 6 bases ajoutant XY,XZ,YZ ×513; 9 bases ajoutant YX,ZX,ZY ×342. Chaque tir provient d'une loi jointe de Born multinomiale à quatre issues (ordre ++,+−,−+,−−). Les échantillons sont imbriqués sur les bases communes par trois blocs indépendants 342+171+513. Les politiques alternatives ne sont pas simultanément acquises; leur coût n'est pas additionné. La phase de lecture a son propre bruit de tir. Pas de bruit matériel de lecture, ni de coût des portes inclus: même budget de tirs, pas nécessairement même coût expérimental.

Inversion linéaire de Pauli, marginales regroupées à travers les bases disponibles; corrélations non mesurées fixées à zéro (hypothèse, non-identifiabilité). Projection PSD par projection des valeurs propres sur le simplexe de trace 1. Comparaison avec reconstruction exacte sans bruit, référence non-projetée (diagnostic: peut être non physique), et régression Ridge secondaire dev-only λ=1 sur résumés temporels. Aucun estimateur natif TLog réexécuté ici, le monolithe gelé demeure inchangé et n'est pas importé. Les contrastes sont appariés par système avec 5000 rééchantillonnages (10 clusters réserve), intervalles descriptifs conditionnels.

## Résultats réserve (3 / 6 / 9 bases)
| Mesure | 3 | 6 | 9 |
|---|---:|---:|---:|
| RMSE négativité original | .010743 | .019161 | .018280 |
| RMSE négativité rotation | .067194 | .068496 | .018650 |
| RMSE moyenne des deux vues | .038968 | .043829 | .018465 |
| Instabilité inter-vues RMS | .066584 | .080541 | .025832 |
| RMSE sans bruit, original | .002160 | .011185 | ~1e−16 |
| RMSE sans bruit, rotation | .067620 | .070833 | ~1e−16 |
| MAE max changement, direct | .018694 | .022855 | .042615 |
| MAE max changement, Ridge | .006895 | .007533 | .008911 |

Neuf bases améliorent RMSE groupée de −.020503 vs 3 (IC [−.022750,−.018149]) et −.025363 vs 6 (IC [−.027344,−.023258]). Cependant **sur la vue originale 3 bases sont meilleures**: neuf perdent +.007538 [+.007265,+.007848], effet du budget par base et de l'état particulier. Six ne suffisent pas avec cette orientation triangulaire: plus de bases partielles n'assurent pas une amélioration. La reconstruction complète réduit la dépendance à la mesure mais sa variation inter-vues résiduelle ~.026 provient des tirs finis. Le maximum temporel naïf amplifie ce bruit; pour le changement de négativité, neuf bases directes sont pires, et la régression apprise neuf vs trois perd .002016 (IC [.000891,.002900]). La médiane de dev seule MAE .012054.

Le seuil descriptif N>.025 donne sur la vue tournée 12, 279, 3862 détections sur 3899 positions positives. Seulement une position négative sur3900 par vue: aucun FPR extrapolable, pas de certification d'intrication. Les fenêtres temporelles ne sont pas des unités indépendantes. Les intervalles de FPR sont conditionnels aux tirages contenant l'unique système avec un négatif.

## Témoins exacts et portée
Bell (|00>+i|11>)/√2 et mélange incohérent 00/11 ont mêmes distributions sur XX,YY,ZZ malgré négativité .5 contre 0. Avec six bases choisies (XY sans YX), la reconstruction PSD de Bell phase i donne .166667; neuf opérateurs reconstituent .5. Ce n'est pas une preuve que toutes les sélections de six bases échouent sur tout état. Les 9 bases couvrent les 15 coefficients de Pauli d'un état de deux qubits; ce résultat est un contrôle connu de tomographie, pas une découverte. La projection PSD d'un estimateur bruité ne constitue pas un témoin statistique valide d'intrication en soi. Le maximum de négativité exact varie de ~0 à .05448 dans la réserve; les états sont majoritairement intriqués, pas de test étendu de séparabilité. Pas de nouvelle phase, ni validation universelle de TLog, ni avantage démontré de batterie native.

## Traçabilité et rejeu
Depuis `S6/quantique`, avec `../frozen.py` SHA `8d4db9e1e273bbb19a254a59d149fed261373293773de5c36445d4c7b5875952`:
```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -u run.py > execution.log 2>&1
python evaluate.py > evaluation.log
python audit.py > audit.log
```
Collecte 42.4s, plus évaluation/audit. `raw.npz`: rho [96,2,65,4,4], counts [96,2,3,65,9,4], blocs [96,2,3,65,9,4]; N, Nraw, Nexact, bell [96,2,3,65]; features3/6/9 [96,2,65,7+b]. Les bases absentes sont des comptes zéro, non des observations. `collected.json` contient les métadonnées physiques, témoins, protocol/source hashes, versions; `results.json` ajoute métriques, prédictions et référence; `audit.json` vérifie intégrité. Raw SHA e397f8b31175bebb1de75617c54efe44faa8cb0be1c08055743308ab5b1e1724; results SHA 07471ab58e8da05a5251ea9e737127c71b682e4266057167349cb0f44cc6ad4c.
37.440 tables budget contrôlées; scores recalculés bit-exacts; négativité par transposition explicite=0 différence; invariance physique phase ≤3.06e−16; pleine tomographie sans bruit ≤4.03e−16; erreur norme ≤3.70e−10; largeur énergie stationnaire ≤6.02e−9; replay DOP853 4× plus strict sur une trajectoire forte réserve erreur rho≤3.28e−12. Pas de fuite de fit dev (remplacement des entrées/labels réserve, paramètres strictement invariants). Checkpoints redondants non nécessaires au rejeu.
