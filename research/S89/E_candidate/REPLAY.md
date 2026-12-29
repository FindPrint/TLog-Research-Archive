# Reproduction S89-E

L'outil et les preuves restent séparés. Le ZIP d'audit ne contient pas de données personnelles ni de campagne réelle. Les exemples sont des témoins logiciels artificiels. Le fichier Python candidat se remet séparément ; le build source-only permet de le reconstruire exactement à partir du parent.

## Préparer

```sh
curl --fail --location 'https://github.com/FindPrint/TLog-Research-Archive/releases/download/s83-controlled-detrending-v33-evidence/TLog_V3_3_0_Universel_Candidate.py' -o parent.py
sha256sum parent.py
# 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3
python -m pip install numpy==2.3.5 scipy==1.17.0
sha256sum -c MANIFEST.sha256
python build_candidate.py --parent parent.py --out TLog_V3_3_1_Universel_Candidate.py --audit build-replay.json
sha256sum TLog_V3_3_1_Universel_Candidate.py
# d95968f81a00e131637c7fe67a3114dbab33e7675578b62410f9eb4218ccb95c
cmp build_audit.json build-replay.json
```

N'écrasez pas les fichiers originaux de preuve. Pour vérifier les mêmes commandes, définir OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1 et MKL_NUM_THREADS=1 ; utiliser Python 3.12.16 en Linux x86-64 pour le rejeu identique observé.

```sh
python TLog_V3_3_1_Universel_Candidate.py --verify
python TLog_V3_3_1_Universel_Candidate.py --selftest-all > selftest-replay.json
python historical_cli_probe.py TLog_V3_3_1_Universel_Candidate.py > historical-replay.json
python audit_v331.py --parent parent.py --candidate TLog_V3_3_1_Universel_Candidate.py --out audit-replay.json
cmp audit_v331.json audit-replay.json
python TLog_V3_3_1_Universel_Candidate.py --s57-multiflux --input before_fixture.json > legacy-replay.json
cmp before_output.json legacy-replay.json
python TLog_V3_3_1_Universel_Candidate.py --s57-multiflux --input example_joint.json
python TLog_V3_3_1_Universel_Candidate.py --s57-multiflux --input example_joint_counts.json
```

Le script `historical_cli_probe.py` est le probe historique `probe_S81_unchanged.py` conservé sans modification depuis le ZIP technique S83. Les preuves de réussite et les métadonnées de la candidate doivent être comparées, non les durées de calcul ou les chemins temporaires des logs. L'audit utilise également une vérification arithmétique indépendante par ensembles, sans revendiquer une qualification physique. Sur d'autres architectures, déclarer toute divergence plutôt que masquer les différences.
