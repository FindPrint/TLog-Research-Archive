# S76-C — Le chaos peut être indiscernable du bruit, et une calibration locale peut mentir

## Résultat analytique

Pour l'application de doublement x→2x mod 1, un x initial uniforme a une suite de chiffres binaires IID équitables. L'exposant tangent (hors discontinuités) est ln 2 par pas. Un capteur qui ne lit que le premier bit produit une observation temporelle de même loi qu'un processus qui réinitialise indépendamment son état uniforme à chaque pas. La loi complète de A est identique, et non seulement sa moyenne ou sa variance. Aucun estimateur ni classifieur utilisant A seule ne peut distinguer ces deux modèles avec erreur équilibrée inférieure à 50% (en population). Il ne s'agit pas de nier le chaos déterministe, mais d'établir l'absence d'identifiabilité par cette projection.

Le deuxième bit B du système déterministe coïncide exactement avec le premier bit A au pas suivant. Dans le processus de reset, B et le A suivant sont indépendants. On peut exploiter cette information complémentaire, mais seulement si le capteur mesure réellement le bit déclaré, à la date déclarée.

Les simulations sont symboliques sans approximation de mantisse. 512 groupes appariés indépendants, deux mécanismes et cinq vues par groupe (5 120 lignes dépendantes), 64 slots de deux lectures plus 24 lectures de challenge = 152 lectures par vue. Réserve fixée avant calcul, gel SHA relu dans la sauvegarde privée au commit 6b23dbe0d88148df91794e9e945652a815f623cf. Les deux fichiers scientifiques ont été reproduits exactement.

## Test C7 et qualification C8

Le nombre K sur 63 accords B_t=A_{t+1} est Binom(63,.5) sous le nul reset et capteur indépendant correctement déclaré. Au seuil K≥39, la taille exacte est 0,0384629168, non 5% par ajustement. Les erreurs de bit A et B à 3% donnent une probabilité d'accord .9418 sous l'alternative; la puissance théorique du test vaut pratiquement 1. Ce test porte sur une association intercapteur, non sur une preuve universelle de chaos ni une prédiction en ligne. C8 préqualifie le capteur déclaré, sa puissance de conception, et un challenge de calibration de 24 états dont le second bit est connu (au moins 22 accords exigés).

## Résultats (512 groupes par vérité/vu, appariement conservé)

| Instrument | Couverture D/R | Rejets sous reset C7 seul | Rejets sous reset C7+C8 | Détections sous dynamique D C7+C8 |
|---|---:|---:|---:|---:|
| Répétition redondante déclarée | 0/0 | 24 | 0 (refus) | 0 (refus) |
| Mesure complémentaire, bien calibrée | 493/493 | 16 | 15 | 493 |
| B lit en réalité A futur, défaut présent au challenge | 0/0 | 512 | 0 (refus) | 0 (refus) |
| B lit en réalité A futur, défaut absent au challenge | 493/493 | 512 | 493 | 493 |
| Mesure B très bruitée (45% retournements) | 0/0 | 25 | 0 (refus) | 0 (refus) |

Dans le cas complémentaire, faux rejets opérationnels 15/512=2,93%, Wilson supérieur .04777; parmi acceptés 15/493=3,04%, Wilson supérieur .04959. Puissance opérationnelle 493/512=96,29%, Wilson inférieur .94277; parmi acceptés 493/493. Couverture 96,29%. Les refus ne sont pas des prédictions négatives. Comparaison des erreurs conditionnelles à couvertures différentes seulement, pas une preuve de gain de représentation.

La qualification empêche les attributions abusives si le défaut de horloge est présent dans le challenge. En revanche, un défaut qui apparaît seulement pendant la mesure rend les sorties D/R exactement identiques sous la vue buffered/shifted_context, et fait accepter 493/512 fausses attributions. C8 n'est donc ni une preuve de validité universelle ni un remède automatique aux changements d'instrument. Il faut contrôler la provenance et le contexte temporel, notamment l'absence de fuite de données futures.

Les cinq contrôles préétablis passent, mais G2 et G5 sont des propriétés de refus intégrées et G4 vérifie un **contre-exemple prévu**, pas une performance. G1 est local, avec une vraie mesure complémentaire et des hypothèses connues; G3 confirme le challenge dans le monde où le défaut persiste en calibration. Ce résultat n'établit pas de nouvelle classe physique et n'autorise aucune modification du monolithe. Aucun participant humain, aucun jeu de données tiers.

Le script s76_c.py régénère toutes les lectures binaires et décisions, les graines des groupes étant conservées. Commandes :
    sha256sum -c FROZEN.sha256
    python s76_c.py --output new_run
    cmp new_run/summary.json held/summary.json
    cmp new_run/decisions.csv held/decisions.csv
Les versions de référence sont Python 3.12, NumPy 2.3.5, SciPy 1.17.0.
