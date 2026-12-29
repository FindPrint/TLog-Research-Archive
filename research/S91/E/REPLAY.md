# Rejeu technique H8

Le fichier autonome source est fourni séparément. Le parent V3.3.2
doit avoir SHA-256 ccda07cbc78637621b950ec934563ef2325b8850c7bf436bfdd15c3888ace225.
La régression historique S89 requiert V3.3.0
(84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3).
Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, Linux x86-64 sont
l'environnement d'essai déclaré. Toutes les entrées sont des fixtures
logicielles synthétiques, aucune réserve scientifique, aucun fichier humain.
Les durées et certains détails environnementaux peuvent varier.

```sh
sha256sum -c MANIFEST.sha256
sha256sum -c PRE_BUILD.sha256
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python build_candidate.py --parent TLog_V3_3_2_Universel_Candidate.py --out TLog_V3_4_0_Universel_Candidate.py --audit build_replayed.json
cmp build_audit_r2.json build_replayed.json
python TLog_V3_4_0_Universel_Candidate.py --verify
python test_h8.py --parent TLog_V3_3_2_Universel_Candidate.py --candidate TLog_V3_4_0_Universel_Candidate.py --out test_h8_replayed.json
python test_external_reference.py TLog_V3_4_0_Universel_Candidate.py
python historical_cli_probe.py TLog_V3_4_0_Universel_Candidate.py > historical_replayed.json
python audit_v331.py --parent TLog_V3_3_0_Universel_Candidate.py --candidate TLog_V3_4_0_Universel_Candidate.py --out old_regression_replayed.json
python TLog_V3_4_0_Universel_Candidate.py --selftest-all
```

Le script externe a 10 assertions composées; le compteur 12 inscrit
dans sa sortie gelée n'est pas un nombre de tests indépendants.
Le manifeste PRE_EXTERNAL concerne aussi les deux témoins de la
construction intermédiaire, conservés dans le dossier privé (non
dupliqués ici). Vérifier le hash du script public par rapport à la
première ligne du manifeste ; les sources intermédiaires ne sont pas
des livrables.

Les tests ne certifient pas la validité théorique ni une performance
hors échantillon. Les nuls sont des références conditionnelles.

### Révisions R1/R2

La section finale fournie dans `h8_core.pyfrag` reconstruit R2 (hash
e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e).
Comparer `build_audit_r2.json`, pas le manifeste de l'intermédiaire R0.
Les fichiers `H8_PRE_SUPPORT_DETAIL.pyfrag` et `H8_R1.pyfrag` permettent
de reconstruire les versions R0 et R1 en substituant temporairement
le fragment dans une **copie séparée** du dossier de build, jamais dans
l'exécutable historique. Les manifestes PRE_SUPPORT_DETAIL et
PRE_NULL_MASK préfixent les témoins et les sources correspondantes.
Rejouer :
```sh
python test_internal_support.py TLog_V3_4_0_Universel_Candidate.py
python test_null_finite_mask.py TLog_V3_4_0_Universel_Candidate.py
```
Le témoin de masque doit échouer sur R1, et réussir sur R2. Le fichier
`null_mask_before.json` conserve le résultat R1 avant l'échec attendu.
L'audit indépendant R0/R1 est conservé séparément.
