# S79-B — Réplication non linéaire indépendante : réponse contrôlée, 29 champs et classes

**Statut scientifique : 1/6 critère, uniquement le contrôle de fausses alertes du nul C7 nommé; 0/5 critère prédictif. Aucune adoption.**
V3.2.5 et les textes théoriques restent gelés. Les systèmes sont simulés, sans prétention de validation universelle, de causalité observée ni d'identification du chaos. La référence 4 n'est pas testée dans ce banc; un autre banc S79 traite la question.

## Construction et budget

- Trois familles DEV/CAL de récurrences bornées : tanh, sinus, saturation rationnelle.
- Trois mécanismes entièrement nouveaux dans HELD : quadratique couplé, rotation dépendante du rayon avec saturation, mélange polynomial récurrent. 36 groupes supplémentaires réservent les trois familles connues à nouvelles plages de paramètres. 60 DEV, 30 CAL, 72 HELD indépendants au niveau système (12/famille), 36 de transfert de mécanisme. Aucune réserve pour le développement et l'ajustement; aucune répétition temporelle assimilée à un groupe.
- Pour chaque groupe, une perturbation contrôlée ±0,05 le long du premier axe à base initiale fixée, deux trajectoires x+ et x−; les deux capteurs mesurent leur différence coordonnée par coordonnée. Chaque différence scalaire coûte deux vraies lectures; pour 2 coordonnées et w points, 4w lectures scalaires. Observation bruit blanc indépendant de σ=0,025 par lecture (variance 2σ² par différence), mêmes bruits potentiels en contrôle alias apparié. Le capteur déclaré y du contrôle alias mesure x au lieu de y; rang de l'observation déclaré2, réel1, sans accès à ce dernier pour les prédicteurs.
- Cible indépendante de l'acquisition : seconde intervention dans une direction aléatoire à une autre base initiale, distance euclidienne vraie des deux trajectoires à h=16,64,192. Réponse `ln(1+||x+(h)-x−(h)||/0,1)`. Elle ne mesure pas un exposant asymptotique, l'ordre des classes, une bifurcation vérifiée ni un régime de chaos. Le mot « réponse » désigne ici une grandeur de simulation finie; aucun label D−4 construit des estimateurs.
- Fenêtres w=64,128,256, neuf orientations W→H. Les cibles appartiennent à la seconde expérience, non à la continuation du premier signal. Même pour h<w, aucune fuite de données dans la cible; ce sont des comparaisons de supports et de budget, pas des alertes temps-réel h secondes après l'origine commune.
- Tous les prédicteurs reçoivent exactement la même acquisition. Comparateur riche de 88 caractéristiques portant sur deux flux mesurés (résumés de forme/amplitude, 16 sous-blocs temporels par flux, FFT, 4 retards ACF, AR2, signal terminal, covariance). Les moyennes de sous-blocs résument **une même mesure**, jamais des ancres différentes. Les 29 champs sont calculés individuellement via `s57_qualified_battery(backend='f3', order='ordered_time')`, archivés avec catégorie, valeurs, status, unité, type, supports et qualification. Aucun champ n'est déclaré un régime physique.
- Standardisation et masques à partir du DEV exclusivement, seuil de dispersion numérique et refus des anciennes substitutions arbitraires; catégorie SpectralRegime séparée. Les 29 champs bruts et les variantes qualifiées gardent leur sens. Toute valeur numériquement disponible n'est pas nécessairement métrologiquement validée.
- Les deux variantes Ridge et RBF sont ajustées sur DEV uniquement. Toutes les fenêtres/orientations conservent les mêmes hyperparamètres déterministes. Le modèle RBF additionnel par classes utilise des noyaux distincts par classe et les six produits de paires, avec noyau de base des mesures physiques; les moyennes sont celles de **similarités de noyaux**, pas de dimensions. Ce sont des familles fonctionnelles différentes du RBF global (capacité pas exactement égale). Le contrôle de spécificité compare 16 partitions aléatoires de cardinalités identiques avec la **même architecture** et la meilleure partition choisie sur CAL avant réserve. L'H4 (C1–C4 du registre d'origine) et le regroupement littéral H8 (C2/C3/C5/C6) sont exactement le même partitionnement; un simple renommage ne peut apporter d'information. H8 C1/C4 figurent comme mesures de confinement/réponse descriptives dans le comparateur de base; C7 et C8 transversaux, aucune comparaison de nouvelles classes physiques auto-certifiées. Les groupes de type de quantité ont 28 classes, dont TwoNN/LB partagent un type. Atlas d'ablations Ridge à w128 pour chaque champ ajouté ou retiré, quatre classes ajoutées/retirées, 28 groupes par type, et résultats sur les trois horizons. Aucune causalité d'une interaction déduite d'une valeur prédictive.
- 131 modèles vectoriels gelés (393 sorties horizon), 56 592 prédictions réservées (deux conditions appariées), 1 404 batteries au total : (60+30+2×72)×3×2, dont 864 réservées. Chacune contient les 29 champs; les masques figurent séparément. Le nul HELD comporte 64 groupes de bruit sans perturbation distincts.

