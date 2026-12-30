# S95-C — Acquisition complémentaire : information physique, coût observationnel et transfert expérimental

## Verdict

**2 des 10 portes préfixées passent.** L'acquisition réellement complémentaire apporte une information exploitable dans les mondes synthétiques réservés pour ExtraTrees, y compris avec un comparateur simple sans estimateurs fractals. La contribution supplémentaire des 29 champs, la qualification prédictive C7 et l'abstention C8 ne passent pas leurs critères. Le pilote expérimental de transfert entre appareils n'établit pas de préférence générale pour la paire de capteurs de types différents. Aucun changement du monolithe, de TLog ou de la référence 4 n'est justifié.

## 1. Protocole gelé et identifiabilité

V3.4.1 autonome, SHA-256 38fe9c94a17772270d29a05120bf5115a256ea5e98e2983203de7940bb443ba2. 24 mondes DEV, 24 CAL et 48 HELD indépendants (96, 96, 192 états). Chaque monde contient quatre cas : stable, changement physique, changement de l'observation, mixte. Une entrée contrôlée u est disponible dans les deux lectures. La réserve change de familles : saut/rampes pour DEV/CAL, réponse saturante progressive et impulsion transitoire pour HELD.

Y+R et Y+C ont exactement 256 lectures chacun, la même durée et les mêmes conditions de bruit/quantification. L'égalité concerne le budget en slots, pas le coût matériel, énergétique ou humain. R répète le signal apparent (bruit indépendant), C observe l'état latent avec une chaîne d'erreur indépendante du changement instrumental. Les gains sont conditionnels à cette structure : on ne peut les déduire de la géométrie seule.

Sur les 48 mondes, les cas physique et instrumental ont exactement les mêmes signaux Y/R et sorties des 29 champs correspondants, avec étiquettes opposées. Toute décision déterministe basée sur cette seule vue possède au moins 50 % d'erreurs sur ces paires équilibrées, donc 25 % sur les quatre états si les autres sont tous correctement distingués. Aucune transformation de Y/R ou combinaison d'estimateurs ne peut lever cette ambiguïté. Une prédiction identique p sur deux étiquettes opposées produit une erreur Brier moyenne minimale de 0,25 sur la paire, 0,125 sur les quatre états. La voie C diffère dans 48/48 paires. La paire physiquement indépendante apporte donc par construction de l'information absente dupliquée, plutôt que de rendre un changement universellement identifiable.

Le gel inclut script, protocole, observations DEV/CAL, prédictions et seuils. Archive locale S95_C_PREHELD.zip SHA-256 8f9f8183002dc05835d9ef569f6f5ed15b35a5e06458d4a17c28d64d98dbb903. L'ensemble ABC a été sauvegardé dans le dépôt privé avant toute ouverture de HELD : `s95-abc-preheld`, archive vérifiée SHA e00b16b3ac1ba5be82eac863e6b0251e2b0fed1a1d339035606289b8337053c6. Aucune révision des portes après observation de la réserve.

## 2. Résultats synthétiques

