# S83-B — Retrait de tendance causal : expérience de falsification prospective
## Pré-DEV, aucune réserve consultée

**Question.** Est-ce qu'une décomposition brute/tendance/résidu améliore la
distinction d'un changement physique vrai par rapport à un changement
instrumental ? Ne pas confondre retrait de tendance et nouveau capteur.
La règle de décomposition et les classes restent des instruments
descriptifs ; une partie de la structure physique peut appartenir à la
tendance supprimée. Aucun changement du monolithe V3.2.7 (SHA-256
c4e57f77765be01bc916511a8594363372b2fee77524cb815d8f1f5c23a5bdd7).

**Décomposition causale figée.** À chaque emplacement t, estimer la droite
locale sur les 32 emplacements strictement antérieurs t−32,…,t−1. OLS
centrée ; autre option Theil–Sen, médiane de toutes les pentes de paires
et médiane des intercepts (poids égaux). Prédire tendance à t ;
résidu = x_t − tendance_t. Les deux tendances n'utilisent pas x_t.
Aucun ajustement global, filtre centré, anticipation ni interpolation.
Les premiers 32 points ne possèdent pas de tendance ; si t ou l'un
des 32 points précédents est absent, conserver le masque et les emplacements,
ne jamais comprimer les trous. Une batterie exige sa fenêtre commune
continue qualifiée ; sinon abstention. Pas de réduction d'information
cachée : tous les jeux principaux emploient exactement les mêmes
emplacements [32,112), [32,176), [32,240) — 80,144,208 valeurs et
même durée que les dérivées. La source comporte 272 points, dont aucun
point au-delà du support n'intervient dans ses caractéristiques. Les
acquisitions sont appariées, et non la fusion de faux capteurs indépendants.

**Données synthétiques avec vérité physique indépendante** :
- PH_level, PH_trend, PH_variance : changement de niveau, pente ou échelle
  d'une variable latente physique, à une date programmée.
- PH_slow : passage AR(1) court→lent, avec variance d'innovation ajustée ;
  témoin de ralentissement, pas preuve d'une bifurcation.
- PH_dynamic : oscillation → carte tent avec expansion positive,
  dispositif contrôlé (pas exposant Lyapunov mesuré et certifié).
- INST_level, INST_trend, INST_gain : exactement les mêmes modèles
  d'observation que les homologues physiques, mais changement situé dans
  l'instrument, variable latente inchangée. Des données seules ne
  distinguent pas en général ces explications. Les familles sont des
  vérités du générateur, jamais des caractéristiques fournies au modèle.
- NULL : stationary AR/IID/harmonic noisy with fixed parameters.
Transitions DEV 64,130,195 ; HELD 80,150,220. Au HELD, nouvelles graines,
nouveaux paramètres de base AR, amplitude ou gain, forme de pente
courbe plutôt que linéaire, et carte skew tent différente. Aucune donnée
réelle ni étiquetage déduit de TLog.

**Plan.** 9 familles ×12 réplications = 108 DEV et 108 HELD
groupes indépendants. 24 DEV nul, 48 CAL nul, 64 HELD nul stationnaires
(mixture i.i.d/AR/oscillateur bruité). 48 CAL négatif supplémentaires
(INST_level, INST_trend, INST_gain, NULL) pour calibrer les seuils
opérationnels ; 24 alias pairs held structurellement distincts des
groupes principaux : deux mécanismes opposés produisent exactement
le même flux observé, aucun double comptage statistique. Six
contrôles de lacunes et invariance aux suffixes en plus, non considérés
comme groupes de validation. Graines PCG64 disjointes DEV 831100,
DEV-null 831200, CAL-null 831300, CAL-NEG 831400, HELD 831900,
HELD-null 831990, alias 832100, checks 832400. Chaque groupe possède
des sous-graines pour latent vs perturbation. Gel PROTOCOL et source
avant DEV, puis tous les modèles/thresholds et calibration nul avant
HELD ; attendre preuve de sauvegarde distante exacte/GO.

**Batteries.** Sur les cinq représentations raw/OLS_trend/OLS_residual/
robust_trend/robust_residual, 29 valeurs F3 qualifiées chaque support
chronologique ; support exact, unité, estimand, statut, dépendances et
champs non estimables conservés. La normalisation interne du moteur ne
transforme pas les grandeurs brutes en dimensions physiques. Aucun
d moyen des ancres. Les simples caractéristiques (mean, std, niveau
et variance premiers/derniers segments, slope, amplitudes, ACF, puissance
spectrale et différenciation) utilisent les mêmes supports ; la
décomposition reste explicitement déclarée. H4 = familles originales
C1–C4 ; H8 = C1 confinement descriptif (range/end/return),
C2 saturation-rugosité (H4 C1), C3 transition (H4 C2 + contrastes simples),
C4 ralentissement-réponse (ACF/power), C5 complexité (H4 C3 +
échantillonnage/largeur multifractale), C6 MaxLyapunov proxy,
C7 null rank et max, C8 observabilité compte des champs et support.
Aucun rôle physique validé. Inclure les observables simples dans tous
les comparateurs pour ne pas donner un budget additionnel artificiel.
Les familles typées sont toutes celles des shared_source F3 constatées,
pas d'agrégation en dimension.

