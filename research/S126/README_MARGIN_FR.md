# S126-U — Marge d'incertitude : possible, robuste, inconnu
Pour un profil vectoriel dont chaque coordonnée possède une borne d'erreur indépendante déclarée, la marge produit une boîte d'observation. La compatibilité **possible** signifie que cette boîte intersecte celle d'une hypothèse ; la compatibilité **robuste sous les déclarations** signifie qu'une même hypothèse contient toute la boîte. Ce n'est jamais une garantie que le mécanisme physique est vrai. Une seule hypothèse possible peut simplement toucher la frontière et n'être robuste pour aucune valeur incertaine complète. Une coordonnée inconnue ne doit ni devenir zéro ni exclure une hypothèse ; la robustesse complète est refusée. Un catalogue incomplet peut manquer le mécanisme vrai même si l'unicité mathématique existe. Un modèle de bruit faux peut exclure la vérité malgré des intervalles précis.

Banc rationnel de 256 profils à chaque rayon (5 rayons) : 13 572 assertions, monotonicité ensemble possible croissant et robuste décroissant. Exemple singleton possible D mais aucun robuste. Biais caché : la petite marge declare B seul alors que la vérité supposée A est en dehors de la borne déclarée. Avec une marge externe plus large, A/B/C sont possibles et aucun n'est robuste. Cette marge élargie n'est pas une estimation de la vérité : elle traduit une limite d'observabilité.

## Requalification exploratoire des signatures A
Les 72 profils DEV, 69 coordonnées numériques et 12 groupes CAL de la campagne A sont réutilisés sans ajout de données réservées. À 90 % nominal, le score maximal de groupe (nul + intervention) donne 44/48 observations HELD contenant le vrai label synthétique, 21/24 groupes couverts conjointement, 2 singletons corrects et une taille moyenne de 5,44 labels sur 7 parmi 45 observations qualifiées. En TRANSFER : 28/48 couvertes (13/24 groupes), 32 qualifiées, 16 refus. Le seuil est estimé avec CAL uniquement. Ce sont des résultats posthoc sur la même réserve A, pas un gain confirmatoire, ni une validation universelle du niveau nominal. L'échangeabilité du transfert n'est pas présumée.

Ajout de rayons hypothétiques uniformes dans l'espace normalisé par l'étendue DEV, non calibrés par la métrologie des 29 :
| Rayon hypothétique | Transfert : vrai label possible | Transfert : vrai label robustement compatible avec un même prototype | Ensemble possible moyen sur 32 qualifiés | Singletons robustes |
|---:|---:|---:|---:|---:|
| 0 | 28/48 | 28/48 | 4,47/7 | 3 |
| 0,05 | 28/48 | 26/48 | 4,84/7 | 1 |
| 0,10 | 28/48 | 24/48 | 5,13/7 | 1 |
| 0,25 | 29/48 | 15/48 | 6,00/7 | 0 |

Une grande marge peut effacer le signal « hors catalogue » (3 vers 0 observations qualifiées en transfert), et ne doit jamais servir à sauver artificiellement la couverture. Les 16 refus restent refus. La robustesse par inclusion de la boîte dans un même prototype est suffisante, pas nécessaire pour une union de plusieurs prototypes d'un même label. Les rayons ci-dessus ne sont ni des IC95, ni des estimations d'erreur physique, ni des paramètres à utiliser automatiquement en production. La référence 4 et le monolithe V3.6.3 sont inchangés. 
Les scripts et JSON exacts sont fournis ; group_catalogue.py et margin_catalogue.py exigent les mesures synthétiques A et ses scripts (archive A). Rejoués à l'octet près, 9 231 + 478 assertions.

À rayon .25 en transfert, trois observations donnent encore un ensemble possible singleton et les trois sont faux ; aucun n'est robuste. Ceci est précisément un exemple où le dénombrement d'une seule compatibilité possible ne doit jamais être converti en verdict automatique.
