# S27 — Transfert prospectif du candidat C3+C4

Le candidat C3+C4 provient d’une sélection secondaire de S26 loupe; S27 ne constitue pas une validation générale de la théorie. Les anciens fits C34, simple et brut29 sont reconstruits depuis les huit groupes d’entraînement S26, seuils depuis quatre groupes calibration S26. Tous les six vecteurs scores des 48 mondes réservés S26 et six seuils anciennement archivés reproduits exactement (delta max 0); échelles et catégories identiques. Aucun ajustement sur S27. Les caractéristiques sont exactement celles du script historique (sélection des trois modèles), avec imputation et modèle logistique ridge C=.1. La matrice de représentation combine profils bruts, référence d’ancre, résidus signés/absolus, LOO recalculées, toutes aux mêmes fenêtres.

Nouveau banc : familles inédites pour le modèle S26 gelé, indépendantes de la branche S27 qui étudie FHN/Duffing avec autres graines en développement; aucune adaptation croisée. FitzHugh–Nagumo et Duffing, 12 blocs indépendants par famille, quatre mondes L×I appariés, 96 observations décisionnelles non indépendantes; deux capteurs synchronisés, deux tailles 96/128, pré/post. Matrices latentes vérité non exposées; A gain1.6 + bruit .35×SD pré post, B intact. Même budget que S26; test de transfert de détecteurs, non attribution de classe physique ni découverte. Le candidat est très sélectif; risque ponctuel seul ne constitue pas une garantie. Comparateur constant 0.5 abstient opérationnellement, son classement 50% est une convention d’égalité, pas une aptitude.

## Primaire instrumental
| Modèle | Brier | NLL | Erreurs @50% | Op erreur/décisions |
|---|---:|---:|---:|---:|
| classset_34 | 0.115164 | 0.366604 | 1/48 | 0/21 |
| prior | 0.250000 | 0.693147 | 24/48 | 0/0 |
| raw | 0.047940 | 0.166559 | 0/48 | 1/67 |
| simple | 0.211053 | 0.758463 | 6/48 | 6/48 |
- C34 vs prior: gain Brier +0.134836, IC98,333% [+0.070513,+0.193673].
- C34 vs raw: gain Brier -0.067224, IC98,333% [-0.131395,-0.002632].
- C34 vs simple: gain Brier +0.095888, IC98,333% [+0.011548,+0.177190].
Gate: FAIL; critères identiques pour description secondaire. Aucun changement/adoption.
## Secondaire physique
| Modèle | Brier | NLL | Erreurs @50% | Op erreur/décisions |
|---|---:|---:|---:|---:|
| classset_34 | 0.443106 | 2.519822 | 23/48 | 18/38 |
| prior | 0.250000 | 0.693147 | 24/48 | 0/0 |
| raw | 0.489927 | 5.515104 | 21/48 | 39/87 |
| simple | 0.456273 | 8.823547 | 22/48 | 40/88 |
- C34 vs prior: gain Brier -0.193106, IC98,333% [-0.216993,-0.166443].
- C34 vs raw: gain Brier +0.046821, IC98,333% [+0.022285,+0.071910].
- C34 vs simple: gain Brier +0.013166, IC98,333% [-0.049779,+0.064214].
Gate: FAIL; critères identiques pour description secondaire. Aucun changement/adoption.

### Décisions multi-label, seuils gelés
Les deux axes sont évalués séparément; + indique positif, − négatif et ? abstention.
- simple: {'-+': 42, '--': 4, '-?': 42, '?+': 2, '??': 6}
- raw: {'-+': 40, '--': 20, '-?': 27, '?+': 5, '?-': 2, '??': 2}
- classset_34: {'-+': 4, '--': 7, '-?': 27, '?+': 10, '??': 48}

## Support et rejeu
Fenêtres uniques 384; C1..C4 support [384, 384, 384, 118]; régimes spectraux {'bruit_plat': 32, 'lisse_exponentiel_ou_periodique': 94, 'non_powerlaw_r2_faible': 70, 'powerlaw_fbm': 118, 'stationnaire_ou_bruit_colore_faible': 70}. Les champs NA restent NA; le C4 qualifié est la dimension spectrale physique, pas la brute. C34 inclut autres témoins C4; ne pas attribuer le signal au seul C4 qualifié.

- BoxCounting: 384/384
- CorrelationD2: 85/384
- DFA_Dim: 384/384
- FisherInfo: 384/384
- GraphDimension: 384/384
- Higuchi: 384/384
- Hurst: 384/384
- HurstRS_Raw: 384/384
- InformationD1: 384/384
- Katz: 384/384
- LZ76_Witness: 384/384
- LevinaBickel: 384/384
- LocalPCA: 384/384
- MFA_Dim: 384/384
- MaxLyapunov: 384/384
- MultifractalDeltaAlpha: 384/384
- PCAIntrinsic95: 384/384
- PermutationEntropy: 384/384
- Petrosian: 384/384
- SampleEn: 384/384
- Sevcik: 384/384
- SingularityFmax: 384/384
- SpectralBeta: 384/384
- SpectralDimension: 118/384
- SpectralDimensionBruteInfo: 384/384
- SpectralR2: 384/384
- SpectralRegime: 384/384
- TwoNN: 384/384
- VisibilityGraph: 384/384

Quatre diagnostics: {'autocorr_lag1': 384, 'sample_en_vs_perm': 384, 'spectral_non_flat': 384, 'time_reversal_asymmetry': 384}
Rejeu natif présélectionné 32 fenêtres, octet-identique. Vérification inter-version échantillon archive: [{'exact': True, 'key': '96_a12cb448bf1f25d36309c51c034c782ee4beaed829099eb71f6845f330a9f190', 'split': 'dev'}, {'exact': True, 'key': '96_2e73d35c557d052d93eb63284dcdc83a750a20688e75f48e93b13b8f9fa5bab6', 'split': 'held'}]; non-exhaustive. Rejeu intégral cache des scores et métriques, des signaux régénérés et poison métadonnées vérité exact. Aucun recalcul natif complet de toutes fenêtres (commande possible).

Décisions séparées physiques/instrumentales dans results.json; chacune peut être indéterminée, les deux peuvent être positives. Pas de classification mutuellement exclusive. Vérité commune ambiguë exclut attribution certaine; pas preuve de causalité.

Rejeu: conserver original S26/loupe/results, LOCK.pkl, seed, protocol et engine SHA; python runner.py replay; python audit.py. Réexécution complète dans une copie isolée avec checkpoints vides: python runner.py held 2.