## Gel et qualification R0a avant réserve

Le protocole et R0 ont été scellés avant DEV. La métadonnée Levina–Bickel F3 s57 est imbriquée dans `known_support.qualification.status`, pas toujours dans `support_qualification`; tous les 360 DEV et 180 CAL sont AVAILABLE_DESCRIPTIVE. Le contrôle de support qualifié a été complété pour cette métadonnée. Une première comparaison du fit après lecture JSON a révélé l'ordre alphabétique des clés; R0a fixe explicitement l'ordre original du registre V25_BATTERY_NAMES. Les deux changements précèdent toute réserve et ne changent **aucun coefficient** ni score CAL: le fit reproduit est strictement égal à celui déjà sérialisé. R0, diff, protocole inchangé et note PREHELD_CLARIFICATION.md sont conservés. Le checkpoint de 476536 octets contient l'état réel des ajustements, transformations, groupes, choix CAL et empreintes. Relu exactement dans la sauvegarde privée avant que HELD soit généré. Aucun réentraînement ou sélection d'hyperparamètres sur HELD.

## Critères préétablis

Support principal w128/h64. Baisse MSE minimale 0,005, IC apparié des groupes inférieur >0 et permutation de signe unilatérale (hypothèse de symétrie), Holm sur cinq comparaisons. Bootstrap empirique groupé (10000 tirages), permutation 19999 tirages. Adoption seulement si toutes les portes passent.

| Critère | Gain MSE (positif = meilleur) | IC 95% | Holm p | Passe |
|---|---:|---|---:|---|
| G1 Rich Ridge → +29 bruts | +0,012593 | [−0,101950; +0,137672] | 0,8504 | Non |
| G2 Rich RBF → +29 qualifiés | −0,011702 | [−0,063084; +0,029242] | 0,8504 | Non |
| G3 +29 RBF global → H4/H8 littéral par classes | +0,023326 | [−0,007355; +0,065745] | 0,6595 | Non |
| G4 partition aléatoire random_3, choisie CAL → H4 | +0,017003 | [−0,007406; +0,056573] | 0,71895 | Non |
| G5 Rich Ridge → +29 bruts, mécanismes nouveaux | +0,121820 | [−0,032441; +0,334660] | 0,6595 | Non |
| G6 C7 nul sans perturbation: FPR≤5%, Wilson supérieur≤15% | 2/64 (3,125 %) | borne supérieure 10,697 % | distinct (pas Holm) | Oui |

**Aucun gain prédictif n'est confirmé.** H4 kernel MSE 0,455837, qualitativement inférieur aux 16 partitions aléatoires (minimum 0,457447, médiane 0,471588, maximum 0,483113), mais pas de différence significative avec la partition sélectionnée avant réserve. Le regroupement par type d'estimand atteint 0,445178, encore exploratoire. La spécificité de la taxonomie n'est pas démontrée. Le meilleur ajout individuel (CorrelationD2, MSE 0,717383) et le meilleur retrait (VisibilityGraph, MSE 0,722249) sont des recherches descriptives parmi 29 candidats, non validées et non utilisées pour sélectionner un nouveau modèle.

## Résultats multi-échelles

Les MSE clean ci-dessous proviennent toutes de la même observation; trois horizons h16/h64/h192.

| w | Rich Ridge | Rich Ridge +29 bruts | Rich RBF | Rich RBF +29 qualifiés |
|---:|---|---|---|---|
|64|0,7354 / 0,6158 / 0,5476|0,8755 / 0,6364 / 0,6700|0,6079 / 0,4620 / 0,5600|0,5959 / 0,4699 / 0,5602|
|128|0,9923 / 0,7495 / 0,7158|0,9583 / 0,7369 / 0,6758|0,5631 / 0,4675 / 0,5593|0,5844 / 0,4792 / 0,5674|
|256|0,8777 / 0,6622 / 0,7885|0,8820 / 0,6917 / 0,6864|0,5762 / 0,4514 / 0,5541|0,5832 / 0,4769 / 0,5655|