Brier (plus petit meilleur ; binaire équivalent au carré de l'erreur sur p). 29 = F3 qualifié via s57, sans moyenne inter-estimateurs ; RAW = caractéristiques signées simples, par canal et bloc ; RAW29 = concaténation. Les catégories et masques restent distincts.

| Acquisition | LR RAW | LR 29 | LR RAW29 | ET RAW | ET 29 | ET RAW29 |
|---|---:|---:|---:|---:|---:|---:|
| Y+R répété | 0,22229 | 0,22879 | 0,22618 | 0,20778 | 0,20593 | 0,20416 |
| Y+C complémentaire | 0,21642 | 0,23157 | 0,21607 | 0,16783 | 0,17742 | 0,15995 |
| Stress biais commun (comp entraîné, R donné) | 0,23543 | 0,26743 | 0,25728 | 0,21012 | 0,19920 | 0,19413 |

| Comparaison préfixée | Gain Brier Δ | IC99 par monde | Mondes améliorés | Porte |
|---|---:|---|---:|---|
| ET RAW, R→C | +0,03995 | [0,01617 ; 0,06314] | 34/48 | OK |
| ET RAW29, R→C | +0,04421 | [0,02234 ; 0,06669] | 37/48 | OK |
| LR RAW, R→C | +0,00587 | [−0,01290 ; 0,02460] | 25/48 | NON |
| LR RAW29, R→C | +0,01011 | [−0,03520 ; 0,05446] | 28/48 | NON |
| ET C, RAW→RAW29 | +0,00788 | [−0,01541 ; 0,03260] | 23/48 | NON |
| LR C, RAW→RAW29 | +0,00035 | [−0,06022 ; 0,06113] | 26/48 | NON |

Le gain ET RAW de 19,23 % est concentré sur la famille de réponse saturante (Brier 0,17128→0,09701) et bien plus faible sur les impulsions (0,24427→0,23864). Ceci est une indication descriptive de dépendance au mécanisme. La moyenne de Brier est un résumé de performance par monde, non une moyenne de dimensions. ET RAW29 diminue les erreurs de 65 à 40 sur 192 entre R et C, mais RAW seul diminue de 64 à 44. Aucun gain propre aux 29 démontré à niveau de preuve préfixé.

Lorsque la voie présentée comme indépendante porte le même biais que Y/R, les probabilités PHYS/SENSOR redeviennent identiques sur 48/48 paires, pour tous les modèles. Le Brier ET RAW29 se détériore de 0,15995 à 0,19413 (gain de l'indépendance 0,03419 ; IC99 [0,00391 ; 0,06722]). Un contrat déclaratif de support ne certifie pas l'indépendance instrumentale ; C8 doit séparer déclaration et preuve de cette indépendance.

### C7, C8 et risque

| Méthode complémentaire | Faux mondes /48 | Borne unilatérale 95% | Vrais positifs /96 | Couverture gelée | Risque gelé |
|---|---:|---:|---:|---:|---:|
| ET RAW29 | 0 | 6,05 % | 32 | 63,02 % | 14,88 % |
| LR RAW29 | 1 | 9,51 % environ | 32 | 75,52 % | 22,76 % |

Les deux C7 échouent au rappel de 70 %, même quand les faux positifs sont rares ; les deux C8 dépassent le risque permis de 10 %. Les seuils de la condition commune sont les seuils COMP gelés, non retunés.

Contrôle post-gel descriptif à **couverture identique exactement 60 %**, interpolation fractionnelle des ex æquo de confiance (sans utiliser les étiquettes pour choisir les observations) : risque ET RAW R 27,43 %, ET RAW C 17,53 %, ET RAW29 C 14,76 %, stress biais commun ET RAW29 20,92 %. Ce contrôle compare les mêmes fractions observées ; ce n'est pas un seuil de déploiement ni une nouvelle porte confirmatoire. C8 préflight : 87/87 champs refusés sur trois témoins déclarés (lacune, support court, constant).

Les 1 152 batteries F3 des trois partitions (33 408 champs) gardent leurs statuts. HELD : 15 552 points disponibles, 576 catégories disponibles, 576 non-estimables (SpectralDimension sur les 576 batteries). Un statut numérique accessible ne constitue jamais une dimension physique validée.

## 3. Expérimentation réelle : qualification plus exigeante que la taille apparente

### GRISI
Dépôt https://zenodo.org/records/21258515, DOI 10.5281/zenodo.21258515. La métadonnée publique annonce mesures optiques PTB et IMT et références de pression/température. Appel direct API HTTP 403 : données non obtenues, pas d'alignement, de résolution instrumentale ou d'indépendance certifiée de ce système. Pas de test présenté comme exécuté.

### Pilote matériel : Twin gas sensor arrays
Jordi Fonollosa (2016), [UCI 361](https://archive.ics.uci.edu/dataset/361/twin+gas+sensor+arrays), DOI [10.24432/C5MW3K](https://doi.org/10.24432/C5MW3K). Archive téléchargée (640 fichiers texte), SHA-256 e8801de3a98d3db2b48fccf0be4d681879a1441f5732ac6fbee1c48a05b49167. Documentation : cinq unités de capteurs, 4 gaz à des concentrations prescrites, support nominal 600 s à 100 Hz. Étiquette d'identité du gaz issue du protocole de génération, pas une mesure indépendante de concentration dans la chambre. Les deux vues ont le même nombre de lectures (120×2), choix de voies documenté avant réserve : Y0+R4 (même type de capteur, chauffage différent, donc **pas copie stricte**) et Y0+C2 (autre type). Le coût réel n'est pas connu. Les horodatages réels sont utilisés, grille de 5 s, délai maximal 0,5 s ; pas de comblement, pas d'anti-aliasing, pas de certificat dynamique. L'ordre de la batterie est déclaré indéterminé ; la lecture de MaxLyapunov et les autres observables dynamiques n'est pas assimilée à un mécanisme physique.

Développement 80 expositions prévues sur 2 appareils ; calibration 40 sur un autre ; réserve 80 expositions de 2 nouveaux appareils. C8 refuse strictement les horodatages non monotones, doublons inclus. Résultat :

| Partition | Prévu | Admis | Refusé |
|---|---:|---:|---:|
| DEV | 80 | 26 | 54 |
| CAL | 40 | 10 | 30 |
| HELD (appareils 4 et 5) | 80 | 26 | 54 |

Audit technique post-gel DEV/CAL : les 84 fichiers refusés contiennent tous des pas d'horodatage nuls, 538 DEV et 3847 CAL, aucun pas décroissant, aucune valeur non finie et neuf colonnes correctes. Le refus est un résultat de métrologie, non une preuve de panne physique. Les 10 essais CAL n'incluent pas CO. La sélection de dossiers complets peut introduire un biais ; aucun traitement des horodatages dupliqués n'a été ajouté après ouverture.

Brier multiclasses demi-somme des carrés par essai (appareils tenus à l'écart, 15 et 11 essais valides) :

| Acquisition | LR RAW | LR 29 | LR RAW29 | ET RAW | ET 29 | ET RAW29 |
|---|---:|---:|---:|---:|---:|---:|
| même type à chauffage distinct | 0,26717 | 0,30242 | 0,28260 | 0,19795 | 0,28551 | 0,21071 |
| type distinct | 0,34597 | 0,34704 | 0,29296 | 0,23592 | 0,31903 | 0,24404 |

ET RAW même type : 8/26 erreurs ; type différent : 13/26. Cette paire de types différents dégrade le Brier sur les deux appareils, de même que LR RAW. Les 29 ajoutés à LR type distinct améliorent descriptivement les deux appareils (0,34597→0,29296) tandis que ET se dégrade. Les 26 essais ne sont pas 26 appareils indépendants : **deux unités réservées**, forte perte de support et faible CAL, pas de confirmation statistique ou de généralisation. Aucun lien avec une transition physique ou la référence 4. Documentation UCI indique CC BY 4.0 mais un texte réserve l'usage à la recherche ; par prudence aucun signal réel ni résultat individuel n'est redistribué.

### Autre source contrôlée disponible : audit UCI 487
Javier Burgués, [Gas sensor array temperature modulation](https://archive.ics.uci.edu/dataset/487/gas+sensor+array+temperature+modulation), DOI [10.24432/C5S302](https://doi.org/10.24432/C5S302). Archive effectivement téléchargée SHA cb5ce4a6af1a51b933d1979952d7845f0e9baac54e15a81a1e3599e8b85905d4. **3 843 160 lignes dans 13 fichiers de 20 colonnes** (page annonce 4 095 000), pas de non-fini, un pas temporel non positif. Pas médian 0,307–0,308 s (documentation 3,5 Hz ≈0,286 s), plus grand intervalle 3,791 s. Mélanges CO produits par dispositif contrôlé avec incertitude documentée <5,5 %. Référence température/humidité indépendante SHT75 à 5 s, pas de référence CO analytique indépendante explicite et un seul dispositif sur 13 jours. Convertisseur 15 bits ne suffit pas à garantir le pas de résolution en résistance. Cette source justifie un futur banc de réponse contrôlée C8, mais aucune validation externe de système physique ni résultat de modèle n'est revendiqué ici.

## 4. Implications pour TLog

L'indépendance de capteurs est une hypothèse à tester ou à documenter, jamais une propriété que les 29 champs seuls peuvent garantir. Une différence de type de capteur n'est pas nécessairement une information complémentaire pour la cible étudiée. L'identifiabilité, la connaissance du support, la cadence et les manipulations expérimentales doivent rester des dimensions séparées. C7 doit être calibrée pour la famille de référence et la puissance testée séparément. C8 doit exposer la part non observée et peut demander une acquisition, mais aucune garantie généralisée de décision n'est démontrée. Les contradictions, TLog et pondérations entre ancres n'ont pas été modifiées.

Les vérifications indépendantes du comptage des groupes, alias, erreurs, probabilités, Brier et couverture fixe totalisent 1 050 assertions. Deux audits structurels des sources ont produit les mêmes empreintes exactes à leur rejeu. L'intégralité des sorties de la réserve synthétique et des données dérivées réelles est préservée dans les résultats privés ; les données de source officielles restent accessibles par lien et empreinte, non incorporées. 

Rejeu intégral HELD (48 mondes simulés, 80 expositions expérimentales candidates, profils admis et refus, prédictions) et réajustement des modèles exclusivement DEV avec prédictions CAL : égalité exacte des objets résultats, champs et prédictions. L'audit indépendant est séparé du code gelé. Les critères n'ont jamais été modifiés.
