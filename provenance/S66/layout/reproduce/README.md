# Reproduire S45 / Reproducing S45

Le dépôt public contient des preuves et sources sélectionnées, **pas** les données individuelles sous droits de tiers ni l'archive privée complète. Les monolithes fournis à la racine restent autonomes et inchangés. Les campagnes se rejouent dans un dossier distinct.

## 1. Vérification et préparation hors dépôt

Depuis la racine du dépôt, avec Python ≥ 3.11 (aucune dépendance tierce pour ces deux commandes) :

```sh
python reproduce/reproduce.py verify
python reproduce/reproduce.py prepare --work-dir /tmp/tlog-s45-prepare
# Facultatif : six ZIP supplémentaires de preuves synthétiques auditées
python reproduce/reproduce.py prepare --with-supplementary --work-dir /tmp/tlog-evidence-prepare
```

Le dossier de travail doit être neuf et extérieur au dépôt. Adapter les chemins à votre OS. Le vérificateur refuse les chemins absolus, traversées, doublons, collisions de casse/Unicode, fichiers non réguliers, empreintes invalides, archives dont le manifeste ne couvre pas tous les fichiers, et toute divergence de l'inventaire. SHA-256 et CRC contrôlés en flux. Les manifestes internes restent disponibles sous `archive_manifests/<nom-du-zip>/MANIFEST_PUBLIC.sha256` après préparation. Les sept archives de S45 et les quatre sources monolithiques sont reconstruites au bon emplacement (`S44_recovered/`, `S45/universal/`, `S45/blackbox/`) sans écraser le dépôt. Avec `--with-supplementary`, les six ZIP de preuve synthétique du dossier `evidence/` sont également extraits après contrôle global des collisions (leurs manifestes restent séparés). Les gels historiques potentiellement redondants et les résultats archivés sont conservés. Le contrôle n'est pas une preuve de justesse scientifique ni de signature d'auteur.

## 2. Environnement puis contrôle rapide

Python 3.12 est nécessaire pour viser les conditions initiales (exécution documentée : Linux x86_64, CPython 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0, pandas 2.2.3, joblib 1.5.3, matplotlib 3.10.8, seaborn 0.13.2). L'environnement historique de chaque volet figure aussi dans son `environment.json` public.

```sh
python3.12 -m venv /tmp/tlog-s45-venv
. /tmp/tlog-s45-venv/bin/activate
python -m pip install -r reproduce/requirements.txt
python -m pip check
python reproduce/reproduce.py smoke --work-dir /tmp/tlog-s45-smoke
# Option pour y ajouter le test natif complet (plus long) :
python reproduce/reproduce.py smoke --work-dir /tmp/tlog-s45-full-smoke --native-full
```

Les versions directes sont épinglées, et les versions transitives observées pendant le rejeu sont dans `requirements-observed.txt`. Pour Linux x86_64, CPython 3.12, glibc ≥ 2.28, utiliser de préférence :

```sh
python -m pip install --require-hashes -r reproduce/requirements-linux-x86_64-cp312.sha256.txt
```

Les 18 roues de cette configuration ont été téléchargées depuis PyPI, contrôlées par CRC, puis leurs SHA-256 calculés localement. Ce verrou est limité à ces roues; ni le système d'exploitation, ni le compilateur, ni l'implémentation BLAS ne sont verrouillés. Pour d'autres plateformes, `requirements.txt` épingle les dépendances directes, avec les contraintes transitives facultatives `-c reproduce/requirements-observed.txt`. Les comparaisons octet pour octet sont intentionnellement strictes; une autre plateforme peut produire des différences d'arrondi et un échec honnête. Ne pas s'en servir pour modifier les seuils scientifiques après coup.

Le smoke test crée un espace nouveau, rejoue C4 exact, le contrat analytique relationnel et les 192 panneaux Blackbox conservés, vérifie le monolithe universel, lance les selftests rapides et régénère la banque synthétique rapide (`ranks.json`, `helpers.json`) puis un groupe temporel figé (bruit blanc, n=128, trois familles nulles × 20 substituts). Ce dernier contrôle réalise vraiment les calculs des estimateurs et nuls; c'est un rejeu limité, non une nouvelle validation de puissance. Chaque sortie scientifique rejouée doit correspondre à son empreinte archivée.

CI : `../.github/workflows/reproduce.yml` utilise cette commande rapide; aucune acquisition de données participantes ou exécution de longues campagnes. La CI proposée n'a pas encore été observée sur GitHub. Les dépendances pip et actions de CI nécessitent leur réseau habituel.

## 3. Campagnes longues synthétiques (facultatives, non réalisées intégralement dans ce nouvel audit)

Préparer une **nouvelle** copie pour chaque volet, garder celle d'origine en lecture seule et définir `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONHASHSEED=0` avant les calculs. Ne jamais activer Python `-O` pour les scripts historiques : leurs contrats internes utilisent encore `assert`. Le nouveau vérificateur n'en dépend pas.

