# S110 — Contrats mathématiques d'observabilité, référence et atlas C1–C8

## Objet

Cette campagne est **une validation logicielle**, pas une nouvelle validation physique. Sur le fondement des démonstrations S108–S109, l'objectif est d'exprimer des conditions d'identifiabilité utilisables par le monolithe lorsque les nœuds, échelles et incertitudes sont déclarés. Référence parent V3.4.6 : SHA-256 `1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb`. Les originaux, les textes théoriques, la formule historique et les 29 champs restent identifiables et conservés. La nouvelle fonctionnalité est opt-in dans la route H8 existante ; pas de nouveau moteur, ni d'agrégation des ancres incompatibles.

## A — Enveloppe exacte de tension dans C8

[Note A](A/README_S110_A.md). Le contrat `tlog-h8-c8-envelope-v1` vérifie explicitement les nœuds exacts en coordonnée logarithmique externe, borne V de variation totale, éventuellement borne L de Lipschitz, provenance, déclaration d'indépendance des bornes et disponibilité dans le préfixe déclaré. Refus si les données ou déclarations nécessaires manquent : pas de borne inférée des 29 estimateurs, fenêtre ou taille d'échantillon.

Calcul rationnel : pour les observations exactes, V_min somme des différences absolues consécutives, la borne intermédiaire entre A et B est `[min(A,B)−(V−V_min)/2, max(A,B)+(V−V_min)/2]` ; avec L, intersection avec les cônes des extrémités. Les rapports rationnels exacts sont encodés par numérateur et dénominateur en chaînes JSON. On conserve les certificats strictement positifs, négatifs, zéro exact et ambigus plutôt que signer un milieu d'intervalle. Le code ne vérifie pas la vérité des déclarations physiques ou l'indépendance ; le résultat est conditionnel, jamais un intervalle de confiance ou une prédiction.

Les enveloppes sont ponctuelles et ne certifient pas une trajectoire commune. Exemple : X(0)=X(3)=0, V≤2 ; X(1) et X(2) peuvent chacun être entre −1 et 1, mais (+1,−1) conjointement est impossible, car |u|+|v−u|+|v|>2. Les nœuds incertains sont refusés plutôt que remplacés par des milieux ; une extension exacte sous contraintes d'intervalle est un travail séparé.

Banc autonome R1 : 48 DEV/384 HELD, dix comparaisons de seuil par groupe partageant des nœuds. 1 372 993 assertions exactes, 56 refus nommés, 11 situations numériques extrêmes et rejeu à l'octet près. Sans L : 223 signes positifs, 218 négatifs, 390 zéros, 3 009 ambigus. Avec L déclaré : 609 positifs, 602 négatifs, 401 zéros, 2 228 ambigus. 2 535/3 840 comparaisons resserrées et 534 valeurs-point (incluent des requêtes répétées ou nœuds exacts). Ce ne sont pas 3 840 essais indépendants ni un taux de faux positifs physique. R0 et R1 préservés et changement de garde documenté.

## B — Références concurrentes et calibration conditionnelle

[Note B](B/README_S110_B.md). Les références 2–6 sont exposées sans remplacer 4. Avec T_R=(D−R)ℓ et un modèle comportant librement ℓ, a T_R+cℓ = a T_R' + [c+a(R'−R)]ℓ. Dans les formes explicitement déclarées compatibles avec cette identité, le code indique l'alias ; il ne prétend pas analyser arbitrairement un modèle externe ni identifier R à partir d'une meilleure erreur de prédiction. À échelle fixe, un intercept libre peut absorber le même changement. Le canal d'étalon doit être annoncé séparément, avec estimand/unité/support, provenance, disponibilité et bornes compatibles ; aucune calibration n'est ajustée à la cible. Un intervalle honnête contient la vérité par hypothèse, et ce contrat n'est pas une validation de l'hypothèse physique qui le motive.

