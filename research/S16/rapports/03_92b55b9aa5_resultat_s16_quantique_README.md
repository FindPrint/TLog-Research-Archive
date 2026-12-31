# S16 Quantum — impulsion physique, dérive soutenue et erreur d'observation

## Question et plan
Une rupture de profil est-elle une structure du système latent ou un artefact de l'instrument? Modèle transverse d'Ising à bords ouverts H=−Σ ZZ−gΣ X, J=1, ħ=1. État initial fondamental à g0=1.8, tailles DEV L6/L8, HELD L10/L12 avec amplitude de perturbation physique tenue à part (g cible .8 versus .95). Deux évolutions de base: g=1.8 stationnaire, ou quench initial intra-phase g=1.25. À t=7.5, impulsion physique temporaire jusqu'à t=12 ou changement soutenu jusqu'à la fin; comparaison même durée avec erreur artificielle d'instrument (gain multiplicatif 1.25 ou bruit gaussien additif .12 sur quatre canaux, même réalisation bruit pulse/soutenu). Les erreurs d'instrument n'altèrent jamais le système latent. Ce sont des expériences numériques, non du bruit de tirs réel ni une transition de phase démontrée par un quench.

56 dossiers (8 groupes taille/base ×7 conditions), 257 instants communs entre 0 et24, dt=.09375; Mx, ZZ_nn, Mz², ZZ_end observés simultanément, état latent exact conservé séparément (mêmes quatre observables + retour, entropie demi-chaîne, énergie, norme). L'énergie n'est pas une feature observée. Contrôles physiques: 24 évolutions latentes effectivement intégrées par exponentielle creuse par morceaux, erreur norme ≤6.38×10⁻¹³, variation d'énergie intra-segment ≤1.05×10⁻¹¹, résidu initial ≤1.15×10⁻¹⁰. Les sauts d'énergie aux changements de H sont physiques et exclus du test de conservation intra-segment. Tous les états sont appariés avant intervention. Pas de pseudo-causalité depuis axes de contrôle triés.

## Comparateurs physiques et temporels
Les vérités sont l'intervention Hamiltonienne et les observables latentes exactes; ni Tlog ni classe ne définissent une phase. Les métriques du comparateur simple (physical_metrics.json) donnent moyenne signée, RMS, amplitude max par segment, premier/dernier échantillon dépassant .05, occupation fractionnaire des échantillons et persistance tardive/pendant. Le nombre de cellules d'échantillon×dt n'est pas une durée exacte et un dépassement peut être discontinu. La baseline appariée idéale est disponible dans la simulation mais pas présumée en situation réelle. Le comparateur non apparié prend la moyenne pré-intervention, et peut confondre dérive intra-phase et intervention. La projection scalaire sur trace baseline teste résidu de gain commun, non une mesure universelle de fiabilité. Une impulsion physique peut laisser une réponse après retour de H; la durée de l'intervention n'est pas celle de la réponse.

Sur ce banc primaire, tous les cinq scores simples (amplitude RMS appariée pendant/post/tard, RMS non appariée pendant, résidu de gain pendant) atteignent AUROC=1 sur physique vs instrument, séparément pulse et soutenu, en DEV et en HELD (4 dossiers physiques vs8 instrument par rôle/type, seulement quatre groupes physiques par rôle, simulations apparentées). Le banc est donc **facile et sans marge de supériorité**, aucune revendication de gain pour batterie/Tlog. Les amplitudes fixes ont produit une séparation forte; le stress secondaire est explicitement post-observation, non une confirmation.

## Pipeline natif et profils
Le moteur exact est lu de ../frozen.py (SHA conservé), préfixe avant V25_PAYLOADS, aucune modification des fonctions. Quatre fenêtres 48 points: pré [32,80), pendant [80,128), post [128,176), tard [208,256). Mx et ZZ_nn: batterie native 29 champs (28 numériques et SpectralRegime catégoriel distinct), quatre tests, statuts NA conservés. Valeurs exactes identiques dédupliquées par octets dans le même rôle/flux, mapping intégral, afin de ne pas compter les mêmes segments comme mesures supplémentaires. Fenêtres ne sont pas indépendantes. Les axes physiques sont 12 directions ordonnées entre quatre flux, sur série entière et quatre segments, global maxsep natif, local sur série entière. Les axes de classes sont des différences signées de profil sur quatre segments (pas scanner temporel à quatre points), direction et persistance seulement grossières.

La suppression native réelle d'un estimateur s'effectue en passant None pour son champ à _anchor_from_battery, puis recalcul de l'ancre exacte. Ce n'est pas un recalcul de la géométrie de l'estimateur; retrait d'un champ d'ancre directe rend l'ancre indisponible au lieu de remplacer la dimension. Comparaison des maxima de différences sur support commun après retrait, pertes de support explicitement listées. En parallèle profils standardisés exploratoires distincts, médiane/IQR par champ sur fenêtres uniques DEV uniquement (n≥4 et IQR>0), groupe de flux, classe médiane de ≥2 champs; pas de remplissage, scaler non réajusté HELD. C4 dimension spectrale native séparée de C4 profil. Les contrastes de ces profils ne sont pas des différences de dimension physique. Le seuil arbitraire d'une unité robuste sur changement de profil sert à délimiter premier segment dépassant, nombre de segments, persistance tard/pendant; pas de seuil p ni règle opérationnelle. Baseline appariée et pré simple sont documentées séparément. Cadence secondaire 24 points à horizon temporel identique par prise d'un point sur deux, pas transfert du scaler n48.

