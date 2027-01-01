# S112 — Qualification d'une validation physique multicapteur

**Statut : NO-GO à la porte des sources et de l'indépendance.** Le 1er janvier 2027. Aucun score physique n'a été calculé, aucune réserve consommée, aucun moteur ni texte théorique modifié. S111 reste la dernière campagne de calcul scientifique ; S112 est une qualification prospective documentée, non un résultat négatif de prédiction.

## Question et contrat

La politique de choix d'un flux en fonction de l'état observé, à quantité de mesure égale, gagne-t-elle face au meilleur flux fixe et à une alternance fixe dans des données physiques indépendantes ? Les 29 champs, les classes C1–C8 et les interactions signées apportent-ils un gain conditionnel distinct ? Pour éviter les cycles répétitifs, le [contrat pré-score](CONTRAT_S112_FR.md) fixe des conditions de qualification, la comparaison et une règle d'arrêt. Aucune adaptation du critère au vu des résultats.

## A — Source Paderborn

Le [catalogue officiel](https://mb.uni-paderborn.de/en/kat/research/bearing-datacenter/data-sets-and-download) décrit 32 roulements (6 sains, 12 endommagés artificiellement, 14 après tests de durée de vie), quatre réglages et 20 acquisitions par réglage de 4 secondes, courants électriques et vibration synchronisés. Les identités matérielles doivent être conservées dans le découpage. La licence [CC BY-NC 4.0](https://mb.uni-paderborn.de/en/kat/research/bearing-datacenter) autorise la recherche non commerciale avec attribution. Lessmeier C., Kimotho J.K., Zimmer D., Sextro W., PHME 2016.

Le 1er janvier, le serveur officiel des fichiers répond HTTP 503 avec restriction temporaire annoncée au réseau universitaire, réouverture estimée au 4 janvier 2027. Aucune tentative de contourner cette restriction. Aucun fichier de mesure téléchargé. Le plan de séparation préfixe reste virtuel : un roulement ne peut être à la fois apprentissage et réserve. Les états sont documentés, mais les réglages sont constants au sein de la fenêtre : ne pas inventer une trajectoire de détérioration.

## B — Lenze et alternative KAIST

[Lenze-MB](https://doi.org/10.5281/zenodo.14762423) (CC BY-NC 4.0) : catalogue qualifié, courants et données de commande/encodeur, mais absence de vibration indépendante documentée. Les accès aux fichiers de métadonnées ont répondu HTTP 403 ; aucun fichier de mesure n'a été demandé ni obtenu. Le groupe matériel, le support de mesures, la comparabilité des unités et la procédure de transfert ne sont pas établis. Un transfert de courant seul ne validerait pas la sélection adaptative courant/vibration.

L'[alternative KAIST](https://doi.org/10.1016/j.dib.2023.109049) présente des mesures physiques des deux modalités, avec variations de vitesse, mais l'indépendance des spécimens entre répétitions n'est pas établie. La mise à l'échelle, les supports et les identités doivent précéder le calcul. D'autres [candidats documentaires](SOURCES_ALTERNATIVES_FR.md) ne satisfont pas le contrat sans nouvelles qualifications. La réserve externe reste intacte.

## C — Ce que la taille de l'expérience permet réellement

Dans le cas idéal de groupes Bernoulli indépendants et zéro fausse alerte, la limite supérieure unilatérale à 95% est (1-0,05^{1/N}). Pour deux roulements sains réservés, elle vaut 77,64% ; même six roulements sains utilisés comme réserve unique donneraient 39,30%. Pour borner ce taux à 5% avec zéro événement, 59 groupes sains indépendants sont nécessaires. Ce n'est pas une estimation du taux d'erreur de TLog et les centaines de fenêtres d'un même roulement ne peuvent être comptées comme autant d'unités. Le [calcul déterministe](precision_groupes.py) est rejouable.

## Décision

Pas de test confirmatoire S112 en l'état : 0 groupe de mesures acquis et qualifié, 0 score, 0 comparaison prédictive, 0 réserve consommée. Pas de V3.5.1. Aucun verdict sur D, la référence 4, la causalité ou le régime physique. Le test d'acquisition de S111 reste local et conditionnel, non une validation générale. Les sources publiques et les archives sont conservées via leurs références, sans redistribution des données originales. Réévaluer une seule fois l'accès annoncé le 4 janvier ; en cas de retour, un banc descriptif reste possible, sans certifier un transfert externe ni une faible FPR.
