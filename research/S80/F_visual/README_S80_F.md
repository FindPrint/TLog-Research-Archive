# S80-F — Prototype de visualisation multi-échelle (lecture seule)

**Statut :** outil expérimental extérieur au monolithe ; aucun changement de V3.2.5 active ni de V3.2.6 candidate, aucune modification des portes d'adoption S80. Aucune réserve HELD ouverte pour ce volet. Les figures ne constituent ni un classificateur, ni une preuve de causalité, ni une validation physique.

## Figures produites (PNG et SVG)

| Figure | Échelle / lecture | Provenance |
|---|---|---|
| A_boundary | Micro : nombre de points réellement retenus près de 420, sensibilité de Levina–Bickel à l'inversion de l'ordre | Tous les 40 groupes A DEV, 419/420/421/422/768 points ; chaque trait est un groupe, aucun moyennage |
| B_scale | Macro : pentes logarithmiques locales par observable, différence signée et intégrale cumulative, comparaison au log-ratio observé | Premier groupe B DEV (seed 8002000) ; seulement les six mesures de support ; les mesures cibles indépendantes ne figurent pas |
| C_signed, C_conditional | Méso : carte des 29 champs par fenêtres 64/128/256, différence standardisée B−A et résidu conditionnel orienté B prédit depuis A et contexte | Premier groupe C DEV, premier cas ; transformation exacte par le fit DEV conservé. 78/87 et 77/87 cellules disponibles, respectivement. Gris = non disponible. |
| D_flow | Macro : contraste mesuré du log-couplage et estimation locale indépendante de x² ± une erreur standard Monte Carlo | Premier groupe DEV par famille weak/finite et dimension spatiale stipulée D=2…6 ; 10 groupes, pas de vérité ou de famille HELD |
| fixture_ordered | Méso/micro : série brute, couples adjacents, pic spectral fenêtré ; lacunes visibles | Signal synthétique de démonstration (pas de résultat scientifique) |
| fixture_unordered | Micro : support géométrique 2D retenu, arêtes de plus proche voisin, histogramme de distance | Anneau synthétique 768 points, cap 420, sélection canonique reproductible ; pas de dimension ou d'ordre temporel inféré |
| Apercu_S80_F_DEV | Aperçu français des trois lectures A/B/D | Même sélection DEV, pour lecture sur téléphone |

La figure A met en évidence la discontinuité de support : 420 observations retenues à n=420, puis seulement 211 à n=421 pour la sélection historique ; la méthode canonique de **S80-A** conserve 420. Le tracé utilise une abscisse catégorique indiquant les budgets exacts, et ne doit pas être lu comme une interpolation. Cette méthode scientifique (tri par empreinte de contenu) est différente de la sélection graphique et de S80-E (tri canonique puis tirage par rang). Aucun gain métrologique transféré par assimilation.

B expose explicitement une différence entre l'intégrale trapézoïdale de deux pentes mesurées et la différence des log-ratios mesurés. Les canaux sont indépendants et bruités ; leur désaccord ne doit pas être corrigé silencieusement ni interprété comme une phase. D montre le contraste du couplage même lorsque le terme canonique D−4 est nul. Il s'agit d'une **simulation contrôlée de flot inspirée du RG**, pas d'un laboratoire ni d'une preuve de théorie universelle.

C représente des contrastes standardisés **par champ** et fenêtres, sans moyenne d'ancres. La standardisation appartient au protocole C, les valeurs ne sont pas des unités physiques communes. *SpectralRegime* est une catégorie codée selon ce protocole (powerlaw_fbm = 1, nonqualified_spectrum = 0, autres = indisponibles), non une dimension. Un zéro standardisé peut notamment venir d'un champ inactif dans le fit. Les couleurs indiquent uniquement le signe et l'amplitude de la transformation affichée, pas des régimes ; les deux palettes sont mises à l'échelle de leur propre carte, donc les couleurs ne sont pas directement comparables. C8 est le statut de qualification par sonde effectivement fourni par C (sur ce cas vrai) ; C7 n'est pas calculé ici. Ni C7 ni C8 ne sont inventés par le visualiseur.

## Exporteur réutilisable

Dépendances de dessin facultatives, **hors monolithe** : Python, NumPy, Matplotlib. Pillow est utilisé uniquement par l'audit des PNG. Les entrées de campagne compactes sont livrées en JSON. Les fichiers sources, leurs empreintes SHA-256 et la recette d'extraction sont fournis.

