# TLog / UNIVERSAL_LOG — archive scientifique

Projet de recherche de **TagPrint / Zackary Drasse-Ménard (FindPrint)**. État de référence : **V2.5.4, campagne F25-S45, décembre 2026**.

## Outil universel
- [Monolithe Python autonome V2.5.4](TLog_V2_5_4_Pipeline_Universel.py) : C1–C4, 29 champs, voies F1/F2, diagnostics, axes orientés. Il n'embarque pas les campagnes.
- [Texte théorique original](TLog_Theorie_Originale.txt) et [texte V2.4](TLog_Theorie_V24.txt). Ne pas confondre classes de la théorie et hypothèses de mécanisme expérimental.
- SHA-256 monolithe : `631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67`.
- Pour examiner l'outil : `python TLog_V2_5_4_Pipeline_Universel.py --verify`, `--doctor`, `--selftest-all`. Le cœur dépend de NumPy/SciPy; les extensions historiques peuvent nécessiter d'autres dépendances. Les tests logiciels 49/49 natifs et 11/11 rapides ont été rejoués en S37. Cela ne valide pas une théorie universelle.

## Historique des recherches
Le [rapport Markdown cumulatif](TLog_Recherche_Notes_Cumulatives_S37.md) contient 301 références documentaires et 292 textes uniques jusqu'à S37. Le projet conserve les résultats positifs **et négatifs**, les limites, critères gelés et contrôles de reproductibilité. Les résultats sont exploratoires, non revus par les pairs. Aucune nouvelle classe physique, thérapie ou supériorité universelle n'est démontrée.

Les six archives ci-dessous regroupent 2 258 entrées sélectionnées dans le dossier S37 et ses anciens historiques encapsulés S23. Chaque archive comporte son manifeste SHA-256. Les fichiers publiés sont les octets originaux des éléments sélectionnés, et non un nouveau résultat scientifique.

| Période | Archive publique |
|---|---|
| F25 S01–S08 et éléments précédents | [Historique F25 S01–S08](Historique_F25_S01-S08_audit.zip) |
| F25 S09–S16 | [Historique F25 S09–S16](Historique_F25_S09-S16_audit.zip) |
| F25 S17–S23 | [Historique F25 S17–S23](Historique_F25_S17-S23_audit.zip) |
| S23–S28 | [Campagnes S23–S28](Campagnes_S23-S28_audit.zip) |
| S29–S33 | [Campagnes S29–S33](Campagnes_S29-S33_audit.zip) |
| S34–S37 | [Campagnes S34–S37](Campagnes_S34-S37_audit.zip) |

## Intégrité et périmètre
```sh
python verify_publication.py
```
[Manifeste de publication](MANIFEST_PUBLICATION.sha256) ; [audit de sélection](AUDIT_PUBLICATION.json) ; [inventaire des éléments S23](INVENTAIRE_HISTORIQUE_S23.json) ; [manifest original S37](MANIFEST_ARCHIVE_ORIGINALE_S37.sha256).

Ce dépôt public est une collection sélectionnée, distincte de la sauvegarde privée exhaustive du projet. L'archive cumulative originale S37 contient 7 636 entrées (7 635 empreintes + manifeste), 446 130 151 octets, SHA-256 `714e586d12eec70432f95ff6c25a7dede37fabcb71eb5ad5b0b3bbc365f67507`. Elle est conservée et reconstructible à l'octet par la chaîne de sauvegarde privée. Les données brutes tierces, les documents externes copiés et des résultats non audités pour redistribution ne sont pas inclus ici. Les programmes et protocoles sélectionnés peuvent donc demander de récupérer les sources originales chez leurs producteurs ou de reconstruire les entrées non publiées avant exécution. Le manifeste original est un inventaire, pas une affirmation que tous ses fichiers sont dans le dépôt. Les résultats ne sont pas modifiés pour transformer un échec en réussite.

Les droits de redistribution des sources et jeux de données restent ceux de leurs détenteurs. Aucune licence logicielle générale nouvelle n'est attribuée sans décision de l'auteur. Les références et conditions des producteurs de données sont à respecter.

## Maintenance
Après chaque campagne validée, actualiser le monolithe seulement si un changement est validé, ajouter les preuves et protocoles, conserver les versions précédentes, et vérifier les empreintes avant et après publication. Les projets de recherche distincts de FindPrint demeurent dans leurs propres dépôts.

## Actualisation S38 — Atlas des invariances

