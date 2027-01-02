# Contre-audit indépendant S129-D

Périmètre : résultats synthétiques conservés, programme générateur/analyse et protocole gelé. Aucun changement des sources, pas de nouvelle campagne F3 ni de génération complète par le contre-auditeur. Le contrôle exécutable `review.py` repasse les invariants à partir des fichiers JSON; deux ajustements ciblés reprennent uniquement l'entrée d'analyse. Les graines et masques sont reconstruits indépendamment; le code d'origine n'est importé que pour les tests adversariaux de l'entrée d'analyse et les deux réentraînements.

## Reproduction ciblée

15 533 assertions réussies. Les 68 groupes (32 développement, 24 réservés, 12 transfert) et 408 mondes principaux sont distincts à l'unité groupe. Les 24 groupes d'entraînement initial et 8 de choix CAL ne se recouvrent pas; le réajustement DEV=32 n'inclut aucune réserve. Chaque monde contient quatre états stationnaires simulés séparément. Les 1 728 phases incluent le stress horloge supplémentaire. Les 29 entrées par batterie sont présentes; la qualité de chaque estimateur ne découle pas de son simple enregistrement.

Le rapport masse au pulse donne λ, celui du premier mode donne κ, et sqrt(κ/λ) la longueur déclarée; 1 728 identités vérifiées à 10⁻¹⁰. Les aliquotes temporelles et spatiales font bien 128 lectures par vue brute (MIX 64+64). Il s'agit d'un compte de lectures, pas d'un coût complet. Le pulse est une intervention idéale distincte de la lecture passive, pas une mesure bruitée ou une validation par indépendant réel.

Alias : PRE/GEOM_ONLY sont identiques jusqu'à l'epoch 1 inclusivement, sur les flux, vues directes et batteries; ils ont pourtant des futurs différents. CANCEL/NULL ont les mêmes instantanés spatiaux et les mêmes caractéristiques spatiales aux quatre epochs, y compris MIX_SPACE. L'alias horloge cachée CLOCK_CANCEL/NULL est invariant sur les deux types d'acquisition passive et estimations déclarées; la réponse au pulse distingue les λ après l'epoch 2 uniquement quand le temps physique est qualifié.

Les 200 scores réservés (50 variantes × 2 modèles × 2 réserves; Brier multiclasse non normalisé, somme de six carrés) sont recalculés à partir des probabilités, ainsi que les matrices de confusion et les 12 portes individuelles/6 portes conjointes. Bootstrap de groupes reproduit, dans le même ordre lexicographique que la procédure gelée, avec 2 000 tirages. Les résultats de SPACE respectent exactement les deux paires d'alias sur les probabilités. Les deux meilleurs choix parmi familles/individus utilisent réellement les valeurs CAL enregistrées (LR C2+C6; ET SpectralRegime). Rien ne prouve néanmoins que ces choix exploratoires méritent une adoption.

| Brier HELD | LR | ET |
|---|---:|---:|
| TIME | .38263 | .37186 |
| SPACE | .34869 | .35458 |
| MIX | .16686 | .18096 |
| MIX+29 | .19792 | .17332 |
| MIX+SIGN | .22083 | .18032 |

| Brier TRANSFER | LR | ET |
|---|---:|---:|
| TIME | .50120 | .31266 |
| SPACE | .42517 | .44414 |
| MIX | .19488 | .31900 |
| MIX+29 | .24898 | .33390 |
| MIX+SIGN | .27088 | .32671 |

3/12 portes individuelles positives : MIX contre TIME pour les deux variantes HELD et LR seulement TRANSFER. 1/6 portes conjointes positives (HELD). Aucun ajout des 29 ou signes ne gagne une porte. Les 2 088 tableaux de directions individuelles ont aussi été recomptés depuis les champs bruts typés, sans moyenne inter-ancres. Les intervalles sont des IC bootstrap nominales, non une garantie finie simultanée.

## Anti-fuite

Le code de construction des caractéristiques ne prend que les vues déclarées et D; il ne lit pas les valeurs λ, κ, ℓ, réponse au pulse, cadence physique cachée ou étiquette. Le test mutile volontairement les champs exclus (étiquette, groupe, split, réplication, pulse, true_dt, declared_dt, temporal/spatial brut, stage) : 408/408 dictionnaires restent identiques. Les deux ajustements ciblés exacts aux prédictions archivées sont BASE_SPACE LR et BASE_MIX ET HELD. Muter tous les champs HELD retenus en valeurs manquantes dans ces deux configurations ne change aucun octet des matrices d'entraînement. Les catégories/échelles de représentation sont apprises exclusivement dans le lot d'ajustement.

Cette anti-fuite concerne la classification rétrospective sur quatre epochs déjà observées, non une prédiction de la date ou de la causalité. D est connu et différent en transfert. Les labels sont définis selon les paramètres du générateur, ce n'est pas une découverte indépendante de six mécanismes du monde réel.

## Limites

La démonstration de non-identifiabilité est exacte dans le modèle et la cadence déclarés. Le recours à des innovations partagées entre mondes est un dispositif apparié de simulation; il ne rend pas indépendants les mondes d'un même groupe. Les partitions et le bootstrap respectent cette dépendance. Le gain du MIX est une preuve conditionnelle d'un bénéfice de complémentarité, pas une preuve générale de TLog ou de la référence 4. Le ralentissement/diffusion est linéaire, stationnaire dans chaque epoch, non une bifurcation réelle. Aucun gain supplémentaire des 29 n'est démontré. Les portées sont C7 nul/alias, C8 observabilité, C9 horloge, C10 allocation. Aucun changement de D physique, et tous D=1,2,3. Les signatures ne déterminent pas les causes en général.

## Rejeu de l'auteur contrôlé

Quatre sorties des rejeux distincts de l'auteur ont été comparées à leurs originaux : evidence.json, results.json, descriptive.json et audit.json sont chaque fois identiques octet pour octet. Le contre-audit ne prétend pas avoir refait les 1 592 batteries uniques; son contrôle ciblé est distinct des 156 appels F3 vérifiés par l'audit de l'auteur.

Archives fermées contrôlées indépendamment : public 7 627 709 octets, 19 membres /18 empreintes, SHA256 05e5d4a57918dec2e21b62657700fbb98c019924469f1e888484c07edf565b57; privé 15 412 372 octets, 33 membres /32 empreintes (et manifeste public 18), SHA256 a562a46c70fb56777dbf038952218d918a2239605d6a5a42dc10a43161941c36. CRC, chemins et chaque empreinte conformes. Les cinq fichiers de référence contrôlés sont identiques aux fichiers audités. Données synthétiques, aucune donnée individuelle externe.
