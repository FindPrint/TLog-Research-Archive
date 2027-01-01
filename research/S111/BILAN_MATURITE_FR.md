# Bilan de maturité du pipeline TLog — avant l'ouverture des réserves S111

**État au 1er janvier 2027, après S110.** Ce bilan n'est ni une évaluation par les pairs, ni une méta-analyse : les campagnes, comparateurs, tailles et générateurs diffèrent. Les nombres d'assertions logicielles, de fenêtres et de décisions ne représentent pas des expériences physiques indépendantes.

## Qu'est-ce qui a effectivement progressé ?

| Niveau | Évidence | Ce qui manque |
|---|---|---|
| Outil logiciel | V3.5.0 R1, un seul fichier autonome à 25 sections ; 29 champs historiques conservés, 294/294 autotests, opt-in H8 et contrôles dédiés ; ancien code disponible. | D'autres plateformes et données réelles peuvent encore exposer des défauts. Aucun autotest ne valide la physique. |
| Métrologie C8 | Distinction de n, fenêtre w_obs, rapport d'échelles b, estimand, unité, support, résolution, orientation et source ; valeurs non estimables conservées ; bornes exactes de variation sous hypothèses déclarées (S109-A, S110-A). | Connaître les bornes et le mécanisme d'acquisition dans le monde réel ; une borne marginale n'est pas une trajectoire commune. |
| Mathématiques | Identité de tension logarithmique relative, additivité et renversement du signe, décomposition AC/atomique/singulière sous hypothèses, alias exact des références (S108-B, S109-A/D, S110-B). | Une démonstration de la valeur 4 et de son rôle physique universel ne découle pas de ces identités. |
| Profils des 29 estimateurs | Atlas signé par rôle C1–C8, estimands et supports distincts, pas de dimension moyenne S110-C. Les données réelles et synthétiques montrent des réponses conditionnelles. | Orientations et cascades prédictives répliquées sur des familles indépendantes, après exclusion des dépendances algébriques et des artefacts. |
| Information complémentaire | Une vue transversale peut lever un alias de deux observations temporelles ; elle ne remplace pas la chronologie (S105–S109). | Reproduire le bénéfice à budget identique, prospectivement ; changer de flux sans fuite, dans les contextes où il devient insuffisant. |
| Référence 4 | S104-C et S105-D présentent des seuils 2/4/6 selon l'opérateur déclaré. S109-D montre que les modèles à pente libre en ln b sont algébriquement indifférents à R. | Mesurer dimension et référence avec canaux indépendants, puis départager références fixes et modèles alternatifs sur une réserve. |
| Détection / transfert physique | Exemples de gains locaux, refus documentés, comparateurs simples parfois meilleurs. | Une validation sur de nouvelles acquisitions et familles, puis réplication ; aucune indication clinique. |

## Où le programme risque de tourner en rond

* S104-A : profils signés versus +29, deux modèles se dégradent ; 0/5 portes principales.
* S105-B : 5/8 portes, mais pas de gain incrémental général des 29 ni des contrastes, ni contrôle C7 suffisant.
* S106-B : 6/7 portes contrôlées, utile pour distinguer le temps de la géométrie, sans avantage général des 29.
* S107-B : 0/3 portes conjointes sur banc hydraulique ; S107-D : 0/2 portes conjointes sur PPG, comparateur mouvement 23/24.
* S109-C : sur 32 mondes réservés appariés P/I, le modèle temporel a exactement Brier .25 par alias ; transversal simple + ExtraTrees .11110, mais logistique .26840. Les ajouts de 29 et de signes ne battent pas les deux comparateurs ensemble. Le signal exploratoire de variation de |corrélation| 59/64 et rang apparié 32/32 justifie une réserve nouvelle, non l'adoption immédiate.
* S110 : nouvelle qualification **logicielle et mathématique**, non une répétition physique confirmatoire. L'atlas est une représentation contrôlée, pas une source indépendante d'information.

Ces résultats ne disent pas que les 29 estimateurs seraient inutiles. Ils disent que leur valeur spécifique dépend de la question mesurée et de ce qui est déjà observé. Toute transformation déterministe de champs déjà disponibles ne constitue pas une acquisition nouvelle. La moyenne des ancres est écartée, mais une grande collection de différences orientées peut rester algébriquement redondante.

## Décision avant S111

1. Distinguer réplication d'un signal prospectif sur mécanismes réellement différents, gain incrémental des estimateurs et avantage d'une nouvelle mesure.
2. Comparer les politiques de choix de flux au même coût de scalaires, avec une référence simple forte et une évaluation séparée du contexte caché ou erroné. La connaissance du régime ne peut pas être présumée.
3. Démontrer séparément le contrat mathématique joint de C8 ; aucune calibration externe inventée.
4. Qualifier les sources physiques et leurs incertitudes avant calcul de performance. Un no-go est une conclusion de conception, pas une évaluation négative de TLog.
5. Si aucune amélioration robuste n'est établie, ne pas ajouter de moteur ou prolonger automatiquement une suite de simulations similaires. Privilégier une collecte prospective indépendante et une synthèse des invariants/contre-exemples.

Le résultat le plus prometteur serait un choix **conditionnel et vérifiable** des observations, pas un nouveau scalaire universaliste. V3.5.0 demeure gelée à SHA-256 `8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be` pendant S111.

## Sources internes

[Rapports S104](../S104/README_S104.md), [S105](../S105/README_S105.md), [S106](../S106/README_S106.md), [S107](../S107/README_S107.md), [S108](../S108/README_S108.md), [S109](../S109/README_S109.md), [S110](../S110/README_S110.md).

[Monolithe V3.5.0](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s110-conditional-observability-evidence/TLog_V3_5_0_Universel_Candidate.py).
