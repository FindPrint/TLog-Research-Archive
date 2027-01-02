# Contre-audit indépendant S129-A/B/F

**4 527 assertions (3 958 scientifiques et 569 intégrité/contrelecture F), aucune divergence.** Aucun import des programmes auteurs et aucune modification de leurs résultats. Reproductibilité contrôlée sur deux archives scientifiques A et B ; les mesures A et B sont entièrement synthétiques.

## A – Ising 2–5 dimensions
184 traces relues et empreintes vérifiées, 1 288 moments recalculés, 552 ESS par produit scalaire direct (plutôt que FFT), 186 Rhat et 62 qualifications vérifiées, ainsi que les 96 erreurs et prédictions DEV/CAL/HELD et les choix d'appariement à partir des pilotes. Les résultats, chaînes, bootstrap sont identiques au rejeu analytique archivé ; il ne s'agit pas d'une nouvelle simulation indépendante de toutes les chaînes.

20/22 cellules primaires qualifiées. D4 L16 et D5 L8 échouent au critère gelé ESS≥40 ; aucune porte primaire 4D franchie malgré des MAE HELD descriptives favorisant LOG_HALF (0,05775 contre PURE2 0,13030 et puissance libre 0,10179). Les états assortis passent D2, D3 et D4 mais pas D5. Ce sont des résultats locaux et dépendants des observables magnétiques ; la simulation Wolff n'échantillonne pas un temps de récupération physique. Les ratios de g4 et ξ/L dépendent algébriquement de moments communs. Les estimands physiques connus du modèle ne sont pas les 29 dimensions effectives d'une observation.

## B – Retour spectral et transport
49 masses de boule recalculées par récurrences de coquilles entières ; 33 gardes finies, 99 rapports de bande, 132 prédictions et erreurs comparatives ; intégrales infinies de retour fractionnaire vérifiées par quadrature en k rescalée (distincte de la substitution analytique auteur). 12/33 cellules satisfont les gardes de taille et du retour infini ; dans ces 12, toutes satisfont les signes et tolérances gelés. Pour les 8 cellules qualifiées où masse et spectral sont distincts, le modèle spectral est plus proche dans 8/8, six graphes/lois. Cela vérifie le rôle spécifique du retour local et de l'ordre du moment, non la référence 4 pour tout système. La forme 4 est conditionnelle au premier moment; la masse et le plongement ne sont pas interchangeables. Les bandes de temps et tailles sont dépendantes ; pas d'inférence empirique indépendante. Le refus de 21 cellules est conservé et ne doit pas être converti en zéro.

## F – Tableau 2 primaire
La version indexée du [PDF éditeur, page 5](https://cmpj2.icmp.lviv.ua/index.php/cmpj/article/download/83/76/167#page=5) (DOI 10.5488/cmp.27.33604) concorde exactement pour les 28 h et les 28 incertitudes décimales, y compris conversion des parenthèses. La source ne constitue pas une réserve prospective; les racines sont dépendantes à taille commune. Le PDF n'est pas archivé. L'équation (3.6) définit la correction logarithmique dans le modèle spécifié; les écarts associés aux corrections sous-dominantes sont décrits dans le papier. Aucun seuil universel D=4 n'en découle.

## Archives
CRC, absence de noms dangereux ou dupliqués, manifestes internes A (211/219 membres) et B (12/12) vérifiés. B a même contenu public et privé; le préfixe private/ contient exclusivement les deux JSON de rejeu synthétique, identiques à leurs agrégats publics, aucun fichier sensible. Rejeu B résultats et audit à l'octet. A est simulation synthétique avec traces artificielles. Aucun élément biologique ou individuel réel.

Rejeu depuis ce dossier : `python review.py --root ../.. --output review.json` puis `python verify_archives_F.py --root ../.. --output archives_F.json`.
