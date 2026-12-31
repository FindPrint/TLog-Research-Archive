# S30 — Choix d'acquisition relationnel à budget égal
## Question et statut
Un outil peut être utile non seulement pour interpréter une observation, mais pour choisir la prochaine observation qui lève une ambiguïté. Cette campagne interne synthétique teste directement ce point. Pas de nouvel état physique, ni de modification du monolithe; pas de validation externe ou universelle. Les quatre classes historiques restent intactes. Le protocole et les trois sources primaires ont été gelés avant exécution (frozen.sha256), avec moteur V2.5.4 SHA 631850…ab67.

## Quatre mondes et coût
P=présence de mécanisme latent, I=présence de distorsion d'observation. Le signal passif repose sur la relation XOR(P,I), avec produit des signes de moyenne +.55 quand XOR=1 et −.55 sinon. Les mondes 00/11 et 01/10 donnent **exactement les mêmes octets** passifs dans chaque groupe; deux pilotes de bruit indépendants des cibles sont également partagés. On ne peut donc pas discerner les mécanismes par les seules données initiales: erreur conjointe forcée au moins 50 % sur les quatre mondes équiprobables, abstention sinon. Ce n'est pas un modèle universel de causalité. Les pilotes sont calibrations de bruit indépendantes de réalisation, mais de même loi que les capteurs candidats, et non mesure d'un label caché.

96 groupes de graines indépendants, 4 mondes appariés par groupe, quatre familles de nuisance: AR1 DEV, AR1 avec impulsions DEV, bruit par blocs HELD, biais sinusoïdal à phase aléatoire + Student t5 HELD. Deux familles DEV (32 groupes train, 16 calibration, familles séparées du held), 48 groupes réservés, 192 mondes réservés. Six flux initiaux (4 passifs + 2 pilotes) ×128 points, tous identiques entre politiques. Coût additionnel abstrait égal de 128 unités: physique ou instrumental, 128 lectures basse précision à coût1, ou 64 lectures meilleure précision aux indices pairs à coût2. Même intervalle de 128 indices, haute précision ne signifie pas double durée; dernières dates distinctes mais horizon demi-ouvert identique. NaN des positions non acquises gardé. 896 unités totales si on compte chaque mesure initiale à coût1. Coût synthétique, aucun tarif/matériel réel proposé. Les quatre actions contrefactuelles sont générées afin d'évaluer chaque choix à données appariées, mais une politique déployable ne voit que le témoin qu'elle a choisi. Les actions sont choisies par groupe à partir des deux pilotes, sans valeurs des témoins futurs ni labels de famille.

## Méthode
Chaque politique partage exactement les mêmes décodeurs: régression logistique DEV sur moment de parité pour XOR, valeur moyenne du témoin sélectionné divisée par variance proxy calculée sur pilote pour P ou I. Produit des probabilités binaires, classement conjoint des quatre mondes; cette combinaison est un score pratique, pas preuve d'indépendance conditionnelle/calibration parfaite. Paramètres lisibles dans fits.json. Seuil de confiance par politique fixé par médiane des confidences DEV-CAL (objectif approximatif 50 % couverture); aucune retouche sur réservé.
- Fixe: meilleur choix unique sur DEV train; aléatoire: graines fixées.
- Analytique: variance estimée SD et autocorrélation de lag1, minimum entre les 4 actions, approximation AR(1) même sur familles non AR.
- Appris simple: Ridge α20, moyennes/SD/MAD/lag1/variances proxy des pilotes, prédiction de l'erreur moyenne des actions sur les 4 mondes DEV par groupe.
- Brut, ancres, contradictions, combiné: ajoute au même modèle les batteries des deux pilotes, quatre ancres, et résidus signés entre champs numériques et ancre de leur classe après standardisation robuste DEV; pas de moyenne arbitraire interclasses. Catégorie spectrale codée séparément par vocabulaire DEV. Imputation, échelle et paramètres DEV uniquement; NA dans données natives préservés, indicatrice de manque pour le modèle lorsque observée sur train. C4 native spectrale souvent indisponible. Résidus standardisés descriptifs, pas définition théorique d'une nouvelle dimension.
- Oracle: demande les erreurs contrefactuelles après observation des labels, **non déployable**; borne de marge de progression sur ce banc, pas un comparateur opérationnel.

Les 16 sous-ensembles (vide compris) des 4 classes en addition et retrait incluent leurs champs, ancres et résidus. 29 ajouts et 29 retraits individuels au niveau des caractéristiques brutes; ne réestiment pas les ancres prédictives lorsque l'on retire un champ (distinct des recalculs LOO natifs archivés). Tous ajustés et calibrés sur DEV, 83 politiques dont oracle et doublons de définition (simple=masque vide, complet=masque15), aucune sélection parmi elles sur held.

