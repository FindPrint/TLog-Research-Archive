# S102-C — témoin physique externe de la correction logarithmique
**Statut : audit exploratoire de figure, pas de validation indépendante des échantillons, pas de nouvelle preuve de TLog.**
## Provenance et qualification
Li et al., *Logarithmic finite-size scaling of the four-dimensional Ising model*, Phys. Rev. E 110, 064139 (2024), [DOI](https://doi.org/10.1103/PhysRevE.110.064139), [prépublication v2](https://arxiv.org/html/2408.15230v2). Fig. 1 (a1/a2), modèle Ising 4D périodique à champ nul et Kc=0,149693785(20), deux représentations FK (second moment des amas, S2) et boucles (temps de retour, Tw). Les auteurs rapportent 10^6 à 4×10^6 échantillons indépendants par taille et L jusqu'à 96. Ce n'est pas le protocole état apparié / réponse à champ fini de S101.
Le téléchargement [source TeX v2](https://arxiv.org/src/2408.15230v2) a réussi. L'archive ne contient que le texte, la bibliographie et trois figures vectorielles PDF. Aucune table de données brutes ni covariance retrouvée lors de cette recherche; pas de contact auteurs. Les points numériques proviennent de la figure vectorielle originale (pas de raster, pas de valeurs brutes). Code reproductible à partir de la source, fichiers source exclus du paquet diffusé.
## Lecture vectorielle et comparaison de modèles
38 symboles au total : a1 + a2, deux séries; dix tailles (4 à 96) dans a1, neuf (6 à 96) dans a2. Les centres des symboles et des barres d'erreur sont lus directement dans le PDF, avec étalonnage sur les graduations. La concordance des Y=χ/L² extraits séparément dans les deux panneaux est meilleure que 0,047 % en relatif; **cela mesure seulement la cohérence graphique, pas la précision physique**. Les barres dans a2 sont graphiquement de longueur nulle dans 17/18 points : la résolution du dessin ne permet pas d'en retrouver les valeurs originales. Le panneau a1 possède davantage de segments visibles, mais leur interprétation statistique exacte demeure inconnue.
La famille marginale u=(Y²)^-1 est inverse-affine en ln L si Y² est affine en ln L; une puissance en Y reste une puissance en u. Les extrémités L=6/96 sont utilisées pour prédire les sept tailles intérieures, sans ajustement aux points intermédiaires :
| Série | MAE log Y constante | puissance | marginale |
|---|---:|---:|---:|
| S2 (FK) | 0,085270 | 0,035130 | 0,005917 |
| Tw (boucles) | 0,085664 | 0,036670 | 0,007913 |
Le logarithme marginal décrit ici beaucoup mieux les points intermédiaires que cette puissance contrainte, comme l'indiquait déjà l'article. Ce n'est pas une découverte nouvelle de la loi physique. Les deux panneaux ne constituent pas des réplications indépendantes, car ils représentent les mêmes observations.
## Épreuve des enveloppes graphiques sur 84 triplets par série
L'enveloppe commune contient les deux lectures graphiques et leurs barres visibles, élargies de ±0,10 point graphique; les stress ci-dessous élargissent encore en log Y. Les nombres ONLY indiquent une compatibilité exclusive parmi deux familles, **pas un diagnostic de certitude physique**. La famille vraie n'est pas connue exactement; corrections de taille finie et erreurs de mesure demeurent possibles.
| Élargissement log Y | Série | marginale seule | ambiguë | ni l'une ni l'autre | puissance seule |
|---:|---|---:|---:|---:|---:|
| 0 | FK | 44 | 6 | 34 | 0 |
| 0 | loop | 31 | 3 | 50 | 0 |
| 0,001 | FK | 55 | 12 | 17 | 0 |
| 0,001 | loop | 54 | 8 | 22 | 0 |
| 0,005 | FK | 42 | 42 | 0 | 0 |
| 0,005 | loop | 47 | 37 | 0 | 0 |
| 0,01 | FK | 21 | 63 | 0 | 0 |
| 0,01 | loop | 21 | 63 | 0 | 0 |
Point important : les enveloppes graphiques les plus étroites excluent **les deux** familles dans 84/168 triplets. Même une loi asymptotiquement bien établie ne doit pas être forcée à convenir exactement à toutes les tailles finies. Les triplets partagent des tailles, et leurs comptes ne sont pas des répétitions indépendantes ni une p-valeur. L'élargissement est un stress explicite, non une calibration des vraies erreurs.
## Plan nominal indépendant des données extraites
L = taille spatiale; L0=0,55 est le décalage illustratif utilisé dans l'article, non une constante universelle. On utilise r=ln(Lhaut/L0)/ln(Lbas/L0), J du contrat S101-E sur u=Y^-2. Comme ln u=-2 ln Y, la suffisance J>4 ε_u exige ε_Y<J/8. Calcul de l'entier optimal parmi toutes les tailles intermédiaires.
| Extrémités | L intermédiaire optimal | budget dur uniforme log Y (<) | ratio nombre de sites |
|---|---:|---:|---:|
| 6–9 | 7 | 0,0366 % | 5,06 |
| 8–32 | 15 | 0,2712 % | 256 |
| 8–96 | 24 | 0,6695 % | 20 736 |
| 16–96 | 37 | 0,2833 % | 1 296 |
Le ratio de sites n'est pas une mesure du temps de calcul réel. Ces budgets sont des bornes hypothétiques simultanées comprenant biais et incertitudes, pas des IC marginaux. Il faut une précision supérieure aux estimations graphiques si les tailles et la variation sont faibles. Les plans ne supposent aucune relation entre la dimension effective estimée et la dimension spatiale.
## Contrôle asymptotique non nul et forme concurrente supplémentaire
Lv et al., [DOI 10.1093/nsr/nwaa212](https://doi.org/10.1093/nsr/nwaa212), [arXiv 1909.10347](https://arxiv.org/abs/1909.10347), Figures 1(d), 3(b), 4. L'archive [source](https://arxiv.org/src/1909.10347) contient des figures EPS et tableaux de coefficients ajustés en supplément, mais pas les séries brutes. Cet article étudie notamment χ_k/L² pour k≠0, avec convergence vers une constante, contre la correction logarithmique de χ_0/L². Attention : les articles partagent un coauteur; ce n'est pas une réplication indépendante de groupe.
Le cas exactement plat donne r=1, J=0 : aucune séparation possible entre la puissance d'exposant nul et la marginale de pente nulle. Il s'agit d'un contrôle d'abstention et non de preuve de puissance.
L'article précédent rapporte aussi, pour la susceptibilité critique Ising, des ajustements avec terme de fond additif Y=q1√ln L+q2 (exemple Lmin=8, q1=1,440(6), q2=0,46(1), χ²/DF=8,2/10; tableau supplément fit_result_2). Cette forme ne se réduit pas en général à Y² affine en ln L : le terme croisé 2q1q2√ln L subsiste. Il faut donc comparer ces familles supplémentaires avant de conclure; les points numériques de cet article distinct n'ont pas été attribués au premier article, ni inventés.
## Décision et prochaine expérience
Aucun nouveau calcul Monte Carlo lourd : un pilote de quelques chaînes aux petites tailles ne peut pas établir les budgets simultanés requis, et S101 a déjà montré les difficultés de convergence à grande taille. Une nouvelle acquisition serait utile avec un protocole gelé champ nul, Kc contrôlé, tailles réellement séparées, observables χ0 et χk sur mêmes états, dispersion entre chaînes, correction de taille finie et qualification de couverture, plutôt qu'un nouvel ajustement forcé. En priorité obtenir les tables numériques originales et les incertitudes jointes si une source publique les rend disponibles. 
Le code V3.4.3, les 29 estimateurs, la référence 4, et la théorie originale restent inchangés. Aucun résultat de classification physique généralisable ne résulte de cet audit.
## Reproduction
Python avec NumPy et PyMuPDF. Télécharger source.tar via l'URL v2, vérifier PRE_EXECUTION.sha256 (les trois fichiers sources ne sont pas fournis); exécuter `python audit_figure.py --source source.tar`. Le PDF inclus dans le tar est lu sans extraction de chemin; résultats JSON et CSV sont reproductibles octet à octet. Les CSV sont des valeurs graphiques dérivées, clairement étiquetées, jamais des données brutes.
