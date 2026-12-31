# S11-QACQ-RELIABILITY-01 — Fiabilité sous changement d'acquisition et de réglage

## Protocole et provenance

Archive expérimentale publique originale Zhang et al., *Probing quantum floating phases in Rydberg atom arrays*, Nature Communications (2025), https://doi.org/10.1038/s41467-025-55947-2. Archive d'origine intacte SHA7803b3c91199dd10b5e023f1d106dcf72f437d5227bbd74a738fd5c34f47c59e; lecteur S9 inerte (aucun global externe exécuté), SHA c4dac50849b375149aa9c87a7bcf8738a7322e85080b8af7945dbb74c17a90e2. Source/licence article CC BY-NC-ND 4.0, non utilisée comme preuve de nouvelle phase. Ce sont des **fichiers jusque-là non traités dans S9/S10**, du même dépôt/équipe, pas une nouvelle campagne matérielle indépendante. Protocole gelé avant accès, SHA cd153ef55088d94704b34da4fc884a4b9a09a165c09d0454ee0a2dfaed82216a.

- DEV L21 : alpha 2.15/2.25/2.55/2.75, 4 fichiers (3000 tirs, 2406 intégralement SORTED).
- CAL L21 : alpha 2.2/2.4/2.6/2.8, 4 fichiers (3000 tirs, 2456 admissibles).
- HELD L33 : alpha 2.15/2.2/2.25/2.3/2.4/2.5/2.55/2.6/2.65/2.75/2.8, 11 fichiers (8250 tirs, 5479 admissibles). Les 3 alpha 2.3/2.5/2.65 n'apparaissent ni en DEV ni CAL. Les fichiers L21 correspondants n'ont pas été ouverts.
- Tous au désaccordage Δ/Ω=3.5, chacun 750 tirs présentés. Géométrie centrale 8 barreaux/16 sites ; coordonnées normalisées relatives vérifiées à 1e−4. Identifiants de tirs réels, aucun ordre temporel supposé. Prédiction d'un bit mesuré de perte atomique (pas l'état physique exact caché). Toutes les mesures d'un tir public existent, le choix de capteur est un masquage offline. Aucune intervention matérielle, coût en bits seulement.

Choix fixe par cible appris sur les quatre fichiers DEV groupés: marginal sans bit, proche1 vs MI1 avec un bit, proche2 vs LOO2 complémentaire avec deux bits. Modèle conditionnel lissé Jeffreys par contexte, aucune cible exposée. Pour chaque modèle score de confiance marge = |p−.5|, marge−écart-type des probabilités conditionnelles apprises séparément sur les quatre fichiers DEV, marge×racine fréquence du contexte DEV. Seuils opérationnels appris seulement CAL : quantile pour 50% et 80% de couverture, et maximal niveau de couverture à risque empirique CAL ≤10%. Les ex-aequo peuvent rendre la couverture réalisée différente de la cible. Pas de garantie du risque sous changement de domaine; seulement quatre fichiers CAL, entrées cible×tir dépendantes. On rapporte également la couverture rétrospective exactement 50/80% par rang fixe pour comparaison descriptive (non opérationnelle), risque oracle rétrospectif inférieur théorique si labels connus, et score AUROC erreur par fichier.

## Résultats

Moyenne par fichier HELD:

| Modèle | NLL | Risque sans abstention |
|---|---:|---:|
| Marginal | .58882 | 27.17% |
| Proche1 | .50017 | 27.17% |
| MI1 | .50266 | 27.17% |
| Proche2 | .37031 | 21.85% |
| LOO2 complémentaire | .37337 | 21.53% |

Le choix appris ne bat pas systématiquement le capteur proximal. Pour la fiabilité propre, AUROC erreur (moyenne fichiers): proche2 marge .8123, dispersion .8104, support .8055; LOO2 .8166, .8148, .8028. Les deux corrections n'améliorent donc pas le classement descriptif des erreurs.

### Seuils opérationnels gelés

Paires couverture/risque (%) regroupées sur 87 664 prédictions cible×tir HELD; pas 87 664 unités indépendantes.

