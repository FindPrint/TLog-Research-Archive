# F25-S25 — Plancher historique 0,07 et calibration par mode
Moteur V2.5.1 gelé SHA 2c90a1dd7be8d512ac50cc76a1c12fa9f751242786aa338cea568515965f430a. Rien n'est modifié dans le moteur. Protocole et code/étalonnage fixés avant l'autorisation de lire la réserve; vérifier PREHELD_SHA256. 72 tables de développement nulles (6 familles), 120 réservées (72 nulles/48 changements, 4 familles de changements dont une de variance seule), 65 lignes x4 ou 8 flux. Unité = table entière, aucun pseudo-échantillon. Deux orientations (x→flux primaires, capteur0→autres colonnes incluant x en stress), deux modes mean/topk2, scan exhaustif global et multi-échelle local. Chaque orientation emploie 39 matrices nulles lisses/blocs natives identiques entre modes; même sélection de maxima observés et substituts. 8/8 parité exacte avec l'API axe_externe sur contrôle dev. Aucune orientation inverse n'est une preuve causale. Les alternatives ne démontrent pas les régimes fondamentaux C1–C4, et une variation de variance n'est pas un saut de moyenne.
 
L'historique SOLIDE exige que ≥95% des nuls soient battus avec marge absolue .07 et que le score dépasse le quantile .95. Ce .07 porte sur la différence d'une séparation agrégée au nul, pas une différence d'unités physiques ni une garantie de risque. Q seul = réel>q95; rang p≤.05. Gap = réel−q95; robuste = gap/(1.4826 MAD des nuls), MAD=0 → NA. Calibration des maxima par table sur les deux orientations et deux scans, séparée mean/topk; nominal 5% ou taux égal au nombre historique d'alertes en développement. Le taux réellement atteint sur réserve est rapporté, jamais imposé par sélection après test. Les seuils négatifs sont possibles et ne constituent pas une marge d'effet. Les nuls lisses peuvent conserver une partie de la rupture et ne sont pas nécessairement échangeables; calibration empirique conditionnelle aux familles simulées, pas p-value universelle.

## mean
Calibration : {"gap": {"matched": -0.0796185532891549, "n": 72, "nominal": -0.1715056311715062}, "historical_alerts": 1, "robust": {"matched": -0.23469924004982604, "n": 72, "nominal": -0.5973624378516782}}

| Variante | Faux dev /72 | Faux réserve /72 (borne CP95) | Détections physiques /48 | Sauts moyenne /36 | Variance /12 |
|---|---:|---:|---:|---:|---:|
| gap_matched | 1 | 0 (0.041) | 0 | 0 | 0 |
| gap_nominal | 2 | 0 (0.041) | 2 | 2 | 0 |
| historical | 1 | 0 (0.041) | 0 | 0 | 0 |
| quantile | 1 | 0 (0.041) | 0 | 0 | 0 |
| rank | 1 | 0 (0.041) | 0 | 0 | 0 |
| robust_matched | 1 | 0 (0.041) | 0 | 0 | 0 |
| robust_nominal | 2 | 0 (0.041) | 3 | 3 | 0 |

gap_nominal : Δ détection 0.0417 IC97,5% [0.0, 0.125], Δ fausses alertes 0.0000 IC97,5% [0.0, 0.0].

robust_nominal : Δ détection 0.0625 IC97,5% [0.0, 0.14583333333333334], Δ fausses alertes 0.0000 IC97,5% [0.0, 0.0].

gap_matched : Δ détection 0.0000 IC97,5% [0.0, 0.0], Δ fausses alertes 0.0000 IC97,5% [0.0, 0.0].

robust_matched : Δ détection 0.0000 IC97,5% [0.0, 0.0], Δ fausses alertes 0.0000 IC97,5% [0.0, 0.0].
## topk
Calibration : {"gap": {"matched": -0.31641997461914584, "n": 72, "nominal": -0.3255335588582523}, "historical_alerts": 1, "robust": {"matched": -0.7362436287317686, "n": 72, "nominal": -0.9409089182959345}}

| Variante | Faux dev /72 | Faux réserve /72 (borne CP95) | Détections physiques /48 | Sauts moyenne /36 | Variance /12 |
|---|---:|---:|---:|---:|---:|
| gap_matched | 1 | 1 (0.064) | 5 | 5 | 0 |
| gap_nominal | 2 | 1 (0.064) | 5 | 5 | 0 |
| historical | 1 | 0 (0.041) | 0 | 0 | 0 |
| quantile | 1 | 0 (0.041) | 1 | 1 | 0 |
| rank | 1 | 0 (0.041) | 0 | 0 | 0 |
| robust_matched | 1 | 1 (0.064) | 2 | 2 | 0 |
| robust_nominal | 2 | 2 (0.085) | 4 | 4 | 0 |

gap_nominal : Δ détection 0.1042 IC97,5% [0.020833333333333332, 0.20833333333333334], Δ fausses alertes 0.0139 IC97,5% [0.0, 0.05555555555555555].