**C7.** Même opérateur de décomposition (y compris warmup et support)
sur DEV/CAL/HELD nuls. DEV-nul centre/échelle IQR des champs numériques
sur chaque vue/horizon ; pas de score sur dispersion insuffisante,
absence distincte. CAL-nul indépendant ; p rang = (1+#{S_cal≥S})/(1+Ncal).
Score global = maximum absolu normalisé sur cinq vues, trois horizons
et champs éligibles; rang global préfixé .05. Aucun appel de nul
universel. Rapporter sous-familles et couverture.

**Prédictions.** Cible binaire indépendante = changement physique
débuté avant l'emplacement de fin de l'horizon cible (111/175/239
inclus) ; les alarmes instrumentales ne sont pas positives.
Neuf combinaisons support/cible : traiter celles dont la cible est
passée comme reconnaissance rétrospective, diagonales comme détection,
cibles plus tardives comme prévisions. Aucun futur dans les features.
Logistique L2 C=.3 fixée, standardisation robuste et masques DEV-only,
bornage des z explicite à ±20, dispersion minimale, pas de réajustement.
Sur les 5 vues : simple et simple+29. Paires OLS et robuste (tendance+
résidu séparés), simple et +29 ; triple raw+robuste pair, +29.
Primary h=meso/cible meso : toutes vues/paires, H4/H8 pour raw et
robuste paire, chaque champ ajouté/retiré individuellement, chaque
classe et famille vraie add/retract, paires H4/H8. Neuf horizons :
raw simple, raw+29, OLS résidu+29, robuste résidu+29, OLS paire+29,
robuste paire+29, H8 robuste paire et H8 raw. Les modèles/calibration
sont exportés comme chiffres transparents, sans pickle. Toute
ablation individuelle non primaire est descriptive.
Seuils des modèles primaires : calibrer sur 48 CAL groupes négatifs
stationnaires/instrumentaux, rang conforme à α=.10 (seuil =
ordre statistique ceil(.90*(N+1)) borné par +∞ si hors support,
alerte strictement > seuil). Calcul cible sur meso uniquement.
Évaluer FPR et couverture, TPR, Brier et IC par groupe, pas par point.
Aliasing impossible à lever dans un seul canal : mêmes prédictions
devront être vérifiées sur vues opposées.

**Portes préfixées** : gains Brier comparateur − candidat,
bootstrap apparié 5000, CI95 percentile, permutation de signe 9999,
Holm sur cinq portes d'efficacité. Correction α .05, marge et IC inf>0;
couverture des groupes ≥.9. Toute adoption exige réplication physique.
- G1 raw+29 vs raw simple, gain ≥.01.
- G2 robuste résidu+29 vs raw+29, gain ≥.01 et non dégradation
  sur PH_trend déjà survenu au meso.
- G3 robuste paire+29 vs robuste résidu+29, gain ≥.01 sur PH_level
  et PH_trend déjà survenus au meso ; doit être positif dans les deux.
- G4 robuste paire+29 vs raw+29 sur tous groupes, gain ≥.01 et non
  dégradation sur transitions physiques de niveau/pente.
- G5 OLS paire+29 vs raw+29 tous groupes, gain ≥.01.
- G6 opérationnel robuste résidu+29 vs raw+29 : sur vérités
  INST_trend déjà survenues, FPR baisse ≥.10 avec couverture ≥.9;
  sur toutes transitions PH déjà survenues, TPR baisse max .05,
  et Wilson supérieur FPR globale ≤.20. Cette porte descriptive à
  seuil calibré distinct ne compte pas parmi permutations.
- G7 contrôle C7 nul global : Wilson95 supérieur FPR≤.10, couverture≥.9.
- Contrôles structurels : restitution raw=trend+resid (tolérance
  relative 2e-15), invariance du préfixe, traduction/affinité et
  trous non compactés, alias pair toutes prédictions identiques.
  Ce ne sont pas des gains d'efficacité.
Évaluer atténuation de pente observable (± sign) après intervention
commune pour PH_trend/INST_trend ; ne jamais déduire la nature
physique de l'atténuation. Rapporter réserve toutes familles,
neuf orientations, interactions et résultats négatifs.

**Reproductibilité :** code et gel SHA pré/post, DEV/HELD exact replay,
audit indépendant des transformations, seuils, prédictions et portes,
figure PNG+SVG. V3.2.7 gelé. Pas de promotion automatique d'une nouvelle
version à partir de ce banc synthétique.