287 306 assertions indépendantes (8 849 cas d'intervalle nominal : 3 882 positifs, 3 882 négatifs, 34 zéros et 1 051 indéterminés ; 10 800 affectations pour chacune des deux identités algébriques), rejeux exacts. Une vérification contre la candidate provisoire rend le JSON strictement identique. Le monolithe ne modifie jamais en douce R=4.
## C — Atlas de réponse et visualisations

[Rapport C](C/README_S110_C.md). L'atlas exploite les sorties H8 déjà produites (aucun nouveau calcul des estimateurs ou des nuls) et garde 29 champs nommés, types et unités, rôle, fenêtre, représentation, état de support, tests C7 et qualification C8. La comparaison garde le signe, les variations brutes et les catégories ; la magnitude reste attachée à l'estimand approprié, pas comparée arbitrairement entre ancres. Les liens algébriques connus (dont Hurst/DFA) sont explicités. Les différences d'échelle ne prouvent ni délai temporel, ni causalité ; une paire complémentaire déclarée ne prouve pas l'indépendance ou l'information additionnelle. L'outil n'attribue aucune classe physique nouvelle.

Cinq pages SVG complémentaires sont produites pour la fixture A+B+C (douze pages au total en comptant les vues historiques). Le JSON reste autoritatif ; l'affichage ne recalcule aucun instrument. Vert signifie signe tranché **sous hypothèses**, ambre signifie ambigu, les statuts de refus restent visibles. Les enveloppes ponctuelles ne sont pas attribuées à une trajectoire commune. Contrôle visuel R0 a motivé deux corrections R1 : libellés longs et distinction du signe inversé de T par rapport à la pente inchangée. Les quatre profils atlas JSON restent exactement identiques. 5 888 assertions sur le snippet canonique ; 5 892 sur la candidate intégrée R1 ; cinq nouvelles pages déterministes, XML strict et protections de contenu. Les aperçus et anciennes preuves sont dans le ZIP C.

## D — Intégration et validation logicielle du .py unique

[Rapport D](D/README_S110_D.md) · [Guide V3.5.0](D/GUIDE_V350_FR.md). Candidat R1 `TLog_V3_5_0_Universel_Candidate.py` (1 058 004 octets ; SHA-256 `8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be`), une seule source autonome, 25 sections, 393 fonctions historiques : 386 inchangées au niveau AST, sept ajustements d'intégration, interfaces ou sceaux et quinze nouvelles définitions ciblées ; aucune fonction historique supprimée. Registres et textes théoriques vérifiés exacts. R0 source entière conservée en sauvegarde privée comme révision de travail non opérationnelle ; le passage R0→R1 ne change que la fonction de rendu `_h8_observability_svg`, en plus des métadonnées et sceaux. Aucun ajout de moteur.

La route H8 existante accepte l'objet optionnel `observability` (schema `tlog-h8-observability-v1`, sous-objets envelope/reference/atlas) pour un préfixe explicitement déclaré. Sans cette option, les tests de parité H8 vérifient des sorties identiques à la V3.4.6 hormis version. Aucune inférence automatique de bornes, relation log-échelle ou dimension physique. Respect de la coupure et non-divulgation future, JSON machine strict, protections des fichiers de sortie et SVG, reconstruction byte-identique.

| Contrôle | Résultat |
|---|---:|
| R1 verify : théorie, registre, sections, extensions et sceau | PASS |
| R1 selftest-unified | 245/245 |
| R1 selftest-all (native 49 + unified 245) | 294/294 |
| Nouveaux contrats intégrés | 12/12 |
| R1 audit API/CLI/AST | 38/38 |
| Rejeu historique adapté S94 sur R0 | 1 581/1 581 |
| Rejeu historique adapté S95 sur R0 | 418/418 |
| Rejeu historique S104 sur R0 | 14 669 assertions |

Les anciens bancs S94–S104 utilisés sur R0 sont clairement attribués à R0 : les seules modifications ultérieures portent sur le SVG ; R1 a subi sa propre suite complète et son audit CLI/AST. Ne pas appeler cela un nouveau calcul R1 des anciens bancs. La suite CI additive dédiée S110 vérifie les octets du .py dans un dossier isolé avec la dépendance verrouillée ; aucun ancien job n'est retiré.

## QA indépendant

[Rapport QA](Q/README_QA_FR.md). R1 : 9 204 assertions (7 394 pure math/AST, 1 766 F3/API/CLI/SVG, 44 révision/standalone), zéro échec ; R0 : 9 144 assertions natives/API supplémentaires sur son empreinte préservée. Le témoin indépendant de marginalité énumère 1 681 paires rationnelles dont 1 261 faisables : mêmes enveloppes [-1,1] mais différence jointe [-1,1], non [-2,2], la paire (+1,-1) est impossible. Les tests confirment `joint_extrema_certified=false` et l'annotation marginale dans SVG. Les chiffres d'audit peuvent se recouvrir : ils ne doivent pas être sommés comme des expériences indépendantes. L'absence d'erreur dans ces fixtures n'est pas une probabilité de réussite sur un système quelconque.

## Décision

V3.5.0 R1 devient la **candidate technique** d'utilisation, non une loi validée. V3.4.6 demeure disponible et vérifiable. Les conditions C8 sont universelles au sens d'un contrat mathématique explicite applicable indépendamment du domaine ; les valeurs des bornes, l'identification de D, la référence R et la disponibilité des mesures exigent une qualification propre à chaque acquisition. Rien ne force 4 ou ne fabrique une confiance de mesure. Les événements intra-fenêtre et la dépendance entre plusieurs enveloppes restent non identifiés en général ; un véritable gain prédictif, transfert physique ou diagnostic doit être testé séparément.