## Résultats réservés, coût égal
| Politique | Erreurs forcées /192 | Couverture | Erreurs acceptées |
|--|--:|--:|--:|
| Fixe (physique, 128 basse précision) |16 (8.33%)|87/192 (45.31%)|0/87|
| Aléatoire |18 (9.38%)|104/192 (54.17%)|6/104|
| Analytique simple |18 (9.38%)|96/192 (50%)|0/96|
| Appris simple |16 (8.33%)|107/192 (55.73%)|1/107|
| Brut natif + simple |16 (8.33%)|106/192 (55.21%)|2/106|
| Ancres + simple |18 (9.38%)|112/192 (58.33%)|3/112|
| Contradictions + simple |22 (11.46%)|113/192 (58.85%)|2/113|
| Combiné natif + simple |20 (10.42%)|108/192 (56.25%)|2/108|
| Oracle non déployable |4 (2.08%)|110/192 (57.29%)|1/110|

Contrastes primaires appariés (IC bootstrap 2 000 réplications stratifiées par famille, groupes comme unités; descriptifs à95 %, sans sélection):
- Combiné vs simple : gain (réduction d'erreur) −2.08 points, IC [−7.29;+2.08], familles +2.08 / −6.25.
- Combiné vs analytique : −1.04, IC [−5.21;+2.08], familles 0 / −2.08.
- Brut vs simple: 0, IC [−4.17;+4.17].
- Contradictions vs simple : −3.13, IC [−7.29;+1.04].
**0/2 critères primaires franchis.** Aucun choix natif adopté. Une acquisition complémentaire est utile dans ce mécanisme construit (erreur passive ≥50 %, fixe 8.33 %), mais aucune valeur ajoutée du calcul TLog pour la sélectionner n'est démontrée. Les choix adaptatifs ne battent pas le meilleur choix fixe DEV sur ce banc. Potentiel non atteint: oracle 2.08 %, écart de 6.25 points avec fixe/simple; il connaît l'erreur future, ne pas l'utiliser en pratique.

FPR/FNR de P et I séparément: fixe et simple 8.33 % chacun; combiné FPR P=9.38 %, I=11.46 %; FNR P=11.46 %, I=9.38 %. Les autres sont archivés. Pas de promesse d'égalité exacte des FPR. Risque sélectif simple 0.93 %, combiné 1.85 %; bootstrap des groupes [0;2.94%] vs [0;5.77%]. La couverture varie avec la politique. Le diagnostic transductif rang96 (50 % précis sur prévision de confiance tenue à l'écart, non seuil opérationnel) donne fixe/simple/brut/combiné 1 erreur, analytique 0, contradictions/ancres 2, aléatoire 4. Les 0 erreurs de fixe/analytique n'établissent pas un risque nul; bootstrap dégénère [0;0] en absence d'erreur. 41 /44 groupes ont au moins une acceptation, 0 avec erreur; borne binomiale unilatérale à95 % 7.05 /6.58 % sous indépendance des groupes sur événement « au moins une erreur » (autre estimande que risque par décision, extrapolation non garantie).

Exploratoire a posteriori, pas adoption: masque C2+C4 (10) obtient 12/192 erreurs contre16/192 simple mais 4 erreurs acceptées sur119, sans correction des nombreuses comparaisons. Masques C1+C2+C4 et C3+C4 14/192. Meilleurs ajouts individuels MaxLyapunov ou SpectralR2 14/192; plusieurs retraits 14/192. Aucun de ces minima consultés après scoring ne justifie une modification de pondération ni de classe. Reproduire ce candidat dans une nouvelle famille et un seuil gelé avant tout choix.

## Couche native et audits
192 pilotes, 5 568 emplacements de registre (192×29, un champ catégoriel), 5 001 retraits numériques LOO recalculant les ancres, 3 072 masques de classes natifs (16×192), 768/768 diagnostics disponibles, 192 scans orientés des deux pilotes A→B et B→A. Disponibilité C1–C4: 192/192,192/192,192/192,5/192. Deux F1 saturation, un F2 « pas de plateau », C4 non applicable (NON_APPLICABLE_NON_POWERLAW); **F2 réduit** B_boot/B_iaaft/B_perm=3, sans stress, pas défaut intégral. Pas de classification physique à partir du signe TLog; à n=128 fixe ce score ne fournit pas de classement additionnel par rapport à d seul.
Complément audit-only pré-score: premier groupe tenu à l'écart deux XOR, 8 fenêtres passives (5 uniques), 24 orientations entre quatre flux, batteries/LOO/masques. Aucun ajout aux sélecteurs. Les classes et estimations restent lues comme signatures descriptives, pas vérité mécanistique. L'audit vérifie identité octet des paires passives, positions non acquises NaN, coût égal, identités de groupes, 83 reconstructions de décisions à partir des probabilités sauvegardées, et les 29 colonnes de chaque batterie. Toutes les valeurs de politique sont évaluées sur mêmes groupes/conditions, pas pseudo-indépendance de 192 mondes.

## Rejeu
bash replay.sh vérifie le gel et l'engine historique relatif puis régénère données, batteries, F1/F2, modèles/choix, audits et panneau passif. Les dix sorties attendues ont été reproduites octet par octet; logs de rejeu inclus. Données brutes synthétiques, probabilités contrefactuelles, décisions, coefficients et seuils présents. Les checkpoints ne sont pas nécessaires au transport car native.json contient tous les calculs.
