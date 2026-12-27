# Proposition H8 — séparation de la qualification en deux rubriques (non testée, non adoptée)

Suggestion de l'auteur le 27 décembre 2026, pendant S74. Les protocoles S74 C1–C7 et les textes historiques restent inchangés. Ne pas dénombrer huit phases physiques : les rubriques de mesure peuvent coexister. H7-1 à H7-6 restent confinement, rugosité/saturation, géométrie/transition, ralentissement/réponse, complexité, chaos. La H7-7 transversale est scindée comme hypothèse H8 :

- **C7 : hypothèses nulles conditionnelles**. Une hypothèse nulle nommée spécifie quelles propriétés du signal, du support, du contrôle et du mécanisme sont conservées. Permutation, IAAFT, AR, bruit blanc, oscillation stationnaire ou nul de dérive ne sont pas interchangeables. Quantifier les tailles d'effet dans l'estimand propre, rangs, multiplicité et puissance ; compatibilité ne signifie pas preuve du nul, rejet ne signifie pas causalité ou chaos.
- **C8 : métrologie, identifiabilité et qualification de l'observation**. Vérifier résolution, unités, support et continuité, cadence/temps physique, durée, m/τ/Theiler, sensibilité à l'instrument, confondants et alias, disponibilité/abstention. Un champ non estimable n'est pas une valeur nulle. Les tests de stabilité informatique et l'incertitude sont distincts des hypothèses statistiques. C8 qualifie quelles comparaisons C7 sont admissibles.

## Matrice logique proposée

| C8 (observation) | C7 (hypothèse nulle définie) | Interprétation admissible |
|---|---|---|
| Qualifiée | Non rejetée | Données compatibles avec ce nul à la résolution/pouvoir disponibles. |
| Qualifiée | Rejetée | Écart à ce nul; attribution physique et régime restent à tester. |
| Non qualifiée | Valeur éventuellement calculable | Aucune inférence valide sur le nul; ne pas appeler p faible découverte. |
| Non qualifiée | Non estimable | Abstention explicite, tester support, mesure complémentaire ou protocole adapté. |

Des témoins connus illustrent la distinction : alias de cadence (S73-M), gain instrumental construit (S73-C), rejet d'un nul inadéquat sur sinusoïde sans rupture (S45), changement de signe de Levina–Bickel avec m sur le même signal (S43). L'observation préalable à toute évaluation de nul ne fournit pas de nouvelle dimension d, et le nul n'est pas un régime. Retenir l'égalité de nombre d'observations indépendamment du coût matériel.

**Test prospectif proposé pour la suite :** factoriser qualité/observabilité et vérité nulle/alternative sur familles indépendantes, avec 4 cellules, modèles nuls adaptés/mal adaptés et mêmes supports d'estimand. Comparer H7 qualification fusionnée à H8 deux mécanismes diagnostiques, même information et même capacité, puis mesurer fausses alertes, couverture et risque sélectif. Fixer seuils, n et contexte avant réserve. Cette note ne constitue ni un nouveau protocole lancé ni un résultat expérimental H8.
