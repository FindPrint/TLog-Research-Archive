# V3.2.2 — Un outil actif, archive historique indépendante

TLog_V3_2_2_Universel_Candidate.py : une seule source autonome, dépendances de calcul NumPy/SciPy. Aucun chargement de l'archive historique, aucune installation ou exécution dynamique. Black 25.1.0 est un outil de développement seulement. Les deux textes théoriques et registre 29 restent intacts. Les voies natives F1/F2 et F3 partagent le registre et la théorie mais conservent leurs méthodes et supports différents; on ne force pas leur convergence.

| Ancien usage | Migration |
|---|---|
| --pipeline (moteur v6.2, closure 322 cellules) | Retiré (code2 et message stderr). Pour reproduire un ancien résultat, exécuter l'original V3.2.1 dans TLog_V3_2_1_Historical_Archive.zip, avec les anciennes options. Le nouveau fichier ne lit jamais cette archive. |
| --input-policy legacy | Retiré. Utiliser --input-policy strict (défaut), --csv-header no si CSV sans en-tête; déclarer axe, colonne, cadence, résolution. Reproduction du parseur historique: V3.2.1. |
| API v25_pipeline_module, _legacy_worker*, _LegacyNamespace | Absentes; utiliser l'archive. Les bases numériques natives privées _v25_legacy_* restent comme auparavant, elles ne sont pas le moteur v6.2. |
| --selftest, --selftest-fast, --selftest-unified, --selftest-all, --f3 --selftest | stdout un JSON strict, stderr traces; --output écrit un JSON sans autre document stdout, quand supporté. --help, --version, --theory/original restent textuels. --f3 --version indique la version de son backend historique, distincte de la distribution. |
| --verify champs legacy_static_* | Remplacés par archived_legacy.absent_verified et empreintes provenance; vérifie absence du moteur, pas un fichier externe absent. |
| 3 tests pipeline rapides historiques | Déclarés non exécutés dans le candidat actif. Pas de faux résultat vert. 23 autres tests rapides actifs + garde absence moteur. |

Toutes routes modernes F1/F2, axes/nuages, F3/blackbox, loupe, multi-axes, qualifications, ablations et extensions S55/S57 sont conservées. Le scan natif harmonique explicite, déjà optionnel, n'est pas réécrit; le Monte-Carlo propre à l'ancien moteur v6.2 est archivé. Aucun changement des estimateurs/statistiques et aucune adoption physique.

Original exact SHA db90cdfc0da8e4d132cb40b00271ddf22e85cd9f530232c7c840bae57f7355f3. Candidate exacte SHA 0f1f7248aca79b75fc073f31088e861f8ae20a8568a38c63a0ac3a16d40abb50. L'archive historique n'est pas une dépendance de l'outil moderne.

## Utilisation moderne
```sh
python -m pip install numpy scipy
python TLog_V3_2_2_Universel_Candidate.py --verify
python TLog_V3_2_2_Universel_Candidate.py --doctor
python TLog_V3_2_2_Universel_Candidate.py --selftest-unified
python TLog_V3_2_2_Universel_Candidate.py --selftest-all > tests.json
```
Les dépendances ne sont pas intégrées au code .py ; NumPy/SciPy sont nécessaires. Black est uniquement utilisé pour construire et formater, jamais requis à l'exécution. L'empreinte brute du .py doit être comparée à celle ci-dessus ; les autotests ne prouvent aucune loi physique.

## Limites numériques explicitement conservées
V3.2.2 est une refonte d'architecture et d'interface et non une correction des estimateurs. Les résultats S60-M/N montrent que la dépendance au suffixe est réelle pour le calcul de croissance dans un contexte prospectif, que la fenêtre de Theiler doit être déclarée selon le support, et que les anciennes formules de variance cumulative pour Cohen-d peuvent être instables à grand décalage. La robustesse des nuls ne suit pas automatiquement du centrage ou de Theiler. Pour une analyse causale de disponibilité, sélectionner explicitement les données d'entrée avant prétraitement, sans fournir de suffixe indisponible. Ne pas employer un score de rupture à vocation critique sans qualification numérique et comparateur. Les candidats correctifs restent en recherche séparée tant que leur intégration n'est pas qualifiée. Voir le [rapport S60](README_S60.md).
