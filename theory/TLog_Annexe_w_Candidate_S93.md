# Annexe candidate — W : axes, support et géométrie des mesures

Statut : proposition mathématique et métrologique à falsifier. Ne remplace pas le texte original ni H8. TLog original pour n>1 : (T_{\log}(n,d)=(d-4)\ln n). La référence 4 demeure une hypothèse; jamais réajustée implicitement.

## 1. Distinguer plusieurs objets portant le nom w

- **w_obs** : taille de fenêtre causale, en observations, avec durée/étendue physique déclarée séparément. Un index n'est pas une unité physique. Pour l'estimateur j et la représentation a, conserver d_j(a,w_obs), son estimand, son statut, son incertitude et le support effectif. Ne pas traiter les 29 sorties comme des dimensions commensurables.
- **w_scale** : rapport d'échelles b2/b1 de même grandeur et unité. Seule l'échelle relative est sans dimension. Sur un axe déclaré de longueur b, `T_scale=(d-r)ln(b2/b1)` est un modèle distinct du T_log à n = nombre de lignes. Si ce dernier avait déjà le sens de rapport physique, c'est le même cas mathématique.
- **w_i = Δln b_i** : mesure des intervalles d'échelle; permet une quadrature non arbitraire. Lorsqu'une observable positive Q possède un exposant local compatible, d_i = Δln Q/Δln b_i, et R une référence du même estimand, T_i = Δln(Q/R). Les T_i sont additifs même sur une grille irrégulière. Une dimension de nuage estimée localement n'est pas automatiquement cet exposant.
- **w_geo** : éventuels poids géométriques de redondance ou stabilité, calculés à partir d'un ensemble de référence indépendant, sans cible. Un vecteur non négatif entre flux ne doit pas remplacer le vecteur signé des 29 sorties; un poids nul ne justifie pas de supprimer une mesure. Poids déterministes n'ajoutent aucune information indépendante à leurs entrées. L'invariance de PCA à une rotation de base ne signifie pas invariance de ses coordonnées, ni invariance à duplication ou changement d'unités des capteurs.
- **w_info, w_cov, w_rank** : taille effective spécifique à l'estimand, couverture du support, rang d'observation sous convention métrologique. Ce sont des qualifications C8. La taille effective d'une moyenne n'est pas celle d'une entropie ou d'une dimension. La couverture complète n'identifie pas une projection cachée; le rang des capteurs ne mesure pas nécessairement la dimension physique. Une répétition ne doit pas se transformer en nouvelle acquisition indépendante.
- **w_unc** : largeur d'incertitude (IC ou ensemble de valeurs admissibles) sur une quantité déclarée. À n>1 et r fixé, l'intervalle [d_min,d_max] se transporte exactement par multiplication de ses extrémités décalées par r avec ln n. Respecter la covariance lorsque n ou r sont estimés simultanément. Ne pas traduire une incertitude par un coefficient qui écrase mécaniquement le signal.
- **w_coupling** : observable d'un couplage, d'une perturbation ou d'un flux d'énergie, rendue sans unité par une référence physique déclarée. Seulement si elle est mesurée indépendamment avec un contrat explicite et si le modèle de flot passe des contrôles hors échantillon. Pas un paramètre universel supplémentaire; ne pas inférer la causalité d'une seule chronologie.

## 2. Décomposition sans moyenne inter-ancres

Sur la même voie d'estimation, conserver:
- les points d'échelle et les intervalles de support;
- chaque T_i avec son signe et son statut;
- T+ = somme des max(T_i,0), T− = somme des min(T_i,0), T_net = T+ + T−;
- la variation absolue T+ − T− comme diagnostic descriptif, pas preuve de transition et pas indépendante des données.

Les trajectoires de signes distincts, les annulations et les ordres de passage doivent rester visibles. Les sommes par intervalles d'une même grandeur sont différentes d'une moyenne de mesures hétérogènes. Une interpolation ou une subdivision n'invente pas de résolution. Si le support est lacunaire ou si un estimand est non estimable, la valeur locale ne doit pas devenir zéro.

## 3. Contrat universel, pas loi imposée

Le contrat peut fonctionner pour des données linéaires/non linéaires, des axes transversaux ou temporels et des champs C1–C8, mais chaque grandeur doit être déclarée. C1 et C4 exigent des observables physiques adaptées lorsqu'on veut conclure sur confinement ou ralentissement; C7 choisit et qualifie les nuls; C8 observe la qualité et les limites, pas la vérité cachée. Les familles historiques restent inchangées. Conserver n, w_obs, w_scale, d déclaré, d estimé, référence 4, référence calibrée, statut(s), orientation et ensemble des supports. Le n_eff est une lecture supplémentaire, jamais substitution silencieuse.

## 4. Critères avant intégration

Utilité marginale par rapport aux variables brutes à coût égal; stabilité sur groupes et mécanismes nouveaux; même taux de couverture et mêmes nuls; insensibilité aux transformations considérées comme instrumentales et sensibilité aux vraies interventions. Contrôler d seul, d et n, d et w, et w seul. À w scalaire positif constant, T_log multipliée ne change pas le signe ou les rangs. Un w additif déplacerait la référence et impose une nouvelle hypothèse. Même une valeur sans unité n'est pas nécessairement une observable physique universelle.
