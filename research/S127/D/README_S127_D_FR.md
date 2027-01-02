# S127-D — Ralentissement critique : discrimination rétrospective de conditions expérimentales réelles

**29 enregistrements physiques qualifiés ; porte d'adoption des 29 non franchie.** Les signatures classiques de fluctuation sont prédictives de la condition expérimentale dans ce banc, mais l'ajout systématique des 29 estimateurs dégrade les deux modèles. Les marges élargies séparent compatibilité possible et robuste, sans améliorer la validité physique. Le monolithe V3.6.3 et la référence 4 restent intacts.

## Source, provenance et limites d'accès

Pavithran, I., Sujith, R. I. (2021), *Effect of rate of change of parameter on early warning signals for critical transitions*, Chaos 31, 013116, [DOI 10.1063/5.0025533](https://doi.org/10.1063/5.0025533). Données déposées par Bury et al. (2021), *Deep learning for early warning signals of tipping points*, PNAS 118, e2106140118, [DOI 10.1073/pnas.2106140118](https://doi.org/10.1073/pnas.2106140118), [dépôt des auteurs](https://github.com/ThomasMBury/deep-early-warnings-pnas). Les trois objets CSV prétraités sont figés au tree Git d56b5df879efbd557dad38aca1281cd00dc404c9, avec chemins, tailles et empreintes Git du manifeste primaire. Leurs SHA-256 téléchargés sont vérifiés dans les résultats.

La licence du dépôt est [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), accessible sans compte mais limitée à l'usage non commercial. Ce n'est pas une licence d'usage commercial libre. Cette analyse est de la recherche non commerciale ; **aucune trace ou sortie par enregistrement n'est redistribuée**, ni publiquement ni dans la sauvegarde privée. Seules preuves agrégées, code d'acquisition et empreintes de la source sont inclus. Les agrégats S127-D issus de cette source sont mis à disposition sous la même licence CC BY-NC-SA 4.0, avec attribution aux auteurs de la publication et du dépôt cités ci-dessus. Aucun système de commande ou dispositif physique n'est conçu, testé ou optimisé ici.

Le jeu concerne un tube de laboratoire de Rijke chauffé électriquement, avec mesure de pression acoustique en kPa (d'après le prétraitement publié), et deux protocoles distincts : variation de la commande au cours d'un essai (forced) et essais à commande fixe (fixed). Les auteurs publient 19 trajectoires forcées et 19 conditions fixes, mais leur code d'analyse prend seulement les dix premières comme contrôles. Nous reprenons ce périmètre, en préservant un seul groupe par essai original : 19 forcés et 10 fixes. Neuf conditions fixes restantes ne sont pas déclarées nuls valides dans ce banc. La source prétraitée fournit 85 500 points forcés et 114 000 points de commandes fixes ; sélection de 29 essais distincts. Les essais ne sont pas 29 dispositifs indépendants : une même plateforme et un même protocole d'étude sont utilisés. Aucun second laboratoire, capteur de retour indépendant, ou mesure expérimentale indépendante du mécanisme critique n'est disponible.

L'article documente une transition de Hopf sous le changement de commande, mais l'instant de transition est **sélectionné visuellement dans les données de pression** par les auteurs. Le CSV forcé est déjà centré rétrospectivement autour de cette sélection. Les labels expérimentaux forcé/fixe sont indépendants du calcul des estimateurs, mais l'alignement vers la transition ne l'est pas. Ceci teste une discrimination de protocoles sur une fenêtre présélectionnée avant transition, et **non** la prédiction prospective d'un événement indépendant, l'estimation de sa date ou la preuve d'un ralentissement du retour à l'équilibre. Le CSV a été sous-échantillonné par les auteurs à 2 kHz depuis des cadences originales distinctes ; le code source emploie une sélection de points et ne documente pas un filtre anti-repliement dans cette étape. C'est une limite instrumentale. La cadence déclarée est vérifiée dans le CSV, sans calibration matérielle indépendante.

## Gel et support

Protocole et empreinte écrits avant téléchargement des données de pression. Une seule observation de catalogue par essai original. TRAIN 7 forcés + 3 fixes ; CAL 6 forcés + 4 fixes ; HELD 6 forcés + 3 fixes. Découpage d'identifiants d'essais fixé a priori, non réadapté selon les signaux. Les sous-fenêtres d'un même essai ne sont pas indépendantes. Les différentes conditions de commande peuvent violer l'échangeabilité même dans le même laboratoire ; aucune garantie de généralisation à un autre dispositif.

Tous les 29 essais sont qualifiés : signal fini, pas déclaré 0,0005 s (tolérance numérique 10⁻⁸ s), contrôle de cohérence de l'axe et du champ de provenance. Le segment forcé correspond aux derniers 2 400 points disponibles avant l'instant de transition visuel moins 0,25 s ; le fixe correspond aux 2 400 points centraux de l'enregistrement. La fenêtre temporelle forcée est donc sélectionnée différemment du contrôle, par construction de l'étude. Deux blocs non chevauchants (premiers/derniers 512 points), chaque bloc observé à trois échelles emboîtées 128, 256, 512 points. Aucune donnée postérieure à la garde de transition dans les entrées. Environ 0,064, 0,128, 0,256 s par échelle nominale ; ce ne sont ni six acquisitions indépendantes ni nécessairement des temps de relaxation physiques.

Descripteurs classiques BASE : moyenne, écart-type, lag1, lag2, descripteurs de décroissance AR1/AR2 en indice d'échantillon, fréquence et rapport de pic spectral, autocorrélation de l'amplitude centrée, médiane des incréments absolus, pente. Plus différences signées tardif−précoce. UNION ajoute les 29 champs F3 qualifiés V3.6.3, vues et différences signées numériques comparables, sans agréger les dimensions. Les catégories et statuts restent explicites. Seules les caractéristiques sont standardisées avec paramètres TRAIN, masque des valeurs manquantes et colonnes constantes/non résolues conservées comme masques. Pas d'imputation du signal de pression.

Logistique (C=.2) et ExtraTrees (128 arbres, feuille min.2, graine 127) fixés sans tuning. Cible forcé/fixe, Brier binaire moyen (p_forcé−y)², distinct du Brier multiclasse éventuellement normalisé dans d'autres volets, et exactitude descriptifs. Aucun taux de retour expérimental mesuré indépendamment, aucune identification d'une dimension spatiale ou d'un seuil 4. Les descripteurs AR sont des indicateurs de persistance, pas des preuves de mécanisme critique.

## Modèles et CSD descriptif sur HELD

174 batteries F3 (29 groupes × 6), 5 046 slots : 4 698 points numériques disponibles, 174 catégories disponibles, 174 non estimables.

| Méthode | Brier HELD LR | Brier HELD ExtraTrees | Exactitude |
|---|---:|---:|---:|
| BASE classique | 0,04150 | 0,04825 | 8/9 |
| BASE + 29 | 0,05574 | 0,08388 | 8/9 |

L'ajout des 29 augmente le Brier de 34,3 % et de 73,8 % respectivement. La principale perte apparente concerne les trois contrôles fixes réservés ; le petit nombre d'essais interdit une généralisation. BASE encode 198 colonnes après masques ; UNION 1 056 colonnes pour seulement dix essais TRAIN. Cette différence est compatible avec une estimation plus instable et des entrées redondantes, sans établir une contribution causale unique à la perte.

Évolution moyenne tardif−précoce au macro (512 points), réserves :

| Indicateur | Forcé (6 essais) | Fixe (3 essais) |
|---|---:|---:|
| Lag1 | +0,25618 | −0,03852 |
| Écart-type de pression (kPa) | +0,0006053 | −0,0000308 |
| Lag1 d'amplitude absolue centrée | −0,11265 | +0,00253 |

Lag1 et écart-type évoluent dans le sens souvent associé au CSD de l'état mesuré, tandis que l'autocorrélation de l'amplitude n'évolue pas dans le même sens. Un signal oscillatoire, le changement de commande et le sous-échantillonnage peuvent modifier ces statistiques. La concordance locale de deux descripteurs classiques n'est pas une mesure indépendante du taux de rétablissement, ni un verdict causal. Les changements de variance et de persistance sont conservés séparément.

## Catalogues et marges de mesure hypothétiques

Sur les différences signées numériques entre blocs, retenir uniquement les coordonnées complètes sur TRAIN et dont l'étendue globale TRAIN dépasse 32 ULP. Une enveloppe par classe déclarée est construite par minima/maxima TRAIN et élargie par le score de non-conformité maximum par enregistrement CAL, normalisé par étendue globale TRAIN. Niveau nominal 80 % : rang 6/6 forcé et 4/4 fixe. Les deux enveloppes sont finies pour BASE (33 coordonnées) et UNION (114 coordonnées). Avec quatre ou six CAL, le rang est simplement le maximum observé. L'incertitude estimée n'est pas une garantie physique ; les conditions de commande et la sélection temporelle peuvent rompre l'hypothèse d'échangeabilité.

On ajoute trois rayons **hypothétiques** 0, 0,01, 0,1 de l'étendue TRAIN propre à chaque coordonnée (pas des erreurs instrumentales mesurées). Une hypothèse est possible si aucun intervalle déclaré est disjoint de son enveloppe ; robuste si toute la boîte d'observation y est contenue sur support complet. Un champ inconnu n'autorise pas une exclusion. Les valeurs sont sans moyenne inter-ancres.

| Méthode, rayon | Vrai possible | Vrai robuste | Singletons corrects | Ambigus | Vides |
|---|---:|---:|---:|---:|---:|
| BASE 0 | 8/9 | 8/9 | 2 | 6 | 1 |
| BASE .01 | 8/9 | 7/9 | 2 | 6 | 1 |
| BASE .1 | 8/9 | 7/9 | 1 | 7 | 1 |
| UNION 0 | 8/9 | 8/9 | 3 | 5 | 1 |
| UNION .01 | 8/9 | 8/9 | 3 | 5 | 1 |
| UNION .1 | 8/9 | 7/9 | 1 | 7 | 1 |

Aucun singleton faux sur ce petit lot, mais un essai vide reste hors catalogue pour toutes les méthodes. Une faible marge peut préserver le vrai label possible tout en supprimant sa contenance robuste ; à rayon .1 les deux catalogues deviennent plus ambigus. L'amélioration d'un singleton à rayon zéro n'est pas une adoption démontrée. Porte conjointe gelée exige un gain de Brier ≥10 % des deux modèles et le support de catalogue prévu. Elle échoue.

## Conclusion et portée

Le meilleur comparateur reste ici classique, à horizon défini rétrospectivement. Le cadre TLog peut conserver la diversité des réactions et les marges conditionnelles, mais la géométrie et 29 estimateurs n'ont pas fourni ici de gain prédictif confirmatoire. Pour étudier réellement une relation avec CSD, une nouvelle expérience devrait mesurer séparément une relaxation post-perturbation et une transition définie indépendamment du signal prédicteur, dans plusieurs appareils/sites. Une telle validation externe de retour physique est un **no-go sur ces données**, que nous ne remplaçons par aucun score inventé. Les résultats ci-dessus concernent uniquement la distinction de conditions expérimentales historiques.

## Rejeu

Python/NumPy/SciPy/scikit-learn, un fil de calcul :
- python fetch_source.py DATA
- OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py --data DATA --core /chemin/TLog_V3_6_3_Universel_Candidate.py --output results.json --detail LOCAL_NOT_FOR_REDISTRIBUTION.json
- python audit.py --data DATA --result results.json --detail LOCAL_NOT_FOR_REDISTRIBUTION.json --output audit.json

822 assertions indépendante de source, axe, support pré-guard, écart-type/AC, Brier, rang par groupe et possibilités/contenances. Les résultats, sorties détaillées conservées localement seulement, et audit sont rejoués exactement au même environnement. Les archives ne contiennent que code, métadonnées et agrégats/rejeux agrégés, aucun CSV source ni résultat par enregistrement. V3.6.3 préservée.
