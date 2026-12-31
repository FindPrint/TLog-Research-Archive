# S17 — Information jointe irréductible aux marginales inférieures (parité connue)

Campagne synthétique gelée, graine OS unique 834231870. 72 banques indépendantes (24 entraînement, 12 calibration, 36 test tenu à l'écart), chacune 4 signaux de 64 mesures et deux mondes appariés : nul équilibré et contrainte de parité sur un sous-ensemble de degré 2, 3 ou 4. Les quatre familles de porteurs se distinguent par modulation d'amplitude, et les familles réservées comprennent une modulation de gain instrumentale commune. Il s'agit d'une construction de loi jointe artificielle, pas d'une dynamique physique ni d'une découverte de phase. Les 432 batteries natives se répartissent en 288 profils individuels non appariés et 144 profils du produit analogique synchronisé des quatre signaux. L'ordre des tuples est synthétique, sans prétention de chronologie physique.

La loi uniforme sur les 16 quadruplets de signes est comparée à celle uniforme sur les huit quadruplets satisfaisant une parité de signe ±1 sur un sous-ensemble connu du générateur (non communiqué au modèle). La projection sur n'importe quel sous-ensemble de taille strictement inférieure au degré de parité reste uniforme. Cette propriété est exacte par construction et vérifiée dans chaque strate de 16 tuples : 2 688 assertions de lois marginales inférieures, 864 vérifications de préservation de multiensembles et 20 contrôles d'égalité des matrices/scores concernés. Les valeurs analogiques ne sont pas présumées avoir exactement la même loi jointe inférieure ; l'égalité porte sur les signes et les marginales analogiques individuelles. Les deux mondes réutilisent les mêmes traces individuelles et mêmes profils non appariés ; seule la table de correspondance des indices change.

### Résultats principaux (log perte par banque)

| Degré vrai | Δ NLL du modèle d'ordre k vs k−1 | IC simultané 98,333 % | Critère gelé |
|---|---:|---:|---|
| 2 | −0,020447 | [−0,060662 ; +0,013333] | Non |
| 3 | −0,077077 | [−0,107214 ; −0,044412] | Oui |
| 4 | −0,171186 | [−0,268634 ; −0,056793] | Oui |

Le gain prescrit sur le log loss est observé aux degrés 3 et 4 sur les deux familles réservées. C'est une confirmation du banc de parité connu, et non une validation générale de détection. L'inaccessibilité de la relation aux marginales inférieures de signes découle directement de la construction. Aucun modèle de profil individuel non apparié ne peut distinguer les deux mondes : leurs entrées sont identiques et la log perte est exactement ln(2) sur les 72 observations réservées.

### Comparateurs et limites opérationnelles

| Méthode | NLL (72 mondes) | Erreurs seuil fixe 0,5 |
|---|---:|---:|
| Marginales / tous profils non appariés | 0,693147 | 36 |
| Signatures jointes ordre 2 | 0,701631 | 36 |
| Signatures jointes ordre 3 | 0,686222 | 36 |
| Signatures jointes ordre 4 | 0,646949 | 31 |
| Histogramme joint complet | 2,090853 | 36 |
| Analogique corrélations et différences pairwise | 1,573201 | 33 |
| Joint ordre 4 + C1–C4 individuels | 0,620380 | 34 |
| Joint ordre 4 + C4 indirecte | 0,667700 | 28 |
| Joint + simple produit analogique | 2,079958 | 38 |
| Joint + batterie produit analogique | 3,246838 | 36 |

Le pauvre transfert des modèles appris est essentiel : malgré le gain de NLL, le modèle ordre 4 donne 35 TP et 30 FP, soit 31 erreurs. La batterie native sur le flux joint dérivé n'améliore pas ce comparateur. Les 15 combinaisons de classes non appariées et jointes, ajouts/retraits de 29 champs, C4 directe et indirecte sont archivés. Quatorze ajouts individuels améliorent descriptivement NLL vs ordre4, onze retraits vs joint complet, sans multiplicité corrigée ni confirmation. Les résultats locaux ne justifient aucune adoption. Le cas de parité démontre le besoin d'un accès à la correspondance jointe ; un enrichissement de descripteurs marginaux ne la remplace pas.

### Contrôle de permutation : falsification majeure

Les permutations indépendantes des correspondances au sein des strates préservent les multiensembles des quatre capteurs. Le contrôle descriptif du générateur (manipulation_audit.json) vérifie que les 36 contraintes de parité idéales ont disparu : moment absolu de la cible 1 initialement, 0 dans les nuls équilibrés, moyenne 0,104167 et maximum 0,3125 après permutation. Aucun moment de degré 2 à 4 n'atteint 1 après permutation (maximum 0,375). Le témoin algébrique max|moment|=1 caractérise exactement ce générateur idéal sans ajustement ; cette démonstration descriptive n'est pas un nouveau protocole confirmatoire.

Les modèles appris échouent sur cette perturbation. Le modèle ordre4 classe 36/36 permutations comme structurées au seuil gelé 0,5. Le contrôle shuffle_diagnostic.json démontre que tous les nuls d'entraînement étaient exactement à zéro sur leurs moments joints. Les résidus d'échantillonnage des permutations sortent de ce support ; les 36 banques en ont au moins un. Les moments d'ordre 1 demeurent zéro. Le score moyen monte de 0,627613 (nul équilibré tenu à l'écart, déjà 30/36 faux positifs) à 0,748984 (permuté), avec mêmes marginales. La contribution moyenne à la variation du logit est +0,246980 ordre2, +0,202216 ordre3, +0,148630 ordre4, total +0,597825 ; variation positive pour tous les cas. Il s'agit d'une décomposition exacte du modèle fixé, non d'une preuve causale en système réel. Le modèle est extrapolé vers les résidus finis des nuls permutés et confond ceux-ci avec les contraintes idéales. Ne pas adopter ni présenter les deux succès NLL comme un détecteur opérationnel. Un prochain protocole devrait inclure ces nuls stochastiques dès la calibration, à nouveaux groupes et sans réajuster ce banc.

### Audit et disponibilité

Rejeu cache exact des fits, seuils, prédictions et métriques, 72 banques et 432 profils archivés ; régénération exacte des cartes d'appariement, des signaux et des 2 688 lois ; les annotations de vérité (degré, sous-ensemble, parité) modifiées n'affectent pas les scores. Pas de seconde exécution native de chaque batterie. Disponibilité des 144 profils individuels réservés : CorrelationD2 5, dimension spectrale physique 0, autres champs 144. Pour les 72 profils du produit joint : D2 42, physique spectrale 2, MFA et MaxLyapunov 70, autres 72. N/A et métadonnées conservées.

Conclusion : l'ordre de relation est une propriété du dispositif d'observation joint et de la loi choisie ; ajouter des statistiques déterministes aux mêmes marginales ne crée pas d'information jointe absente. Cette démonstration ne prouve ni l'existence d'une nouvelle classe fondamentale ni un attracteur physique. Aucun changement du noyau théorique et aucun détecteur adopté.
