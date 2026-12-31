# S25 proposé, non exécuté : calibration de la contradiction entre ancres
Ce protocole n'adopte aucune nouvelle règle et ne modifie pas T_log ni C1–C4.

## Hypothèses falsifiables
1. Les scores de fiabilité C2/C3 n'ont pas de sémantique probabiliste identique. Une calibration propre à l'ancre améliore-t-elle la fiabilité sur des familles réservées ?
2. Une norme vectorielle conserve-t-elle un avantage informationnel sur les désaccords signés, à précision et couverture égales ?
3. Le plancher fixe de 0,07 pénalise-t-il certaines distributions nulles ? Distinguer un effet minimal pertinent (unité de Cohen d agrégé) d'un seuil statistique contrôlant le risque d'alerte, qui dépend du mode mean/topk, du nombre de flux et du dispositif.
4. T_log apporte-t-il une information propre au-delà de d, n, précision et covariables ? À n fixe, les classements de d et T_log sont identiques, à n variable utiliser des comparateurs ayant accès aux mêmes variables.

## Références et contrôles
- Conserver intégralement les sorties signées par ancre, les intervalles, chaque estimateur, chaque désaccord et les NA. Ne jamais transformer une indisponibilité en zéro.
- Simuler des familles à vérité latente indépendante, avec appariement des capteurs, résolutions, gains, cadence et durée. Inclure saturation/criticité/divergence et C4 comme témoin qualifié; ne pas mapper arbitrairement chaos sur dimension >4.
- Définir avant observation les familles et graines d'apprentissage, calibration et test; division au niveau du système latent, pas des fenêtres.
- Comparer le score historique, une calibration monotone propre à chaque ancre (hors test), et un vecteur sans fusion basé sur les signes et les intervalles. Mesurer fiabilité (Brier/logloss), risque-couverture et qualité des contradictions; aucune probabilité physique pour un score non calibré.
- Comparer le plancher historique, un seuil de quantile nul propre au mode et un seuil robuste défini par la dispersion du nul. Les différences d'effet doivent rester interprétables dans l'unité originale; MAD nul/plat => non estimable ou règle exacte préétablie, pas division arbitraire.
- Rejouer les nuls avec le même scan (sélection et max), mêmes orientations, budget, topk et correction de multiplicité. Évaluer les fausses alertes par unité indépendante.
- Ablations additives et soustractives sur toutes les classes, 29 champs, ancres et axes, dans les deux directions. Respect des catégories et valeurs indisponibles.
- Aucun ajustement sur les familles réservées. Contrastes primaires fixés avant test, intervalles par famille/groupe, seuils minimaux de gain et risques opérationnels définis en amont.
- Une amélioration exploratoire n'autorise pas une adoption. Rejeu sur familles et instrumentation indépendantes requis.

## Gouvernance
Nouveau banc dans la distribution de recherche uniquement. Le moteur V2.5.1 et ses deux textes théoriques servent de référence gelée. Les résultats négatifs seront conservés, et toute évolution du moteur fera l'objet d'une version explicite après validation.