La différence relative varie selon l'horizon et le budget. Le RBF de base dépasse ici nettement Ridge +29, sans revendication d'une optimisation générale. En OOD w128/h64, Ridge de base 0,987429 → 0,865609 (+29), IC traverse zéro; RBF de base 0,443151 → 0,419376 (+29), descriptif sans porte dédiée. La contribution peut dépendre davantage de la géométrie et du modèle de prédiction que d'une structure universelle des classes.

Les deux variantes Ridge raw/qualified donnent les mêmes scores sur ce banc (les valeurs effectivement disponibles sont qualifiées descriptivement). À court w64, MaxLyapunov disponible dans 0/144 (144/144 insuffisants); à w128, w256, 144/144 disponibles localement, pas preuve du chaos. SpectralDimension 1,2,0 /144, respectivement. Les masques empêchent toute dimension moyenne.

## C7 et C8 restent transversaux

Le nul C7 est explicitement « aucune perturbation, bruit indépendant connu de différence ». Statistique maximum des moyennes standardisées de 8 blocs ×2 capteurs, Bonferroni global sur 16 tests **par fenêtre**. À la fenêtre principale, 2/64 témoins nuls rejettent, et 29/72 contrôles avec perturbation (28/72 alias). Le contrôle de niveau passe sous les hypothèses construites, mais la puissance est limitée; aucun rejet ne certifie une transition physique. Les trois horizons ne sont pas trois tests indépendants et ne font pas entrer une nouvelle phase dans la théorie.

C8 : rang réel2 sur clean, réel1 sous alias apparié pour tous, rang déclaré2 dans les deux. Le vrai rang est connu par construction, non deviné par le pipeline. Au support principal, Ridge brut passe de 0,736947 à 1,190196 sous alias, RBF qualifié de 0,479163 à 0,456405, H4 de 0,455837 à 0,416100. Les effets sont mixtes, donc la dégradation de capteur n'implique pas mécaniquement une hausse de toute perte prédictive; un capteur mal déclaré reste métrologiquement faux même lorsqu'un modèle en bénéficie ici. C8 doit vérifier la calibration indépendamment. Aucune inférence causale de ces résultats.

## Rejeu et stabilité numérique

Audit indépendant interne : 100684 contrôles DEV/CAL et 164512 contrôles complets, écart maximal 1,15×10⁻¹³ (comparaison des valeurs métriques de même exécution). Toutes les 56592 prédictions, 72 vérités de simulation vectorielle, statistiques et portes recalculées. Le rejeu complet des prédictions et du résumé est strictement égal, et six groupes témoins intégralement régénérés (72 batteries clean/alias), valeurs et métadonnées identiques.

**Attention à la vérité de trajectoire au long terme :** une implémentation scalaire mathématiquement équivalente de la simulation amplifie les différences d'arrondi. Comparées à la récurrence vectorielle gelée, les différences maximales de cible sont 2,89e−14 (h16), 2,56e−9 (h64 primaire) et 0,5997 (h192), deux groupes dépassant 0,1 au long horizon. Les valeurs alternatives et nombres sont dans numeric_sensitivity.json, diagnostic séparé après HELD; elles n'ont jamais remplacé les cibles historiques et ne sont pas une preuve de chaos déterministe. Une future étude devra distinguer cible de trajectoire et ensemble de réponses physiquement résolues. Ce banc ne prouve pas la portabilité bit-à-bit sous arithmétique modifiée. La vérification strictement vectorielle est distincte de cette sensibilité. La revue indépendante de campagne, avec sa propre implémentation scalaire, observe à son tour 5/72 groupes sensibles (3 quadratiques, 2 mixtes; 4 observations et 3 cibles avec différence >1e−8), écart maximal 3,112 sur l'observation et 0,341 sur la cible; seeds 7903005, 7903009, 7903021, 7903041, 7903069. Les écarts ne sont pas identiques entre implémentations scalaires, mais les trajectoires vectorielles reproduisent les archives. Le paquet de revue indépendant fournit les calculs source.

Voir REPRODUCTION.md pour rejouer en gardant les originaux intacts.
