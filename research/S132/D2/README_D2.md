# S132-D2 — sensibilité à la résolution et au modèle de transport (exploratoire)

**Résultat : la fenêtre géométrique et le transport dépendant de l'échelle sont essentiels ; aucune confirmation physique d'une dimension spectrale, d'un seuil 4 ou d'un régime universel.**

Prolongement rétrospectif du S132-D, mêmes acquisitions déjà consultées. R0/R1 de D restent inchangés. Source primaire Fares et al., PNAS 121(42) (2024), [doi:10.1073/pnas.2411956121](https://doi.org/10.1073/pnas.2411956121), [texte](https://pmc.ncbi.nlm.nih.gov/articles/PMC11494331/), [PDF p2 et p5](https://pmc.ncbi.nlm.nih.gov/articles/PMC11494331/pdf/). Le texte décrit une résolution nominale de suivi spatial d'environ **20 nm**, distincte de la précision sur le rayon optique. À défaut d'incertitude de déplacement par axe, de corrélation des erreurs de localisation et de calibration indépendante, r≥40 nm n'est qu'un écran de prudence, pas une certification. Les noms de fichier donnent une cadence nominale, non des horodatages individuels; la continuité reste supposée. Données tierces publiées par leurs auteurs, commit MIT et inventaire SHA-1 figés; aucune trajectoire redistribuée ici.

## Protocole (grille figée avant calcul de D2, mais réserve D déjà consultée)
Sept acquisitions, six dates ; pilote exclu. Suffixes nuls R1 retirés uniquement, quatre DEV qualifiées, trois HELD. 5 demi-largeurs fixes 10/20/40/80/160 nm × 7 retards × 3 projections × 7 trajectoires = **735 cellules répétées**. Préfixe 40 %; suffixe 60 % en huit blocs contigus. Les paires de positions sont choisies sans chevauchement ni extrémités partagées (pas = lag+1), sans prétendre que les mouvements sont IID. Les blocs donnent une dispersion temporelle descriptive de probabilités et des pentes, pas un intervalle de confiance. Le nombre de paires décroît mécaniquement quand la durée de retard augmente. Garde locale : au moins 20 retours observés, boîte suffisamment petite (r ≤ moitié du plus petit écart-type des déplacements observés) et r≥40 nm. La qualification d'un profil de pente exige ces trois critères aux quatre grands retards et une étendue ≤0,25 des trois pentes locales pour le simple écran plateau.

## Résultat des gardes (cellules et profils, non unités indépendantes)
| Sous-ensemble | Cellules | ≥20 retours | Petit-box seul | Seuil résolution seul | Petit-box et retours | Trois écrans | Profils longs admissibles | Écran plateau |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DEV |420|328|235|252|143|51|2/60|2/60|
| HELD |315|287|123|189|96|21|1/45|1/45|

Le rétrécissement de la boîte peut rendre l'approximation asymptotique plausible, mais fait chuter le nombre de retours et se rapproche de la résolution. À 40 nm, une seule vue XY HELD franchit les écrans sur les quatre grands retards; deux vues Z DEV le font. Ce n'est pas un plateau robuste transférable. Les taux dépendent d'observations répétées sur un petit nombre de dates. Les gardes sont basées sur le suffixe observé, uniquement pour décrire la validité locale après mesure, et non sélectionner des prédictions prospectives.

Exemples de pentes de retour longues, moyenne par date des pentes définies (non filtrée par la garde afin de montrer la sensibilité) :

| Demi-largeur | XY HELD | XYZ HELD | Z HELD |
|---|---:|---:|---:|
|40 nm|1.0523|1.2946|.2980|
|80 nm|.9254|1.0932|.1962|
|160 nm|.6035|.6582|.0604|

À 10/20 nm, certains comptages sont nuls, donc pentes non définies : le JSON omet les pentes indisponibles, il ne les remplace pas par zéro. Les pentes ne sont **pas** des mesures de dimension intrinsèque. La boîte finie peut saturer même sous diffusion parfaitement gaussienne; le confinement vertical est compatible avec la variation observée, mais une attribution à une cause spécifique nécessiterait d'autres mesures.

## Comparateurs de transport
Le produit des marges gaussiennes centrées, la gaussienne avec covariance complète et sa version avec dérive sont calibrés au premier petit lag sur le préfixe; covariance et moyenne extrapolées linéairement avec le lag. Le comparateur empirique mesure directement chaque lag sur ce même préfixe; il a davantage de degrés de liberté et ne constitue pas une comparaison d'efficacité d'acquisition. Test sur suffixe séparé, pas transfert interdate, pas validation externe. MAE moyenne **des 15 cellules géométriques** (d'abord scores individuels, agrégés par date puis date moyenne, enfin même poids pour largeur/projection). Tous les scores par cellule dans JSON, cette moyenne descriptive ne remplace pas les profils des observations.

| Modèle | DEV | HELD |
|---|---:|---:|
| Produit gaussien |.025926|.058310|
| Covariance complète |.025927|.058309|
| Covariance + dérive |.025938|.058370|
| Empirique préfixe, même lag |.006773|.006871|

Le modèle empirique bat les trois gaussiens sur **14/15** cellules HELD, contre 8/15 DEV. L'apport de la covariance à la MAE HELD est au plus 0,0000192 par cellule; celui de la dérive au plus 0,000308. Dans ces conditions, l'inadéquation de l'extrapolation du transport à partir d'un seul retard a bien plus d'importance que la correction des corrélations linéaires. Toutefois, les variations de mobilité, de structure de bruit, de diffusion et de confinement ne sont pas isolées. La meilleure lecture du résultat est donc **qualification C8/C9 de l'échelle et acquisition C10**, non validation de la théorie physique ou d'une nouvelle classe.

## Contrôle numérique et rejeu
R0 D2 : quadrature déterministe 16/24 nœuds par dimension, 38 avertissements (écart absolu >10^-6). R1 uniquement numérique : bornes standardisées tronquées à ±9 (masse de queue normale marginale négligeable ≤ 2qΦ(-9)) et 32/48 nœuds. Aucune modification des seuils, ni grilles, ni données, ni agrégation. Zéro avertissement R1; MAE longs corrigés d'au plus 3,35×10^-15, toutes les gardes identiques. R0 maintenu. 1491 assertions pour chaque version et rejeu R1 exact. Contrôles numériques ne certifient pas les hypothèses gaussiennes ou l'horloge.

Depuis le répertoire : `python fetch.py /chemin/source`, puis `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python analyse_D2_R1.py /chemin/source resultat.json` ; R0 via `analyse_D2.py`. Le script et le manifeste ne republient aucune source brute.

### Diagnostic complémentaire : moments de retour sur bandes dyadiques
Après calcul D2 et avant calcul de cette annexe, liste fixée q=0, 1/2, 1, 2. Approximation de M_q(b,2b)=∫ t^q p(t)dt par trapèze aux deux seules extrémités, bandes 0,16–0,32, 0,32–0,64, 0,64–1,28 s, rapports bande suivante/précédente. Une puissance idéale p∝t^{-D/2} donne un rapport 2^{q+1-D/2}, notamment 1 pour D=3, q=1/2. On applique ce calcul à la probabilité moyenne par date et non à une moyenne de rapports. Aucun profil XYZ HELD ne passe la garde complète sur quatre retards, à aucune largeur ; aucune conclusion de marginalité. L'intégration à deux points et la durée limitée ne certifient pas la loi asymptotique. Les ratios complets sont des diagnostics reproductibles exploratoires dans `moments_D2.json`, aucun choix de q après lecture et aucune nouvelle preuve.
