# S16 transport de la carte S15
Tous les paramètres directionnels et scalers utilisés ici proviennent de `resultat_s15_cartographie_resultats_models.json` dans le parent S15. SHA attendu d3b196a831ec997db35cf41e5cec4ded0f596fa0acf79bfe77fe1157a3f90e1c. Aucun réapprentissage S16. Le code historique de calcul des ancres et du résidu est extrait intégralement depuis le parent, et les fonctions natives sont inchangées. Traces distinctes par SHA, avec correspondance complète des observations. Les 8 blocs de graines sont les unités appariées, non les 80 enregistrements ni les fenêtres.

La référence stable AR est comparée aux modifications temporaires/durables du coefficient, du gain et du bruit. Les contrôles instables inchangés ne sont pas des transitions. Les variantes d'amplitude physique et gain instrumental ont exactement les mêmes mesures par construction et des latentes différentes. Ces paires ne sont pas des répétitions indépendantes. Les modifications de coefficient AR1 et AR2 générées sont toutes deux des changements de dynamique sans franchissement nécessaire du seuil de stabilité; voir correction algébrique séparée. Deux tailles, n64 et n128, pas64, disponibilité réelle au dernier échantillon. Les fenêtres n128 chevauchent.

La phase pre/dur/post est connue à l'évaluation. Les scores ne prétendent pas découvrir le seuil en temps réel. Fraction de résidus signés au-delà de 3, temps de retour sous ce seuil, persistance de même signe, direction classe-source versus cible sont des descriptions conditionnelles. Pas de causalité, pas de probabilité statistique, pas de seuil réajusté. Les 15 sous-ensembles comptent les relations disponibles dans les classes sélectionnées, ce n'est pas une ablation prédictive. Voir branche fiabilité pour ablations prédictives.

## Rejeu
Dans le dossier extrait, avec `../frozen.py` présent:
```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python transport.py --output nouveau --workers 2
python propagation.py --results nouveau
python transport.py --output nouveau --workers 1 --mode f2
python audit.py --results nouveau --output nouveau/audit.json --native
```
Pas de modification d'un fichier de preuve original. `tail_replay.py` et `merge.py` matérialisent la partition de calcul (indices 360–527 de l'ordre des clés) qui préserve toutes les valeurs. Le résultat final `final_resultats/` est trié par clé. Les exécutés partiels redondants et logs d'exécution sont indiqués dans l'audit de partition; les bruts et profils distincts sont présents une seule fois. Le test des 24 profils maximum de l'audit native rerun vérifie les champs enregistrés et le résultat F1 direct; la vérification exhaustive des résidus est un rejeu à partir des batteries préservées.
