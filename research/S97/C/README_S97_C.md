# S97-C — Réseau de relations partielles et acquisition ciblée
## Résultat
**6/8 portes locales. Pas de supériorité du choix adaptatif sur le pont fixe fort, ni validation opérationnelle.** Les 672 mondes réservés (96 par famille) comprennent 384 mondes nominaux accessibles (ordre uniforme, mélange/rang, sélection XOR sur deux relations, bruit déclaré), 192 cas de biais cachés et 96 refus déclarés. Tous les plans ont quatre créneaux, jamais la mesure directe de la cible.

| Plan | Brier nominal (384) | Erreurs | Cibles certifiées* | Ordres complets |
|---|---:|---:|---:|---:|
| Adaptatif orienté vers la cible | .120755 | 87 | 178 | 0 |
| Deux ponts fixes | .120755 | 87 | 178 | 0 |
| Chaîne fixe | .175618 | 110 | 12 | 0 |
| Ordre-entropique | .170929 | 97 | 0 | 0 |
| Aléatoire | .170427 | 98 | 28 | 0 |

*Certificat logique uniquement si les comparaisons sont supposées exactes. Aucun certificat erroné sur les conditions nominales. Pas de certificat sous bruit déclaré positif. L'adaptatif ne bat pas le pont fixe, gain à l'arrondi près zéro. Par rapport à la chaîne, à l'ordre-entropique et à l'aléatoire, les gains Brier sont respectivement .054863 (IC99 [.031589,.078144]), .050174 ([.026604,.073441]), .049672 ([.026466,.072832]). IC bootstrap apparié par monde, non corrigé pour multiplicité. Les distributions hors prior sont incluses : cela n'autorise pas l'interprétation de la probabilité comme calibrée.

La sélection XOR (la cible et les deux relations vers le même sommet proviennent d'un ordre total) produit 96/96 certificats d'orientation : c'est une propriété des contraintes sélectionnées, pas une intervention ou un mécanisme causal. Au contraire, sous inversion cachée, 73/96 erreurs, 45 faux certificats ; sous polarité cachée dépendante du contexte, 73/96 erreurs, 46 faux certificats. Les observations restent cohérentes avec l'ordre inversé ; aucune méthode ne peut détecter une inversion globale non déclarée à partir des comparaisons seules. Les 96 mondes au support invalide déclaré sont tous refusés. L'orientation cible et la chronologie entière sont deux estimands distincts.

## Limites et reproduction
Les 29 champs ne sont pas évalués sur un ordre arbitraire. La preuve combinatoire est indépendante du monolithe : permuter les mêmes instantanés ne change pas le support transversal, et une transformation déterministe de ce support ne crée pas un bit d'ordre indépendant. Il faut qualifier une acquisition complémentaire et son orientation. V3.4.2 intacte, référence 4 inchangée. Aucun transfert réel ni causalité ni nouveau régime physique établis. Le coût égal est un nombre de relations et non une équivalence matérielle. Quatre relations ne peuvent pas déterminer un ordre total de six distincts dans ces cas.

`python run.py --part DEV --out REPLAY_DEV.json` (CAL, HELD analogues), comparer octet à octet aux JSON inclus. `python audit.py` vérifie les postérieurs par énumération et poids rationnels entiers indépendamment, les refus, les identités de renversement exact et les compteurs. `sha256sum -c preheld.sha256` vérifie le protocole et script scellés avant HELD. Aucun ajustement aux résultats réservés.