Commande :
```bash
python visualize.py gallery/fixture_ordered_input.json nouvelle_figure
python visualize.py gallery/fixture_unordered_input.json nouveau_nuage
python visualize.py inputs/B_scale.json tension
python visualize.py inputs/C_signed.json contrastes
```
Chaque commande produit `.png`, `.svg`, `.json` strict (diagnostics et empreinte de l'entrée). Aucun écrasement d'entrée ni de sortie existante. Tous les modes exigent `source`, `units`, `interpretation: DESCRIPTIVE_ONLY`, `order`. Les exemples sont les spécifications exécutables.

- **ordered** : `t` strictement croissant, `time_unit`, `values` (null explicite accepté), `windows` et `step`. Les fenêtres terminées à une observation contiennent uniquement les observations précédentes et cette observation. Le pic spectral est descriptif, calculé seulement pour les fenêtres entièrement finies et régulières (tolérance relative 1e-9 sur les pas). Une fenêtre manquante, irrégulière ou constante ne devient pas un pic nul ; la croix graphique sur la ligne de base signifie indisponible. Les couples adjacents ne signifient pas délai physique constant en cadence irrégulière. Aucun comblement de lacune.
- **unordered** : tableau 2D explicitement choisi, axes dans une unité commune, pas de projection automatique ni chronologie ; distances euclidiennes brutes sur support retenu. Tri canonique lexicographique / PCG64 sur les rangs sans remise ; conservation des répétitions, statut de dimension effective absent. La sélection n'est pas une preuve d'observations indépendantes. Les arêtes sont des voisins locaux, pas une trajectoire, et le tirage illustratif n'est pas l'algorithme scientifique A.
- **scale** : `L` croissant positif, `local`, `reference`, option `log_Q_over_R`, unité *dimensionless* et quantité obligatoire *d_log_Q_d_log_L*. Intégration trapézoïdale dans log L, propagation des lacunes ; absence de mesure ou d'incertitude ne crée aucun verdict.
- **fields** : matrice de contrastes standardisés signés, lignes/colonnes nommées et statut de chaque cellule. N'affiche que les cellules qualifiées AVAILABLE ; ne standardise pas les champs bruts et ne mélange pas des grandeurs incompatibles.

L'export exige une déclaration d'unités, pas une vérification métrologique de leur vérité ; les coordonnées et mesures numériques sont des valeurs binary64 après décodage JSON. Les entiers reçus qui perdraient leur précision sont refusés ; les décimaux JSON déjà arrondis ne peuvent être reconstruits. Les très grandes entrées peuvent être coûteuses ; le nuage retenu est limité à 2048 pour le calcul de toutes les distances, le nombre de points disponibles affichés n'est pas limité. Pas de calibration de détecteur, d'estimation de Récurrence Quantification Analysis, de qualification indépendante de C7/C8 ou de classification de régimes dans ce prototype.

## Rejeu et tests

```bash
python gallery.py --out nouveau_dossier
python audit.py
```

`gallery.py` utilise les entrées compactes de la présente archive, sans moteur ni accès réseau. Les données extraites sont traçables aux empreintes déclarées dans `inputs/sources.json`. Dans l'arborescence originale des campagnes S80, `extract_dev.py --out nouvelles_entrees` reconstruit ces entrées depuis les seules observations DEV et le fit C conservé ; il importe la transformation C, pas un modèle entraîné ici. Les sorties de l'analyse visuelle ne sont pas injectées dans une campagne confirmatoire.

86 contrôles logiciels indépendants réussis : identité après inversion et permutation du nuage, support et répétitions, entrées invalides, lacunes et cadence, intégrale indépendante, masquage, collage de fichiers interdit, CLI, intégrité PNG/SVG, rejeu complet à l'octet près dans l'environnement courant. Identité d'image inter-version Matplotlib/FreeType ou inter-plateforme non démontrée. Inspection visuelle des huit figures : aucune collision visible des titres, axes ou légendes. Les figures, sources, extraits, résultats des tests et manifeste d'empreintes sont joints.

## Proposition S81 : imagerie et information indépendante

Un graphique calculé à partir de X (avec paramètres de dessin D fixes) est (V=f(X,D)), donc (I(Y;V\mid X,D)=0). Le graphique peut faciliter la reconnaissance de forme, la compréhension humaine ou la généralisation d'un modèle à capacité finie, **pas ajouter d'observation indépendante**. À l'inverse, une image mesurée avec un instrument indépendant peut apporter une information conditionnelle à X, au même titre qu'un canal physique indépendant.

Protocole prospectif distinct, à geler avant toute réserve : données observées brutes X seules ; X + 29 champs qualifiés ; X + image déterministe de X ; image déterministe seule ; X + image instrumentale indépendante ; X + canal redondant de même coût d'acquisition ; X + image contrôlée (permutée par groupe, masquée ou bruitée selon les nuls annoncés). Comparer également une compression brute de capacité équivalente et des modèles équivalents en taille/calcul ; budgets temporels, d'acquisition et de résolution explicites. Les fenêtres d'imagerie doivent finir au moment disponible ; axes, légendes, couleurs, métadonnées, nom de fichier, marqueurs de classe, événements futurs et cibles ne doivent pas révéler les labels. Les graphiques de résultats portant une vérité HELD seraient exclusivement descriptifs après gel, jamais entrées d'inférence.

Prévoir des groupes indépendants par domaine et réserve d'acquisition séparée, plusieurs graines appariées, erreurs et Brier/log-loss, couverture/risque d'abstention, faux positifs globaux sous nuls, calibration, incertitude groupée et comparaison des représentations à capacité égale. Tester les changements de cadence, fenêtre, ordre, unités et rendu (couleurs, résolution, marges) : un gain qui disparaît au changement de style graphique n'est pas une nouvelle propriété physique. Publier les échecs et les exclusions, sans faire de moyenne entre dimensions incommensurables. S81 ne doit pas être annoncé comme exécuté par les seuls résultats S80-F.
