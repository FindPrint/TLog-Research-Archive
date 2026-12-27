# S71-B-R1 — Audit indépendant

**PASS, 20 389 assertions** ; vérification indépendante séparée, aucun changement aux originaux. S71-B-R1 est le nouveau banc de remplacement (pas une récupération de S71-B interrompu), distinct de S71-C.

## Intégrité et reproductibilité
CRC et 26 entrées de manifeste interne vérifiés, chaque fichier identique à son exemplaire local, gel protocole/code/scope et cinq empreintes DEV vérifiés, dix replays effectivement relus et SHA identiques (pas uniquement drapeau boolean). Source V3.2.5 e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc intacte. Le contrôle FREEZE est effectué explicitement par la commande de reproduction documentée; run.py vérifie la source et le DEV seal mais ne relit pas seul FREEZE. Les empreintes établissent l'intégrité, et la chronologie du gel relève des messages/registre de campagne.

112 identités de graines uniques (48 DEV,64 HELD), génération latente reconstruite indépendamment à partir des paramètres (solutions radiales via équation linéaire de r^-2, récurrence entière pour branches), écart maximal 3.33e−16. Les projections sont identiques (écart zéro), les 112 bruits d'observation/quantification régénérés exactement; 43 008 positions symboliques archivées contrôlées (dont les chiffres de la carte). Vérités et codes dérivés des mécanismes, supports des trois fenêtres et catégorie vérifiés. Le HELD de la carte chaotique est u→3u modulo 1 observée linéairement, et non la carte logistique conjugée du DEV; le rapport doit être lu avec cette distinction explicite du protocole/code.

## Reconstruction des codes
Les sept axes communs (INFO exclu de la comparaison de tuple) donnent 12 tuples distincts. Décodeur optimal connaissant seulement le symbole, reconstruction exacte :
- H4 forcé : 24/64.
- H5 strict : 32/56, couverture 56/64; huit divergents hors code.
- H5 forcé : 32/64, C4 mélange chaos borné et divergence.
- Borne pour n'importe quel code à respectivement 4 ou 5 symboles : 32/64 et 36/64. La somme des fréquences des tuples les plus fréquents borne une reconstruction déterministe à information de symbole seule, pas un Brier moyen sur axes ni une décision causale.

Les collisions correspondent exactement aux codes préfixés; ce ne sont pas une invalidation de toutes lectures possibles de la théorie. BOUND=1−DIV, INFO=CHAOS∨STOCH sur support défini : les huit axes ne sont pas indépendants, Brier groupe moyen = convention gelée et pondère certaines notions deux fois. Les métriques par axe sont disponibles et vérifiées séparément.

## Équité de capacité et limites
Toutes **71 680 prédictions** ont été recalculées à partir des coefficients gelés, préprocesseurs, encodeurs de catégorie, masques et décodeurs reconstruit indépendamment sur DEV; écart maximal ZÉRO. 2 520 métriques Brier/NLL groupe et par axe, 43 traces SVD du degré de liberté effectif, df total 4 à 8.88e−16 près. Les quatre représentations primaires et trois codes respectent le contrat df des coefficients pénalisés. La couverture 98.4375% est couverture de vérité (INFO manquant dans la divergence), pas abstention de modèle; toutes prédictions sont finies. La comparaison one-hot vs ordinal utilise les mêmes huit axes évalués et df total, mais espaces de sortie/intercepts différents.

Petite nuance d'équité : H4 et H5 utilisent tous les 28 numériques (alias inclus), mêmes deux capteurs et mêmes masques/catégories. Leur pondération par 1/sqrt(taille du bloc) donne une **somme quadratique des poids numériques de 4 vs 5** (pas normalisée au nombre de blocs), même df effectif mais importance relative des blocs par rapport à la base susceptible de varier. C'est conforme au protocole B-R1; l'effet n'isole donc pas seulement le choix de groupes ni une égalité totale de capacité. S71-C a explicitement normalisé le budget total à 1, retiré les trois alias numériques (25), utilisé une autre partition 5/4/7/3/10, autres cibles et Ridge alpha fixe. B-R1 6/5/10/1/7 met MaxLyapunov seul dans le groupe chaos. **Ne pas agréger les deux comme réplication de H5 unique.**

## Portes primaires
Rangs de groupes, Brier/NLL, p du test des signes calculée par somme binomiale entière exacte, bootstrap stratifié (stream [7191001,4,0,m,q] du code ; le protocole abrège le préfixe [7191001,4,0]), Holm et conditions conjonctives recalculés, résultats à 10^-14 près.

| Candidat / comparateur | gain Brier | IC95 | Holm | verdict |
|---|---:|---|---:|---|
| S29 / base | −.00173076 | [−.00315238, −.00019874] | 1 | échec |
| H5 poids / H4 poids | −.00065727 | [−.00080806, −.00051364] | 1 | échec |
| base axes / H5 ordinal | +.01617483 | [.00907078,.02312161] | .06553152 | échec |
| H5 code forcé / H4 code | −.00812034 | [−.00930672,−.00700453] | 1 | échec |

0/4; le troisième échoue également le gain non négatif par mécanisme (−.10504916 minimum, malgré NLL global favorable). Aucune adoption. La distinction structure/information/chaos et la compression exclusive à symboles constituent des contre-exemples utiles dans ce banc, pas une taxonomie universelle.

Fichier AUDIT.json pour valeurs complètes, audit.py pour recalculs. L'audit ne contient ni les données originales ni un second monolithe.
