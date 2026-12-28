# Commencer avec TLog : un fichier, des analyses séparées

**Ne pas cloner le dépôt pour calculer.** La version active est `TLog_V3_2_5_Universel_Candidate.py` (autonome). V3.2.6 et V3.2.7 sont des candidates techniques archivées, non des moteurs concurrents actifs. Téléchargez la version exacte et son empreinte. La [release S81](https://github.com/FindPrint/TLog-Research-Archive/releases/tag/s81-conditional-contract-visual-human-audit) contient la V3.2.7 candidate seule (.py) pour un essai; les archives de campagne restent extérieures.

### 1. Vérifier son outil

Dans un dossier de travail contenant le fichier choisi :

```sh
python -m pip install numpy scipy
python TLog_V3_2_5_Universel_Candidate.py --verify
python TLog_V3_2_5_Universel_Candidate.py --help-all
python TLog_V3_2_5_Universel_Candidate.py --capabilities
python TLog_V3_2_5_Universel_Candidate.py --selftest-unified
```

Le test complet `--selftest-all` est plus long. Pour essayer la candidate V3.2.7, substituez son nom de fichier aux commandes, sans écraser l'ancienne. Vérifiez la version et les sceaux. Les tests logiciels ne valident pas une loi physique.

### 2. Commencer par déclarer ce que vous mesurez

| Besoin | Route ou documentation |
|---|---|
| Série temporelle, unité et cadence réellement connues | Qualification native `--qualify`, puis `--qualified-battery` ou F1/F2 |
| Prévision uniquement à partir d'un préfixe disponible | `--prospective` et cutoff exclusif déclaré |
| Nuage sans ordre temporel | `--s80-f3-cloud` dans V3.2.6/3.2.7 candidates, Theiler=0; pas un estimateur universel de phase |
| Axe de contrôle externe, plusieurs flux | `--mode axe`, `--multiaxis`, documenter contrôle, cible et nul |
| Fenêtres avant/après seuil, multi-échelles | `--loupe`, préciser support; rapport complet peut être volumineux |
| F3 exploratoire | `--f3`, précisez colonnes et type d'observation, sortie descriptive |

L'[audit et guide détaillé en français (V3.2.6)](../../research/S81/E_human/GUIDE_FR.md) donne les exemples synthétiques, le tableau des commandes, les limites et les clés à lire. Le [guide anglais](../../research/S81/E_human/GUIDE_EN.md) est plus court. Adapter seulement le nom de fichier pour la candidate V3.2.7 lorsque la commande est supportée; voir [révision et tests S81-D](../../research/S81/D_software/README_S81_D.md). Les commandes qui n'existent pas dans V3.2.5 sont signalées, pas silencieusement substituées.

### 3. Lire les sorties sans inventer une étiquette

Observer d'abord qualification, unités, support nominal et retenu, statut et raison de refus, nuls déclarés, puis les valeurs individuelles. Les ancres de types différents ne sont pas additionnées en une dimension. Séparer dimension spatiale, estimateur géométrique ou rugosité, et dimension du plongement.

Le [schéma de contrat documentaire S81-A](../../research/S81/A_contract/contract_schema.json) est un exemple expérimental configurable, non un nouveau verdict universel. Le [prototype de figures S80-F](../../research/S80/F_visual/README_S80_F.md) est séparé du moteur et n'ajoute pas de dépendance de traçage obligatoire. Le rapport HTML F3 est un export opt-in; une image dérivée n'ajoute pas une nouvelle mesure. Les nouveaux prototypes n'utilisent pas les données futures dans une décision.

### 4. Auditer, refaire, publier

- [Rapport S81](../../research/S81/README_S81.md) : décisions, comparateurs et limites.
- [Index des fonctions](../../research/S81/E_human/functions.csv) : navigation dans les 21 sections V3.2.6.
- [Graphe statique d'appels](../../research/S81/E_human/dependency_edges.csv) : relations directes, pas tous les appels dynamiques.
- [Preuves et empreintes S81](../../research/S81/ASSETS.md) : ZIP séparés; pour les analyses de recherche, extraire l'archive et suivre son protocole.

Conserver l'empreinte du fichier et les résultats; ne pas écraser un original. Un refus fait partie du résultat. Les regroupements H8 sont des axes de recherche, non des régimes physiques certifiés.
