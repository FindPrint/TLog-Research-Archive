# S70-V — Audit indépendant du registre et des comparaisons

Source V3.2.5 vérifiée SHA-256 `e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc`. Audit statique AST en lecture seule, sans changement du monolithe ni consultation de résultats réservés. Rejeu : `python registry_audit.py chemin/vers/monolithe.py`. Le JSON associé conserve les gardes, supports, normalisations, dépendances et types de grandeur natifs, plus les différences F3 lues dans le code.

## Inventaire et théorie

Le texte original comporte 7 entrées C1, 7 C2, 7 C3, 6 C4, soit 27 entrées conceptuelles (D₂ et Grassberger-Procaccia sont deux descriptions de la même famille). Le registre logiciel compte 7/5/6/11 = 29 champs, dont 28 numériques et 1 catégoriel. Il est partagé par construction entre native et F3. DANCo et homologie persistante sont des exclusions nommées non qualifiées ; Kolmogorov exact est non calculable en général, LZ76 est un témoin non dimensionnel. Les champs supplémentaires C4 sont des sorties diagnostiques, non de nouveaux estimateurs indépendants. Les classes C1–C4 sont des rôles instrumentaux inspirés de la théorie, pas des étiquettes de vérité physique. C4 est une référence, non l'affirmation d'une quatrième phase physique/distribution nulle. 

## Inventaire complet (estimand et support)

Les unités « sans dimension » n'impliquent jamais une même grandeur. La dernière colonne est une famille d'étude proposée, pas une autorisation de moyenner. Les métadonnées exhaustives sont dans REGISTRY.json.

