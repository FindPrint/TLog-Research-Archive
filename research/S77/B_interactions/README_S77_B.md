# S77-B — Perturbations randomisées et réponses non linéaires C1–C6

## Périmètre

Ce banc synthétique ne valide pas la théorie comme loi physique. Il étudie six réponses mesurables à une intervention sur un modèle discret non linéaire, avec trois fenêtres finissant avant une perturbation et trois horizons postérieurs. Les vérités proviennent des états latents du modèle et de ses trajectoires jumelles, non des 29 champs. Aucune classe n'est réputée physiquement certifiée. Les familles du registre historique sont seulement recartographiées comme C2/C3/C5/C6 pour l'expérience; C1/C4 sont directement définies ici par des observables de domaine. C7 est descriptif par rangs à nuls nommés, C8 est une qualification de mesure, non une phase. Aucune moyenne de dimensions d'ancres.

## Générateur et plan

Chaque ensemble DEV et HELD comprend 64 groupes indépendants, un plan factoriel complet de six facteurs binaires :
1. confinement cubique faible/fort;
2. couplage auxiliaire linéaire/tanh;
3. puits unique/bistabilité dans la dynamique isolée;
4. réponse auxiliaire rapide/lente;
5. un/trois modes de forçage;
6. rétroaction faible/forte.

La transition autonome du composant x utilise la solution exacte sur DT=.15 de dx/dt=a*x-b*x^3, puis ajoute un terme de couplage et un forçage discret. La composante auxiliaire suit une relaxation linéaire et une rétroaction sin(x). Il s'agit d'une application split-map définie par construction, non de la solution exacte d'une EDO couplée complète. La perturbation est un ajout à t=256, amplitude .45 ou .90, direction sur un axe signé tirée indépendamment. Les trois trajectoires contrôle, dose et double-dose sont appariées, même état initial, mêmes forçages et innovations après l'impulsion. Les groupes de développement (namespace 7710219), références (7710221) et réserve (7710223) sont distincts.

