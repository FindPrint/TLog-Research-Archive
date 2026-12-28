# S81 — Contrat universel conditionnel, représentation visuelle et audit humain

**28 décembre 2026.** Le moteur et les preuves sont distincts; l'objectif est un seul Python autonome, robuste et lisible. La V3.2.5 demeure la référence active ; V3.2.6 et la nouvelle révision technique V3.2.7 ne sont pas des validations physiques de TLog. Les textes originaux, V2.4, H8 et l'annexe S80 restent inchangés. V3.2.6 (S80) SHA-256 `0165f55e785885c918767c5fb1de9d397d46f2832e40a0f13d13eb947437b636`.

## Vue de départ : outil universel, hypothèses conditionnelles

Un contrat universel d'analyse n'impose pas une constante physique à tous les domaines. Déclarer l'axe, les unités, le support et la provenance, la dimension ou l'estimand mesuré (D spatial, d fractal, m plongement, n nominal/retenu/effectif), l'interaction et la référence. La relation entre une dimension géométrique et une pente de loi physique doit être testée séparément. Les nuls C7 doivent nommer leur mécanisme; C8 qualifie l'observation et l'identifiabilité. Une correspondance documentaire ne garantit pas le bon fonctionnement d'un instrument, et le rejet d'un nul n'est pas une cause ou une phase. La même architecture accepte des mesures de différents domaines, tout en rapportant l'hypothèse et les refus.

| Volet | Résultat et portée |
|---|---|
| [A – contrat conditionnel](A_contract/README_S81A.md) | 2/4 critères structurels; risque et nul non confirmés, biais caché accepté. Validateur documentaire 13/13, non adopté comme qualification physique. |
| [B – dispersion à axe déclaré](B_dispersion/REPORT.md) | 4/4 critères conditionnels dans un modèle simulé : référence 4 en flexion sèche, 5 hydroélastique profonde, croisements à modéliser. Pas de données expérimentales acquises. |
| [C – données numériques, images et mesure complémentaire](C_visual/README_S81_C.md) | 4/10 contrastes : caméra indépendante simulée préférable, cartes dérivées et +29 non confirmé. Pas de caméra réelle. |
| [D – validation et amélioration de l'interface](D_software/README_S81_D.md) | Candidate technique autonome, correctifs ciblés, versions et parité historiques; pas de changement scientifique. Voir détail des environnements testés. |
| [E – audit humain des 21 sections](E_human/RAPPORT_S81_E.md) | Inventaire complet des fonctions de premier niveau, liaisons statiques et tests réels CLI. Guides de prise en main et défauts reproduits; ne constitue pas un audit scientifique exhaustif. |
| [V – revue indépendante](V_review/README_S81_V.md) | Recalculs indépendants, provenance, contrôle des versions et des preuves, limites documentées. |

## A — La qualité documentaire ne détecte pas un instrument trompeur

Contrat générique configurable (schéma, validateurs et 13 contrôles) séparé du monolithe. Le banc numérique déclaré fixe un cadre de mesure particulier; il ne prétend pas valider directement tous les domaines. Vérifie les niveaux d'axe, unités, interaction, support déclaré et calibration, ainsi que des témoins construits d'altération des métadonnées ou de calibration. La réponse future demeure cachée au moment de la décision. Les neuf cellules court/intermédiaire/long sont conservées, prédiction et statut distincts. Les 64 groupes CAL actifs ne servent pas au fit; seuls 32 nuls CAL déterminent C7; comparateur de confiance à couverture identique rétrospectif, non méthode de seuil prospectif optimisée.

Primaire macro vers horizon .50 : 256/1024 décisions admissibles (25 %). Risque C8 89/256=34,77 %, comparateur confiance à couverture égale 35/256=13,67 %, gain −21,09 points, IC groupé [−25,40;−16,68]. Contrat accepte 128/128 propres et refuse 768/768 corruptions déclarées/calibrables **par construction**, mais laisse passer 128/128 biais cachés, dont 68 erreurs. C7 fausse alerte 10/64 (borne supérieure Wilson 26,43 %). Les fenêtres courtes/intermédiaires ont d'autres scores descriptifs non choisis après résultat. Les deux portes satisfaites qualifient la cohérence documentaire, pas une capacité de détecter une vérité cachée. Aucun seuil universel C7 ou C8 établi; pas d'adoption.

## B — Reference dépendante de l'interaction et du choix d'observable

Veille de sources physiques : données brutes de dispersion accessibles non confirmées à budget raisonnable; les tableaux de flexion déjà consultés ne constituent pas une réserve aveugle. Le banc est **numérique**, à partir de modèles physiques linéaires explicites, avec bruit et paramètres de mesure simulés. Il ne prétend pas observer une poutre ou une eau réelle. Sources et limites dans le rapport de banc.

Pour une flexion sèche idéale, la contribution de rigidité à la dispersion de ω² varie comme k⁴; pour une flexion hydroélastique profonde sous certaines hypothèses, elle varie comme k⁵. L'exposant porte sur une observable (ω²) et un axe déclaré (nombre d'onde k), **pas** sur le nombre de dimensions spatiales. Avec ω, les exposants sont divisés par deux; avec longueur d'onde, l'orientation de log-échelle change de signe. Le bon terme change lorsque gravité, tension et masse effective interviennent. 128 configurations DEV, 256 HELD (64 par régime, nouveaux k), une ancre locale commune par modèle, aucun terme libre en ln k pour compenser un repère.

