# S75-B — Six axes contrôlés, estimateurs individuels et qualification C7/C8

## Objet et limites

Ce banc numérique indépendant de S75-A étudie la valeur prédictive de la représentation H7/H8 sur un mélange non linéaire synthétique et les interactions entre six facteurs contrôlés. Il ne présuppose ni la vérité de la taxonomie, ni l'ordre des axes, ni l'universalité de 4. Aucun monolithe ni texte théorique n'a été modifié. Le fichier Python actif reste V3.2.5, SHA-256 `e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc`.

Ce banc est un **modèle construit**, pas une expérience physique ni une confirmation indépendante d'une loi universelle. Les six facteurs sont croisés en plan complet, avec une trajectoire indépendante dans chaque configuration. Ils sont des proxys opérationnels et non six étiquettes physiques démontrées :
- C1 : marche libre ou marche réfléchie dans un intervalle (confinement de ce composant latent).
- C2 : deux coefficients d'autocorrélation d'un pilote stochastique (rugosité, pas une définition de toute saturation).
- C3 : saut de niveau futur programmé, avec précurseurs partiellement confondus; aucune criticité thermodynamique invoquée.
- C4 : deux taux de relaxation d'un pilote AR(1) indépendamment du saut (ralentissement, pas nécessairement critique).
- C5 : un ou trois modes quasipériodiques de puissance comparable (richesse modale, pas complexité universelle).
- C6 : application logistique idéale r=3,2 ou r=4 (cycle périodique attractif versus dynamique typiquement chaotique); les trajectoires numériques finies ne constituent pas une mesure physique d'un exposant.

Les produits rough×slow et confinement×logistic créent des interactions d'observation; les mécanismes latents ne sont pas causalement couplés. Les conditions instrumentales (propre, quantification déclarée, lacune, bruit fort) sont affectées indépendamment par permutation équilibrée.

64 groupes DEV, 32 séries REF indépendantes AR(1) stationnaires (16 à phi=.3, 16 à phi=.8), 64 groupes HELD neufs. Les neuf orientations croisent les fenêtres de 64, 128 et 256 points (toutes finissant à 256) et les horizons futurs 32, 96 et 256. C3 utilise l'événement futur à l'horizon considéré; les cinq autres étiquettes décrivent le paramètre latent fixe, et **ne constituent pas des prédictions de trajectoire future**. Les futures observations ne sont jamais utilisées pour les caractéristiques. Les références C7 sont propres à ce banc, pas nécessairement des nuls pertinents pour toute observation; les rangs empiriques n'ont ni interprétation universelle ni résolution en p-valeur à 5 % avec 16 témoins par famille.

Les 29 champs natifs et leurs métadonnées sont archivés individuellement, y compris non-estimable, refus, catégories, qualité de support et résolutions. Le pipeline ne compacte pas silencieusement la lacune. Les statistiques simples opèrent sur les valeurs finies et les paires consécutives existantes en conservant le taux de données présentes; ce comportement différent est déclaré. Les familles H7 littérales reprennent 7+5+6+11 champs historiques (C2,C3,C5,C6). C1 et C4 n'ont pas d'estimand direct propre dans les 29. Le modèle ne fabrique pas un score moyen d'ancre. Il utilise des variables individuelles, avec variante de pénalité par famille (énergie totale de pondération constante). Les 16 pseudo-groupes conservent les tailles des familles. Les 29 attributions ne sont pas toutes physiquement compatibles avec H7; le champ MaxLyapunov reste un proxy local. C7 (rangs) et C8 (masques et support) sont ajoutés comme représentations distinctes du même budget d'observations dynamiques et augmentent le nombre de colonnes. C8 reçoit aussi le statut instrumental déclaré (bruit fort), une métadonnée connue de la simulation, non reconstruite à partir des seules valeurs. Ce statut ne constitue pas une mesure dynamique supplémentaire, mais la comparaison RAW29/H8 n'est pas un contrôle strict de l'information instrumentale ou de la capacité. Les différences entre modèles ne démontrent donc pas une innovation physique.

