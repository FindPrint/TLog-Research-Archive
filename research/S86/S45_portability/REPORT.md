# S45 — Pourquoi la CI de S85 échoue encore

**Diagnostic partiel sur S85 ; qualification d'un environnement de référence, pas de changement de critère.**

Le workflow et le verrou des dépendances (NumPy 2.3.5, SciPy 1.17.0, CPython 3.12) sont identiques à S84. Le nouveau contrôle logiciel a réussi. Sur les deux essais du [run S85](https://github.com/FindPrint/TLog-Research-Archive/actions/runs/52537776878), les métadonnées officielles indiquent que la seule étape échouée est `Exact S45 history replay` ; la seconde tentative a conservé le succès moderne. Les deux archives de diagnostic existent, cependant leur obtention n'a pas abouti dans ce contrôle : archive 1 #18150852977 (SHA-256 201abb61fdbc9e83a7fc75f750ff9772947a6c982461c993ca11f4ef198f7bb5) et 2 #18152845702 (518a2d18bbd65af48270e61ea2a44c70c62057af56e720b7b1ea57486f07b1ae). Il n'est pas établi à cette étape qu'elles contiennent exactement les mêmes différences que S83.

Le [diagnostic S84](../../S84/D_portability/REPORT_S84_D_FR.md) a reproduit exactement deux échecs sur le même code source gelé. Sur l'hôte AMD EPYC avec SIMD AVX512 et OpenBLAS SkylakeX, les trois sorties historiques sont identiques à l'octet. En désactivant la voie AVX512 et en sélectionnant Haswell sur ce matériel compatible, la sortie helpers.json prenait exactement l'empreinte du runner GitHub S83 ; les rangs restaient identiques. Le changement de dispatch numérique est une cause établie pour S83, hypothèse à vérifier spécifiquement pour les deux essais S85.

Un nouveau rejeu indépendant des trois fichiers historiques S45 sur notre hôte cloud natif, à partir des sources gelées revalidées, réussit **3/3**. Voir `native_comparison.json`. Le rejeu historique complet `smoke` a ensuite réussi sans correction : 383 fichiers publics, 18 337 entrées d'archives, 573 fichiers extraits et quatre sources gelées ; six sorties scientifiques exactes. Les cinq tests de l'utilitaire historique réussissent. Voir `FULL_SMOKE_EXACT_SUMMARY.txt`.

Les [spécifications des runners GitHub](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) déclarent l'architecture et les ressources des exécuteurs standard mais ne fixent pas une implémentation SIMD/CPU. Le lock Python/NumPy ne fixe pas à lui seul le dispatch. Ne jamais imposer une ISA absente. Un émulateur qualifié pourrait constituer un environnement portable, mais il n'est pas encore démontré capable de fournir les mêmes octets.

**Décision opérationnelle :** PR #42 reste bloquée ; aucun passage vert artificiel, aucune modification des sorties historiques. La voie de référence devrait être qualifiée en vérifiant toutes les empreintes exactes dans un environnement explicitement identifié; conserver une trace et un statut à part pour les hôtes incompatibles. Un contrôle diagnostique avec tolérance ne peut remplacer la réussite strictement exacte du contrôle actuel sans décision explicite de gouvernance scientifique.

## Outil de qualification séparé, effectivement testé

`qualification_reference.py` vérifie les empreintes du script historique, du manifeste complet et du lock, refuse les surcharges SIMD/BLAS héritées et les répertoires de sortie déjà existants ou internes à l'archive. Il exécute les cinq tests de l'utilitaire, puis le `smoke` historique **inchangé** ; seul un véritable code retour 0 et les trois SHA exacts produisent `QUALIFIED_REFERENCE_EXACT`. Sinon son code retour est non nul. Le second rejeu complet a réussi sur notre hôte natif (CPython 3.12.16, NumPy 2.3.5, SciPy 1.17.0, OpenBLAS SkylakeX 0.3.30, SIMD AVX512, un thread) ; `qualification.json` et `profile_runtime.json` en conservant le constat. Les trois contrôles de refus (override, sortie dans l'historique, sortie préexistante) refusent correctement.

À partir d'un environnement Python/roues qualifié par le lock :

```sh
python qualification_reference.py --history /chemin/vers/S66_efae97b --out /nouvelle/sortie
```

La preuve est celle d'un exécuteur, pas d'un service GitHub à CPU fixe. Le script n'est pas déployé à la place du workflow, et ne force pas un jeu d'instructions. Pour une solution permanente à coût nul, une référence AVX2 déterministe qualifiée et scellée distincte de l'original serait envisageable, mais changer la politique de tests doit rester explicite et conserver les résultats historiques, sans faire passer une réussite diagnostique pour une conformité au fichier historique.

## Comparaison interventionnelle du workflow historique complet

Sur **la même machine et le même code historique**, après avoir confirmé les capacités AVX2/FMA nécessaires sur les neuf CPU exposés, un rejeu contrôlé a sélectionné le noyau Haswell et désactivé les chemins AVX512. Le reste du calcul a conservé les mêmes dépendances, graines, threads et scripts. Le `smoke` complet **échoue** au même contrôle `Synthetic bank differs: helpers.json` ; il produit `51ba2739…503104` pour helpers, exactement le SHA des deux échecs GitHub S83 audités en S84. Ranks est strictement identique au fichier historique. Le programme s'arrête avant la trajectoire white_00 (non exécutée dans ce rejeu contrôlé, pas de réussite prétendue). Voir `CONTROLLED_FULL_REPLAY.json`. Le test ne modifie aucune référence.

## Émulation : tentative bornée, non qualifiée

Le [paquet officiel Intel SDE 10.17](https://www.intel.com/content/www/us/en/download/684897/intel-software-development-emulator.html) a été téléchargé et son SHA-512 vérifié. Le binaire d'aide fonctionne, mais le test trivial `sde64 -skx -- /bin/true` est refusé par les permissions de traçage de notre environnement : `PTRACE_ATTACH failure: Operation not permitted`. Aucun paramètre de sécurité ni privilège n'a été changé. Pas de paquet Intel redistribué. On ne prétend pas que les sorties sont reproductibles par émulation à ce stade. Voir `EMULATOR_FEASIBILITY.json`.

Le résultat est donc une solution de **qualification locale exacte** et une reproduction contrôlée du défaut de portabilité, pas encore le déploiement d'un exécuteur GitHub stable. Ne pas changer les checks obligatoires pour transformer artificiellement le rouge en vert.