| Régime simulé | Comparaison indépendante | Log-MAE |
|---|---|---:|
| Flexion sèche dominante | R4 / R5 | .01164 / .63446 |
| Flexion humide profonde dominante | R5 / R4 | .01122 / .63503 |
| Croisement sec | Modèle physique déclaré / meilleur fixe R4 | .01485 / .47274 |
| Croisement humide | Modèle physique déclaré / R4 | .01837 / .30497 |

4/4 portes sur ces quatre régimes du générateur stipulé; éligibilité à la loi pure 64/64 chacun des deux cas purs et 0/64 chacun des croisements. Les comparaisons de crossover utilisent des coefficients indépendamment simulés de métrologie, connaissance préalable différente, pas un gain de coût d'acquisition. Couverture des enveloppes d'erreur à 90 % calculées sur DEV : seulement 75 % en sec R4 et 82,8 % en humide R5 lors du changement d'échelles; ne pas déclarer la calibration transférée. Il s'agit d'une confirmation conditionnelle d'une prédiction de modèle, pas d'une preuve expérimentale de TLog. Elle renforce la nécessité d'un contrat de mécanisme, d'une observable, d'un axe et d'une qualification indépendante, pas un repère universel.

## C — L'image peut aider si elle apporte une mesure réellement différente

Simulation contrôlée de capteurs temporels et d'un mode spatial transversal connu indépendamment; caméra 8×16 simulée, bruit indépendant. Trois familles DEV/CAL, trois familles HELD nouvelles, 192 groupes par split, exactement 256 valeurs scalaires budgétées (capteur seul 256, ou 128 temporelles +128 pixels/128 répétitions redondantes). Ceci ne mesure ni le coût matériel réel d'une caméra, ni une acquisition expérimentale. MVTec 3D-AD trouvé comme piste statique RGB/XYZ à licence CC BY-NC-SA, accès formulaire; aucun téléchargement réel autorisé/vérifié, aucune redistribution. Les cartes et spectres micro/méso/macro calculés sur le même signal restent des transformations déterministes, sans information conditionnelle nouvelle.

| Mesures ou représentation | Brier logistique | Brier RFF128 + logistique |
|---|---:|---:|
| Numérique seul | .194593 | .214636 |
| Cartes seules | .227126 | .186973 |
| Numérique + cartes | .195409 | .197024 |
| Numérique + 29 champs | .166195 | .209187 |
| Numérique + mesure redondante | .210811 | .214831 |
| Numérique + caméra indépendante simulée | **.052155** | **.117078** |

4/10 contrastes confirmatoires réussis, exactement les deux modèles caméra vs numérique et redondant. Logistique vs numérique : gain .142438 IC [.103187,.183123], Holm .001; RFF gain .097558, même sens sur les trois familles. Les 29 champs et cartes ne passent pas les critères (effets locaux descriptifs/IC et sous-groupes). Aucun avantage propre à la représentation TLog ni au modèle d'images réelles. La caméra est construite pour rendre accessible un mode latent supplémentaire; les erreurs logistiques passent de 56/192 à 15/192. Le gain montre une possibilité d'acquisition dans ce modèle, pas une garantie universelle. C7 max déclaré calibré sur CAL rejette 1/96 nuls HELD (IC Wilson .00184–.05667), 70 alertes positives; C8 caméra couverture 96,875 % sous critère de support. Les qualifications sont liées à ce générateur, non preuves de causalité. Les prédictions et visualisations contiennent des données disponibles avant la décision; les vues descriptives annotées de vérité réservée ne sont pas des entrées de modèles.