Voies1/2 strictes uniquement sous-banc préfixé Mx: pulse physique DEV stationnaire L6, pulse physique HELD intra L12, gain pulse HELD intra L12, pendant/post + témoin stationnaire pré. B_boot/B_iaaft/B_perm=3, stress désactivé, aucun IC robuste ni test complet de la théorie.

## Rejeu
Données, métadonnées, protocoles, checkpoints, scripts et journaux conservés. Python/NumPy/SciPy, BLAS monofil, deux workers. Depuis ce dossier avec ../frozen.py exact:
```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONWARNINGS=ignore
python simulate.py
python physical_summary.py
python analyse.py  # ou resume.py pour reprise équilibrée décrite
python profiles.py
python paired_class_summary.py
python audit.py
python replay.py
python stress.py  # facultatif: stress secondaire non exécuté dans cette livraison
```
analyse.py reprend les checkpoints; en copie dédiée supprimer les logs JSONL pour reprise intégrale fraîche. replay_protocol.json décrit la vérification bornée fixée avant résultats natifs complets; pas de prétention de rejeu intégral des strictes ou du banc physique. Pour analyses partielles, lire l'état final ci-dessous; un plan non terminé n'est pas un résultat. 

## État final et résultats négatifs
**254/254 fenêtres uniques et 464/464 mappings calculés**, incluant 240 fenêtres principales (120 DEV +120 HELD) et 14 fenêtres uniques cadence réduite (16 mappings). 4040/6720 champs numériques disponibles sur banque principale (2022 DEV, 2018 HELD); 689/960 diagnostics (343 DEV, 346 HELD); C4 dimension native calculable dans 1/120 DEV et 0/120 HELD, profil C4 exploratoire 92/120 dans chaque rôle. Scaler 22/28 champs utilisables par flux. 3360 véritables axes physiques, 2448 calculables, 912 indisponibles (par phase full=624/672, pré=336/672, pendant=528/672, post et tard=480/672 chacun). Les 7 voies strictes achevées : 1 pré stationnaire unresolved_resolution; 6 fenêtres résolues **sans plateau**, physique et gain confondus à ce verdict. Tlog V1 L6 pulse physique −12.386 pendant et −7.678 post; L12 intra pulse physique −9.376/−10.192, gain −8.037/−11.745. Aucun verdict de régime latent n'en découle.

Ablations natives 4040 suppressions effectivement recalculées (185 pertes de support; 639 changements du maximum des contrastes sur support commun). Ablations profils 4032 retraits (2240 changements du maximum, aucune perte de paire ici). Ces nombres concernent des champs liés, pas des unités statistiques indépendantes. La non-contribution ponctuelle à un maximum n'est pas une preuve de redondance universelle. Données détaillées par champ et rôle, pertes de support conservées.

Sur groupes HELD intra-phase (base1.25), différence absolue médiane entre profils de classe et baseline appariée (16 valeurs flux×classe×taille par condition/phase):
| condition | pendant | post | tard |
|---|---:|---:|---:|
| pulse physique | .342 | .262 | .084 |
| physique soutenu | .342 | .330 | .147 |
| gain pulse | 0 | 0 | 0 |
| gain soutenu | 0 | ~0 | ~0 |
| bruit pulse | .882 | 0 | 0 |
| bruit soutenu | .882 | 1.082 | 1.073 |

Gain multiplicatif pourtant réel dans l'instrument, mais profil presque exactement invariant (toutes les 16 valeurs par phase ≤~8e−15); la signature ne signale donc pas ce gain commun. Le bruit instrument fort produit une contradiction plus grande que le changement latent dans ce banc. Les différences post/bruit pulse reviennent exactement à zéro quand l'instrument redevient identique (baseline appariée). Une persistance n'indique pas nécessairement une structure nouvelle, et le comparateur simple sur amplitudes fait déjà parfaitement la séparation. **Sur base stationnaire, comparaison de profils à la baseline indisponible (0/16 HELD dans les conditions ci-dessus), pas zéro**; une absence d'ancre interdit d'inférer une différence. paired_class_summary.json garde les signes et dénominateurs. Un correctif sémantique d'export remplace le décompte de dépassements par null si aucune comparaison temporelle n'est calculable; fichier original conservé, détails dans null_export_amendment.txt. Le stress secondaire est pré-spécifié mais **non exécuté**, pas de résultat revendiqué.

## Audit final
PASS: 56 records, 24 intégrations physiques, 32/32 conditions instrument à état latent identique octet par octet, 32/32 supports temporels vérifiés, 3360 inverses, 56 cellules scaler et mutation held invariante. Rejeu borné 21/21 fenêtres et 4/4 dossiers d'axes (240 directions), JSON canoniques exacts, plan/mapping et fichiers dérivés initiaux SHA-identiques. Après correctif sémantique temporal uniquement, recalcul des 4 dérivés identique (derived_fixed.sha256), les autres résultats inchangés. Le fichier replay.json atteste le contrôle avant correctif; derived_fixed.sha256 la sortie corrigée. Ce n'est pas un rejeu complet des 254 fenêtres ni de la simulation. Aucun nouveau détecteur ou phase adopté.
