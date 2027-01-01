# S114 — Comparer les familles à capacité égale, qualifier le ralentissement critique
**V3.5.0 intacte.** S114 n'est pas une validation de la référence 4 ni une nouvelle classe. S113 utilisait le sigle CSD pour la densité spectrale croisée (cross-spectral density) ; l'auteur a précisé qu'il visait aussi le *critical slowing down*, ralentissement critique (C4). Ces notions sont désormais explicitement séparées dans la documentation et dans le supplément C. Aucun déplacement de la référence 4, aucune moyenne inter-ancres, aucun nouveau moteur.
 
## A — NASA : duel rétrospectif à nombre de variables égal

115 transitions S113 déjà consultées, 15 ensembles d'inserts, 8 recettes. Le pli externe retire tous les outils d'une recette ; aucune étiquette du pli réservé ne participe à la normalisation, la sélection ou le choix des modèles. Trois menus déterministes de 192 colonnes encodées par famille, sélection sur les résidus du contexte (prédictions leave-one-recipe-out internes), K = 4/8/16/32 ; le contexte est commun, nombre de candidats identique, mêmes modèles et graines. Les nombres de colonnes sont égalisés, pas le rang effectif ni la capacité statistique exacte (corrélations différentes). Les familles sont CLASSIC (résumés et corrélations simples), EST29 (29 champs typés), CSD-SPECTRAL (densité spectrale croisée), SIGN (variations et oppositions), MIX (quartiers des quatre menus). Des comparateurs sans restriction et le contexte seul sont également présents. Aucun score n'est présenté comme nouvelle confirmation car les données NASA ont déjà servi en S113.
 
| Budget | Modèle | CLASSIC | EST29 | CSD-SPECTRAL | SIGN | MIX |
|---:|---|---:|---:|---:|---:|---:|
| 4 | Ridge | 0,03551 | 0,04512 | 0,04276 | 0,04381 | 0,03903 |
| 4 | ExtraTrees | 0,04110 | 0,04222 | 0,04084 | 0,04277 | 0,03951 |
| 8 | Ridge | 0,03695 | 0,04544 | 0,04532 | 0,04402 | 0,04173 |
| 8 | ExtraTrees | 0,04174 | 0,04202 | 0,04223 | 0,04282 | 0,04059 |
| 16 | Ridge | 0,03923 | 0,04462 | 0,04950 | 0,04500 | 0,04212 |
| 16 | ExtraTrees | 0,04129 | 0,04278 | 0,04302 | 0,04366 | 0,04063 |
| 32 | Ridge | 0,04321 | 0,04648 | 0,04988 | 0,04610 | 0,04154 |
| 32 | ExtraTrees | 0,03978 | 0,04173 | 0,04280 | 0,04144 | 0,04086 |
 
