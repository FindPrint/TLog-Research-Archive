# V3.2.5 candidate — guide S68
Fichier autonome [V3.2.5](../../TLog_V3_2_5_Universel_Candidate.py), SHA-256 e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc. Python 3.10+, NumPy et SciPy. Les archives d'expériences ne sont pas des dépendances du programme.
Depuis le dossier du fichier :
```sh
python -m pip install numpy scipy
python TLog_V3_2_5_Universel_Candidate.py --verify
python TLog_V3_2_5_Universel_Candidate.py --selftest-unified
python TLog_V3_2_5_Universel_Candidate.py --selftest-all
python TLog_V3_2_5_Universel_Candidate.py --help-all
```
--verify contrôle théorie, registre, sections et sceau. Les autotests intégrés contrôlent les contrats logiciels, pas les résultats scientifiques. La qualification finale de ce candidat est décrite dans [rapport S68](../s68/README_S68_PATCH.md) et [contre-audit R3](../s68/REPORT_R3_FR.md). Parent [V3.2.4](../../archive/monoliths/TLog_V3_2_4_Universel_Candidate.py) et [ancien guide](../../archive/monoliths/guides/GUIDE_V3_2_4_FR.md) conservés à l'octet près pour le rejeu historique.
## Contrats corrigés
- Résolution insuffisante : refus explicite des primitives concernées; pas de valeur inventée.
- Axe avec seuil brut inadmissible : pas de seuil créé par interpolation/lissage; statut non estimable.
- Imports S8/S10/S11 : rangées entièrement vides préservées comme manquantes; DEV/HELD même fichier ou octets identiques refusés. Des fichiers différents ne prouvent pas leur indépendance.
- Exact4 : queues inclusives sélectionnées exactement; décision rationnelle exacte bornée (n≤4096, fibre≤512), sinon masse et décision en précision flottante étendue ou logarithme, qualifiées sans garantie infinie au bord d'alpha. Les indicateurs de sous-flux et de frontière numérique sont distincts de la signification mathématique d'une p-valeur. Voir rapport pour statuts.
## Limites
Toujours qualifier les supports physiques, la disponibilité, les hypothèses IID et les modèles nuls. C1–C4 sont les classes historiques de la théorie; aucune nouvelle classe, segmentation, causalité ou loi universelle validée par S68. Les politiques de support/nuls historiques restent des questions scientifiques distinctes. 

Guide complet utilisé dans le kit logiciel : [copie exacte](../s68/GUIDE_KIT_V3_2_5_FR.md).