- [Rapport cumulatif S38](TLog_Recherche_Notes_Cumulatives_S38.md) : 313 références, 304 textes uniques.
- [Archive publique S38](Campagne_S38_atlas_public.zip) : 89 éléments, code, protocoles, données synthétiques et résultats sélectionnés. [Audit de sélection](AUDIT_PUBLICATION_S38.json).
- [Manifeste original S38](MANIFEST_ARCHIVE_ORIGINALE_S38.sha256) : 7 735 empreintes, archive privée exhaustive SHA-256 : 60af979b6a75a090167992d3a26dbf4884999299e8095a6d4725771155c8a19e.

480 batteries et 960 orientations référencées. La forte invariance à un gain uniforme ne protège pas contre un changement de calibration dans une fenêtre. Les contradictions ne prouvent pas la causalité, aucune classe ou règle nouvelle adoptée. Le monolithe V2.5.4 est inchangé.

## Actualisation S39 — Géométrie des contradictions autour des seuils

- [Rapport cumulatif public S39](TLog_Recherche_Notes_Cumulatives_S39_Public.md).
- [Archive publique S39](Campagne_S39_ruptures_public.zip) : 55 fichiers sélectionnés. [Audit](AUDIT_PUBLICATION_S39.json) et [manifeste de sélection](MANIFEST_SELECTION_S39.sha256).

504 batteries natives, contrôles de ruptures affines et signatures normalisées, aucun gain universel ni nouvelle règle adopté. Les mesures brutes et la normalisation segmentaire demeurent distinctes. Le dossier privé complet est conservé séparément. Monolithe V2.5.4 inchangé.


## Complément S39 — Blackbox (candidat Voie 3, publication autorisée)

- [Monolithe Blackbox original](Tlog_Blackbox_original.py), séparé du monolithe universel V2.5.4. SHA-256 : `3cca2d52173c244017ac0bb65870425620dcff3f282f838f641bd24d8e69ccb1`.
- [Audit indépendant intégral](AUDIT_VOIE3_FR.md) ; [scripts, résultats synthétiques et comparaison appariée](Campagne_S39_Voie3_audit.zip).
- Prototype non validé : 13 tests natifs sur 13 réussis, mais défaut de déballage du plongement univarié, fuite temporelle, alertes stationnaires, et limites des nuls et de la stabilité numérique. Aucun changement ni fusion dans V2.5.4.
- Les mentions historiques de conservation privée dans les pièces de preuve reflètent leur état lors de l'audit. Leur publication a ensuite été explicitement autorisée par l'auteur le 23 décembre 2026. L'original et les preuves sont conservés à l'octet.
- La publication n'est pas une approbation scientifique, ni une licence logicielle nouvelle. L'archive privée exhaustive et les données tierces hors périmètre restent distinctes.


## Actualisation S40 — Blackbox candidate Voie 3 corrigée

- [Blackbox R2, v3.1.1](Tlog_Blackbox_S40_R2.py), monolithe de recherche indépendant. SHA-256 `852b271394b57191249e70166bbdaed1e9ea328d55e16ab5b4d462a3bb6a9bb1`.
- [Rapport S40](README_S40.md), [rapport cumulatif public](TLog_Recherche_Notes_Cumulatives_S40_Public.md), [archive des preuves sélectionnées](Campagne_S40_Voie3_public.zip), [audit de sélection](AUDIT_PUBLICATION_S40.json).
- V2.5.4 et Blackbox original intacts. R1 défectueuse conservée dans les preuves, R2 corrigée et réévaluée sans ajustement de seuils. Causalité logicielle améliorée ; pas de validation opérationnelle ni de classe physique nouvelle. L’archive publique est une sélection contrôlée, distincte de l’archive privée exhaustive ; elle contient son propre manifeste. Les manifestes internes complets et données dérivées non redistribuées ne sont pas nécessairement inclus ; pour rejouer les résultats réels, récupérer le jeu de données d’origine selon le protocole.


## Actualisation S41 — Qualifier les contradictions

- [Rapport S41](README_S41.md), [rapport cumulatif public](TLog_Recherche_Notes_Cumulatives_S41_Public.md), [preuves atlas, causalité, Ising et réel](Campagne_S41_Contradictions_public.zip), [preuves calibration rétrospective](Campagne_S41_Calibration_public.zip), [audit de sélection](AUDIT_PUBLICATION_S41.json).
- Outil universel V2.5.4 et Blackbox original/R2 intacts. Les nouvelles calibrations restent expérimentales. Les données individuelles de la campagne réelle restent distinctes ; consulter le protocole pour récupération de la source.


## Actualisation S42 — Qualification de l’information contradictoire

- [Rapport S42](README_S42.md), [rapport cumulatif public](TLog_Recherche_Notes_Cumulatives_S42_Public.md), [audit de sélection](AUDIT_PUBLICATION_S42.json).
- [Campagne_S42_Calibration_public.zip](Campagne_S42_Calibration_public.zip), [Campagne_S42_Contradictions_public.zip](Campagne_S42_Contradictions_public.zip).
- Les trois outils restent gelés. Les recherches et les résultats négatifs sont séparés; les données individuelles du banc réel ne sont pas redistribuées.