- **Blackbox** : dans `S45/blackbox`, lire `README.md`, puis `bash reproduce.sh` (Linux, reconstruit la candidate, réexécute les 64 traces et l'intégration CLI, puis les rejeux). Lancer uniquement dans la copie de travail; les résultats seront écrasés. Les graines sont codées dans `bench_s45.py`.
- **Conditionnel** : lire `S45/conditional/README_REPRODUCTION.md` et ses amendements. Dans une copie neuve, déplacer les dossiers `groups/`, les sorties de modèles et les résultats archivés dans un dossier de référence hors de ce volet (ne pas charger de pickle d'origine externe). Vérifier d'abord les gels sources, puis `python collect.py FIT --workers 2`, `python collect.py CAL --workers 2`, `python analyze.py freeze`, `sha256sum -c FREEZE_MODELES.sha256`, `python collect.py HELD --workers 2`, `python analyze.py held`, `python anchor_atlas.py`, `python collect.py replay`, `python replay_outputs.py`. Les gels historiques doivent être interprétés avec les copies des amendements listées par les auteurs.
- **Relations** : lire `S45/relations/README_REPRODUCTION.md`. Dans une copie neuve conserver les sources/gels protocole et analyse, déplacer les résultats générés, `shards/`, `GEL_CALIBRATION.sha256`, `calibration.json`, `donors.json`, `cal_results.json`, `held_results.json` vers une référence distincte si présents. `sha256sum -c GEL_PROTOCOLE.sha256` et `sha256sum -c GEL_ANALYSE.sha256`, puis `python run_relations.py cal --workers 2`, `python run_relations.py freeze`, `python run_relations.py held --workers 2`, `python run_relations.py replay`, `python analyse.py`, `python native_support.py`.
- **Loupe et audits numériques** : les scripts et protocoles restent sous `S45/root`, `S45/review` et `S45/universal`. Pour les commandes d'audit, voir `S45/review/README_REPRODUCTION.md` et le rapport universel.
- **Données expérimentales** : voir `../DATA_AVAILABILITY.md` et `S45/real/PUBLIC_RECONSTITUTION_FR.md`. L'acquisition reste séparée, explicite et conditionnée par les sources/licences; aucune donnée de participant n'est téléchargée par `prepare` ou `smoke`. Ne pas lancer les anciens scripts avant d'avoir lu leurs chemins et contrôlé leurs gels.

Aucun des résultats négatifs ne doit être omis et aucun des nouveaux résultats ne doit être interprété comme découverte physique indépendante sans protocole dédié.

## English summary

Run `python reproduce/reproduce.py verify` (Python 3.11+, standard library), then use Python 3.12 with pinned direct dependencies and run `python reproduce/reproduce.py smoke --work-dir /tmp/tlog-s45-smoke` in a fresh external directory. The smoke test verifies integrity and performs actual deterministic analytical and synthetic replays. Exact output hashes are deliberately required. An 18-wheel SHA-256 lock is supplied specifically for CPython 3.12 Linux x86_64, not a universal operating system/BLAS lock; historical complete scientific banks and real-data acquisition are out of scope of the fast CI. For full reproducibility use the historical per-campaign protocols referenced above. See the data availability statement for restrictions and source acquisition.

S47 : `reproduce.py verify` vérifie l'ensemble des fichiers publics, tandis que `prepare` et `smoke` sont volontairement limités au banc historique S45 documenté. Les bancs S47 sont dans les archives `Campagne_S47_*` et possèdent leurs propres protocoles/scripts. Ne pas assimiler le rejeu du smoke aux tests de toutes les campagnes. Voir README_S47.md.

S48 : [rapport](../README_S48.md), protocoles dans les archives S48. Audit d’un écart strict du runner GitHub sous dispatch Haswell ; comparateur complémentaire diagnostique uniquement, aucun changement du smoke historique.

S49 : rapports et protocoles séparés dans les archives S49, résultats négatifs et preuves de transport. Pas de nouvelle version ni modification du rejeu historique strict.

S50 : les archives S50 contiennent scripts, protocoles, manifestes, et limitations détaillées. Aucune modification du rejeu strict historique.

## S52 — lots scellés et manifestes de preuve

Les ZIP de sauvegarde ont été figés et relus avant ouverture des réserves correspondantes. On ne les réécrit pas pour imposer le format des anciens ZIP. `AUDIT_PUBLICATION_S52.json` contient une entrée explicite pour chacun des lots S52, sa taille, son SHA-256 et chaque membre (y compris le manifeste original). Ce fichier est lui-même couvert par le manifeste principal. Le vérificateur teste couverture exacte, sûreté des noms, absence de liens, SHA et CRC pour ces ZIP, et conserve les règles strictes des archives historiques. `python -O tests/test_reproduce.py` contrôle également les cas détachés malformés.

Les bancs utilisent le moteur V3.1.0 inchangé et leurs propres protocoles, versions de paquets et commandes de rejeu dans les ZIP. Le pipeline S45 strict n'est pas modifié. Les preuves humaines dérivées privées ne sont pas requises pour contrôler les archives publiques, et ne doivent pas être republiées. S52-F documente l'ordre de somme et `PYTHONHASHSEED=0` pour les nouveaux agrégats reproductibles, en conservant l'échec initial.

## S53
L’inventaire détaché AUDIT_PUBLICATION_S53.json est requis pour chaque ZIP S53 et inclut tous les membres originaux. Les anciens tests restent stricts. S53-F documente la cause numérique du rejeu S45 et des profils proposés séparés; aucun changement du workflow historique.
