# S41-R — pilote expérimental hydraulique : contradictions entre capteurs et conditions imposées

## Provenance et limites

Travail exploratoire sur **un seul banc hydraulique réel**, jeu officiel UCI 447 (Helwig, Pignanelli et Schütze, 2015, [DOI 10.24432/C5CW21](https://doi.org/10.24432/C5CW21), CC BY 4.0). Le ZIP source est vérifié par SHA-256 (voir SOURCE.json); aucun fichier de mesures brutes n’est redistribué. La cible est une fuite interne de pompe imposée (faible ou sévère contre absence), non une rupture chronologique, non un défaut de capteur, et non une vérité de régime physique C1/C2/C3/C4. Le protocole complet a été interrompu pour durée avant consultation d’un résultat; le repli équilibré, gelé avant toute lecture des scores, a été utilisé. Les 6 capteurs PS1–PS6 de pression nominalement à 100 Hz sont réduits à 300 moyennes consécutives de 20 observations sur les mêmes 60 s. Chaque modèle utilise exactement le même support de 1800 nombres par cycle. Les conditions, les dates et les index n’entrent jamais comme prédicteurs.

## Partition et exécution

- 18 cycles DEV dans 6 triplets de conditions nuisibles et 18 cycles HELD dans 6 autres triplets complets; 27 cycles sélectionnés exclus dès le protocole complet par embargo autour de toute ligne stable réservée. Toutes les partitions sont fixées par les trois conditions de refroidisseur/valve/accumulateur, hors fuite. Distance minimale d’un cycle DEV à une ligne stable réservée : 7 cycles.
- Répartition DEV niveaux 0/1/2 : {'0': 6, '1': 6, '2': 6}; HELD : {'0': 6, '1': 6, '2': 6}. Seuls les cycles étiquetés stables par les auteurs sont inclus. Un seul cycle médian par quadruplet complet; indépendance des six triplets réservés non garantie (même instrument et campagne séquentielle).
- Les modèles sont ajustés et hachés exclusivement sur DEV avant ouverture des données HELD. Aucun réglage d’hyperparamètres sur la réserve.

### Atlas de support et de contradictions

| Élément | DEV | HELD |
|---|---:|---:|
| Batteries natives | 108 | 108 |
| Champs batterie (29, catégoriel compris) | 3132 | 3132 |
| Champs numériques valides | 2661 | 2556 |
| Tensions intra-capteur orientées | 1296 | 1296 |
| Tensions intra-capteur disponibles | 984 | 924 |
| Couples de capteurs orientés | 540 | 540 |
| Tensions inter-capteurs orientées | 17280 | 17280 |
| Tensions inter-capteurs disponibles | 13628 | 12466 |
| Quatre diagnostics de bruit calculables | 400 | 384 |

Les champs numériques et les quatre diagnostics sont obtenus par V2.5.4 inchangée; T_log historique est conservé à n fixe (redondant avec la dimension) sans lui attribuer une information prédictive indépendante. Les directions inverses sont gardées dans l’atlas mais une seule orientation algébrique entre dans la modélisation. Les dimensions d’ancres de nature hétérogène ne sont pas interprétées comme une comparaison d’estimands identiques; elles sont des descripteurs statistiques. La Voie 1 réutilise la formule et quatre champs natifs déjà calculés, vérifiée contre son entrée directe sur DEV; F3 a exécuté quatre composantes gelées seulement, pas une analyse R2 complète.

- DEV : états F1 {'non estimable': 8, 'saturation': 100}; états holographiques F3 {'CRITICALITY': 5, 'SATURATION': 13}; qualifications spectrales F3 {'APPROXIMATE_WITHIN_DIAGNOSTIC_TOLERANCE': 8, 'FAILED_SPECTRAL_TOLERANCE': 10}.
- HELD : états F1 {'non estimable': 12, 'saturation': 96}; états holographiques F3 {'CRITICALITY': 7, 'SATURATION': 11}; qualifications spectrales F3 {'APPROXIMATE_WITHIN_DIAGNOSTIC_TOLERANCE': 5, 'FAILED_SPECTRAL_TOLERANCE': 13}.

Les scores de décomposition F3 avec B=8 ont une résolution minimale 1/9. Ils restent des descripteurs, même si le nul spectral passe; aucune preuve à 5 % n’est revendiquée. La fonction causale, attribution détaillée, robustesse, scan externe et phantom sont non exécutés dans le repli.

### Comparaisons principales sur les mêmes cycles réservés

| Modèle | Brier ↓ | Perte logarithmique ↓ | Erreurs / n | FP | FN | AUROC ↑ |
|---|---:|---:|---:|---:|---:|---:|
| prevalence | 0.22222 | 0.63651 | 6/18 | 6 | 0 | 0.5000 |
| LR:SIMPLE | 0.22670 | 0.64424 | 6/18 | 3 | 3 | 0.6111 |
| LR:SIMPLE+RAW | 0.26417 | 0.76772 | 6/18 | 4 | 2 | 0.5000 |
| LR:SIMPLE+TENSIONS | 0.30251 | 0.89648 | 8/18 | 4 | 4 | 0.5139 |
| LR:SIMPLE+RAW+TENSIONS | 0.30890 | 0.94175 | 8/18 | 5 | 3 | 0.5278 |
| LR:SIMPLE+F3 | 0.23680 | 0.66506 | 5/18 | 2 | 3 | 0.6250 |
| LR:SIMPLE+RAW+TENSIONS+F3 | 0.30620 | 0.93109 | 8/18 | 5 | 3 | 0.5139 |
| ET:SIMPLE | 0.23724 | 0.65982 | 7/18 | 3 | 4 | 0.5556 |
| ET:SIMPLE+RAW | 0.22422 | 0.63753 | 6/18 | 5 | 1 | 0.5694 |
| ET:SIMPLE+TENSIONS | 0.22044 | 0.62917 | 5/18 | 4 | 1 | 0.5833 |
| ET:SIMPLE+RAW+TENSIONS | 0.22115 | 0.63231 | 6/18 | 5 | 1 | 0.5278 |
| ET:SIMPLE+F3 | 0.23708 | 0.65888 | 7/18 | 3 | 4 | 0.5556 |
| ET:SIMPLE+RAW+TENSIONS+F3 | 0.22392 | 0.63825 | 6/18 | 5 | 1 | 0.5694 |

LR : régression logistique réguliarisée; ET : ExtraTrees à 300 arbres. SIMPLE contient des caractéristiques de pression, relations entre capteurs et moyennes par phase, sans connaissance des labels. RAW : 28 champs numériques potentiels, ancres et dimension F1. TENSIONS : différences signées intra/inter-capteurs, sans les doubles inversions. F3 : quatre composantes. Toutes les imputations, exclusions (minimum six cycles valides et quatre triplets DEV, IQR non dégénéré), échelles et indicateurs de manque sont ajustés sur DEV uniquement. Hors-support HELD : clip à ±5 IQR, documenté par modèle.

| Contraste primaire | Δ Brier (candidat − référence) | IC95 % apparié par triplet | Δ erreurs | Passe localement |
|---|---:|---:|---:|---|
| ET:SIMPLE+RAW+TENSIONS vs ET:SIMPLE | -0.01609 | [-0.04188; +0.01294] | -1 | Non |
| ET:SIMPLE+RAW+TENSIONS vs ET:SIMPLE+RAW | -0.00307 | [-0.01582; +0.01026] | +0 | Non |
| LR:SIMPLE+RAW+TENSIONS vs LR:SIMPLE | +0.08220 | [-0.02797; +0.21558] | +2 | Non |
| LR:SIMPLE+RAW+TENSIONS vs LR:SIMPLE+RAW | +0.04474 | [-0.02976; +0.14623] | +2 | Non |

**Bilan local : au moins un contraste échoue au critère local. Aucune adoption opérationnelle sur ce panneau de repli.** Le bootstrap a six unités de regroupement seulement, sans prétendre à six bancs indépendants. Les ablations additives et soustractives de classes (descripteurs contribuant à RAW) et les modèles seuls sont enregistrés intégralement dans RESULTATS_AGREGES.json; ce sont des explorations et non un choix rétrospectif de gagnant.

## Interprétation

- LR : comparer directement Brier 0.22670 → 0.30890 et erreurs 6 → 8; les contradictions ne démontrent pas nécessairement une information nouvelle indépendante des 29 champs dont elles sont calculées.
- ET : comparer directement Brier 0.23724 → 0.22115 et erreurs 7 → 6; les contradictions ne démontrent pas nécessairement une information nouvelle indépendante des 29 champs dont elles sont calculées.

Une éventuelle amélioration locale est un résultat de classement du composant affecté, pas une information de causalité, de détection universelle de chaos ni un remède. Une dégradation n’établit pas l’inutilité descriptive des contradictions. Pour une confirmation : plusieurs bancs indépendants, défauts instrumentaux disposant d’une mesure de référence séparée, plus d’unités et nouveaux groupes, et modèles figés avant mesure. Le monolithe universel et le Blackbox R2 ne sont pas modifiés.

## Sous-banc F2 indépendant

{
  "DEV": {
    "B_boot": 3,
    "B_iaaft": 3,
    "B_perm": 3,
    "c4_gate": {
      "DEGRADED": 2,
      "NON_APPLICABLE_NON_POWERLAW": 9,
      "PASS": 1
    },
    "completed": true,
    "cycles": 6,
    "cycles_planned": 6,
    "profiles": 12,
    "profiles_planned": 12,
    "qualification": "EXPLORATORY_INSUFFICIENT_RESOLUTION",
    "verdict_hypothesis": {
      "pas de plateau": 12
    }
  },
  "HELD": {
    "B_boot": 3,
    "B_iaaft": 3,
    "B_perm": 3,
    "c4_gate": {
      "DEGRADED": 5,
      "NON_APPLICABLE_NON_POWERLAW": 6,
      "PASS": 1
    },
    "completed": true,
    "cycles": 6,
    "cycles_planned": 6,
    "profiles": 12,
    "profiles_planned": 12,
    "qualification": "EXPLORATORY_INSUFFICIENT_RESOLUTION",
    "verdict_hypothesis": {
      "pas de plateau": 12
    }
  }
}

B=3 ne permet aucune décision inférentielle à 5 %; résultats descriptifs, jamais entrés dans les modèles.

## Qualification numérique complémentaire

Adaptateur local de calcul des fenêtres stables, sans modification du monolithe : 240 tableaux supplémentaires, les 29 champs de batterie du cycle réel DEV contrôlé et la sortie complète F1 sont strictement égaux. Sur cette comparaison seulement, durée de la batterie 1.830 s → 0.656 s. DEV a été calculé sans adaptateur, HELD avec adaptateur et rejeu par fonctions originales. Il ne s’agit pas d’un gain scientifique de détection.

## Contradictions et information : identité algébrique

Les 37,152 cases orientées ont été reconstruites exactement depuis les champs/ancres existants. Parmi elles 28,002 sont numériques et antisymétriques, les autres conservent leur indisponibilité réciproque. Les différences signées sont des transformations déterministes des informations natives, non des observables indépendantes. Elles peuvent rendre certains motifs accessibles plus facilement à un modèle (par régularisation, géométrie de décision, traitement de l’absence) sans augmenter l’information brute à support identique. Inclure la direction opposée comme seconde preuve serait un double comptage. Une éventuelle amélioration nécessite une comparaison à RAW seul et ne prouve pas une structure physique nouvelle.
