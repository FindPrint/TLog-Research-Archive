# S29 — vérification indépendante du socle logiciel V2.5.4

L'outil universel demeure le **même fichier**, sans modification de théorie, de formule, de seuil, de méthode, de registre des 29 champs ou d'interface. Cette vérification est un dossier de recherche séparé. Aucun second monolithe n'est inclus dans S29.

## Références gelées

- V2.5.4 : SHA-256 631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67.
- ZIP cumulatif S28 : SHA-256 8c87ebdcca2a60dd51d797006d87456357f6f0ae4f40d9a310a7b672b2a1f978.
- L'archive a été parcourue en flux : 1 561 fichiers uniques, CRC de chacun contrôlé par lecture complète ; aucun chemin absolu ou traversée de répertoire. 1 560/1 560 entrées du manifeste cumulatif concordent (le manifeste lui-même étant exclu). 27 manifestes antérieurs ou de branche, GEL inclus, 4 729 vérifications cumulées (recouvrements et répétitions de chemins possibles), aucun manquant ni écart. Le fichier outil dans le ZIP est identique à l'octet au fichier de travail. Manifeste du dossier architecture : 57/57 dans l'archive et sur disque.
- Aucun fichier historique ni manifeste n'a été réécrit ou corrigé. L'intégrité atteste l'identité des octets comparés, pas la validité scientifique.

## Rejeux et portée

Le point d'entrée public --verify et --doctor est rejoué sur le fichier exact : 10/10 sections, deux théories, registre et gel legacy confirmés. Le point d'entrée --selftest-all a terminé code 0 : 49/49 natifs en 169,02 s et 11/11 rapides. SHA du moteur avant/après identiques. Le test logiciel complet --selftest-all utilise une affinité d'un seul CPU, OPENBLAS/OMP/MKL/NUMEXPR_NUM_THREADS=1. Les rapports verify.json, doctor.json, selftest_all.json, run_env.txt et selftest_all.log sont des preuves de l'exécution.

audit_standalone.py teste les fonctions publiques depuis une copie **temporaire et supprimée automatiquement** dans un répertoire isolé (Python -I, PYTHONPATH vide). La copie est vérifiée par SHA avant exécution et n'est pas placée dans S29. Des fixtures synthétiques vérifient que les fonctions utiles à la recherche restent accessibles sans adaptation interne du moteur : qualification stricte, valeurs manquantes, support 29 champs, Voies 1/2, rotations d'axe, qualification de synchronisation, contrat d'observations binaires, modèle joint et test exact4 avec preuve d'indépendance déclarative. Le smoke standalone a terminé code 0 : 29 valeurs de batterie/support égales, trois axes traités et quartet exact4 accessible avec quatre ordres joint. Les budgets Monte Carlo réduits sont de simples tests logiciels, non des preuves statistiques.

## Commandes de rejeu

Depuis le dossier S29/verification :
~~~sh
python check_parent.py
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
CPU=$(python -c 'import os; print(min(os.sched_getaffinity(0)))')
TOOL=../../S28/architecture/TLog_V2_5_4_Pipeline_Universel.py
taskset -c "$CPU" python "$TOOL" --verify --output verify.json
taskset -c "$CPU" python "$TOOL" --doctor --output doctor.json
taskset -c "$CPU" python "$TOOL" --selftest-all --output selftest_all.json
python audit_standalone.py
sha256sum -c MANIFEST.sha256
~~~

La reconstruction exige l'archive S28 au chemin de projet et ses fichiers extraits ; l'exécution de l'outil ne nécessite ni ce dossier ni l'archive. Les opérations de vérification ne téléchargent rien.

## Limites

Python 3.12.16/Linux (voir doctor.json). Les dépendances optionnelles absentes et branches correspondantes ne sont pas validées dans cet environnement. Un test sur un seul CPU ne renseigne pas la performance, et les tests de logiciel ne démontrent ni une nouvelle structure physique, ni une généralisation scientifique, ni une classe supplémentaire. Les campagnes S29 ont leurs propres protocoles et résultats ; aucune conclusion n'est tirée du simple test d'accès aux fonctions publiques.