Les six sorties par horizon h sont calculées directement par l'oracle latent:
- C1 proxy : dépassement d'une enveloppe de rayon 1,8 dans les h pas après l'impulsion (pas une preuve d'évasion asymptotique).
- C2 proxy : RMS de réponse dose double divisée par deux fois le RMS dose simple <.8, calculé sur les vecteurs de différences homogènes en unités de modèle (pas sur des dimensions d'estimateurs).
- C3 proxy : signes opposés de x entre trajectoires contrôle et dose avec séparation >.2, au moins un pas dans l'horizon (pas une preuve de bifurcation ou transition thermodynamique).
- C4 proxy : gain euclidien de séparation terminale inférieur à .25 de l'amplitude initiale; retour à une tolérance relative, pas nécessairement temps de corrélation.
- C5 proxy : réponse des deux composantes, chacune dépassant .25 amplitude au moins une fois dans l'horizon.
- C6 proxy : séparation terminale supérieure à 1,3 amplitude de perturbation. C'est une réponse à dose finie, pas un exposant de Lyapunov, une preuve de chaos ou un régime asymptotique.

Les données instrumentales A sont x+.3y plus bruit; quatre profils (propre, quantifié pas .2, lacune contiguë, bruit fort) affectés par permutation équilibrée indépendante des facteurs. Les batteries utilisent le support des séries A brutes, avec continuité explicite et statuts individuels. Le simple comparateur utilise les valeurs finies et paires adjacentes disponibles, sans recréer des paires au travers d'une lacune; ce comportement différent est déclaré. Les rangs C7 proviennent de 16 séries IID propres et 16 AR(1) phi=.8 propres, par longueur de fenêtre. Ils ne sont définis que pour les observations propres à support correspondant; pas des p-valeurs universelles. La qualification C8 incorpore les métadonnées, y compris le profil de bruit déclaré; toute comparaison qui ajoute C8 dispose de davantage d'information de qualification, pas uniquement d'une autre représentation des mêmes valeurs.

Toutes les prédictions de base utilisent uniquement la série A de longueur w∈{64,128,256} finissant juste avant t=256 et les métadonnées d'impulsion connues, jamais une réponse future. Les neuf orientations correspondent à h∈{16,64,128}. Pour les variantes probe prospectives, une mesure à t257 (un pas après l'impulsion, strictement avant les horizons) est autorisée. Chaque variante emploie quatre lectures au total: deux lectures A contrôle/dose et deux lectures du second capteur contrôle/dose. Le capteur redondant répète A avec bruit indépendant, le complémentaire observe y avec le même bruit apparié. Les deux hypothèses supposent disponibles des répliques exactes et une intervention connue; le coût matériel d'un véritable reset ou d'une manipulation n'est pas chiffré. La comparaison probe est à budget identique, mêmes observations A, même temps, pas un privilège de groupe ou supplément de durée. Le deuxième capteur orthogonal apporte toutefois une information modale réellement différente et n'est pas strictement indépendant statistiquement des deux états latents. Le calcul de différences ne crée pas une information indépendante par lui-même. Les oracles et trajectoires jumelles complètes ne sont jamais des prédicteurs.

## Protocole original et amendement pré-HELD

Les six portes principales de R0 ont été fixées avant DEV/REF et conservées. Les contrastes emploient mêmes groupes et prédicteurs Ridge fixes (lambda=8, centrage/échelle DEV seuls, imputation à médiane et masque, planchers numériques, clip ±12 en z-score). Les 29 champs sont conservés individuellement; analyses par groupe historique, ajouts/retraits, 16 pseudo-partitions et atlas de 15 paires/20 triplets, chaque champ et fenêtre. Les contrastes factoriels conditionnels aux valeurs disponibles peuvent être biaisés par la disponibilité; cette disponibilité est explicitement mesurée et l'atlas est descriptif.

**Limite observée en DEV sans réserve**: l'expansion terminale est rare (1/64 à h16, 0/64 à h64 et h128). La récupération est presque systématique aux plus longs horizons (63/64 à h64 et 64/64 à h128). Il n'est pas légitime d'interpréter un score de Brier de classes presque constantes comme validation de la discrimination. Les critères R0 et les observables restent intacts. Avant ouverture HELD, un amendement R0a distinct ajoute une régression continue log(max(gain terminal, 1e-8)), sans nouveau seuil physique. Son objectif est de tester la magnitude de la vraie réponse plutôt que leur étiquette rarissime. Les trois portes MSE de R0a sont fixées avant HELD mais après ce constat DEV, et ne constituent donc pas les portes prospectives originelles. Les modèles continus utilisent les mêmes colonnes, prétraitement DEV et lambda=8. Les vérités de l'oracle ne sont jamais des entrées de modèle.

Le fit R0 a été réajusté sur DEV/REF et retrouvé octet à octet avant réserve; fichiers du fit R0 et R0a sauvegardés dans le checkpoint pre-HELD, avec code, protocole et empreintes.

## Résultats sur HELD (64 groupes, aucun réentraînement)

Les 6 portes R0 échouent. Au primaire w128/h64:

| Comparaison | Brier gauche | Brier droite | Gain absolu | IC95 % apparié |
|---|---:|---:|---:|---|
| Simple → +29 | .116616 | .127568 | −.010952 | [−.023781, .001277] |
| Retrait C6 → +29 (expansion seule) | ~0 | ~0 | 0 | [0,0] |
| +29 → H8 | .127568 | .136146 | −.008578 | [−.015554, −.001409] |
| Sondes redondantes → complémentaires | .119313 | .120349 | −.001036 | [−.003699, .001667] |
| Complémentaires → +29 | .120349 | .130778 | −.010429 | [−.024050, .002312] |

Pour la qualification C8, la sélection à couverture appariée 50 % ne bat pas la confiance du même modèle H8 : risque de classification .182292 vs .119792, gain Brier −.028864 (IC [−.091598,.029501]). Tous les p ajustés Holm = 1. Cette comparaison a une qualification de couverture rétrospective, pas une politique seuil opérationnelle.

Nombre de vérités positives C1–C6: à h16 [27,8,11,33,14,1]; à h64 [28,8,11,62,14,0]; à h128 [28,8,11,64,14,0]. La discrimination expansion n'est pas estimable au primaire (aucune vérité positive DEV comme HELD). La récupération est presque constante aux longs horizons. Ces limites sont intrinsèques au banc et empêchent de généraliser les scores à toute réponse dynamique ou au chaos.

Les 29 champs augmentent légèrement ou fortement la perte de base en fonction des horizons. Brier joint sur les neuf vues:

| w | Simple h16 | +29 h16 | Simple h64 | +29 h64 | Simple h128 | +29 h128 |
|---:|---:|---:|---:|---:|---:|---:|
| 64 | .156859 | .181665 | .120770 | .130860 | .115787 | .124365 |
| 128 | .150558 | .169147 | .116616 | .127568 | .111508 | .121477 |
| 256 | .148410 | .156415 | .110368 | .110824 | .105443 | .105656 |

Les tests individuels (29 ajoutés isolément) au primaire restent descriptifs : Sevcik .115426, SpectralR2 .115638, Katz .116265 contre .116616 simple. Leur sélection après consultation interdit d'en tirer une confirmation. Le groupe H7 pondéré (.126650) est égalé ou surpassé par 2/16 pseudo-partitions de taille appariée; ce n'est pas un soutien au découpage H7 universel. Les comparaisons individuelles, par famille, par retrait ou pseudo-partition et les 15 paires/20 triplets sont intégralement disponibles et réversibles dans les fichiers structurés. L'atlas représente les réponses à combinaisons de **facteurs randomisés du générateur**, pas une matrice de causalité C1–C6. Les moyennes d'échantillons utilisées pour les pertes et contrastes statistiques ne moyennent jamais les dimensions hétérogènes des ancres.

### Amendement R0a (distinct)

0/3 portes continues franchies. Au primaire log-gain h64, MSE simple 12.454282, +29 17.083947 (gain −4.629666, IC [−9.885382,−.512207]); retrait C6 14.821224 (gain −2.262723, IC [−6.239619,1.216314]). Les mesures complémentaires donnent 12.477488 contre 12.581244 pour les redondantes, gain .103756 [−.120155,.326264], Holm .588. Le plancher du logarithme touche 0/0/13 des 64 observations respectivement h16/h64/h128; la borne d'extension aux horizons longs est réelle. R0a ne confirme pas un avantage de mesure complémentaire ici et ne répond pas à la preuve du chaos.

## Rejeu et audit

Le fit original R0 est retrouvé bit à bit par refit DEV/REF. 8 trajectoires sélectionnées DEV et HELD, 24 batteries, recalculées exactement avec autre parallélisme; prédictions, scores et atlas factoriel sont exactement rejoués. R0a retrouve ses prédictions et ses résultats octet à octet. Un audit indépendant, sans import du générateur principal, a effectué 86 822 assertions, reproduit trajectoires par équation analytique équivalente (écart max 8.88e-16), reconstruit les entrées de modèles et vérifié les équations de Ridge pour 189 modèles (résidu max 7.61e-13). Il retrouve exactement 217 728 prédictions R0 et les 6 portes. L'audit R0a retrouve 3 456 prédictions et les 3 portes, résidu Ridge max 1.35e-12. Tous les résultats restent exploratoires : le modèle est synthétique, les 64 groupes couvrent une grille fixe mais non un échantillonnage d'une population universelle.

## Exécution

Décompresser ce ZIP seul dans un dossier de travail. La source monolithique inchangée est volontairement séparée et doit provenir du commit public cee14ec7401efb2139bb3e23cb3829dfe0e87161, sous le nom local `monolith.py`. URL:
https://raw.githubusercontent.com/FindPrint/TLog-Research-Archive/cee14ec7401efb2139bb3e23cb3829dfe0e87161/TLog_V3_2_5_Universel_Candidate.py

SHA attendu e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc. Vérifier le manifeste avant exécution; utiliser un dossier copie pour tout rejeu. Exécuter le script avec Python/NumPy dans un environnement compatible V3.2.5 :
```
sha256sum -c PRE_DEV.sha256
sha256sum -c FIT_FROZEN.sha256
sha256sum -c AUX_PRE_HELD.sha256
python s77b.py replay --workers 2 --token f2c0c8d7325a535e5146773e24c5b21a101cb18dcc769c23a40d45bb6b379cc2
python continuous.py replay --token b5bc1f91075c99ea7509daa8e193ee7085dac7aed4011fe89dd9fdc61f44111e
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit_continuous.py
```

Le fichier DEV/REF/HELD contient uniquement les séries et mécanismes synthétiques; aucune donnée individuelle humaine. Les 29 champs doivent rester distincts dans l'outil universel actuel. Aucun élément de ce banc n'autorise un changement de la théorie ou du monolithe.
