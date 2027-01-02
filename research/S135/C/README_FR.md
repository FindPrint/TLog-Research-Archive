# S135-C — Géométrie intrinsèque, dynamique et référentiel observé
**Verdict.** La complémentarité temporelle/multiflux est confirmée dans ce banc. Les 29 estimateurs, combinés ou séparés, n'ajoutent pas un gain prédictif conjointement confirmé à des comparateurs classiques adaptés. Les oppositions brutes entre estimateurs sont nombreuses même lorsque le mécanisme ne change pas; leur lecture nécessite une qualification de résolution et un contrôle nul, pas une moyenne ou une attribution causale.

## Dispositif
44 groupes indépendants (DEV20, CAL8, HELD16), 220 mondes en tout (80 HELD), deux époques de 384 instants simulées chacune. La dynamique de rotation gaussienne stable est U_(t+1)=ρR(θ)U_t+sqrt(1−ρ²)ε_t, covariance stationnaire I2. Cinq mondes appariés :
- BASE : dynamique inchangée entre époques, nuage stationnaire de rang2.
- SLOW : ρ augmente, taux de retour −lnρ décroît et variance stationnaire conservée. Le ralentissement est une propriété du mécanisme et non de sa variance. Pas de bifurcation critique réelle.
- REV : θ change de signe, même géométrie et signal X que BASE; Y est exactement réfléchi.
- DIM : troisième coordonnée indépendante Z au lieu de zéro, support géométrique passe de dimension2 à3, X/Y inchangés.
- FRAME : mécanisme physique BASE inchangé, orientation instrumentale Y inversée; acquisitions identiques à REV malgré impulsion physique opposée.

La réponse physique à une impulsion e_x connue du modèle est E[U1]=ρ(cosθ,sinθ). La même réponse *rapportée* dans le référentiel instrumenté ne distingue pas REV de FRAME, sans étalon indépendant d'orientation. Ce résultat sépare causalité conditionnelle connue de la simulation et attribution causale par des données passives. Les processus gaussiens ont variance bornée, non un support strictement borné. Aucune référence4 universelle, aucun régime physique validé.
TIME : X seul aux préfixes96/192/384. MIX : X,Y,Z à 32/64/128 instants synchrones; même nombre total de lectures scalaires, durée d'acquisition plus courte et capteurs complémentaires (pas le même coût physique). TRANS : 32/64/128 instantanés indépendants sur trois flux, même budget scalaire sans chronologie; observés exactement identiques dans BASE/SLOW/REV/FRAME, DIM diffère par Z. Aucune fabrication d'un temps en aplatissant les instantanés.
C1 confinement/variance/étendue, C2 saturation/rugosité, C3 transition géométrique, C4 temps de retour/CSD, C5 complexité, C6 chaos/dynamique; C7 modèle nul BASE, C8 observabilité, C9 axe de mesure, C10 acquisition complémentaire (rôles candidats). Ni C5 ni C6 nouvellement validés en physique. Spatial/transversal et temporel restent des axes, non un ordre de classes.

## 29 estimateurs / comparateurs
V3.6.7 gelée, 5280 demandes sémantiques, 1584 appels réels uniques F3 (réutilisation exacte des signaux identiques). 153120 emplacements de champs : 85378 AVAILABLE_POINT, 3168 AVAILABLE_CATEGORY, 3326 NON_ESTIMABLE, 61248 REFUSED_PREFLIGHT. Parmi les 5280 batteries, 3168 descriptives et 2112 refus préflight (flux constants/fenêtres courtes, notamment 32 points). Les refus sont conservés, jamais remplacés par une dimension zéro. Les 29 entrées historiques sont évaluées individuellement et par sous-ensembles de familles C2/C3/C5/C6 (15 combinaisons non vides, 29 individuelles). C1/C4 sont aussi représentées par les comparateurs classiques, et C7–C10 qualifient les sorties. Pas de moyenne inter-ancres, ni agrégation des catégories en nombre. F3 appliqué seulement aux flux chronologiques; TRANS géométrie/distribution directe sans F3 ordonné.
Comparateurs classiques : variance, amplitude, lag1/2/4/8, taux AR1/AR2, spectre, incréments, corrélations orientées X→Y et Y→X, covariances et rang. Le rang géométrique distingue DIM; les corrélations orientées distinguent la rotation apparente; l'ACF et la relaxation distinguent SLOW malgré variance stationnaire fixe. Les modèles passifs ne voient ni valeurs physiques vraies ni réponse à impulsion ni étalon caché. Standardisation et encodage appris uniquement sur DEV puis DEV+CAL, réserves par groupes; aucun choix HELD pour les variantes.
 
| Variante | Brier HELD LR | Brier HELD ExtraTrees | Accuracy LR/ET |
|---|---:|---:|---:|
| TIME classique | .607852 | .601415 | .40/.40 |
| TRANS classique | .600071 | .600000 | .40/.40 |
| MIX classique | .216993 | .215086 | .80/.80 |
| MIX +29 | .209442 | .211644 | .80/.80 |
| MIX +29 + profils signés | .209285 | .212258 | .80/.80 |
| TIME +29 | .600175 | .601719 | .40/.40 |