| C | Champ | Type natif / unité | F3 : support/estimand distinct | Famille candidate |
|---|---|---|---|---|
|C1|Higuchi|curve_scaling_proxy / dimensionless|Higuchi graph length; kmax=max(6,min(32,n//8)), capped n//3, clipped [1,2]|curve_scaling|
|C1|Katz|curve_geometry_proxy / dimensionless|Same planar index-time path/diameter ratio; standardized series|curve_geometry|
|C1|Petrosian|sign_transition_proxy / dimensionless|Same sign-transition count with zeros removed; nominal n|sign_transition|
|C1|Sevcik|normalized_curve_geometry_proxy / dimensionless|Unit-square curve length; normalized inputs; near-zero span returns 1 primitive|curve_geometry|
|C1|BoxCounting|box_occupancy_slope_proxy / dimensionless|Unit-square occupied grid slope, grid max=min(64,n//4) subject to floor 8|curve_scaling|
|C1|DFA_Dim|conditional_fGn_fBm_dimension_proxy / dimensionless|DFA alpha -> H=alpha if 0<alpha<1 or alpha-1 if 1<alpha<2 else missing; d=2-H; no clamp|conditional_self_affinity|
|C1|PermutationEntropy|normalized_ordinal_entropy / dimensionless|Ordinal patterns order3 delay1, all n-2 motifs, normalized Shannon entropy|ordinal_entropy|
|C2|CorrelationD2|conditional_correlation_dimension / dimensionless|F3 finite-scale correlation slope; C2 cloud and original-slot Theiler correction, no embedding plateau|phase_measure_scaling|
|C2|InformationD1|embedding_entropy_box_slope_proxy / dimensionless|Mean local log probability vs 10 radii on C2 cloud; quantiles .05-.45, column standardized pairwise with Theiler; clipped slope|phase_measure_scaling|
|C2|TwoNN|conditional_local_intrinsic_dimension / dimensionless|C2 cloud, column-standardized distances, cap420, Theiler; trim ranks .1-.9; ratio guards|local_intrinsic_dimension|
|C2|VisibilityGraph|degree_tail_exponent_proxy / dimensionless|Natural visibility index graph cap180 vs native220; degree CCDF slope clipped .5..10|graph_degree_tail|
|C2|FisherInfo|histogram_fisher_proxy / dimensionless|16 bins, 4*sum squared adjacent sqrt probability differences|histogram_shape|
|C3|LevinaBickel|conditional_local_intrinsic_dimension / dimensionless|C3 cloud, dynamic k=min(10,max(4,V//10)), Theiler; s47 detail|local_intrinsic_dimension|
|C3|PCAIntrinsic95|component_count_at_95pct / components|Fractional count at 95% of standardized column energies via s46_bb_pca_detail|variance_component_count|
|C3|LocalPCA|median_local_component_count / components|C3 cloud; <=24 centers, k20 neighbors, local centered SVD median integer 95% counts|variance_component_count|
|C3|GraphDimension|graph_neighborhood_slope_proxy / dimensionless|C2 cloud cap140; radius=1.6 median neighbor distances; <=8 sources, h1..5|graph_growth|
|C3|MFA_Dim|partitioned_component_count / components|C2 cloud, quantile partition PC1 into3 then centered SVD 95% counts median|variance_component_count|
|C3|LZ76_Witness|normalized_binary_dictionary_complexity / dimensionless|Median binarization ties=1; normalized phrase count c*log2(n)/n|binary_dictionary_complexity|
|C4|SpectralBeta|spectral_slope_exponent / dimensionless|Hann FFT after mean removal; positive frequencies PSD>EPS, 5-85% slice; -loglog slope|spectral_slope|
|C4|SpectralR2|spectral_fit_quality / dimensionless|Same loglog fit, R²|spectral_fit_metadata|
|C4|SpectralDimension|conditional_fBm_spectral_dimension_proxy / dimensionless|(5-beta)/2 only if 1<=beta<=3 and R²>=.5|conditional_self_affinity|
|C4|SpectralDimensionBruteInfo|algebraic_spectral_transform_not_physical / dimensionless|(5-beta)/2 unrestricted finite beta|spectral_fit_metadata|
|C4|SpectralRegime|spectral_fit_category / categorical|Two labels powerlaw_fbm/nonqualified_spectrum from beta/R² if preflight OK|spectral_fit_metadata|
|C4|Hurst|conditional_memory_exponent / dimensionless|2-DFA_Dim; no RS fallback|conditional_self_affinity|
|C4|HurstRS_Raw|rescaled_range_exponent / dimensionless|R/S 9 geometric scales, full segments, centered cumrange/sd|rescaled_range|
|C4|SampleEn|sample_entropy / nats|m2; stride ceil(n/320) if n>320 (not native prefix); .2 sd of retained series; no Theiler; zero A gets pseudo .5/B|template_entropy|
|C4|MaxLyapunov|local_log_separation_slope_proxy / per_sample_step|Rosenstein C3-derived m<=5/tau, Theiler≈.618*m*tau; neighbor prefix cap240, <=12 forward steps|local_growth|
|C4|MultifractalDeltaAlpha|mfdfa_width_proxy / dimensionless|MFDFA 6 q in [-3,-2,-1,1,2,3], 8 w, residual variance floor 1e-12; >=4 q; width alpha|multifractal_shape|
|C4|SingularityFmax|mfdfa_peak_proxy / dimensionless|Same q/hq/alpha as width; max f(alpha)|multifractal_shape|


## Règles de comparabilité

1. **Géométrie de courbe** : Higuchi, BoxCounting, Katz et Sevcik sont des proxys distincts (rugosité ou occupation/longueur). Comparer résidus calibrés à support/cadence/échelles identiques ; aucune moyenne dimension physique automatique. Petrosian est un proxy de changements de signe et non de géométrie indépendante. 
2. **Mesure intrinsèque locale** : TwoNN et Levina–Bickel ont la meilleure justification de comparaison dimensionnelle conditionnelle, mais seulement si le même nuage, la même métrique, la même plage, la même densité et l'exclusion temporelle sont contrôlés. La batterie native utilise des m différents, F3 C2/C3 aussi potentiellement ; leurs estimateurs et gardes diffèrent. D1 et D2 sont des dimensions généralisées distinctes, même si un monofractal homogène offre une hypothèse d'égalité. Un multifractal n'exige pas D1=D2. La D2 native est un plateau conditionnel ; la pente finie F3 n'est pas équivalente. D1 native est l'entropie de cases, F3 est une pente de masse moyenne locale.
3. **Composantes de variance** : PCA95, LocalPCA, MFA sont des comptes de composantes globaux/locaux/partitionnés. L'échelle F3 globale est fractionnaire et standardisée colonne par colonne. Les différences peuvent refléter la géométrie locale et la définition des sous-populations, non une contradiction entre estimations de même grandeur. 
4. **Auto-affinité conditionnelle** : DFA dimension, Hurst DFA et dimension spectrale conditionnelle ne deviennent comparables que sous hypothèses fGn/fBm explicites, support et fit valides. Hurst R/S est témoin séparé. 
5. **Graphes** : pente de queue degré et croissance BFS sont deux estimands, pas un sous-groupe dimensionnel homogène. Entropie ordinale normalisée, SampleEn en nats, Fisher histogramme et LZ76 normalisée sont quatre témoins hétérogènes. Pente locale de Lyapunov par pas ne fournit le taux physique qu'avec horloge déclarée et validité scientifique ; aucune comparaison directe avec dimension ou entropie.
6. **Spectre** : β, R², dimension brute et conditionnelle, catégorie sont une seule famille de fit. Traiter R² comme qualité, catégorie comme catégorie (pas de numéro ordinal ni d), jamais cinq voix indépendantes. MFDFA largeur et maximum viennent du même fit, restent des quantités distinctes.

## Dépendances et garde-fous d'ablation

- Hurst=2−DFA_Dim lorsque DFA disponible en natif, sinon repli HurstRS_Raw ; F3 Hurst=2−DFA_Dim sans repli. En C1↔C4, une association parfaite peut n'être que cette identité.
- SpectralDimensionBruteInfo=(5−SpectralBeta)/2 exactement si disponible ; SpectralDimension est égale à cette valeur seulement si la porte de loi de puissance est ouverte. SpectralRegime est déterminé par le fit ; R² en exprime la qualité. Séparer « absent », « rejeté par porte », « zéro mesuré » et « catégorie ». Ne pas imputer H puis d en deux preuves.
- MultifractalDeltaAlpha et SingularityFmax partagent q, échelles, hq, alpha. Pas une identité scalaire mais une provenance commune.
- Tests d'ajout ET retrait des champs individuels, des classes, puis des blocs de source (DFA, spectre, MFDFA, etc.), avec budgets communs et une variable représentante par identité. Les contrôles de taille aléatoire doivent conserver masques, redondances et chemins du fit. Le nombre brut de champs ou de paires n'est pas un nombre de mesures indépendantes.
- Préserver le support exact par champ : préfixe SampleEn natif max400 mais F3 sous-échantillonne sur tout horizon max320 et gère A=0 autrement ; visibilité 220 vs180 ; D2 cap/nuage/support nuls et observés à déclarer. Une fenêtre n'est pas un n indépendant et la pré-normalisation globale peut dépendre de points hors support local. Pas d'agrégation masquant une absence.
- Le T_log théorique (d−4)ln(n) ne s'applique qu'à un d explicitement admissible, interprété comme proxy conditionnel ; jamais à chaque valeur brute dimensionless. Pour n>1, signe identique à d−4. Tester n physique, durée, cadence, fenêtre et référence indépendamment.

## Orientation et ordre

Pour quatre classes distinctes: 12 paires orientées, 24 triplets et 24 quadruplets ordonnés (contre 6/4/1 ensembles non orientés). Pour 29 champs distincts: 812 paires, 21 924 triplets, 570 024 quadruplets. Avec trois horizons source/cible, les paires orientées deviennent 7 308 cellules (plus 261 auto-relations si autorisées, explicitement distinctes). Si on exclut la catégorie des mesures numériques, 756 paires numériques. Ces nombres sont des cellules de design, pas des preuves.

Une permutation de variables dans une statistique symétrique n'est pas une nouvelle mesure. Une relation orientée requiert une définition source→cible conditionnelle, prospective, ou une mesure asymétrique ; une interaction à ordre 3/4 doit être comparée à un modèle contenant les ordres inférieurs, avec un nul adapté. Une chaîne A→B→C est un chemin indirect hypothétique, non une médiation prouvée sans interventions/mesure des confondeurs. L'inversion doit être calculée avec horizons et supports appariés; les 9 combinaisons court/moyen/long sont des tests distincts, et une cible future n'entre jamais dans les caractéristiques initiales. Agréger les comparaisons au niveau de groupe latent indépendant, pas au niveau des centaines de cellules corrélées. Évaluer multiplicité globale et par famille avec seuils figés ; le manque de contrôle indépendant limite les affirmations.

Ce registre n'est pas une nouvelle validation scientifique, ne prescrit pas une recalibration post-réserve, et ne change aucune formule de V3.2.5.
