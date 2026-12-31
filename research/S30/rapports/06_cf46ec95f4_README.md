# S30 — vérification indépendante du moteur et contrat logiciel d'acquisition

Le moteur universel demeure le fichier V2.5.4 original. Cette vérification appartient à la recherche séparée : **aucun second monolithe ni modification du moteur, de la théorie, des 29 champs ou des règles historiques**.

## Intégrité cumulée

- ZIP parent S29 : SHA-256 2fe79ce35a136c58b7d6601fef6088ba14d1988fb325a9596af63e4b389d7e5d.
- Moteur universel : SHA-256 631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67.
- Lecture en flux intégrale des **2 287 fichiers ZIP** : CRC vérifié, noms sûrs/uniques, aucun membre omis ; **2 286/2 286** empreintes du manifeste S29 concordantes. 35 ensembles manifestes/GEL (incluant le manifeste cumulatif) avec 7 718 vérifications d'empreintes concordantes, recouvrements compris, aucun manquant ni écart. Manifeste architecture S28 : 57/57 concordants dans archive et disque. Bytes outil archivés et outil de travail identiques.
- Le contrôle ne donne pas une signature d'auteur ni une preuve de validité scientifique des résultats archivés.

## Contrat externe d'acquisition adaptative : résultats de QA synthétique

Le protocole PROTOCOL_POLICY_QA.md a été gelé avant exécution (GEL.sha256). policy_contract.py implémente une **transaction de démonstration** séparée du moteur et distincte des modèles scientifiques appliqués dans S30. Elle n'a aucune dépendance au monolithe, n'utilise aucune donnée réelle, ne prétend pas sélectionner des mesures scientifiques utiles et n'est pas une adoption de politique. Les assertions testent uniquement des propriétés logicielles que doit respecter un dispositif d'acquisition prospectif.

**73 cas, 424/424 assertions réussies.** Le premier audit (71 cas, 413 assertions) reste conservé ; les deux cas supplémentaires du critère déjà gelé opposent des vérités cachées « stable » et « instable » et valident la même décision et le même journal. Tous les résultats et assertions initiaux sont identiques dans le rejeu final (amendement documenté). Le JSON complet policy_qa.json a été rejoué à l'octet près. 20 graines de décision distinctes, tirages dédiés reproductibles pour chaque unité, changement explicite de domaine via index de décision. Ce contrôle de non-collision sur 20 graines ne constitue pas une preuve d'indépendance statistique des unités ni de la qualité du générateur.

### Invariants effectivement vérifiés

| Contrôle | Résultat |
|---|---|
| Coût | Initial = 8 lectures simulées ; action 4 lectures = coût final 12, reste 0. Coût après commit comptabilisé avant accès au candidat et conservé pour tout échec/duplicata. Budget insuffisant connu dès le départ : 0 nouvelle dépense. Un initial déjà acquis au-delà du budget est détecté et déclaré, pas masqué. |
| Sélection avant information retenue | Signature sélecteur : features immuables initiales, menu, budget restant, seed. Le vault et la vérité ne sont pas passés au sélecteur. Les journaux imposent choix → charge → lecture. Altérer tous les candidats cachés, retenu ou non, et rendre la vérité inaccessible ne change pas la décision/charge si les features initiales restent identiques. Rendre le candidat choisi invalide change l'issue, non la décision précédente. Altérer le désaccord initial change la décision dans le cas prévu. |
| Coût en cas de refus | Action hors budget éliminée avant choix; absence d'action = aucune charge supplémentaire. Types unsupported, action dupliquée, coût négatif/flottant/booléen refusés. En cas d'échec post-engagement (taille, timestamp, identité, origine, horloge, retour indisponible), coût maintenu et pas de second accès. |
| Temps et observation | Timestamps initiaux absents, dupliqués, désalignés, valeurs non finies, unité/provenance absente ou incompatibles et sémantique temporelle non déclarée sont refusés sans accès aux candidats. Pas de tri, compaction ni temps déduit du rang. |
| Duplicata | Copie exacte sous alias et nouveau groupe déclaratif : coût supplémentaire 4, 0 payload distinct supplémentaire et 0 crédit d'unité indépendante. Extension d'une origine déjà observée : contenu distinct possible, mais 0 crédit d'indépendance. Contenu distinct d'une nouvelle provenance : indépendance reste inconnue, pas d'imputation n_eff. |

### Limites et décision

L'unité de coût est une lecture synthétique avec coefficient entier déclaré ; pas de coût monétaire/matériel, de latence ni de temps machine réel. Horloge et provenance sont des déclarations pour fixtures discrètes, non une authentification de synchronisation. Le seuil interne de désaccord >1 est uniquement une convention de démonstration sur les petits tableaux fixés, pas un seuil du moteur. Une décision par unité seulement. L'interface pure et les tests de mutation n'établissent pas une isolation de sécurité contre un sélecteur malveillant ou des canaux cachés. Un hash d'égalité exacte détecte les duplicatas exacts, pas toute redondance statistique ou informationnelle ; une origine différente n'établit pas l'indépendance. Aucun score d'efficacité/coverage/risque n'est évalué ni réglé dans ce banc. Les résultats scientifiques S30 doivent être lus séparément.

## Rejeu logiciel terminé

Le point d’entrée --verify a confirmé 10/10 sections, théorie, registre et gel legacy. Le rejeu --selftest-all, sur CPU0 unique, a terminé code 0 : **49/49 tests natifs (430,01 s de durée murale sous concurrence) et 11/11 tests rapides**. Les empreintes du moteur avant/après sont identiques. Aucun gain ou ralentissement intrinsèque du moteur n’est inféré de la durée murale.

## Rejeu du contrôle

Depuis S30/verification avec l'archive S29 à la racine :
~~~sh
python check_parent.py
sha256sum -c GEL.sha256
python audit_policy.py
sha256sum -c policy_qa_first.sha256
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
CPU=$(python -c 'import os; print(min(os.sched_getaffinity(0)))')
TOOL=../../S28/architecture/TLog_V2_5_4_Pipeline_Universel.py
taskset -c "$CPU" python "$TOOL" --verify --output verify.json
taskset -c "$CPU" python "$TOOL" --doctor --output doctor.json
taskset -c "$CPU" python "$TOOL" --selftest-all --output selftest_all.json
sha256sum -c MANIFEST.sha256
~~~
Les tests natifs et rapides sont des tests logiciels du moteur exact ; ils ne valident pas la physique ni de nouvelle classe. Python 3.12.16/Linux, dépendances détaillées dans doctor.json. Une seule CPU, aucune installation automatique. L'environnement ne certifie pas les branches optionnelles dont les dépendances manquent.