Sous classes équilibrées, TIME a quatre mondes aliassés (BASE/REV/DIM/FRAME) et plafond accuracy 2/5=.4; TRANS même plafond à cause de quatre distributions identiques (BASE/SLOW/REV/FRAME); MIX REV=FRAME, plafond4/5=.8. Les modèles atteignent ces plafonds : ajouter toute fonction déterministe des mêmes observations, y compris 29 champs et combinaisons, ne peut lever l'alias. Le gain Brier modeste correspond à une meilleure probabilité pour les profils déjà séparables, non à l'identification physique de REV vs FRAME. Les différences exactes de probabilité entre mondes aliassés sont nulles.
Portes préétablies Bonferroni six contrastes, bootstrap 16 groupes, CI99.1667%: MIX–TIME gains Brier LR .390859 [.374404,.403613], ET .386329 [.376451,.394684], 2/6 portes. +29–MIX LR .007550 [−.000326,.022698], ET .003442 [−.000780,.008922] non confirmés. +SIGN–29 LR .000157 [−.000845,.001098], ET −.000614 [−.010582,.007645], non confirmés. 
CAL uniquement : LR choisit C2 (.210269 HELD), ET C2+C3+C5 (.211170 HELD), gains modestes vs classique; ce n'est pas une nouvelle validation indépendante de ces familles. Tous scores CAL et HELD et 15 combinaisons conservés; les meilleurs observés HELD C2+C5+C6 LR .208688, C2+C3 ET .208687, individus PCAIntrinsic95 LR .210638, SpectralDimension ET .210448 sont descriptifs après lecture et non adoptés. Aucun choix de seuil/estimateur sur HELD.

## Oppositions et cascades
Avant/après par flux/estimateur/échelle, et changements signés entre tailles de préfixe. 107/261 slots numériques qualifiés pour contrôle de nul (IQR DEV BASE >32ULP). CAL 8 groupes, maximum individuel sur 107 slots, rang8/8, seuil 48.1935 en unités IQR; le maximum est X SpectralDimension macro, changement BASE .242545 et IQR .00503274. Un estimateur très sensible domine donc la porte simultanée; petits CAL et Bonferroni implicite conservateur ne démontrent pas absence de mécanisme. Sous HELD, 0/16 alertes BASE, mais **0/16 alertes également pour chaque autre monde**; SLOW maximum34.26. Aucune cascade calibrée n'est revendiquée. Les tailles de préfixe correspondent à une résolution/durée d'acquisition, pas à des étapes causales distinctes. 
Oppositions brutes au même flux/échelle entre champs différents: BASE 9535, SLOW8992, REV9512, DIM9535, FRAME9512. Parmi elles, oppositions potentiellement liées à identités algébriques Hurst=2−DFA et dérivations spectrales: 131 BASE, 139 SLOW,131 autres. Les paires orientées, signes et dépendances sont archivés sans moyenne. Les oppositions abondantes dans BASE invalident l'idée de traiter leur simple présence comme preuve de criticité. Aucun signe brut ni paire ne devient causalité; un test plus précis nécessite une calibration par domaine d'estimand, des nulls adaptés et des interventions indépendantes. La géométrie DIM n'apparaît pas comme cascade F3 ici, surtout parce que Z avant changement est constant et les comparaisons avant/après ne sont pas conjointement estimables; le comparateur de rang la détecte directement. Ne pas assimiler non-estimabilité à absence de changement.

## Illustration
Voir S135_C_diagnostics.png/svg : acquisitions X/Y aliassées, impulsions physiques opposées, scores Brier et seuil simultané maxT. Figure descriptive produite par plot.py à partir des preuves archivées.

## Rejeu / contrôle
Source V3.6.7 SHA 37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75 intacte, incluse en archive privée. Audit indépendant: 74 304 assertions, 132 appels réels F3 et 3828 champs recalculés, 47 086 oppositions brutes contrôlées. Audit indépendant régénère trajectoires via récurrence scalaire, vérifie impulsions/rang/alias, recalcule F3 échantillonné, budgets, métriques, calibration et signes. Comparaison primaire 2 workers et rejeu 1 worker.
`sha256sum -c GEL.sha256`
`python run.py --core /chemin/TLog_V3_6_7_Universel_Candidate.py --workers 1 --output evidence_replay.json`
`python analyze.py --evidence evidence_replay.json --output results_replay.json --workers 1`
`python summarize.py --evidence evidence_replay.json --results results_replay.json --output summary_replay.json`
`python audit.py --core /chemin/TLog_V3_6_7_Universel_Candidate.py --evidence evidence_replay.json --results results_replay.json --output audit_replay.json`
Comparer les quatre JSON par cmp. Données synthétiques uniquement, aucune donnée humaine ni changement ou publication monolithe.