MAE (mm), moyenne des MAE par outil et des trois évaluations par graine, pas moyenne de mesures. Contexte seul Ridge 0,04132, ExtraTrees 0,03809. Les quatre résumés Ridge dépassent le contexte seul, ExtraTrees contexte seul surpasse les menus de même capacité. Les 29 ne surpassent pas conjointement les classiques ; leur avantage vs CSD-SPECTRAL varie selon le budget. L'adaptation à la médiane VB du TRAIN est admissible dans les 8 plis. ADAPT-COMMON EST29 Ridge 0,039825 vs ADAPT-LOCAL 0,043343 ; ExtraTrees 0,042609 vs 0,043969. Les autres familles n'établissent pas un gain stable de sélection locale : le partitionnement double les besoins de données. À K16, les 29 identités apparaissent au moins une fois sur 24 menus ; C2 87, C3 58, C5 99, C6 140 colonnes retenues (tailles de classe inégales ; fréquence n'est pas preuve physique). MIX sélectionne 93 CLASSIC, 110 CSD-SPECTRAL, 89 EST29, 92 SIGN. Oppositions et catégories ne sont pas converties en dimension.
 
2 720 assertions de calcul + 3 567 audit arithmétique et de budgets ; 51 435 contrôles CSD-SPECTRAL recalculés. Aucun menu refusé. Réanalyse sur un jeu vu, non une validation prospective.
 
## B — Qualification indépendante et réplication de méthode Oxford

Trois sources réelles de fraisage ont été qualifiées documentairement, aucune n'autorise un transport strict NASA de l'usure entre coupes directement mesurées : [rapport d'audit](external/EXTERNAL_SOURCE_QUALIFICATION_FR.md). Mondragon comporte des coupes de pré-usure non observées ; Hannover interpole certaines cibles entre mesures futures ; Nonastreda dispose de dix outils, mesures microscopiques et forces, mais le mappage des intervalles bruts aux cibles n'est pas qualifié. Zéro réserve consommée sur ces trois sources. 42 assertions de qualification et rejeu exact. 
 
Une expérience séparée et réellement indépendante est réalisée sur les [huit cellules de l'Université d'Oxford](https://doi.org/10.5287/bodleian:KO2kdmYGg) (Birkl & Howey, 2017), même méthode comparative mais autre observable. Cible : différence de capacité de décharge mesurée (mAh) entre deux caractérisations séparées de 100 cycles, capacité actuelle connue. Aucun poids NASA transféré. 56 paires DEV (cellules 1–4), 54 HELD (5–8), 660 batteries / 19 140 sorties ; deux signaux de la décharge 1C actuelle : tension et température. Premier 1024 s, fenêtres 128/256/512, grille 1 s, licence et contrat dans [Oxford](oxford/SOURCES_OXFORD.md).
 
C8 : le Readme indique t en secondes, mais le MAT contient des ordres de grandeur de jours sériels. La qualification sur une cellule DEV uniquement montre une durée de 3606,33 s après soustraction de l'origine et conversion ×86400, et 739,11 mAh mesurés contre 741,30 mAh attendus à 740 mA, écart 0,296 %. Le temps relatif est donc traité selon cette hypothèse vérifiée ; l'époque absolue n'est pas certifiée. Une caractérisation absente n'est pas interpolée. Les signaux sont interpolés linéairement sur grille commune uniquement sous pas maximum 1,01 s, sans rééchantillonner la cible. Cette transformation est une propriété de l'observation.
 
| Budget | Modèle | CLASSIC | EST29 | CSD-SPECTRAL | SIGN | MIX |
|---:|---|---:|---:|---:|---:|---:|
| 4 | Ridge | 1,79930 | 1,03569 | 0,76312 | 0,78524 | 1,79930 |
| 4 | ExtraTrees | 0,92990 | 0,74162 | 0,68316 | 0,67969 | 0,92990 |
| 8 | Ridge | 1,64269 | 1,16817 | 0,76088 | 0,79102 | 1,64003 |
| 8 | ExtraTrees | 0,97265 | 0,76286 | 0,69645 | 0,72453 | 0,98729 |
| 16 | Ridge | 1,51261 | 1,23214 | 0,76820 | 0,80566 | 1,50920 |
| 16 | ExtraTrees | 0,94202 | 0,77558 | 0,70992 | 0,72122 | 0,97897 |
 
MAE mAh par cellule et moyenne des trois graines. Les deux portes exploratoires préfixées K8 passent : −28,89 % (Ridge, 3/4 cellules) et −21,57 % (ExtraTrees, 4/4) vs CLASSIC de même taille. Pourtant **CSD-SPECTRAL est meilleure que EST29** sur la même tâche et le contexte seul (0,87676 / 0,64740) reste meilleur que les 29 dans les deux modèles ; ExtraTrees contexte seul dépasse tous les budgets. Les signes améliorent Ridge vs contexte mais pas ExtraTrees. Il s'agit d'une comparaison de méthodes et non d'une loi physique, d'autant que quatre cellules réservées bornent sévèrement la précision. À K8 MIX retient 19/24 colonnes classiques, seulement trois estimateurs, une CSD-SPECTRAL, une signature ; une sélection fortement corrélée au résidu d'entraînement ne garantit pas le transfert. Une capacité décroissante chez 54/54 transitions HELD est conservée sans correction.
 
221 assertions de calcul, 1 752 audit indépendant, 24 batteries rejouées exactes et quatre tests d'altération des labels/signaux futurs. Tout le jeu a aussi été rejoué à nombre différent de processus. 
 
## C — Le sens physique de CSD et comparaison supplémentaire

Voir [contrat séparé](slowing/CONTRAT_CSD_CRITIQUE_FR.md). À distinguer : CSD-SPECTRAL est un spectre bivarié ; le ralentissement critique (CSD-SLOW) est une perte progressive de vitesse de retour à l'équilibre. Sous un modèle local stationnaire dX = −λXdt + σdW, ρ(Δ)=exp(−λΔ), τ=1/λ et Var=σ²/(2λ). La diminution de λ augmente la mémoire et τ si les hypothèses tiennent. Modifier σ augmente la variance sans ralentissement. Un signal déterministe en dérive ou une enveloppe lissée peut aussi augmenter la corrélation sans changement de stabilité. Aucun des deux jeux réels ne comporte ici une perturbation contrôlée et un retour à l'équilibre indépendant permettant d'établir une criticité. Les 29 peuvent réagir à une transition mais ne mesurent pas tous λ directement. C4 doit être évaluée comme mécanisme à part, C3 comme géométrie/transitions et C5/C6 comme témoins de complexité et dynamique distinctes ; C7/C8 qualifient les conditions. [Scheffer et al. (2009)](https://doi.org/10.1038/nature08227) ; [Dakos et al. (2012)](https://doi.org/10.1371/journal.pone.0041010).
 
| Budget | Modèle | NASA CSD-SLOW (mm) | NASA EST29 (mm) | Oxford CSD-SLOW (mAh) | Oxford EST29 (mAh) |
|---:|---|---:|---:|---:|---:|
| 4 | Ridge | 0,04160 | 0,04512 | 0,88927 | 1,03569 |
| 4 | ExtraTrees | 0,04166 | 0,04222 | 0,73025 | 0,74162 |
| 8 | Ridge | 0,04424 | 0,04544 | 0,87754 | 1,16817 |
| 8 | ExtraTrees | 0,04190 | 0,04202 | 0,75311 | 0,76286 |
| 16 | Ridge | 0,04472 | 0,04462 | 0,81362 | 1,23214 |
| 16 | ExtraTrees | 0,04228 | 0,04278 | 0,73034 | 0,77558 |
| 32 | Ridge | 0,04844 | 0,04648 | — | — |
| 32 | ExtraTrees | 0,04118 | 0,04173 | — | — |
 
Indicateurs CSD-SLOW bruts et résiduels : autocorrélations aux lags 1/2/4/8/16/32, variance, AR1, taux apparent de retour et fraction basse fréquence ; même budget de candidats et colonnes effectives, mêmes découpages, mêmes entrées de contexte. 328 contrôles NASA et 32 Oxford. Résultat **exploratoire sur réserves déjà consultées**. À Oxford la famille de ralentissement est meilleure que EST29 dans les six comparaisons, mais CSD-SPECTRAL est encore meilleure dans les six et contexte seul ExtraTrees est meilleur que toutes. À NASA le ralentissement est souvent légèrement meilleur que EST29, sans battre les meilleurs comparateurs simples. Ce sont des scores prédictifs, pas des preuves que le ralentissement physique existe dans une coupe ou dans la décharge. L'étiquette de criticité n'a ni été forcée ni déplacée.
 
## D — Réponse des couches à un ralentissement connu et alias instrumental

Contrat distinct [S114-D](controlled/CONTRAT_CSD_ALIASES_FR.md), 24 mondes DEV et 32 HELD, 1 008 batteries sur trois échelles. La réponse d'un AR1 intrinsèque est définie indépendamment de ses estimateurs : φ=0,45→0,90, λ=0,7985→0,1054, τ=1,2523→9,4912 unités. L'autre interprétation des observations est un état physique blanc traversant un filtre causal ayant exactement la même dynamique apparente ; sa mémoire intrinsèque reste nulle à un pas. 168 paires échelle-monde exactement identiques PHYS/FILTER, résultats des 29 et des autres témoins exactement identiques. À classes équilibrées, aucun décideur fondé sur cette seule observation (quels que soient estimateurs, algorithme, images) ne peut faire mieux que 50 % d'erreur sur ce duel. Ce résultat d'identifiabilité est conditionnel à la construction explicite, pas un score terrain. La sonde indépendante de l'état physique sépare analytiquement les deux modèles.
 
Exemples HELD (32 par mécanisme, seuil et direction gelés sur DEV SHAM/PHYS) :
 
| Échelle | Estimateur / témoin | Sens | Physique | Physique variance fixe | Bruit seul | Dérive seule | Filtre alias |
|---:|---|---:|---:|---:|---:|---:|---:|
| 256 | Higuchi (C2) | − | 32 | 32 | 1 | 2 | 32 |
| 256 | PermutationEntropy (C2) | − | 24 | 24 | 1 | 1 | 24 |
| 512 | DFA_Dim (C2) | + | 32 | 32 | 1 | 0 | 32 |
| 512 | Hurst (C6) | − | 32 | 32 | 1 | 0 | 32 |
| 512 | SpectralBeta (C6) | + | 32 | 32 | 0 | 0 | 32 |
| 512 | C4 : autocorrélation brute lag1 | + | 32 | 32 | 3 | 32 | 32 |
| 512 | C4 : variance brute | + | 32 | 6 | 32 | 32 | 32 |
| 512 | C4 : taux de retour apparent, brut | − | 32 | 32 | 3 | 32 | 32 |
| 512 | C4 : taux apparent sur résidu affine (post-réserve) | − | 32 | 32 | 3 | 3 | 32 |
 
Les sens et seuils détaillés sont disponibles dans le résultat intégral ; la dimension spectrale brute et SpectralBeta sont liées algébriquement, comme Hurst et DFA_Dim. Les neuf couples champ/échelle répondant aux critères sans l'alias sont 3 C2 et 6 C6, et ne constituent pas neuf preuves indépendantes. Aucun critère C3/C5/C1 ni C4 brut n'est franchi sur tous les témoins spécifiés. Le test supplémentaire de C4 après détrendage (post-réserve) qualifie 14 créneaux hors alias : il serait injuste de n'utiliser que l'autocorrélation brute comme classique. Aucun champ, y compris C4 détrendé, ne distingue l'alias (0). C1–C6 peuvent donc lire des manifestations complémentaires d'un ralentissement, mais C7 falsifie les imitations et C8 indique où l'information est insuffisante. Les fenêtres imbriquées ne donnent pas des retards causaux, et le passage .45→.90 n'est pas une bifurcation observée. Conserver le V3.5.0 gelé. 
 
488 assertions du contrôle principal, 36 du témoin C4 résiduel. Harnais R0→R1 : ajout explicite de la qualification de support dans la passerelle sans retoucher ni seuil ni données ; résultat agrégé R0 et R1 identique et R1 rejoué. Les deux harnais sont conservés.
 
## Conclusion et reproductibilité
L'avantage des familles dépend des conditions : NASA montre surtout l'intérêt de la parcimonie classique ; Oxford montre une utilité relative des 29 face aux classiques sélectionnés, mais pas face au contexte seul ou à toutes les méthodes relationnelles. Le banc contrôlé montre une sensibilité aux ralentissements dans plusieurs couches, et une impossibilité exacte de résoudre un alias à partir du seul signal. L'hypothèse commune n'est pas rejetée pour toutes les formes de criticité, mais n'est pas démontrée universellement. Ne pas transformer les 29 en moyenne ni en vote de preuves indépendantes, ne pas décréter une seule orientation. S114 n'intègre aucun code de recherche au monolithe.
 
### Rejeu
Python avec versions S113 (numpy, scipy, scikit-learn), monolithe V3.5.0 SHA256 8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be. Conserver le fichier sous son nom original. Télécharger l'archive S113 et reconstituer les mesures avec le script `study.py` et le ZIP NASA officiel (variables `TLOG_V350`, `MILL_ZIP`, `S113_ROOT` vers le répertoire contenant les scripts S113 et `measurements.json.gz`). Le code S114 est organisé `root/`, `oxford/`, `slowing/`, `controlled/`, `external/`. Lancer `python root/duel.py --jobs 6` puis `python root/audit.py`. Télécharger la source Oxford officielle vers `oxford/oxford.mat` (ou `OXFORD_MAT`), vérifier SHA256 ; lancer `python oxford/replicate.py --jobs 5`, `python oxford/audit.py`, `python slowing/slow_duel.py`, `python controlled/controlled.py --jobs 5 --suffix _R1`, `python controlled/c4_residual.py`. Le harnais R0 original est `controlled_R0.py`; l'empreinte R0 du code correspond au gel initial. Le script de qualification des trois sources de fraisage utilise des snapshots documentaires privés ; le rapport et les empreintes publics permettent un examen indépendant. Les fichiers détaillés dérivés restent en sauvegarde privée ; aucune donnée brute fournisseur ni dossier individuel redistribué. 
 
 
![Comparaison à huit variables](comparison_K8.svg)
