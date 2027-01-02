# S132-E — V3.6.6 candidate, qualification explicite de portée C8–C10
**Correction logicielle ciblée**, pas une validation physique de TLog. Un seul fichier Python autonome, 29 champs, théorie et références préservés. Aucun nouveau modèle ni route CLI. Le registre H8 garde C1–C8, C9/C10 restent candidats. Les nuls C7, l'identité conditionnelle réponse-fluctuation S130 et les sorties historiques demeurent inchangés numériquement.

## Pourquoi cette nouvelle version ?
S131-E a reproduit le cas d'un catalogue à 16 états : un flux observé et deux déclarations externes contradictoires. Quand le transfert de référentiel est déclaré discordant, le contrat C9 préserve 3 hypothèses possibles (H02/H05/H08), tandis que l'ancienne vue inverse reste H02 et class_mc annonce une combinaison conditionnelle. Le menu d'acquisition historique disait ALREADY_QUALIFIED_OBSERVATION pour les coordonnées discordantes. Les résultats historiques étaient corrects dans leur propre portée, mais cette portée n'était pas suffisamment lisible localement pour une décision humaine ou automatisée.
La correction **ne change pas l'ensemble historique**, les nombres MC, l'ordonnancement, les paires d'acquisition ou les états d'origine. Elle n'élargit/rétrécit aucune boîte. Elle ajoute seulement une qualification explicite de portée lorsque le contrat d'incertitude S127 est activé. Aucun changement sans cette option (à part identifiant global de version si export H8).

## Utilisation
Conserver la même requête inverse et le même uncertainty_contract. Exemple complet dans examples/inverse_request.json.
```sh
python TLog_V3_6_6_Universel_Candidate.py --verify
python TLog_V3_6_6_Universel_Candidate.py --selftest-unified
python TLog_V3_6_6_Universel_Candidate.py --selftest-all
python TLog_V3_6_6_Universel_Candidate.py --inverse-catalog --input examples/inverse_request.json
python TLog_V3_6_6_Universel_Candidate.py --h8 --input examples/multi_request.json
```
Les routes H8 mono/multi et inverse direct retournent du JSON machine. Les paramètres, dispositions de fenêtres et labels restent ceux du contrat précédent.

