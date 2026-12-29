# Rejeu — S92-E

Aucune installation supplémentaire, aucune connexion et aucune donnée
externe. Déposer le monolithe V3.4.0 R2 exact dans le répertoire de
rejeu. SHA-256 attendu :
`e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e`.

```sh
sha256sum -c MANIFEST.sha256
sha256sum -c FROZEN.sha256
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python test_s92_e.py TLog_V3_4_0_Universel_Candidate.py replay.json
cmp result.json replay.json
# Audit d'un seul témoin synthétique :
python joint_h8_audit.py --monolith TLog_V3_4_0_Universel_Candidate.py --fixture three_mixed_mask --output three.json
# Diagnostic du seul support, sans batterie :
python joint_h8_audit.py --monolith TLog_V3_4_0_Universel_Candidate.py --fixture four_roles_affine --support-only
```

Le prototype accepte aussi `--input votre_contrat.json` avec le schéma
`s92-e-joint-h8-feasibility-v1` (voir `make_fixtures()` dans le source).
Les fenêtres et tous les rôles sont explicitement déclarés. L'exemple
est artificiel et ne valide aucune physique. Les rapports sont
déterministes dans l'environnement testé, pas une garantie de bit-à-bit
sur des plateformes numériques différentes. L'outil ne remplace pas
V3.4.0 ; il orchestre deux de ses commandes existantes.

Les coordonnées de grille/timestamps consommés doivent être fournies
sous forme d'entiers exacts ou chaînes décimales, et tout flux doit
porter un groupe explicite non vide. R2 refuse les ambiguïtés qui
pourraient sinon hériter d'un groupe par défaut ou d'un arrondi
flottant. Rejouer en plus `test_strict_declarations.py` :
```sh
python test_strict_declarations.py TLog_V3_4_0_Universel_Candidate.py
python test_caveats.py TLog_V3_4_0_Universel_Candidate.py
sha256sum -c PRE_DECLARATIONS.sha256
```
`result_R1.json` conserve la sortie valide antérieure à la garde.
Les versions R0 et R1 du prototype, non du monolithe, sont conservées
pour permettre la reproduction des errata. La version finale est
`joint_h8_audit.py`.
