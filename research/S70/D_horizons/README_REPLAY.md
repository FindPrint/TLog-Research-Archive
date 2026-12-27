# S70-D — reproduction
Le code de la campagne est séparé de l'instrument. Décompresser dans `s70/D_horizons/`; placer V3.2.5 R3 exact dans `s68/root/kit/TLog_V3_2_5_Universel_Candidate.py` depuis la même racine. SHA attendu `e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc`. Installer NumPy, SciPy, scikit-learn et joblib; version observée dans ENVIRONMENT.json. Le script impose BLAS1 et ExtraTrees single worker.

```
python s70/D_horizons/run.py REPLAY --out s70/D_horizons/replay_fresh
```
Comparer les SHA avec REPLAY.json. Le mode REPLAY reconstruit les modèles en mémoire sur les graines DEV avant HELD, aucun pickle nécessaire. Les modes DEV puis HELD constituent le déroulé principal; les modèles joblib sont dans le checkpoint de DEV non publié, et leurs SHA sont dans DEV_SEAL.json. `describe.py` calcule les tableaux des résultats déjà enregistrés et contrôle le support/les cibles; ne réentraîne aucun modèle. Le matériel est synthétique (aucune donnée humaine). Un écart numérique sur une nouvelle plateforme est à signaler et non à masquer. Ce rejeu est un contrôle de reproductibilité, non une réplication indépendante.
