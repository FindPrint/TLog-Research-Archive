# TLog / UNIVERSAL_LOG — laboratoire de recherche
**Outil actif unique : V3.2.5 candidate logicielle (S68, correctif technique R3). Dernière campagne scientifique : S66. [Consolidation documentaire : S67](docs/s67/README.md).**

[English](README.en.md) · [Versions et lignées](docs/MONOLITHES.md) · [Index scientifique](experiments/README.md) · [Releases](https://github.com/FindPrint/TLog-Research-Archive/releases) · [Citation](CITATION.cff)

## Télécharger selon votre besoin

| Besoin | Accès direct |
|---|---|
| Monolithe autonome .py (~780 ko) | [V3.2.5 .py](TLog_V3_2_5_Universel_Candidate.py) |
| Kit léger facultatif (247 ko) | [ZIP prévu après validation](https://github.com/FindPrint/TLog-Research-Archive/releases/download/v3.2.5-candidate/TLog_V3_2_5_Candidate_Standalone.zip) · [SHA-256](docs/s68/ASSETS_S68.sha256) |
| Guide du monolithe | [GUIDE V3.2.5](docs/current/GUIDE_V3_2_5_FR.md) |
| Théorie originale | [Texte original](theory/TLog_Theorie_Originale.txt) · [V2.4](theory/TLog_Theorie_V24.txt) |
| Archive historique complète S66 | [Release S66](https://github.com/FindPrint/TLog-Research-Archive/releases/tag/archive-s66-2026-12-27) · [ZIP épinglé](https://codeload.github.com/FindPrint/TLog-Research-Archive/zip/efae97b02e8db79891c33d49a8e00188cff0c6e1) |
| Résultats et limites | [Rapport S66](research/S66/README_S66.md) · [Synthèse S01–S66](docs/s67/SYNTHESIS_S01_S66_FR.md) |
| Rejouer une campagne | [Registre](experiments/INDEX.csv) · [Procédure](docs/REPRODUCTION.md) · [Données et accès](DATA_AVAILABILITY.md) |

Ne pas cloner toute l'archive pour utiliser l'outil. Le fichier .py est exécutable seul avec Python 3.10+, NumPy et SciPy installés. Le kit ZIP n'est ni une dépendance du monolithe ni un autre moteur. Les anciens codes sont des références historiques.

```sh
python -m pip install numpy scipy
python TLog_V3_2_5_Universel_Candidate.py --verify
python TLog_V3_2_5_Universel_Candidate.py --selftest-unified
python TLog_V3_2_5_Universel_Candidate.py --help-all
```

SHA-256 du monolithe : `e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc`. Les deux textes théoriques et la formule historique restent intacts.


**S68 : correctif logiciel, pas une nouvelle campagne scientifique.** Résolution non qualifiée refusée, aucune frontière admissible inventée sur un support brut insuffisant, contrôle des lignes CSV manquantes et de DEV/HELD identique, décision Exact4 rationnelle exacte dans une enveloppe budgétaire et qualification explicite de l’approximation/sous-flux au-delà. [Rapport technique](docs/s68/README.md) · [Contre-audit indépendant R3](docs/s68/REPORT_R3_FR.md). La [V3.2.4 historique](archive/monoliths/TLog_V3_2_4_Universel_Candidate.py) reste intacte; sa [release originale](https://github.com/FindPrint/TLog-Research-Archive/releases/tag/v3.2.4-candidate) demeure disponible.

## Ce qui est établi, ce qui ne l'est pas

Le projet de TagPrint / FindPrint étudie `T_log(n,d)=(d−4)ln(n)`, la non-convergence des estimations, la qualification des observations et les quatre classes historiques saturation, criticité, divergence et nul. Les 29 champs ne mesurent pas tous la même grandeur; leurs contradictions ne sont pas automatiquement une nouvelle information. À d fixé, n>1 ne change pas le signe de T_log. À n fixé, le score est une transformation de d.

Les tests logiciels, les preuves analytiques conditionnelles et les gains locaux sont séparés de la validation empirique. Le seuil universel 4, un nouveau régime physique, la causalité et la supériorité générale de TLog ne sont pas démontrés. S66 a retrouvé une précision géométrique locale de TwoNN, mais aucune méthode ne qualifie suffisamment la bande centrale autour de 4; le banc dynamique C n'a validé aucune de ses 139 portes. La moyenne temporelle et l'acquisition complémentaire ont des effets propres, dépendant du support et de la cible, distincts d'une fusion arbitraire des ancres.

**S67 n'est pas une nouvelle expérience confirmatoire.** [Synthèse scientifique](docs/s67/SYNTHESIS_S01_S66_FR.md) · [Protocole proposé, non exécuté](docs/s67/PROTOCOL_DECISIVE_FR.md) · [Cartographie des dépôts](docs/s67/REPOSITORY_MAP_FR.md).

## Provenance et accès
Cette archive publique est **partiellement rejouable**. Certaines sources historiques ne sont pas entièrement disponibles, certaines données individuelles ne peuvent pas être redistribuées, et un rejeu qualifié n'est pas une réplication indépendante. Les résultats négatifs, échecs et limites sont conservés. S66 a été reconstituée après un incident cloud, avec qualification des empreintes, et non présentée comme conservation intacte de tous les originaux. 
[Manifestes](MANIFEST_PUBLICATION.sha256) · [Attributions](ATTRIBUTIONS.md) · [Historique](CHANGELOG.md) · [Instantané historique de la documentation S66](https://github.com/FindPrint/TLog-Research-Archive/blob/efae97b02e8db79891c33d49a8e00188cff0c6e1/README.md).

Recherche exploratoire, non évaluée par les pairs; aucune utilisation diagnostique, thérapeutique ou de décision à haut risque n'est validée.

**Disposition S67 :** un outil actif, sources historiques séparées, 215 ZIP de recherche accessibles au commit épinglé, aucune republication individuelle. [Catalogue des preuves](research/INDEX.md) · [Implémentation et limites](docs/s67/MIGRATION_IMPLEMENTATION_FR.md).