### Nouveaux champs additifs
Au sommet du résultat inverse si uncertainty_contract est présent, decision_scope_alignment :
- schema = tlog-inverse-scope-alignment-v1 ;
- legacy_conditioning_set = views.not_excluded_ids ; uncertainty_conditioning_set = uncertainty.views.possible_ids (inclut les inconnus, pas une preuve d'intersection) ;
- uncertainty_contract_applied_to_legacy=false ; legacy_decisions_changed=false ; decision_certified=false.
- Chaque vue : comptes legacy, possible, robuste, irrésolu ; legacy_only_ids / uncertainty_only_ids, additional_uncertainty_unresolved_ids ; set_agreement ; complétude déclarative ; status.

| Nouveau statut | Signification |
|---|---|
| DECLARED_SCOPE_CONFLICT | Ensembles différents ou C9 ajoute une qualification non résolue. |
| ABSTAIN_UNRESOLVED_DECLARED_SUPPORT | Inconnus communs, aucun nouveau désaccord d'ensemble. |
| CATALOG_SCOPE_NOT_ESTABLISHED | Pas de complétude/gel qualifié déclaré, si pas de conflit précédent. |
| UNCERTAINTY_CONTRACT_UNAVAILABLE | C9 n'a pas évalué cette vue (paquet futur ou budget), comptes inconnus, jamais égalité implicite. |
| CONDITIONAL_SCOPE_CONCORDANT_NOT_CERTIFIED | Ensembles identiques sous déclarations, sans inconnus ; ne certifie ni une observation réelle, ni un mécanisme unique, ni la causalité. |

Le statut est un avertissement de provenance, pas un nouveau score ou une décision physique. Les comptes, ensembles et indicateurs permettent de distinguer les motifs simultanés. Une concordance possible ne prouve pas une contenance robuste. Un catalogue vide ou incomplet peut rester hors-catalogue même si ses deux voies concordent. Toute qualification repose sur déclarations, sans calibration instrumentale automatique.

Les sections mc_diagnostic, class_mc et acquisition_diagnostic exposent scope_alignment et un pointeur vers les vues. Chaque entrée MC de vue, requête class_mc et vue/candidat du menu d'acquisition reçoit scope_alignment avec conditioning_set=legacy_not_excluded_ids, uncertainty_contract_applied=false, decision_qualification et decision_certified=false. Les noms/status historiques restent lisibles par les consommateurs existants. Les nouvelles données indiquent précisément ce qu'ils ne recouvrent pas.

### C10 : portée locale et transversale
Pour chaque candidat d'acquisition, legacy_status_scope=BASE_INVERSE_DECLARATION_ONLY. La qualification de l'observation C9 est commune à sa coordonnée, indépendamment de la vue. On expose :
- uncertainty_observation_scope=ALL_DECLARED_UNCERTAINTY_VIEWS ;
- uncertainty_observation_source_views : vues qui ont réellement examiné cette coordonnée ;
- uncertainty_observation_evaluated_in_current_view : true/false, pour ne pas confondre une qualification globale et la vue actuelle ;
- uncertainty_observation_qualification : DECLARED_OBSERVATION_CONDITIONAL_ONLY / UNRESOLVED_UNDER_UNCERTAINTY_METADATA / NOT_EVALUATED_IN_DECLARED_UNCERTAINTY_VIEW / UNCERTAINTY_CONTRACT_UNAVAILABLE ;
- uncertainty_observation_reasons : uniquement motifs de l'observation, pas les échecs des prédictions d'hypothèse.

Une coordonnée qualifiée dans une autre vue disjointe ne signifie pas qu'elle est évaluée dans la vue actuelle ; la liste de provenance et le booléen le disent explicitement. Les raisons peuvent être agrégées sur les vues pour la même observation globale ; elles ne constituent pas une qualification indépendante des acquisitions. Une prédiction manquante ne dégrade pas automatiquement la qualification de l'observation elle-même. Le menu conserve l'ancien statut ALREADY_QUALIFIED_OBSERVATION mais ne l'assimile plus à une qualification C9 ou décision réelle. Coût, accès, indépendance et transfert ne sont pas vérifiés.
Le réajustement de MC/C10 sur l'ensemble d'incertitude possible serait une **autre option** à définir et qualifier : les possibles incluent des inconnus, et les fréquences de lignes uniformes ne sont pas des probabilités physiques. Ce candidat ne le fait pas.

## Ce qui n'est pas intégré
L'écriture canonique conditionnelle d'une référence R=pa/(p−2) n'est pas introduite dans cette version. L'identité doit être reliée à un mécanisme et à un estimand précis, avec unités et p/a déclarés, puis évaluée sur un protocole séparé avant de l'incorporer au contrat de référence H8 existant. Pas de déplacement du 4, pas d'ajustement caché, pas de confusion avec les moments de retour R0/R1. La correction de portée est indépendante de cette recherche.

## Validation
Parent V3.6.5 SHA a5dcc2ec8caac7b99e383d6e70b168e8bbde14208114178bf6bfe500ca612ce4. Candidat R1 SHA 6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca, taille 1 203 848 octets. 25 sections scellées, 20 inchangées, 5 modifiées uniquement pour provenance/version, tests et documentation d'interface ; textes théoriques et registre exacts à la vérification.
R0 conservée séparément (SHA ce2d2c4b…3f36), contre-revue a distingué l'évaluation dans la vue actuelle vs provenance globale, R1 ne change aucune arithmétique ou décision. R0 verify/unified/full passés, R1 ajoute le témoin disjoint-view (11 tests scope au lieu de 10).
Audit indépendant : 6 057 assertions, 144 demandes S131 et 576 vues exactes (352 concordances conditionnelles, 62 conflits, 98 inconnus communs, 64 complétudes non établies), 182 parités parent actives après retrait exclusif des nouvelles clés, 144 parités inactives exactes. 1 260 qualifications C10 et 1 260 provenances de vues contrôlées; 30 contrôles rationnels exacts d'intersection/containment chacun. Cas global C9 futur non décodé, refus de budget, prédiction seule discordante, coordonnées non évaluées, vues disjointes, tests trois CLI réelles, préfixes futurs invalides ignorés et sortie JSON stricte lors du rejet. Rejeu intégral de cet audit et des exemples identique à l'octet.
Régression S130 360 configurations de réponse/fluctuation et 3 679 assertions PASS ; route et calculs inchangés. L'audit R1 emploie le parent exact V3.6.5 et le script de requêtes synthétiques gelé S131 en entrée, vérifie la parité complète sans recalculer de nouvelles données.
Reproduire :
```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit.py --parent chemin/TLog_V3_6_5_Universel_Candidate.py --candidate TLog_V3_6_6_Universel_Candidate.py --s131-run chemin/S131/E/run.py --out audit_replay.json --examples examples_replay
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python regression_S130.py --parent chemin/TLog_V3_6_4_Universel_Candidate.py --candidate TLog_V3_6_6_Universel_Candidate.py --output regression_S130_replay.json
```
CI : le même vérificateur fail-closed et verrou d'environnement CPython 3.12 que S130, un job append-only spécifique pour S132, expected 344 tests unifiés et 393 complets (49 natifs). Rapport local de copie autonome et état final selftests dans ce dossier. Aucun changement des jobs ni du verrou précédents ; validation distante restant à effectuer séparément.
Toutes les fixtures sont synthétiques. Aucun régime, mécanisme causal ou référence universelle n'est validé nativement.
