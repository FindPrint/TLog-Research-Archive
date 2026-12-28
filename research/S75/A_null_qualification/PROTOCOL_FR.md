# S75-A — C7 et C8 : test factoriel prospectif (simulation)

Objet : tester si la séparation des nuls et de la qualification observatoire
améliore les décisions ou seulement leur intelligibilité, à données strictement
identiques. La comparaison porte sur des **politiques expérimentales** et non
sur une implémentation H7/H8 validée ou sur une loi physique universelle.

Un groupe indépendant contient 128 slots (-64 à 63), bruit gaussien indépendant
d'écart-type déclaré, et une éventuelle rupture physique à t=0. Deux formes
d'effet de taille déclarée 0,75 : marche durable et impulsions sur les slots
impairs après t=0. Trois contextes : aucun décalage instrumental, décalage
calibré de 1 et décalage déclaré mais non identifié. Six instruments : support
complet (sigma=.65), bruit élevé (sigma=3), quantification de pas 4, lacune
[-12,12), cadence paire, support court [-4,4). Étiquettes physiques déterminées
par la génération, pas par l'estimateur. Les métadonnées de conception (forme
cible, bruit, quantification, timestamps et contexte déclaré) ne contiennent
pas l'étiquette de présence de rupture. Elles sont disponibles à toutes les
politiques.

Statistique : maximum de trois contrastes absolus de niveaux autour du t=0
déclaré (32/64/128 slots), standardisés par le SE gaussien connu; une seule
p-valeur empirique par groupe, aucune pseudo-réplication par fenêtre. 512
groupes CAL indépendants par appareil et contexte calibré/absent, sans
rupture; référence brute ignore le gain, référence ajustée le retire si connu.
Une référence brute sous décalage connu ou inconnu peut parfaitement rejeter
l'absence de changement **mesuré**, sans être admissible pour attribuer un
changement physique direct. Une correction impossible ne reçoit aucune
valeur imputée. Le refus est un état distinct de la non-réjection.

C8 est évalué indépendamment des valeurs observées : >=8 par demi-support
maximal, pas de trou de plus de quatre unités autour de t=0, résolution <=
delta/4, sensibilité non nulle et SNR de conception >=2,5 sur au moins une
fenêtre. Ces limites sont des critères de design pour l'effet cible, non des
seuils universels. C7 est qualifié pour l'attribution directe si aucun offset
déclaré ou si offset calibré et nul ajusté. Il s'agit ici d'un contrat de
conception connu, pas de l'inférence automatique d'un contexte inconnu.

Politiques jumelées : C7-only utilise le rang empirique sans refus;
H7-fused refuse si une condition de qualification manque; H8-typed applique
exactement la même règle de décision et conserve deux axes de statut et
raisons indépendantes. Une amélioration de H8 sur H7 n'est donc pas attendue
par simple renommage à capacité et données égales : l'égalité est un contrôle
négatif indispensable. Les différences de performance C7-only vs H8
reflètent le refus et les entrées de métrologie, pas une nouvelle information
dérivée de données identiques.

NAMESPACE 7501007, branche CAL 0, HELD 1, témoins exacts 2, 192 groupes
indépendants par cellule observation x contexte x mécanisme x vérité.
Deux nuls sont appliqués à chaque groupe sans le doubler statistiquement.
Statistiques primaires sur modèle ajusté seulement : couverture, risque
conditionnel parmi décisions acceptées, alerte/tous groupes par strate et
Wilson 95% individuel. 192 unités par cellule H0. Seuils fixés avant HELD :
FPR de chaque cellule H0 qualifiée <=5% et borne sup Wilson <=10%;
puissance propre sur instrument good agrégeant mécanismes/contextes qualifiés
>=70%; refus de toutes attributions inadmissibles; égalité H7/H8.
Les deux derniers critères sont logiciels, pas une preuve scientifique.
Les comparaisons HR seules ne sont pas une certitude d'absence de phénomène.
Le test n'identifie pas une rupture située à un temps inconnu, ni causalité,
ni un rôle universel de C8. Les points t appartiennent à des groupes, pas à des
réalisations indépendantes de l'appareil. Tous résultats, y compris échecs,
sont conservés. Aucun recalibrage après HELD.
