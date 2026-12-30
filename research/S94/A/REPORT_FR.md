# S94-A — V3.4.1 candidate (logiciel uniquement)

## Verdict technique

**Contrat W optionnel implémenté dans la section H8 du monolithe autonome.** Il ne s'agit pas d'un nouveau moteur, d'une nouvelle formule physique ni d'une validation des régimes. Aucune modification de la V3.4.0 gelée. L'analyse H8 traditionnelle reste inchangée en l'absence de l'option ; aucun nouvel estimateur et aucune agrégation des classes. Le 4 demeure la référence théorique historique non démontrée. Les 29 champs et leurs rôles H8, C7/C8 et les deux textes historiques restent intacts.

| Source | SHA-256 |
|---|---|
| V3.4.0 gelée | `e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e` |
| V3.4.1 candidate | `38fe9c94a17772270d29a05120bf5115a256ea5e98e2983203de7940bb443ba2` |

## Contenu

Le JSON H8 accepte `scale_contract`, avec schéma `tlog-h8-scale-v1`, sans nouvelle route CLI. `--h8` et `--analyze` restent les deux aliases. Avec cette option, un cutoff exclusif explicite et des fenêtres strictement imbriquées à fin commune, un axe déclaré ordonné avec cadence qualifiée, une pleine couverture et une disponibilité des observables externes avant le cutoff sont exigés. Les valeurs Q et R positives et déclarées de même unité, distinctes des dimensions estimées, définissent une trajectoire externe par intervalle. Pas de conversion d'unité implicite ni d'inférence physique.

La relation entre b et l'axe est soit `independent_declared`, soit `observed_axis_span`; dans ce dernier cas l'égalité b = dernier−premier est vérifiée numériquement et l'unité doit coïncider. Le chemin conserve le nombre de points, le span w_obs, la cadence, les b, leur rapport b/b0 et les statuts. Il ne prétend pas déterminer l'indépendance du signal Q, de R ou de b. Une incohérence de support, un manque d'information, une quantité non positive ou un signe exact perdu par la résolution numérique impose un refus.

La fonction historique `scale_tension` reste inchangée ; on réutilise son contraste logarithmique local et son cumul. Une correction numérique limitée et déclarée dans le nouveau chemin traite uniquement les rapports Q/R **exactement égaux sur les valeurs binary64 décodées** afin de ne pas inventer de variations entre rapports égaux. Les signes positifs et négatifs et leur ordre sont conservés séparément, sans les déduire des rôles C1–C6. Le C7 historique ne valide pas les trajectoires externes. Aucune p-value du trajet externe ni verdict scientifique automatique ne sont calculés.

## Témoin exécutable

L'exemple JSON contient les trois fenêtres n=64, 96, 128, avec w_obs=63,95,127 s et cadence déclarée 1 s, sur un axe entier qui commence à 2^53. La précision des coordonnées relatives est conservée par la qualification exacte existante. Les échelles externes b=1,2,4 m sont déclarées séparément des durées. Q/R=1,2,1 donne net=0, masses +0,693147 et −0,693147 et variation absolue 1,386294. Les signes du chemin ne sont pas annulés visuellement ni transformés en un régime physique.

Le rejeu du rapport H8 complet est identique à l'octet entre `--h8` et `--analyze`, avec PYTHONHASHSEED 0 puis 123, SHA256 `4f57f8f1cba58544127e8d2a54838f9b11c48dd6df29fe90479c3d68d8a5f76b`. Ce résultat prouve la reproductibilité de ce témoin, pas celle de toutes les acquisitions.

## Contrôles intégrés et intégrité

- `--verify` : 25/25 sections, SHA intégral canonique, deux textes théoriques, registre des 29 champs, parent, absence du moteur historique archivé conformes.
- `--selftest-unified` : **208/208** checks (24 rapides + 9 F3 + 175 extensions dont 15 S94).
- `--selftest-all` : **257/257** checks (49 natifs complets + 24 rapides + 9 F3 + 175 extensions). Les sorties stdout sont strictement JSON ; stderr conserve le journal des tests.
- Audit AST : 379/384 fonctions/classes antérieures à AST identique, aucune retirée, 3 ajoutées (déclaration, contrat, selftest), 5 fonctions modifiées (H8 analyse, CLI aide, manifeste, capabilités, aide main). 20/25 sections byte-exact, 5 modifiées. Les changements de version/source manifests et de tests sont intentionnels. Rebuild identique à l'octet à partir de la source gelée.

## Contrôles externes ciblés

**1 581/1 581 assertions réussies** dans `test_s94.py`, dont 1 500 propriétés algébriques sur 300 cas déterministes, 27 anciennes surfaces d'aide CLI (25 identiques modulo nom/version, deux messages H8 volontairement enrichis), trois routes historiques calculées à sorties byte-identiques (batterie F3, croissance native, qualification native), les deux textes théoriques via CLI byte-identiques, ancien H8 complet avec absence d'option égal modulo seule version, et H8 optionnel égal à l'ancien après retrait exclusif du nouveau sous-rapport/version. Requêtes nouvelles : disponibilité après cutoff, disponibilité avant fin de fenêtre, données manquantes, ordre/cadence, fenêtre rognée par detrend, unités, valeurs nulles/négatives, contrat ambigu, b dupliqué/régressif, support 2^53/chaîne décimale 10^19, stricte séparation de C7 et des valeurs externes, JSON invalide et absence d'écrasement. L'intégrale coïncide avec le primitif historique sur les 300 cas, et la subdivision préserve le cumul du témoin compatible. Les limites de résolution des logarithmes et les rapports b/b0 non représentables conduisent à un refus. Les égalités rationnelles exactes décodées ne créent pas de variation artificielle.

Ces tests CLI sont ciblés ; ils ne couvrent pas toutes les combinaisons numériques des 27 routes ni la certification inter-CPU/OS. Les autres 29 estimateurs sont préservés par design, et non réévalués scientifiquement ici. Le candidat doit rester qualifié uniquement au plan logiciel tant que les données scientifiques indépendantes ne démontrent pas davantage.

## Reproduction

Voir `GUIDE_V341_FR.md`, `PROTOCOL_FR.md`, `REPLAY_FR.md`, `ENVIRONMENT.json`, `MANIFEST.sha256`. Le `.py` autonome ne dépend d'aucun autre fichier ; le parent et les sources de dérivation sont nécessaires seulement pour les audits de campagne. Les sorties du rapport complet H8 sont vérifiées à l'octet sur le témoin indiqué ; les durées de tests sont spécifiques à l'environnement.