| Modèle et score | CAL cible 50% | CAL cible 80% | CAL risque ≤10% |
|---|---:|---:|---:|
| Proche2 marge | 52.06 / 1.48 | 81.94 / 17.08 | 63.80 / 9.34 |
| Proche2 dispersion | 51.56 / 1.45 | 81.94 / 17.08 | 63.90 / 9.51 |
| Proche2 support | 52.91 / 3.81 | 81.91 / 17.08 | 62.99 / 9.39 |
| LOO2 marge | 51.09 / 1.76 | 82.01 / 16.49 | 67.31 / 10.44 |
| LOO2 dispersion | 50.70 / 1.74 | 82.01 / 16.63 | 67.41 / 10.59 |
| LOO2 support | 49.83 / 2.98 | 81.94 / 16.48 | 63.51 / 8.92 |

Échec du seuil 10% pour LOO2 marge et dispersion au niveau agrégé HELD, malgré calibration. Proche2 marge 9.34% agrégé, mais seulement 6/11 acquisitions ≤10%, risque par fichier allant 5.03–16.83%; LOO2 support 9/11 acquisitions ≤10% (6.27–14.90%), avec couverture plus conservatrice. Pas de preuve d'amélioration universelle, ni garantie par fichier. Marginal seul ne satisfait aucun seuil CAL10, donc abstention totale. Proche1/MI1 atteignent environ 36% couverture et ~9.8/9.9% risque regroupé, mais les trois alpha entièrement nouveaux dépassent 10%.

Sur trois alpha absents DEV et CAL : LOO2 marge 67.47% / 9.88%; proche2 marge 63.79% / 9.06%; LOO2 support 63.79% / 8.47%. Ce sont trois acquisitions seulement, pas une confirmation de supériorité à couverture non identique.

### Comparaison à couverture égalisée, rétrospective (non opérationnelle)

| Modèle | Score | Risque 50% | Risque 80% |
|---|---|---:|---:|
| Proche2 | marge | 2.93% | 16.34% |
| Proche2 | dispersion | 2.94% | 16.84% |
| Proche2 | support | 3.29% | 16.64% |
| LOO2 | marge | 2.43% | 16.15% |
| LOO2 | dispersion | 2.62% | 16.24% |
| LOO2 | support | 3.29% | 16.24% |

La marge simple est difficile à battre. Les seuils de contexte sont discrets et les répartitions par fichier changent; l'opérationnel (couverture globale inégale par fichier avec ties) n'est pas le même que le matched (exact 50/80% par fichier). L'oracle connaissant les erreurs après coup pourrait atteindre 0% à couverture 50% sur chaque fichier, et moyenne pondérée 5.36% (proche2), 5.12% (LOO2) à couverture 80%. Cela montre une marge de progrès réelle du rang de fiabilité, sans prétendre que l'oracle est réalisable. Pas de gain de TLog mesuré ici (pas de batterie native temporelle sur sites); les diagnostics comparés n'établissent pas causalité ou intrication.

## Rejeu

Depuis S11/quantique avec input/source.zip, input/s9_reader.py inchangés et ../frozen.py SHA b9615efef803937ab959d288e576e6b03e1ddc65efa752c44745da0bf8f124bf:
```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -u run.py > execution.log
python -u audit.py > audit.log
```
Audit PASS, 880 mutations spécifiques des cibles réservées, aucune influence sur leur propre prédiction ou confiance, partitions fichiers disjointes, seuils et prédictions bit-exacts, source et lecteur pin. `results.json`: indices source, choix, seuils, métriques par fichier et agrégats; `predictions.npz`: cibles mesurées, probabilités et scores par fichier/modèle. Il contient les dérivés numériques factuels pour audit de prédiction, et pas une redistribution modifiée du texte ou figures. Les données sources originales et lecteur préexistent dans S9/S10, peuvent être dédupliqués dans transport monolithique.
SHA résultats 66a1cfaf678b9b685332c5781772daeb40cc7c2e027703e035e60bff01504711; NPZ e242eec2b8a33af8fa093178822c1fdfe1b1b8b7be4061b853104cf5f58fa760; audit 25bc23d5b1c8f66c78c8bb25f5b3ff139f098777e75449aaecba48118e677554.
