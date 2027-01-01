# S112-A — Qualification de la base physique Paderborn

**Statut : `BLOCKED_OFFICIAL_DOWNLOAD_503`. Aucune mesure de capteur acquise, aucune batterie F3, aucun score.** Le protocole n'a donc pas consommé de réserve et le monolithe V3.5.0 demeure inchangé. L'objet de ce volet est une comparaison de politiques d'acquisition sur deux types de mesure, pas une loi physique universelle ni une preuve de criticité.

## Sources et accès

- KAt-DataCenter, Chair of Design and Drive Technology, Paderborn University : [page des données](https://mb.uni-paderborn.de/en/kat/research/bearing-datacenter/data-sets-and-download), [licence et attribution](https://mb.uni-paderborn.de/en/kat/research/bearing-datacenter), [instrumentation](https://mb.uni-paderborn.de/en/kat/research/bearing-datacenter/test-rig-and-measurement-equipment).
- Christian Lessmeier, James K. Kimotho, Detmar Zimmer, Walter Sextro (2016), *Condition Monitoring of Bearing Damage in Electromechanical Drive Systems by Using Motor Current Signals of Electric Motors: A Benchmark Data Set for Data-Driven Classification*, PHM Society European Conference, 3(1), [DOI 10.36001/phme.2016.v3i1.1577](https://doi.org/10.36001/phme.2016.v3i1.1577). [PDF éditeur institutionnel](https://mb.uni-paderborn.de/fileadmin-mb/kat/PDF/Veroeffentlichungen/20160703_PHME16_CM_bearing.pdf), 17 pages, tables 4–7.
- Le site des métadonnées et le PDF étaient accessibles. Le 1er janvier 2027, 21:06:57 UTC, la [destination officielle pour les archives brutes](https://groups.uni-paderborn.de/kat/BearingDataCenter/) a retourné HTTP **503**, avec annonce de restriction temporaire de l'accès au réseau universitaire pour raison de sécurité. Le rétablissement était indiqué **à partir du 4 janvier 2027**, sans garantie. Aucune tentative de contournement, demande d'identifiants ou VPN. Les dérivés publics localisés sont soit des caractéristiques calculées, soit des segments déjà traités de vibration seule : ils ne qualifient pas le test synchronisé. Aucun miroir vérifiable à deux modalités et identités originales n'a été retenu.
- Licence CC BY-NC 4.0 ; usage scientifique non commercial et attribution de la source. Pas de redistribution des archives ou du PDF ici. Les empreintes des sources effectivement consultées sont documentées dans `QUALIFICATION.json`. Ce sont des empreintes observées, non des signatures fournies par l'institution. Les résultats numériques éventuels ne doivent pas être extrapolés à un usage industriel commercial.

## Ce qui est documenté et ce qui reste à qualifier

| Élément | Déclaration du producteur | Mesures réellement vérifiées |
|---|---|---|
| Roulements type 6203 | 32 : 6 intacts, 12 défauts usinés, 14 dommages après vieillissement accéléré | 0 |
| Séquences | 4 conditions × 20 répétitions de 4 s par unité (2 560 nominales) | 0 |
| Courants du moteur | Deux phases u,v, acquisition 64 kHz, filtrage passe-bas 25 kHz, exactitude transducteur 0,8 % du courant nominal 15 A | Non vérifié sur fichiers |
| Accélération du carter | Piézoélectrique 336C04, amplificateur 5015A, filtrage 30 kHz, acquisition synchrone 64 kHz | Non vérifié sur fichiers |
| Vitesse, couple, force radiale, température | Mesurés synchroniquement à fréquence inférieure ; paramètres stables pendant les 4 s | Non vérifié sur fichiers |
| Labels | Documentation physique des dommages : usinage ou caractérisation après vieillissement | Pas de signal étiqueté local ; date d'apparition du défaut non observée |
| Incertitude conjointe/taux de prélèvement | Non établie ; coût énergétique non publié | Non qualifié |

Les quatre conditions nominales (tr/min, Nm, N) sont (1500, 0,7, 1000), (900, 0,7, 1000), (1500, 0,1, 1000), (1500, 0,7, 400). Ce sont des réglages distincts, non une série temporelle de l'apparition des dommages. Le changement de contexte expérimental ne constitue pas nécessairement un changement de régime dynamique. Plusieurs roulements ont pu partager un banc de vieillissement (quatre par support) : l'indépendance par identité ne garantit pas l'indépendance de lot.

## Pré-gel de faisabilité du découpage

Le plan `PROTOCOL_METADATA.json` (reconstruit par `PROTOCOL_METADATA.py`) est calculé **uniquement** à partir des identifiants et catégories publiés dans les tables 4, 5 et 7 ; aucun résultat n'est consulté. Strates : intact, anneau extérieur / intérieur usiné, anneau extérieur / intérieur / mixte après vieillissement. Ordre SHA-256 déterministe sur la graine déclarée et identifiant, puis affectation stratifiée.

| Split | Intacts | Endommagés | Total nominal |
|---|---:|---:|---:|
| DEV | 2 | 9 | 11 |
| CAL | 2 | 8 | 10 |
| HELD | 2 | 9 | 11 |

Les partitions sont disjointes par roulement entier, pas par fenêtre. Réglage de force réduite `N15_M07_F04` non consommé pour l'ajustement. Autres réglages pour DEV/CAL, puis deux volets descriptifs sur HELD (réglages vus et force réduite jamais vue). Une politique dont le contexte est inédit doit appliquer un repli figé (meilleur flux CAL) ou s'abstenir ; aucune sélection optimale postérieure au TEST. L'identité du roulement/nom de fichier et le type de défaut ne sont jamais entrés comme prédicteurs.

**Limite irréductible :** avec un test sur deux roulements intacts et aucun faux positif observé, la borne binomiale unilatérale à 95 % du taux de faux alarmes serait encore 77,64 %, sous indépendance. Même avec les six intacts, 39,30 %. Les répétitions de 4 s ne sont pas 2 560 spécimens indépendants. La base seule ne peut donc apporter de confirmation décisive d'un risque opérationnel faible ; même si les données réapparaissent, le résultat interne restera descriptif. Si les étiquettes, synchronies, unités et l'indépendance de lot ne se qualifient pas, les strates concernées doivent être explicitement refusées sans substitution.

## Plan avant mesures (candidat prospectif, pas un calcul exécuté)

1. Vérifier archives, tailles, empreintes, fichiers MAT, axes et unités réellement déclarés, timestamps, absence de suffixe anticipé et doublons ; utiliser uniquement des segments communs aux deux modalités. Conserver les fichiers originaux dans le périmètre privé. Vérifier que le diagnostic physique est bien indépendant de la sélection des fenêtres.
2. Cible primaire binaire : dommage **déjà présent**, documenté physiquement. Aucun diagnostic de transition, prédiction d'une panne future ou classement de seuil 4. Éviter une forme dimensionnelle inventée et distinguer C7 nuls qualifiés de C8 métrologie/observabilité.
3. Acquisition par décision de budget identique : même durée et même nombre de points d'un canal primaire choisi parmi un courant de phase et la vibration ; même contexte physique non dérivé de la cible, disponible avant sélection, même nombre de mesures contextuelles pour toutes les politiques. Coût = comptage de points + contexte, pas coût matériel/énergétique. Le choix de phase est figé avant données. Comparaison courant vs vibration, alternance prédéfinie et sélection contextuelle apprise uniquement dans DEV/CAL ; si seules deux phases compatibles sont disponibles dans la réserve externe, test courant-seul à définir et geler avant tout résultat externe, sans le présenter comme validation de la politique courant/vibration.
4. Contrôler le filtrage et décimation sans utiliser le suffixe, préserver une référence temps en secondes ; trois fenêtres causales correspondant à plusieurs durées d'observation (par exemple 62,5 ms, 250 ms, 1 s en amont si support qualifié). Les valeurs C1–C8 sont des vecteurs : les 29 champs individuels restent typés, masques/refus conservés, interactions signées séparées, pas de moyenne des estimands hétérogènes. Comparer comparateurs simples (RMS/dispersion/quantiles, puissance spectrale relative par bandes et énergie d'enveloppe, autocorrélation), +29 champs, +contrastes signés, en évitant une hausse de budget.
5. Séparation par roulement et si possible lot de vieillissement. Fit seulement DEV, choix/calibration CAL, gel de normalisation, sélection, modèles, graines, thresholds et code avant le calcul HELD. Brier par classe et par roulement ; résultats globaux, par réglage et par classe, puissance et intervalles groupés explicites. Pas d'optimisation de seuil 4. Le contrat racine exige gain relatif d'au moins 5 % sur les deux politiques simples à budget égal, intervalles groupés simultanés 95 % excluant zéro, validation externe compatible et comparateurs forts ; faute de groupes indépendants suffisants, statut descriptif/no-go plutôt que validation. Aucun ajout logiciel à V3.5.0.
6. La lecture séquentielle multiple utilise les timestamps vérifiés d'une **même** acquisition ; la lecture transversale utilise les canaux simultanés et les contextes distincts comme tels. Ni enchaîner des 4 s disjoints ni interpréter des fenêtres emboîtées comme une causalité.

## Rejeu

`python PROTOCOL_METADATA.py replay.json` puis comparaison octet à octet de `replay.json` à `PROTOCOL_METADATA.json`. Ce rejeu valide uniquement les métadonnées et l'absence de groupe réservé consommé. Le code scientifique ne peut être gelé complètement avant d'obtenir et qualifier le format brut ; les exemples de durées ci-dessus ne sont donc pas une invitation à consommer HELD. Aucun tableau de mesures, résultat de prédiction ou CSV synthétique de remplacement n'a été produit.
