# S94-B — Tension multiscalaire signée: conserver l'ordre, reconnaître ses limites
## Provenance et portée
Gel DEV/CAL (32/48 groupes) sauvegardé en privé et relu à l'octet près **avant HELD**, le 30/12/2026 à 10:46:27 UTC, dans la [release privée S94-BCD](https://github.com/FindPrint/TLog-Research-Backup/releases/tag/s94-bcd-preheld), SHA256 du ZIP global 25197cbf769e631b01d68adb05a503d3867d2f7ba3c972b82d716ce56b8ceb71. Gel B SHA 73ae14d79d5f737e1a1ec39df589213b440122e24904bb3cf38214ec60c21b3f. 
64 groupes HELD de deux familles synthétiques inédites; 320 états, 1 280 profils support, 160 modèles gelés, 4 supports (9/17 points, grille régulière/irrégulière logarithmique), deux budgets, 5 représentations, 2 modèles, 2 cibles. **Rejeu HELD complet à l'identique** de données et résultats à partir des modèles gelés. V3.4.0 intacte. La propriété indépendante est celle de deux capteurs *simulés*, et Q/r⁴ est construit par définition; ni preuve physique de 4, ni validation empirique réelle. Ce volet teste scale_tension du monolithe, pas le registre des 29 champs.

## Résultats principaux, support 17 irrégulier
Brier (↓) de classification d'un changement physique vs intact ou artefact; mêmes budgets d'acquisition.
| Représentation | LR complémentaire | ET complémentaire | LR redondant | ET redondant |
|---|---:|---:|---:|---:|
| Cumul net | .240000 | .240000 | .240000 | .240000 |
| Trajectoire ordonnée | .240000 | .079058 | .240000 | .214759 |
| Taux locaux triés, ordre perdu | .054105 | .044363 | .253708 | .209392 |
| Log-ratio brut | .240000 | .139881 | .240000 | .233978 |
| Log-ratio relatif au point initial | .240000 | .026087 | .240000 | .206150 |

Les quatre portes prédictives primaires LR échouent. Les signes opposés des variations physiques A/B s'annulent dans une séparation linéaire de la cible binaire; les taux triés introduisent une transformation non linéaire en replaçant haut/bas dans les mêmes coordonnées, utile localement pour détecter la présence d'une excursion indépendamment de son signe. La représentation ordonnée est informative face au seul cumul net pour le comparateur non linéaire ET (−67,06%, gain absolu .160942, IC99% [.139523,.179858]), mais elle est inférieure aux taux triés (−.034695 de gain) et au log-ratio relatif (.026087, meilleur de cette grille ET). Il ne faut donc pas conclure que le flot ordonné crée une nouvelle information par rapport aux données complètes. 
Pour séparer l'excursion A de B **chez les physiques seulement**, la même représentation ordonnée identifie 128/128 (LR et ET), tandis que les valeurs triées sont proches du hasard: LR 67/128, ET 68/128; cumul 64/128. Ceci est une cible secondaire, différente du diagnostic physique vs artefact. Le log-ratio relatif conserve aussi 128/128 et un Brier inférieur à ORDER. Le tri est donc utile pour la cible binaire dans ce banc mais détruit une information directionnelle. Ne pas choisir une représentation universelle sur un seul objectif.
Deux acquisitions complémentaires, avec le même nombre de mesures que deux copies du même flux, réduisent le Brier ET ORDER de .214759 à .079058 (−63,19%, IC99% gain [.119318,.150431]); aucun gain dans LR ORDER. Ce gain résulte de l'information mesurée par le second canal, non de l'algèbre logarithmique. Tous les résultats détaillés sont dans RESULTS.json, sans sélection de nouveaux seuils après HELD.

## C7: tester sous le bon nul et à risque comparable
Sur 64 groupes et 128 états physiques HELD, n17, grille irrégulière:
- maximum mono/duo, nul intact seulement: 54/64 groupes en fausse alerte, 106/128 vrais détectés (COMPL).
- maximum duo, nul apparié incluant artefacts: 5/64 faux, 8/128 vrais.
- minimum des maxima de 2 capteurs (réponse concordante), nul intact seulement: 13/64 faux, 115/128 vrais.
- minimum des maxima, nul apparié (gel CAL): **3/64 faux (4,69%), 99/128 vrais (77,34%)**. Borne supérieure Wilson95% 12,90% > 10% préfixé: G5 échoue malgré une fréquence ponctuelle <5%. 
- même budget en copie redondante, nul apparié: 5/64 faux, 5/128 vrais, car aucune seconde preuve n'est créée. Ce test ne démontre pas un détecteur universel à 5%, et ne couvre pas un biais commun aux deux capteurs.

## C8 et mathématique
G6 technique réussi: 1 280/1 280 propres admis; 7 680/7 680 corruptions déclarées refusées; 512/512 artefacts cachés admis comme entrées valides, aucun statut ne certifie le mécanisme. La C8 est une garde externe du banc vérifiant support déclaré, finitude, taille, coordonnées; elle n'est pas une nouvelle implémentation intégrée au monolithe. 512 paires d'alias stricts primaire/artefact malgré des phénomènes physiques distincts; 1 280/1 280 identités de même cumul initial/final, additivité, changement d'unité. 
Contrôle analytique séparé effectué avant HELD, sans ajustement: deux profils de taux [1,−1,2,−2] et [−1,1,−2,2] ont même histogramme signé et cumul nul, mais ordre opposé. Sur support incomplet (un point intérieur supprimé), la garde refuse le profil complet et les taux de deux intervalles directement couverts restent calculables, sans interpolation. Le log-ratio relatif est reconstructible exactement depuis les taux ordonnés et la grille. Cela distingue **conservation d'information** de **création d'information**.

## Décision
Une seule porte sur six (C8 technique), aucun gain primaire LR. Conserver simultanément le cumul, le profil signé ordonné, le profil relatif brut et les masques de support; C7/C8 qualifient et documentent, ne certifient pas un régime. Examiner pourquoi les deux directions s'annulent pour une cible physique sans orientation signée, mais ne pas moyenner des ancres ou des flux. Priorité à la mesure réellement complémentaire et aux comparateurs non linéaires, pas à une modification de référence 4. Monolithe et théorie gelés.

## Reproductibilité
Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0. Placer le dossier B à côté du monolithe gelé (chemin parent). `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py pre` régénère les modèles localement, puis `python run.py held`, `python run.py replay`; et `python partial_support_check.py`. Le ZIP public contient calculs, données synthétiques, script et empreintes, pas models.pkl; ne jamais charger un pickle provenant d'une source non fiable. Le gel privé en contient la copie authentifiée. 
