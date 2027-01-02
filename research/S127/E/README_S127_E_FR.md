# S127-E — V3.6.4 candidate : contrat d'incertitude déclaré

**Extension logicielle facultative**, non validation scientifique. Le fichier unique V3.6.4 prolonge le catalogue inverse fini existant de V3.6.3. Pas de nouvelle route, pas de moteur indépendant, pas de modification des 29 estimateurs, de C1–C8, du MC C1–C6, des nuls C7, du contrat de référentiel ou des textes théoriques. C9 / C10 demeurent des rôles candidats. Le moteur ne calcule pas une résolution instrumentale ni n'élargit automatiquement une mesure.

## Pourquoi séparer les ensembles ?

Les observations et les prédictions du catalogue inverse sont déjà décrites par des ensembles fermés numériques (intervalles) ou catégoriels. Le contrat facultatif permet de préciser **d'où viennent ces bornes**, puis de vérifier exactement les relations entre elles :

- **Intersection** : deux intervalles fermés qui se touchent sont compatibles ; l'intersection peut ne recouvrir qu'une partie de l'observation.
- **Contenance de la boîte déclarée** : chaque intervalle observé doit être intégralement contenu dans le rectangle d'une seule hypothèse donnée, sur toutes les coordonnées de la vue qualifiées.
- **Contenance robuste instrument/modèle conditionnelle** : même relation de contenance, en exigeant une borne d'instrument déclarée et une boîte de modèle déclarée pour toutes les coordonnées ; ne s'applique ni aux simples points représentés ni aux enveloppes statistiques.
- **Inconnu / indisponible** : métadonnée absente, résolution déclarée insuffisante, intervalle non disponible, conflit d'unité/support, rang CAL non borné, futur ou déclaration de modèle non qualifiée. Ces cas n'excluent pas une hypothèse. Une déclaration numérique explicitement non bornée demeure distincte de l'inconnu, mais ne peut fournir une contrainte finie.

Une union de deux rectangles appartenant à la même classe peut couvrir entièrement l'observation alors qu'aucun rectangle individuel ne la contient : V3.6.4 **n'infère jamais cette couverture d'union ni la classe**. La contenance robuste est géométrique, conditionnelle aux bornes et à l'hypothèse rectangulaire déclarées ; elle ne prouve pas la faisabilité physique conjointe, l'identifiabilité ou la causalité.

Les résultats historiques du catalogue et du MC demeurent exactement ceux de V3.6.3 ; le composant ajoute seulement une projection qualifiée. Si une provenance ne satisfait pas le contrat facultatif, cette projection peut être plus conservatrice que l'intersection historique et retenir des hypothèses supplémentaires. Elle ne réécrit pas l'ancien ensemble exact, les comptages MC ni le certificat logique L/U.

## Comment utiliser le contrat ?

Exécuter le monolithe autonome, NumPy et SciPy requis comme précédemment :

    python TLog_V3_6_4_Universel_Candidate.py --verify
    python TLog_V3_6_4_Universel_Candidate.py --selftest-unified
    python TLog_V3_6_4_Universel_Candidate.py --inverse-catalog --input example_uncertainty.json

Le catalogue peut également être utilisé dans H8, sous observability.inverse_catalog, avec le même cutoff exclusif. La page SVG H8 supplémentaire est en lecture seule. L'exemple fourni est entièrement synthétique, aucune borne mesurée réelle.

### Extension uncertainty_contract

| Champ | Signification |
| --- | --- |
| schema | tlog-finite-inverse-uncertainty-v1 |
| available_at_exclusive | Disponibilité de l'ensemble des métadonnées sur l'horloge exclusive déclarée. Si future, les métadonnées ne sont pas décodées. |
| provenance | Texte explicite non vide. |
| catalog_scope_complete_declared | Booléen strict. Ne démontre pas la complétude du catalogue. |
| observation_metadata | Dictionnaire par identifiant de coordonnée déjà déclaré. |
| prediction_metadata | Dictionnaire par identifiant exact d'hypothèse puis coordonnée. |

Chaque métadonnée comporte exactement basis, unit, support, provenance. Les unités et le support doivent correspondre aux coordonnées existantes ; les valeurs ne sont ni converties ni complétées. Une métadonnée omise est inconnue plutôt qu'automatiquement validée. L'option calibration est réservée aux enveloppes statistiques de prédiction.

