# S98-C — qualification des flux NO₂ et de leur référence (QUANT)

**Statut : `BLOCKED_SUPPORT_NOT_CERTIFIED` — pilote documentaire/métrologique réellement exécuté ; 0 couple horaire qualifié, 0 score calculé, aucune validation empirique du choix adaptatif.**

## Ce que nous avons vérifié

Le protocole de qualification a été figé avant consultation des mesures. Les essais d'accès aux trois CSV horaires Zenodo, à la page et aux API officielles (sept chemins) ont tous répondu 403 depuis notre environnement. Il s'agit d'un résultat d'accès, non d'une indisponibilité mondiale ni d'un refus de licence. Nous avons utilisé la voie CEDA officielle, sans inscription ni contournement, pour examiner la métadonnée disponible. Le catalogue, le manifeste d'instruments, la métadonnée et la licence répondent 200. Le manifeste contient 49 systèmes, tandis que le titre du catalogue en annonce 52 : il faut employer des identifiants effectivement présents plutôt que le nombre annoncé.

| Observation de catalogue | Nombre |
|---|---:|
| Fichiers NO₂ nommés à MAQS | 34 |
| Fichiers NO₂ nommés à LAQS | 4 |
| Fichiers NO₂ nommés à York/Fishergate | 4 |
| Identifiants NO₂ distincts | 34 |
| Identifiants NO₂ présents au catalogue dans MAQS et un autre site | 8 |
| Identifiants non retrouvés dans le manifeste | 0 |

Huit dispositifs potentiellement appariés par identifiant : AQM389 et AQM391, AQY874 et AQY875, Ari086 et Ari093, Zep309 et Zep311. Ce dénombrement n'est pas une taille d'échantillon indépendante ; il ne prouve ni la présence effective à chaque heure ni les chevauchements requis. Six enregistrements AQY ont leurs empreintes MD5 et tailles **de catalogue** documentées, non recalculées sur le fichier intégral. Au total, ces six fichiers seuls atteignent 243 390 928 octets, au-delà de notre plafond de 50 Mo. Un préfixe borné (4 096 octets, HTTP 206) reconnaît effectivement un fichier NetCDF classique ; les attributs et le descripteur OPeNDAP sont accessibles (HTTP 200). Nous ne prétendons pas avoir téléchargé et validé un seul fichier intégral. Les référentiels NO₂ alternatifs sont localisés, mais la série primaire MAQS exige un accès CEDA enregistré selon son catalogue ; aucun login demandé ni utilisé. Les fichiers de référence harmonisés n'ont pas été lus.

## Nouveau résultat concret : l'identifiant du dispositif ne suffit pas

L'attribut officiel OPeNDAP de **AQY874 à Manchester** contient :

| Élément | Attribut observé |
|---|---|
| Cadence nominale | 1 minute |
| Horloge | secondes depuis le 01/01/1970; bornes déclarées UTC (`Z`) |
| NO₂ | ppb ; valeur de remplissage −9999 |
| QC | 1 None, 2 Info, 3 Warning, 4 Error |
| Raison QC | None / Retrospectively_collected |
| Sous-capteur 1 | 10 déc. 2019 14:39Z → 5 mars 2020 11:31Z |
| Sous-capteur 2 | 8 juillet 2022 10:20Z → 31 oct. 2022 23:59Z |
| Calibration | trois valeurs déclarées (`out-of-box`, `cal1`, `cal2`), dates respectives 10/12/2019, 22/04/2020, 04/03/2021 |
| Version | Release 1, 04/05/2023 |

Entre les deux intervalles de début/fin par sous-capteur, le catalogue affiche une interruption déclarée de 854,95 jours. La fenêtre totale du fichier, 2019–2022, dissimule donc un changement de support et de sous-capteur déclaré à MAQS. On ne sait pas, à partir des attributs seuls, quelles heures sont valables ni ce qui s'est passé physiquement sur le dispositif : ce diagnostic n'affirme pas un remplacement matériel confirmé. Les dates de calibration détaillées ne coïncident pas parfaitement avec la ligne agrégée du descripteur publié pour AQY, qui mentionne OOB jusqu'en avril 2020, puis Cal1 à partir de mars 2021. Ne pas harmoniser silencieusement ces nomenclatures. Le passage 2019–2022 ne qualifie pas automatiquement une comparaison même canal/même calibration. Vérifier le code réellement appliqué à chaque observation et s'il est appris à partir du futur référentiel de test. Le constat s'applique directement à C8 : l'identité du flux, l'identité du sous-capteur, le support temporel, le statut QC et la version du produit sont des axes distincts.

Le descripteur (table 11) indique également que plusieurs fabricants ont utilisé des produits corrigés, parfois après accès aux références. OOB AQY disparaît avant la phase de retour. Le pilote pré/post initial AQM/Ari pourrait être faisable dans une fenêtre OOB plus courte, sous réserve de critères. Zephyr n'annonce qu'une recalibration NO ; sa stabilité NO₂ doit cependant être contrôlée. Le même support apparent peut donc cacher des changements d'instrument. Le §3.3 de l'article QUANT donne aussi un exemple publié de deux références fortement corrélées (R² ≈ 0,95) mais pente 0,69 : un accord de corrélation ne garantit pas l'exactitude métrologique. Ce résultat externe n'est pas une analyse S98.

## Décision

Préconditions non satisfaites : aucun CSV horaire complet vérifié, aucune intersection effective QC/produit/temps et référence ratifiée, aucune couverture ou coût certifié, aucun lot test indépendant. Interrompre avant toute modélisation, comme prévu. Il est interdit de déduire les heures de présence à partir des dates de fichiers, de mélanger des produits rétrospectivement calibrés, de remplacer la référence MAQS par un autre site ou de présenter les heures de mesure comme des unités indépendantes. Aucun changement au monolithe, aucun test des 29 estimateurs, aucune implication validée de C1–C8 ou de la référence 4. Cette qualification négative est informative : la bonne prochaine expérience doit déclarer les identifiants de flux et leurs versions métrologiques, conserver les refus de support et comparer le biais de plusieurs référentiels sur le même support.

## Reproduction et conservation

`python qualify.py --output QUALIFICATION.json` (métadonnées officielles, appels bornés); `python qualify_attributes.py --output ATTRIBUTES.json` (attributs sans données de mesure, sans coordonnées personnelles). Les résultats réseau peuvent varier ; les statuts et empreintes des réponses observées sont conservés. `python audit.py` vérifie les assertions structurelles des deux résultats archivés. Le protocole est conservé en l'état. Les URL, tailles, empreintes de métadonnées et valeurs agrégées sont présentes ; aucun fichier de données brutes, identifiant humain, résultat individuel ou source externe privée n'est redistribué. Les publications citées sont dans SOURCES_FR.md (NERC/QUANT, UK Government Open Licence v3).