## D/E — Un seul outil, davantage compréhensible par un humain

L'audit S81-E couvre 21 sections et 334 définitions de premier niveau, 762 dépendances d'appels statiques, aucun doublon de nom de définition au premier niveau. 427 fonctions au total en AST, dont imbriquées; ne pas confondre définition ou appel avec un moteur. Les 13 noms sans référence lexicale directe sont des candidats à revue, pas du code mort démontré. Fonctionnalités natif, F3, axes, loupe et contrats parcourues via **53 contrôles CLI/interface**. Les longueurs des fonctions critiques sont explicites : self_test 734 lignes, loupe 608 et 35 paramètres, multiaxis 586, axe_externe 416. Le legacy embarqué est absent; les responsabilités sont déjà scellées par sections, mais la lisibilité exige une carte d'entrée cohérente plutôt qu'une réorganisation aveugle.

Trois défauts de CLI reproduits dans V3.2.6 et traités dans la candidate V3.2.7 : option native `--audit-output` placée en tête erronément classée historique; fichier F3 non valide ou absent produisant un traceback; CSV nuage mal formé donnant une exception non contextualisée. Les versions affichées dans les aides multiaxe/loupe sont harmonisées. Une carte et un démarrage minimal dans le docstring donnent des points d'entrée lisibles sans modifier l'algorithme. Les textes originaux sont byte-exacts, les six fonctions AST modifiées sont exclusivement CLI/manifeste. Contrôles strict JSON, protection des chemins et compatibilité F1/F2, nuage, batterie et préfixe. L'aide ambiguë `--f3 --selftest --report` ignore encore la génération de rapport : limitation documentée en attendant une révision explicite; aucune promesse d'audit exhaustif. Les tests ont porté sur deux environnements Python/NumPy/SciPy sous **le même Linux x86-64**, pas Windows/macOS/AMD indépendant.

Un rapport loupe de deux flux et 128 points avec deux fenêtres produit 22 522 557 octets de JSON; multiaxe simple 27 157 octets. Les données scientifiques détaillées doivent être gardées. Pour l'humain, la bonne solution future est un résumé séparé et indexé, avec accès explicite aux valeurs, statuts, échelles et liens vers le détail, non un compactage ou une moyenne cachée. L'export HTML opt-in actuel est distinct, échappe les données et ne change pas le résultat JSON. Ne pas lui attribuer une analyse d'image.

[Guide de prise en main français](E_human/GUIDE_FR.md) · [English quickstart](E_human/GUIDE_EN.md) · [Audit intégral](E_human/RAPPORT_S81_E.md). Les commandes et les limitations sont documentées sur V3.2.6; les trois corrections S81-D s'appliquent seulement à la candidate V3.2.7. L'architecture et le guide sont des améliorations d'utilisation, pas une preuve de la formule. La candidate reste un seul .py autonome, sans campagnes ni dépendance visuelle obligatoire.

## Traçabilité et décision

Avant réserve, archives de fits/protocoles A/B et C ont été sauvegardées en privé au commit `2cbb93389c48549e2c77e6c300120db51a189440` (41 319 octets, SHA `e6959fbf2759ecb571c767efca0b65110a7ce1b0844dbd5e4b1e4b227e0c5d66`, 55 092 caractères base64 relus exacts) et `eb0aa045ca1b20f4823943d930fc7f48aed63b7e` (210 765 octets SHA `7970ece155f5c2719910b989ad2755d8340ebbb0b9d4845af27778da383f808e`, 281 020 caractères base64 relus exacts). Aucun fit n'a été changé après accès HELD. Les [preuves séparées](ASSETS.md) contiennent les scripts, résultats, tests, audit et manifestes, sans données humaines ni brutes tierces redistribuées. Le moteur antérieur et les textes sont conservés.

**Décision scientifique :** les métadonnées fiables sont utiles, mais la qualification documentaire n'identifie pas à elle seule le biais caché. Le repère 4 est conditionnel au fait de mesurer une observable et d'avoir un mécanisme où cet exposant est physiquement motivé; il faut calibrer hors de ces conditions et s'abstenir quand elles ne sont pas connues. Les observations complémentaires indépendantes, ici seulement simulées, peuvent être utiles à budget comparable; les cartes dérivées n'ont pas franchi les critères S81. La révision technique ne change pas le statut scientifique. Le monolithe actif V3.2.5 reste préservé; la candidate V3.2.7 est une proposition technique vérifiée séparément, prête pour un examen d'adoption explicite plutôt que remplacement silencieux.