**Bases d'observation :** instrument_interval (ensemble borné numérique ou catégoriel déclaré par l'instrument), represented_point (point numérique ou catégorie unique représentée, sans mesure d'incertitude), unknown, unbounded_declared (numérique sans borne finie ; description explicite, pas un intervalle fabriqué).

**Bases de prédiction :** declared_model_box, group_calibrated_envelope, unknown, unbounded_declared.

Pour group_calibrated_envelope, ajouter un bloc calibration contenant :

- group_unit et split_provenance : unité des groupes et provenance de la séparation ;
- n_calibration_groups : entier de 1 à 1 000 000, nombre de groupes indépendants déclarés, pas le nombre de lignes ;
- alpha : réel exact strictement entre 0 et 1 (préférer une chaîne décimale telle que "0.2" ; un float JSON conserve sa valeur binaire décodée) ;
- rank : entier égal à ceil((n_calibration_groups+1)*(1-alpha)). Au-delà du nombre de groupes, la borne est non qualifiée car le rang est non borné ;
- exchangeability_declared, frozen_before_observation_declared : booléens stricts ;
- simultaneous_coordinates : liste explicite des coordonnées déclarées couvertes, incluant la coordonnée concernée.

Aucun score CAL, échangeabilité, gel des données ou intervalle instrumental n'est vérifié par cette seule déclaration. L'enveloppe statistique est conditionnelle ; même si une observation est contenue dans chacune des enveloppes d'une vue, cela **ne constitue pas une garantie de couverture simultanée de la vue**, en particulier si les scopes de calibration diffèrent. Une borne de calibration statistique n'est pas une marge d'erreur instrumentale ; l'écart MC n'est ni l'une ni l'autre.

### Sorties JSON

Dans uncertainty.views, chaque vue conserve :

- possible_ids : toutes les hypothèses **non exclues** sous les métadonnées qualifiées, incluant partial_intersection_ids et unresolved_possible_ids. Ce n'est donc **pas** la liste des intersections démontrées.
- contained_declared_box_ids : contenance sur toutes les coordonnées disponibles et qualifiées, aucune inconnue.
- robust_contained_ids : sous-ensemble exigeant exclusivement les bornes instrument/modèle déclarées, une seule hypothèse. Jamais d'union de classes, jamais de certification physique.
- statistical_envelope_contained_ids : sous-ensemble contenant au moins une enveloppe statistique déclarée ; aucune garantie de couverture conjointe ou empirique.
- point_or_mixed_contained_ids : cas entièrement contenus sans le statut robuste instrument/modèle ni enveloppe statistique.
- outside_ids, partial_intersection_ids, unresolved_possible_ids : exclusions par disjonction qualifiée, intersection partielle qualifiée, non-exclusion avec incertitude non qualifiée.
- hypotheses : relations et raisons lisibles par machine pour chaque coordonnée. La relation géométrique brute (si les deux bornes finies sont disponibles) est séparée de la relation qualifiée ; une géométrie calculable ne suffit pas pour écarter une déclaration dont la provenance est incertaine.
- legacy_not_excluded_ids : ancien ensemble inverse inchangé.

Pour un intervalle observé [a,b] et prédit [l,u], la marge signée exacte est min(a-l,u-b), dans l'unité propre de la coordonnée ; l'écart de disjonction est max(l-b,a-u,0). Marge positive : intérieur de la boîte, zéro : frontière, négative : au moins une partie hors boîte. Un écart de disjonction nul peut néanmoins accompagner une marge négative (intersection partielle). Pour les catégories, l'intersection et les catégories hors prédiction sont conservées, sans marge numérique.

Aucun verdict d'unicité physique même s'il ne reste qu'une hypothèse. Le statut hors catalogue ne concerne que les boîtes fournies, même si le catalogue est incomplet. Les certificats existants S120 restent séparés : une enveloppe extérieure partielle peut écarter une hypothèse si disjointe, mais son chevauchement ne suffit pas à établir une contenance robuste. Le MC ne certifie ou ne modifie jamais ces ensembles.

Le budget supplémentaire est limité à 16 384 couples hypothèse-coordinate-vue. Au-delà, le composant d'incertitude retourne un refus nommé et conserve le résultat inverse/MC historique sans changement. Aucun calcul infini ou remplissage artificiel.

## Tests et limites

audit.py : oracle indépendant des intervalles rationnels (marges, disjonction, sous-ensembles), catégories, décimales extrêmes, sous-normaux, zéros, conflits d'unité/support, cas futurs/inconnus/non bornés, déclarations CAL, co-présence S120, plafond de calcul, doublons, CLI stricte (JSON invalide, NaN/Inf) ; vérification des sorties historiques et H8+MC. Les tests n'établissent pas la validité des modèles déclarés ni la référence 4.

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit.py --parent /chemin/TLog_V3_6_3_Universel_Candidate.py

## Résultats de l'exemple et contrôles finals

Dans l'exemple A–E, la vue conserve A, B, D, E (D est inconnu), exclut C par disjonction, contient intégralement A (instrument/modèle déclaré) et E (enveloppe statistique déclarée), et ne contient que partiellement B à la frontière. Aucun effet du MC sur ces ensembles. C'est un témoin exact de géométrie déclarée, pas un résultat sur un système réel.

- Parent V3.6.3 SHA-256 : cdad29e3536431c08cfa080cf4b96793baf575ba41c575f4fe096720e7acc5d4.
- V3.6.4 SHA-256 : d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d, 27 904 lignes. 25 sections scellées, 20 inchangées ; ajout dans 03A, version/lignée, manifeste, capacités/aide et autotests seulement.
- 372/372 autotests complets, 323/323 unifiés (rejeu exact), dont 13 nouveaux contrôles S127.
- 1 910 assertions externes (rejeu exact), manifeste et exemple CLI exacts, page SVG facultative additive et XML valide. Le manifeste d'intégrité passe dans un répertoire isolé contenant le seul monolithe avant création de la requête. Les deux textes et le registre de 29 noms sont vérifiés à l'identique.

Benchmark local illustratif, médiane de 5 appels in-process (ms, dépend du matériel et de la charge) :

| Hypothèses × coordonnées | Ancien calcul sans option | Avec contrat |
| --- | ---: | ---: |
| 5 × 1 | 0,095 | 0,173 |
| 64 × 16 | 16,59 | 33,13 |
| 128 × 64 | 182,21 | 440,20 |

Le coût supplémentaire est celui de la géométrie/qualification et de son résultat détaillé ; le catalogue inverse précédent est conservé et aucune accélération n'est revendiquée. À 16 512 couples, refus explicite du contrat supplémentaire ; la réponse historique (129 candidats) reste disponible.

La référence 4 demeure inchangée et conditionnelle. Le contrat ne confirme aucune universalité physique ni un système causal.

Le second harnais audit_cli_edges.py a également vérifié 13 cas adversariaux directement via la CLI autonome (rejeu exact) ; 1 923 assertions externes au total. Les contrôles comprennent l'abstention de budget, le refus de types/valeurs/duplications invalides sans sortie JSON parasite, et les bornes exactes nulles, sous-normales, décimales extrêmes, frontières fermées.