## Actualisation S43 — Audit des 29 estimateurs, C4 et non-tautologie
- [Rapport S43](README_S43.md), [cumul public](TLog_Recherche_Notes_Cumulatives_S43_Public.md), [audit sélection](AUDIT_PUBLICATION_S43.json).
- [Campagne_S43_C4_public.zip](Campagne_S43_C4_public.zip), [Campagne_S43_Audits_public.zip](Campagne_S43_Audits_public.zip).
- [V2.5.5 candidate](TLog_V2_5_5_Candidate_Pipeline_Universel.py) : correctifs numériques ciblés; V2.5.4 demeure disponible. Le nouveau Blackbox original fourni reste séparé, non adopté. Les mesures individuelles ne sont pas redistribuées.


## Complément S43 — trois sources originales (publication explicitement autorisée le 24 décembre 2026)

- [Blackbox V6.0-calibrated-matrix](Tlog%20Blackbox%20%285%29.py) : `083d7e329cb5dac6f09e6be0151a9f608e7d814f2eb861023cf3522ff3ae9203`.
- [Blackbox V6.1-agnostic-pregate](Tlog%20Blackbox%20%286%29.py.txt) : `08a5b59b295fd615ec616beb605e19cd91681d045b0ae94fcdf71add86da3cb7`.
- [Universel V2.5.4 agnostique (07B modifiée)](Tlog%20V2%205%204%20Pipeline%20Universel.py.txt) : `faa7a0012c7c1accfbc22ada979888ac1f7d43a514abacc064c7a4a21cc46f52`.

Fichiers transmis par l’auteur et conservés à l’octet près, avec noms d’origine distincts (les fichiers .py.txt peuvent être enregistrés localement comme .py). L'audit S43 a été gelé avant cette autorisation ; ses mentions initiales de conservation privée décrivent le périmètre historique de la première publication et non le statut présent des trois sources. Leur présence ne constitue ni une adoption opérationnelle, ni une validation scientifique, ni une licence nouvelle. V2.5.4 de référence, V2.5.5 candidate et Blackbox R2 restent séparés. Les données individuelles et les autres sources tierces exclues restent privées.


## Actualisation S44 — Géométrie des réponses et consolidation
- [Rapport S44](README_S44.md), [cumul public](TLog_Recherche_Notes_Cumulatives_S44_Public.md), [audit sélection](AUDIT_PUBLICATION_S44.json).
- [Campagne_S44_Universel_public.zip](Campagne_S44_Universel_public.zip), [Campagne_S44_Blackbox_public.zip](Campagne_S44_Blackbox_public.zip), [Campagne_S44_Reponses_public.zip](Campagne_S44_Reponses_public.zip), [Campagne_S44_Ising_public.zip](Campagne_S44_Ising_public.zip), [Campagne_S44_Reel_public.zip](Campagne_S44_Reel_public.zip), [Campagne_S44_Audit_public.zip](Campagne_S44_Audit_public.zip), [Campagne_S44_Synthese_public.zip](Campagne_S44_Synthese_public.zip).
- [Universel V2.6 candidate](TLog_V2_6_Candidate_Pipeline_Universel.py) et [Blackbox V7 candidate](Tlog_Blackbox_V7_Candidate.py), séparés. Toutes les références originales restent accessibles. Les mesures individuelles ne sont pas redistribuées.


## Actualisation S45 — Information conditionnelle, relations et gardes numériques
- [Rapport S45](README_S45.md), [cumul public](TLog_Recherche_Notes_Cumulatives_S45_Public.md), [audit sélection](AUDIT_PUBLICATION_S45.json).
- [Campagne_S45_Universel_public.zip](Campagne_S45_Universel_public.zip), [Campagne_S45_Blackbox_public.zip](Campagne_S45_Blackbox_public.zip), [Campagne_S45_Conditionnel_public.zip](Campagne_S45_Conditionnel_public.zip), [Campagne_S45_Relations_public.zip](Campagne_S45_Relations_public.zip), [Campagne_S45_Reel_public.zip](Campagne_S45_Reel_public.zip), [Campagne_S45_Audit_public.zip](Campagne_S45_Audit_public.zip), [Campagne_S45_Synthese_public.zip](Campagne_S45_Synthese_public.zip).
- [Universel V2.6.1 candidate](TLog_V2_6_1_Candidate_Pipeline_Universel.py) et [Blackbox V7.1 candidate](Tlog_Blackbox_V7_1_Candidate.py), séparés. Toutes les références originales restent accessibles. Les mesures individuelles ne sont pas redistribuées.