robust_nominal : Δ détection 0.0833 IC97,5% [0.0, 0.1875], Δ fausses alertes 0.0278 IC97,5% [0.0, 0.08333333333333333].

gap_matched : Δ détection 0.1042 IC97,5% [0.020833333333333332, 0.20833333333333334], Δ fausses alertes 0.0139 IC97,5% [0.0, 0.05555555555555555].

robust_matched : Δ détection 0.0417 IC97,5% [0.0, 0.125], Δ fausses alertes 0.0139 IC97,5% [0.0, 0.05555555555555555].

## Contrastes primaires
[
  {
    "Holm": 0.5,
    "gate": false,
    "method": "gap_nominal",
    "mode": "mean",
    "p": 0.5
  },
  {
    "Holm": 0.5,
    "gate": false,
    "method": "robust_nominal",
    "mode": "mean",
    "p": 0.25
  },
  {
    "Holm": 0.25,
    "gate": true,
    "method": "gap_nominal",
    "mode": "topk",
    "p": 0.0625
  },
  {
    "Holm": 0.375,
    "gate": false,
    "method": "robust_nominal",
    "mode": "topk",
    "p": 0.125
  }
]

## Gardes et portée
Les contrôles natifs refusent NaN sans compaction et déclarent non évaluables contrôle constant et split impossible 64/1; les répétitions de niveaux sont groupées, les copies exactes dédupliquées. Flux constants : historique NON, réel=0, MAD nul. Avec les seuils calibrés gap négatifs, 0 peut devenir une alerte, même sans effet physique, raison supplémentaire de ne PAS adopter sans garde substantielle préétablie et nouvelle validation. Les appels directs à la primitive historique sur NaN donnent NON et non NA; l'API publique refuse ces NaN. Les critères candidats excluent les non-finis et le robuste exclut MAD nul (pas d'epsilon). Le plancher de pertinence physique doit être défini indépendamment sur une grandeur mesurable et par domaine; on ne doit pas l'optimiser sur ces résultats. Les intervalles sont bootstrap par table, quantiles 97,5%, et McNemar-Holm pour quatre contrastes. Pas de preuve de contrôle conjoint des deux modes. Localisation des seuils par scan et stratifications conservées dans result.json. La disponibilité/éligibilité n'est pas confondue avec un résultat négatif; pas de règle adoptée. Le moteur et la théorie restent intacts.

## Rejeu
Des graines et SHA brutes permettent la reconstruction exacte des tables; tous les nulls numériques, maxima, sorties observées (détails signés, plateaux, bords et échelles) sont archivés. Exécuter python replay.py ../../S24/TLog_V2_5_1_Pipeline_Universel.py pour reconstruire les tables et verdicts, recalibrer, réévaluer les résultats et rejouer nativement un cas de chaque famille. Option --full : recalcul natif des 192 tables. Le protocole et les choix scientifiques sont inchangés. Lire replay.log pour l'étendue effectivement rejouée. 

## Interprétation spécifique
Le seul contraste passant la porte numérique préfixée est topk-gap nominal (5/48 vs 0/48). Le test exact apparié est p=.0625, Holm=.25 sur quatre contrastes: non significatif au niveau .05. La puissance absolue de la variante est très faible (10,4%; 43/48 changements manqués). Le gain se concentre sur 4/12 sauts rares (un flux) et 1/12 sauts denses, aucun saut à signes opposés ni rupture de variance; 4/24 cas à p4 contre 1/24 à p8. Le faux positif provient d'une famille AR forte et existe déjà dans l'orientation primaire. Les cinq changements localisés par le scan global ont erreurs absolues .00046, .00284, .00378, .00533, .01683 sur x∈[0,1] (sous-ensemble détecté, non performance de localisation générale). Le scan local ne détecte qu'un d'entre eux. La comparaison au taux historique dev égal produit le même 5/48 et 1/72 mais la fausse alerte réserve n'est pas exactement appariée (historique 0). Cela ne valide pas l'abandon du plancher. Un prochain test indépendant doit fixer un effet substantif et des familles de substituts adaptées, renforcer la puissance et distinguer saut diffus, saut rare et changement de variance. La possibilité d'alerte sur flux constants interdit toute adoption naïve.

## Étendue audit final
Rejeu natif complet effectivement effectué : 192/192 tables exactes, 1536/1536 scores/verdicts archivés régénérés, calibration et résultats agrégés byte-identiques, neuf empreintes PREHELD valides. L'annexe observed_details.json contient les profils globaux exhaustifs et les D signés, moyennes pré/post, changements et colonnes originales pour tous les flux aux seuils sélectionnés (768 scans observés); parité des maxima, splits et deux premiers détails vérifiée. Les détails locaux couvrent déjà tous les 4/8 flux dans les JSON du banc. Cette annexe diagnostique n'a changé ni seuil, ni verdict, ni règle. Commande : python observed_details.py ../../S24/TLog_V2_5_1_Pipeline_Universel.py.