Un seul modèle fixe Ridge a été utilisé (lambda=4, sortie bornée pour score de Brier), avec standardisation et plancher métrologique DEV, imputation à la médiane DEV, masques séparés, limitation à ±12 écarts-types pour les colonnes actives. Ce contrôle robuste est un choix algorithmique déclaré, pas un seuil physique. Aucune optimisation sur HELD. Les contrastes et tests principaux sont par groupe indépendant, non par fenêtre ou champ.

Le gel contient le code, le protocole, les données DEV/REF et les poids numériques réels de chaque modèle. Le SHA du fit est `4fba799dde8232897a8ea1a5a2e313db48f1085421eba50a53a9485c2fc71f2a`; il a été sauvegardé et relu avant le premier calcul HELD. Le plan auxiliaire factoriel a été écrit avant toute consultation des sorties DEV ou génération HELD; il est descriptif, séparé des quatre portes principales.

## Reproduction

Placer le fichier V3.2.5 officiel (SHA ci-dessus) dans ce dossier sous le nom `monolith.py`. Python avec NumPy et SciPy, compatibles avec le monolithe. Le fichier n'est pas une dépendance téléchargée silencieusement : il est fourni séparément par le dépôt. Les fichiers scientifiques sont JSON, sans pickle ni données individuelles. Ordre : vérifier les manifestes; `python s75b.py dev --workers 3` dans un dossier neuf; vérifier le SHA de fit; puis `python s75b.py held --workers 3 --token 4fba799dde8232897a8ea1a5a2e313db48f1085421eba50a53a9485c2fc71f2a`; `python s75b.py replay --workers 2 --token ...`; `python interaction.py`; `OPENBLAS_NUM_THREADS=1 python audit_s75b.py`. Les rejeux prévus sont par groupe entier, pas seulement par résumé. L'égalité octet à octet du fit dépend du moteur numérique et plateforme, et ne constitue pas une garantie universelle de portabilité des flottants.

## Résultats réservés

Le banc a produit 480 objets-batterie (160 groupes × 3 supports, dont 96 refus explicites pour lacunes), 13 920 champs et 177 ajustements Ridge multi-sorties gelés. Les 203 904 probabilités réservées incluent 6 cibles sur chacun des neuf croisements; elles ne sont pas 203 904 observations indépendantes. Les 64 groupes HELD sont l'unité indépendante du score principal.

### Quatre portes préétablies : 0/4

Orientation principale : fenêtre 128, horizon 96.

| Représentation | Brier ↓ |
|---|---:|
| Simple | 0,23823650 |
| Simple + 29 champs individuels/masques (RAW29) | 0,30025048 |
| Même contenu pondéré H7 | 0,29856468 |
| RAW29 + rangs C7 | 0,31734611 |
| RAW29 + qualification C8 | 0,29586887 |
| RAW29 + C7 + C8 (H8) | 0,30799267 |

| Porte | Gain gauche − droite | IC bootstrap 95 % | p Holm | Verdict |
|---|---:|---:|---:|---|
| Simple → RAW29 | −0,06201398 | [−0,08517 ; −0,03867] | 1 | Échec |
| RAW29 → H7 | +0,00168580 | [−0,00195 ; +0,00558] | 0,7692 | Échec |
| RAW29 → H8 | −0,00774219 | [−0,02668 ; +0,01055] | 1 | Échec |
| Confiance à couverture égale → filtre métrologique H8 | +0,02087780 | [−0,07291 ; +0,11838] | 1 | Échec |

La dernière comparaison conserve exactement 32 groupes/64 de chaque côté (50 %). Le risque de classification moyen des six cibles reste identique (43,75 %). Le filtre métrologique accepte les groupes propres et quantifiés; il refuse la lacune et le bruit fort déclaré. La sélection de confiance utilise uniquement les prédictions et un budget égal calculé sur le lot, sans vérité; ce comparateur rétrospectif à couverture égale n'est pas une politique de seuil prospectif autonome. Les intervalles/valeurs p sont des diagnostics appariés par groupe à sélection fixée (bootstrap et sign-flip); pas une garantie sous dépendance induite par classement global. Aucune adoption.

