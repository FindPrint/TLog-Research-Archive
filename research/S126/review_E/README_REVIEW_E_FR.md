# S126 — Contre-audit indépendant E, marges et périmètre A–E

**77 967 assertions réussies**. Aucune anomalie bloquante dans le périmètre contrôlé. Le moteur V3.6.3 et les sources auteurs demeurent intacts. Ce contrôle ne réévalue pas toutes les batteries F3, ne constitue pas une nouvelle réserve et ne valide pas une classe physique.

## E — Calibration par groupes et profils qualifiés

Les ensembles DEV=24 (6 par famille), CAL=36 (9 par famille) et HELD=24 (6 par famille) sont distincts. Les deux rôles et deux fenêtres d'un groupe ne sont pas des réplicats indépendants. Le SHA-256 de la calibration est celui archivé avant réserve. Les 1 008 valeurs des trois mesures directes sur les deux rôles et deux fenêtres des 84 groupes sont reproduites à partir des générateurs synthétiques déclarés.

La calibration rationnelle est reconstruite indépendamment : support DEV complet par coordonnée, ensemble exact des catégories, score maximum par groupe CAL, étendue DEV et refus infinis pour catégorie nouvelle, manque de support ou décalage sur une étendue nulle. Le rang CAL 8/9 correspond au niveau nominal 80 % sous échangeabilité. Les intervalles numériques de chaque enveloppe finie sont conservés, avec arrondi extérieur strict (pas plus d'une ULP nécessaire). Les deux familles AR ont une enveloppe CAL infinie pour FIELDS29 et UNION : leurs prédictions deviennent entièrement non établies, non des zéros et non un certificat. Les 106 et 110 coordonnées retenues pour les familles périodique et logistique restent partielles (116 possibles) ; DIRECT a 12/12 coordonnées et des enveloppes finies pour les quatre familles.

Les comparaisons exactes pour chaque rôle/échelle et vue conjointe sont reconstruites pour les 72 couples groupe/méthode. La vérité synthétique est réassociée par le numéro de graine après compilation ; la famille/étiquette HELD n'est pas un argument de la fonction compilatrice. La requête exemple V3.6.3 est rejouée exactement ; une observation future contenant une chaîne volontairement illisible ne révèle pas son contenu. Changer la graine Monte Carlo ne modifie pas les ensembles de vues exactes. Les fractions de comptage exact et de comptage sur trois lignes tirées, par classe, ainsi que l'écart rationnel absolu, sont recalculés. Aucun tirage MC ne remplace la vérification du catalogue entier. Aucun statut de causalité ou de certification physique n'est produit.

| Vue conjointe | Vrai label non exclu | Singleton correct | Singleton faux | Ambigu | Vide | Support incomplet |
|---|---:|---:|---:|---:|---:|---:|
| DIRECT | 22/24 | 17 | 1 | 5 | 1 | 0 |
| FIELDS29 | 22/24 | 0 | 0 | 24 | 0 | 24 |
| UNION | 22/24 | 0 | 0 | 24 | 0 | 24 |

Le compte 22/24 de rétention du vrai label par FIELDS29/UNION **n'est pas** une couverture qualifiée ni une validation comparable au directe : deux enveloppes sont infinies et l'ensemble reste ambigu dans tous les groupes. Le score de rang « couvert » lorsque q est infini est vacu, pas une preuve de qualité. Le comportement prudent conserve l'incertitude réelle mais ne permet pas d'attribution. Le catalogue est déclaré incomplet, les classes sont des hypothèses génératrices et non des labels physiques confirmés. C3/C5 ne sont pas testées dans E.

## Marges : possibilité et contenance robuste sous déclarations

Tous les calculs de marges sont reproduits en rationnel exact par la forme indépendante m=min(x−a,b−x). Une boîte d'observation de rayon hypothétique r intersecte un intervalle [a,b] si m≥−r ; elle y est intégralement contenue si m≥r. Le rayon est multiplié par l'étendue DEV globale propre à chaque coordonnée ; ni les incertitudes d'instrument ni une probabilité ne sont estimées. Les catégories sont comparées par égalité, les inconnues restent non qualifiées.

| DIRECT, fraction de l'étendue DEV | 0 | 0,01 | 0,10 |
|---|---:|---:|---:|
| Vrai label possible | 22 | 22 | 24 |
| Vrai label contenu | 22 | 11 | 6 |
| Singletons possibles | 18 | 18 | 18 |
| Singletons possibles mais sans contenance | 0 | 6 | 12 |
| Singletons possibles faux | 1 | 1 | 0 |

À marge croissante, l'ensemble possible ne diminue pas et l'ensemble entièrement contenu n'augmente pas, confirmé pour chaque profil et chaque méthode. Pour FIELDS29 et UNION, le vrai label possible passe de 22 à 24, mais les 24 groupes sont ambigus et la vraie famille n'est jamais entièrement contenue sur support complet. Un intervalle plus large peut supprimer une exclusion apparente sans fournir de capteur supplémentaire ni résoudre une ambiguïté. La présence d'un seul label possible, même correct, n'est pas la contenance robuste.

Cette logique confirme et précise le résultat mathématique de S126-U du parent : les identités d'intersection et d'inclusion des boîtes sont les mêmes. E utilise ici un rectangle par famille ; la requalification posthoc A du parent utilise une union de rectangles centrés sur plusieurs prototypes d'une même classe. La contenance intégrale dans un prototype unique est suffisante pour la contenance dans l'union, mais non nécessaire. Il faut donc conserver cette nuance dans les sorties. Une borne mal déclarée ou un catalogue incomplet peut éliminer le vrai mécanisme malgré une arithmétique exacte. Aucun de ces résultats n'est une estimation d'incertitude physique ou une validation de la référence universelle 4.

## Périmètre et intégrité des dix ZIP

Les dix ZIP publics/privés A–E sont contrôlés (CRC, noms uniques, absence de traversée de chemin, 316 entrées SHA-256 cumulées de manifestes imbriqués). A contient des preuves synthétiques : les tableaux NPZ bruts et de rejeu sont régénérés à l'octet près, y compris les positions NaN déclarées comme lacunes. Pour C, 60 groupes de générateurs sont régénérés, avec identité SHA des observations de base et égalité des vecteurs d'intervention, contrôle, réponse et idéale par action ; les fichiers de preuve dans les ZIP concordent avec la source synthétique de travail. E ne contient que des preuves synthétiques ; les signatures et marges archivées correspondent à celles examinées. B est un moteur/catalogue de test logiciel synthétique. Les deux ZIP D, données réelles, ne contiennent aucun waveform, intervalle individuel, annotation, entête original ou détail par participant, uniquement agrégats, codes, références et empreintes publiques. Ce contrôle D porte sur les archives de mon propre travail et ne constitue pas un contre-audit indépendant de son résultat scientifique.

Rejeu du script depuis le dossier contenant S126 : OPENBLAS_NUM_THREADS=1 python s126/root/review_E/review.py. Il requiert les preuves synthétiques A/C/E, les dix ZIP et le V3.6.3 gelé, mais ne lit aucune source biomédicale brute. Les détails et empreintes contrôlées figurent dans results.json. Aucun fichier auteur modifié, aucune publication effectuée dans cette revue.
