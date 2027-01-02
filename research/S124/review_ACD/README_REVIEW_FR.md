# Contre-audit ciblé S124 A/C/E et contrôle de périmètre A–E

Le script `review.py` vérifie indépendamment les agrégats A/C, les identités de métrique et les accès aux paquets par des témoins instrumentés. Il ne réexécute pas toutes les batteries du moteur. Le contrôle D porte sur mes propres artefacts et ne constitue donc pas un contre-audit indépendant de D. Les ZIP sont inspectés pour CRC, chemin, noms uniques, manifestes SHA-256 et absence de données brutes tierces de la source BROAD. Les fichiers tiers originaux ne doivent pas entrer dans le composite.

## A — Métrique géométrique

Les 120 mondes et 14 vues par monde sont retrouvés. Les MAE, stabilités, et changements de signe autour de 4 sont reconstruits pour sept vues et six méthodes sur les 80 mondes HELD à partir des valeurs individuelles, sans utiliser la fonction de résumé de l'auteur.

Une régénération indépendante des 120 structures (mêmes graines déclarées) et comparaison de toutes les 32 640 distances entre paires par monde confirme la conservation des distances euclidiennes par rotation. En HELD : 80/80 rotations qualifiées en métrique brute, **4/80** après standardisation par colonne, exactement comme le test partiel de 32 points. Il s'agit d'une vérification complète pour ces rotations connues, pas d'une preuve que les tests partiels sont suffisants dans d'autres situations. La rangée affine vaut d ; le graphe quadratique injectif de dimension d produit un rang affine 2d. Le bruit gaussien non nul donne un support observationnel de rang plein ici. Une colonne purement bruitée, une fois divisée par son écart-type, efface l'amplitude de son bruit ; le contrôle numérique avec sigma=.002 et .05 est satisfait. Cela ne justifie pas une interprétation physique du changement de signe autour de 4.

## C — Distinction des estimands et acquisition

Recalcul indépendant des 320 MSE de synthèse de 14 400 lignes : 3 tentatives uniques (X0 obligatoire), aucun accès à F dans les méthodes en ligne, pas de paquet non acquis utilisé, tentatives manquées payées. Ce budget est un nombre de scalaires, non un coût matériel ou CPU.

Témoin dynamique nouveau : 720 cas (3 h × 4 conditions × 3 régimes × 2 cibles × 10 politiques), exécutés deux fois avec une fonction d'observation instrumentée. Tous les accès sont comptabilisés ; aucune lecture des cibles P/S. Pour chaque seconde exécution, toutes les valeurs jamais achetées au premier trajet sont remplacées par des valeurs extrêmes, incluant P/S et F pour les politiques en ligne ; les choix et prédictions demeurent identiques dans les 720 cas. La graine Monte Carlo est maintenue. Cela contrôle le contrat d'accès aux observations dans ces témoins, mais ne démontre pas la causalité d'un mécanisme réel, ni un optimum global de planification. Les intervalles de moments du mélange ne sont pas des garanties de couverture.

P=S+C, X=P+I+e. Soustraire A=I+a maintient P, alors que B=C+I+b retire une composante de P et vise S. Exemple exact (variances de I=4, localisation=1, repère=1, collectif=3) : coût deux, répétats vers P = 4,5 ; soustraction A vers P = 2 ; soustraction B vers P = 5 ; même soustraction B vers S = 2. Le do(I=0) n'est connu qu'à travers le générateur. Les 80 cas rationnels du risque retardé sont contrôlés indépendamment avec Var(X−A−P)=Var(e)+Var(a)+2Var(I)(1−rho). Les deux portes d'adoption restent fermées.

## D et E

Les archives D ne contiennent ni fichiers MAT originaux ni autres données brutes instrumentales. Les deux ZIP sont nécessaires pour les agrégats publics et la sauvegarde dérivée privée, pas pour une copie redondante de BROAD. Le compte 9 054 de D provient de l'audit original, non de ce contre-audit.

Le fichier E public correspond exactement au candidat final SHA-256 c30565f7...ac259. Les artefacts de vérification, sceaux et rejeux unifiés et de contre-tests auteur ont été comparés. L'exemple est un fixture déclaré synthétique ; les déclarations de référentiel ne prouvent pas leur indépendance physique. Ce contrôle d'identité ne constitue pas une nouvelle adoption scientifique.

Les archives B portent des chemins « private » mais les NPZ et sorties détaillées proviennent exclusivement du générateur synthétique B ; les ZIP public et privé sont identiques. Une régénération directe du générateur B, sans source externe, reproduit exactement chaque tableau du NPZ de chacun des deux ZIP et le NPZ de rejeu. Les manifestes de dossier et d'archive sont vérifiés séparément lorsque présents. Au total **53 996 assertions**, dix ZIP, et 257 entrées de manifeste cumulées (les manifestes imbriqués peuvent vérifier deux fois un même fichier). Le candidat E inclus dans chacun des deux ZIP est identique au fichier .py public. Détail dans `results.json`.

Rejouer avec `OPENBLAS_NUM_THREADS=1 python s124/root/review_ACD/review.py` depuis le dossier contenant S124, sous le même environnement d'analyse. Le script attend les sources complètes A/C et leurs sorties dérivées, ainsi que les artefacts E. Il ne lit pas les données brutes BROAD, ne modifie aucun fichier auteur et n'écrit aucun dépôt.