Huit des seize partitions pseudo-familles, à mêmes 29 champs et énergie de pondération, égalent ou dépassent H7. Le simple bat RAW29 dans les neuf orientations. La partition H7 n'apporte donc pas d'avantage spécifique démontré dans ce banc. Le modèle H8 augmente le nombre de colonnes dérivées et ne contrôle pas la capacité totale de façon stricte; on ne peut pas extrapoler cet échec à toute séparation conceptuelle de C7/C8.

### Résultats par rôle, non confirmatoires

À la même orientation, les scores par axe sont conservés, pas seulement le score global. Une exception locale : pour le pilote logistique C6, le Brier passe de 0,22911715 (simple) à 0,20183581 (RAW29), puis 0,17258134 (RAW29+C7). H8 obtient 0,17741047. Le gain n'est ni une porte confirmatoire spécifique ni une preuve de chaos observé. En effet le proxy MaxLyapunov est positif pour les **22/22** mélanges disponibles avec pilote périodique r=3,2 et les **26/26** avec pilote chaotique r=4; médianes respectives 0,03258164 et 0,03240558 par pas. Le signe ne sépare donc pas les mécanismes latents dans ce cas.

C4 ralentissement est particulièrement difficile : le lag-1 médian de la projection passe seulement de 0,45113 à 0,45689 entre pilotes rapides et lents. Il faudrait mesurer une perturbation/réponse calibrée du composant concerné et son retour; pour C1, une observation de l'état non replié ou des excursions/flux à la frontière. Ces mesures indépendantes ne sont pas fournies aux modèles de S75-B et leur utilité n'est donc pas testée ici.

À w=128, CorrelationD2 est estimable dans 1/64 cas (47 autres non-estimables et 16 refus); SpectralDimension dans 4/64. Refuser un instrument n'est pas réfuter le mécanisme. Tous les résultats individuels, par famille (ajout/retrait) et par horizon sont fournis; les comparaisons descriptives ne sont pas des découvertes supplémentaires. Les ablations H7 C2/C3/C5/C6 seules ajoutées au simple donnent respectivement 0,23927, 0,26016, 0,25463 et 0,27249 : aucune n'est supérieure au simple sur la moyenne principale.

### Interactions non linéaires : atlas descriptif

`factorial_interactions.json` conserve 15 paires de facteurs, 29 champs et 3 fenêtres (=1 305 blocs champ-paire-support), les 4 cellules par paire, les nombres disponibles, le contraste double différence par champ dans sa propre unité et les contrastes de perte par axe. Pour l'interaction rough×slow construite, SampleEn présente une double différence de +0,65095 nats à w=128, avec effectifs 12/11/12/12 et contraste de taux d'absence de +0,0625. Les observables conditionnelles à la disponibilité peuvent être sélectionnées. Pour confinement×logistic, LevinaBickel −0,23394 dans son unité, SampleEn +0,31521 nats; pas de somme de ces deux grandeurs. Des contrastes apparaissent aussi sur les paires non couplées directement dans la génération; aucune significativité confirmatoire, causalité ni nouvelle classe n'est revendiquée.

### Intégrité

- 16 797 assertions indépendantes : reproduction des préfixes et labels, 29 champs/contrats, conservation des lacunes, invariance exacte à une perturbation du suffixe DEV.
- Audit des équations de stationnarité du Ridge sur DEV : erreur absolue maximale 2,39e−12 sur les 177 modèles; aucun nouvel ajustement HELD.
- Calcul indépendant des 203 904 probabilités : variation maximale 3,56e−15 due à l'ordre arithmétique.
- Fit DEV/REF réajusté une fois avant HELD : octets identiques.
- Rejeu exact 8 groupes, 24 batteries (12 DEV + 12 HELD), et réévaluation exacte de toutes les prédictions et du rapport numérique à partir du fit gelé.
- Les résultats d'interactions sont une analyse auxiliaire distincte sans changement de portes.

**Conclusion** : H8 est utile comme distinction épistémique (un résultat refusé n'est pas un nul accepté), mais ce banc ne confirme pas un avantage prédictif de sa représentation. Le bruit, la superposition et le support dominent certains estimateurs. Les axes C1/C4 exigent des observables indépendantes mieux qualifiées. Pas de modification du monolithe V3.2.5, pas de nouvelle taxonomie validée, pas de mécanisme physique ou seuil universel revendiqué.
