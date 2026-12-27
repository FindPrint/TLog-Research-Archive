# Audit CI S67 — proposition locale de remplacement

Le workflow conserve le nom **Public reproducibility (fast)**, les jobs **verify** et **verify-current-monolith**, les déclencheurs, permissions lecture, Ubuntu 24.04, Python 3.12, timeouts, variables BLAS/hash et toutes les commandes précédentes, y compris les artefacts de diagnostic S45. La seule modification de contexte est le checkout isolé en deux répertoires frères :
- `history/` : dépôt canonique, SHA intégral **efae97b02e8db79891c33d49a8e00188cff0c6e1** (contrôle git rev-parse avant exécution), avec le manifeste et les archives historiques.
- `head/` : commit courant ou PR, avec monolithe moderne unique, manifeste du HEAD léger et carte des 384 anciens chemins.

Les commandes historiques (tests optimisés, vérification exhaustive des ZIP/CRC, installation verrouillée, diagnostics, smoke S45 strict, contrôle des versions précédentes) s'exécutent dans history. L'installation à hash verrouillé de S66 est préservée ; le lock moderne doit lui correspondre exactement. Les checks modernes exécutent le vérificateur local, son test adversarial et le contrôle du monolithe V3.2.4 depuis head. Le rapport JSON est strict, le sceau de théorie/sections/source/registre doit être vrai. Pas de tolérance numérique S45 ajoutée, ni changement de ses scripts. La sortie de diagnostic S45 reste à son emplacement d'origine hors dépôt. 

Le vérificateur stdlib est explicite (sans assert, y compris sous Python -O), échoue pour fichier absent ou supplémentaire, SHA incorrect, chemin dangereux, collision casse/Unicode, symlink, FIFO ou format JSON non standard. Aucun cache n'est ignoré, seule la métadonnée .git est isolée. Il vérifie l'ensemble exact des fichiers légers, le monolithe/lock épinglés, l'ancien SHA du manifeste et la copie de ses 383 entrées plus le SHA de lui-même, tous les anciens chemins/tailles/SHA, chaque cible déplacée octet à octet et chaque pointeur d'archive contre l'URL brute et blob du commit historique. Aucun ZIP dans HEAD léger ; les archives ne sont pas prétendues rechargées si des pointeurs vers leur historique servent de référence.

Vérifications locales réalisées :
- unittest : 5/5 en mode normal, 5/5 en mode optimisé, 49 cas adverses/refus parmi les sous-tests.
- Comparaison YAML structurale : nom et IDs originaux, env, timeouts, permissions, déclencheurs, toutes les commandes et diagnostics historiques conservés (8 étapes hors checkout dans verify, 11 dans verify-current-monolith). Les commandes sont identiques, avec working-directory historique explicite.
- Carte réelle du candidat principal à l'état provisoire de 288 fichiers : 384/384 chemins historiques, baseline avec self-SHA exacte, tous les anciens fichiers et cibles référencées vérifiés, monolithe et lock exacts. Le paquet principal est ensuite scellé séparément par l'intégrateur.

La validation reste **locale**. Les vrais checkouts GitHub épinglés, la reproductibilité stricte S45 dans un runner distant et les checks sur la branche après fusion doivent encore être observés avant de déclarer la CI de publication réussie.
