# S104-B — Épreuve posturale contrôlée : série temporelle réelle, acquisition complémentaire et 29 estimateurs

**Statut : pilote hors personnes, non confirmatoire ; 0/7 portes franchies.** Aucune modification du monolithe, de la théorie, de C1–C8 ou de la référence 4.

## Dispositif

La source PhysioNet PRCP v1.0.0 ([DOI 10.13026/C2PC7R](https://doi.org/10.13026/C2PC7R), ODC-BY 1.0) contient 10 personnes volontaires saines, étudiées lors de basculements passifs lents, rapides et de levers actifs. Voir [source primaire](https://physionet.org/content/prcp/1.0.0/) et [SOURCES.md](SOURCES.md). Les trois mesures synchrones sont la pression artérielle (ABP, mmHg), le potentiel ECG (mV) et l'angle de table mesuré (degrés), sur un axe temporel matériel à 250 Hz. Les marqueurs fournis décrivent les interventions, indépendamment de l'estimation des 29 champs.

Il s'agit d'identifier une situation **déjà perturbée**, à +8 s après marqueur, contre la situation appariée 30 s avant ; ce n'est pas une alerte anticipée. Les trois fenêtres contiguës imbriquées de 256, 512 et 1 024 échantillons représentent 1,024, 2,048 et 4,096 secondes de support nominal (premier–dernier échantillon séparés de respectivement 1,020/2,044/4,092 s). Aucune interpolation ou compaction. Les fenêtres gardent toutes leurs grandeurs séparées ; le moyennage des erreurs par sujet sert seulement à ne pas surpondérer un participant.

- `ABP` : flux primaire ; `RED` : même flux à un temps antérieur (-6 s), acquisition temporelle supplémentaire non identique à une réplique ; `COMP` : flux ECG synchrone complémentaire, même budget en nombre d'échantillons que RED. Le groupe complémentaire n'a pas d'avantage chronologique.
- Contrôle physique `ANGLE` : angle de table mesuré, modèle de contrôle séparé ; il ne peut pas être assimilé à l'orientation corporelle lors d'un lever actif. Il n'entre dans aucun des modèles ABP ou ECG.
- La cible est le marqueur de perturbation, non une classe clinique ou dynamique physique établie.
- `RAW` = huit caractéristiques simples de chaque vue (voir protocole) ; `RAW29` = RAW + 29 champs typés de V3.4.5 F3 par fenêtre, sans moyenne inter-ancres. Les catégories, valeurs indisponibles et masques restent distincts. LR et ET fixés avant résultat ; standardisation et imputation éventuelle ajustées uniquement DEV, garde de résolution et seuil de clipping déterministes.

## Intégrité et partitions

Trente sources téléchargées, toutes conformes à l'index officiel SHA-256, et 30 contrôles de checksum WFDB par canal (30 contrôles complémentaires des premières valeurs). Les 10 personnes sont disjointes entre **6 DEV et 4 HELD**. Le gel avant calcul est documenté dans `protocol.json` et `GELS.sha256`.

33 événements appariés DEV (11 lents, 11 rapides, 11 levers), 20 HELD (7 lents, 7 rapides, 6 levers). Quatre marqueurs de tilt ambigus ont été refusés en DEV ; cinq candidats proches d'un marqueur additionnel (dont troubles de signal) ont été refusés (1 DEV, 4 HELD). 106 fenêtres-ancres appariées (66 DEV, 40 HELD). **954 batteries, 27 666 entrées typées** (25 967 points disponibles, 954 catégories et 745 NON_ESTIMABLE), trois vues et trois horizons pour chaque ancre. L'absence d'anomalie explicite ne garantit pas l'absence d'artefacts. Les pas ADC déduits des gains numériques ne sont pas une incertitude absolue de mesure. Aucune donnée individuelle ou valeur par personne n'est publiée.

## Résultats réservés

Brier moyen équilibré entre sujets, plus petit = meilleur. Le constant équilibré vaut 0,25.

| Comparateur | LR | ExtraTrees |
|---|---:|---:|
| ABP RAW | 0,220204 | 0,214751 |
| ABP RAW+29 | 0,216008 | 0,210703 |
| RED RAW | 0,193471 | 0,207968 |
| RED RAW+29 | **0,175988** | **0,198176** |
| COMP RAW | 0,192923 | 0,219194 |
| COMP RAW+29 | 0,250604 | 0,215721 |
| ANGLE RAW (contrôle séparé) | 0,121074 | 0,110067 |

En comparaison non-contrôle, RED RAW+29 obtient le Brier minimal. COMP RAW+29 ne bat pas la lecture temporelle RED RAW+29 ; ne réduit pas non plus le Brier par rapport à COMP RAW d'au moins 10 %. Le faible gain local d'ABP RAW+29 et le gain de RED RAW+29 ne constituent pas une confirmation indépendante.

Les conditions lentes sont difficiles même avec les meilleurs modèles ABP (RED RAW+29 LR 0,325123, ET 0,271141), tandis que le lever est plus discriminant (RED RAW+29 LR 0,067501, ET 0,140). Le bon score de l'angle sur les tilts s'explique par l'action physique directement observée ; le score sur les levers reste près/au-dessus du constant (0,298 LR, 0,307 ET). Ce n'est pas une preuve de mécanisme causal détecté.

À seuil fixe 0,5, COMP RAW+29 déclenche au moins une fausse alerte sur trois des quatre personnes HELD en LR, quatre en ET. Sensibilité moyenne 0,817/0,908 ne suffit pas à justifier une alerte. Avec 4 personnes réservées, même zéro faux positif donnerait une borne supérieure exacte unilatérale 95 % de 52,71 %. Aucune exchangeabilité entre avant et après la perturbation n'a été démontrée ; les faux positifs sont des observations empiriques et non des p-valeurs C7. La chronologie n'est ni randomisée, ni reconstruite.

## C1–C8, référence 4, limites et suite

Ce pilote observe effectivement des changements physiologiques temporels et un contrôle indépendant, mais ne mesure ni une dimension spatiale ni un flot physique de renormalisation. Aucun résultat ne permet la qualification physique de la référence 4. Les estimateurs F3 restent des descripteurs ; leurs disponibilités sont conservées séparément dans le JSON. Les 4 groupes réservés sont indépendants par personne, mais pas une seconde cohorte externe.

Le protocole complet, les scripts, les agrégats, le contrôle et la recette source sont publics. La source prospective [CVES, DOI 10.13026/C2DW96](https://physionet.org/content/cves/1.0.0/) est un programme postural dans une cohorte distincte incluant 120 participants déclarés et des mesures physiologiques complémentaires ; ses marqueurs et supports réels doivent être qualifiés prospectivement avant d'y transférer un modèle. Elle n'a pas été consommée ici.

Les 7 portes préfixées échouent, y compris le minimum de 10 personnes HELD. **Ne pas adopter une nouvelle route, ni ajuster les 29 ancres, ni supprimer C7/C8 sur la base de ce pilote.** La mesure complémentaire doit être qualifiée par contexte et comparée à une mesure temporelle utile, pas simplement déclarée informative.

## Vérification finale

Un second rejeu intégral (les dix acquisitions et les 954 batteries recalculées) produit un résultat agrégé identique à l’octet près : SHA-256 `b552c121141331c5190b1d2b81df9d0ca4bb2c9fa8548cee591063b97047a534` (voir `replay_verification.json` pour la valeur exacte). Audit structurel : 272 assertions. Conversion CSV : six assertions sur fixture synthétique, y compris conservation du pas temporel, du marqueur et d'une valeur manquante, et refus d'écrasement.
