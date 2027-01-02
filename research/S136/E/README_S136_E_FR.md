# S136-E — V3.6.8 candidate, géométrie appariée et dimensions mesurées par question

## Portée et conservation

Monolithe Python universel unique, dépendances historiques NumPy/SciPy. Parent V3.6.7 SHA-256 `37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75`. V3.6.8 R2 SHA-256 `0189a2c4f93efe2ed1ce68ec3e2c4509587d29de407d9815fea5dcf1e51c3001`. Théorie et registre historiques exacts, 20/25 sections identiques. Les cinq changements sont l'intégration dans H8, les métadonnées et tests/CLI/sceaux ; aucune primitive des 29 estimateurs, aucun calcul natif/F3, aucun contrat C1–C8/C7 nul/MC inverse historique n'est remplacé.

Les résultats S135 ont montré que l'ordre canonique des coordonnées garantit l'invariance aux permutations de lignes mais ne conserve pas toujours les mêmes points après changement de repère quand un cap est actif. De plus, une standardisation ou un blanchiment peut modifier/effacer la géométrie physique. Cette version apporte **deux déclarations facultatives au contrat existant** `observability.metrology_alignment`, pas un nouvel analyseur parallèle :
1. `paired_geometry` : mêmes occurrences déclarées, même budget, métrique déclarée. Comparaisons de distances et diagnostic de voisins, pas un nouvel estimateur.
2. `conditional_references` : références numériques éventuellement fractionnaires et questions par rôle/fenêtre/représentation, en gardant d mesuré et D physique externe distincts. Le R1…10 historique demeure disponible séparément.

Aucune loi physique universelle, causalité, calibration probabiliste, régime, prédiction ou sélection automatique de référence n'est démontrée.

## Commandes

```bash
python TLog_V3_6_8_Universel_Candidate.py --verify
python TLog_V3_6_8_Universel_Candidate.py --selftest-unified
python TLog_V3_6_8_Universel_Candidate.py --selftest-all
python TLog_V3_6_8_Universel_Candidate.py --h8 --input examples/paired_request.json
python TLog_V3_6_8_Universel_Candidate.py --h8 --input examples/references_request.json
```

Les anciennes commandes et leurs sorties restent les mêmes lorsque cette option n'est pas demandée (hors chaîne de version du candidat). Les exemples comprennent des résultats JSON complets et un exemple de refus CLI.

## 1. Comparer deux nuages de mêmes occurrences

Sur une requête **multiflux H8** existante, expliciter les rôles en deux ensembles disjoints de 2 à 4 coordonnées de même longueur (maximum 8 rôles total du contrat H8) et déclarer chaque identifiant d'occurrence du préfixe. Aucune obligation d'utiliser le rôle axe dans le nuage si ce n'est pas une coordonnée de l'objet ; c'est le demandeur qui désigne les coordonnées. Un champ de chaîne vide, répété, mal typé ne peut pas rejoindre le nuage. Une inconnue doit être `null` (refus nommé). Deux occurrences peuvent avoir des coordonnées identiques : leurs IDs distincts sont conservés. Pas d'identifiant inventé par index, hash des coordonnées ou proximité.

Dans le bloc `observability` de la requête H8 :

```json
{
  "schema": "tlog-h8-observability-v1",
  "metrology_alignment": {
    "schema": "tlog-h8-metrology-alignment-v1",
    "available_at_exclusive": 96,
    "expected": {"m": null, "tau": null, "theiler": null},
    "paired_geometry": {
      "schema": "tlog-h8-paired-geometry-v1",
      "representation": "unordered_same_id_raw_rows",
      "question": "La modification de repere conserve-t-elle les distances?",
      "left": {
        "roles": ["xA", "yA"],
        "ids": ["a1", "a2", "a3"],
        "id_provenance": "registre externe occurrence capteur A",
        "frame_id": "A",
        "coordinate_unit": "m",
        "error_radius": 0.01,
        "error_provenance": "borne externe en norme metrique"
      },
      "right": {
        "roles": ["xB", "yB"],
        "ids": ["a3", "a2", "a1"],
        "id_provenance": "registre externe occurrence capteur B",
        "frame_id": "B",
        "coordinate_unit": "m",
        "error_radius": 0.01,
        "error_provenance": "borne externe en norme metrique"
      },
      "metric": {
        "mode": "affine_transport",
        "left_spd": [[1, 0], [0, 1]],
        "matrix": [[2, 0], [0, 1]],
        "offset": [0, 0],
        "unit": "m",
        "provenance": "calibrateur externe"
      },
      "max_points": 20,
      "seed": 136
    }
  }
}
```

Cette illustration abrège les identifiants à trois éléments pour lisibilité ; une requête réelle avec cutoff 96 doit en déclarer 96 de chaque côté. Le fichier `examples/paired_request.json` est complet et exécutable. La borne disponible du composant est globale pour toutes les déclarations qu'il contient ; l'appariement est limité au préfixe exclusif H8, et chaque flux doit avoir sa propre disponibilité déjà déclarée/qualifiée par H8. Les IDs après cutoff ne sont jamais lus. Aucun réarrangement temporel n'est effectué : comparer des lignes comme **multiensemble non ordonné** ne permet pas d'en déduire une évolution chronologique. Les deux ensembles d'identifiants doivent coïncider dans le préfixe entier et dans chaque fenêtre comparée ; sinon la fenêtre concernée est refusée, sans intersection opportuniste ni transport d'un point depuis une autre fenêtre.

### Choix du sous-ensemble

Les IDs littéraux UTF-8 sont triés par (SHA-256 de seed binaire sur 8 octets + séparateur NUL + ID, ID en cas d'égalité de hash), cap 6..420. La même sélection est appliquée aux deux nuages. Un digest des IDs retenus, chacun préfixé par sa longueur binaire sur 4 octets, est renvoyé plutôt que les identifiants. Il est invariant exactement sous la permutation des mêmes occurrences et un changement de coordonnées tant que l'ensemble déclaré est inchangé. Cet invariant du **plan de sélection** ne certifie ni l'identité des objets réels ni l'indépendance des lignes. La disponibilité et la correspondance sont des déclarations ; pas de vérification indépendante du registre d'acquisition.

### Métrique

Deux modes :
- `affine_transport` : déclarer une matrice G gauche symétrique, définie positive, un A inversible et une translation b avec convention (y=A x+b). Dérivation (G_y=A^{-T}G_x A^{-1}), par résolution linéaire, **sans pseudo-inverse ni whitening**. L'écart max des distances représentées et le résidu point par point de la relation affine déclarée sont calculés.
- `declared_spd_pair` : déclarer `left_spd` et `right_spd`, mêmes unités et dimensions de coordonnées ; pas de matrice/offset dans ce mode. On compare les distances déclarées, sans supposer une relation affine.

Les unités textuelles des coordonnées, des rôles H8 et du résultat en longueur métrique doivent correspondre exactement. Cela **ne vérifie pas** une conversion physique ou l'étalonnage. Les éléments des matrices/offset sont des nombres finis représentables, bornés en valeur absolue à 10¹² pour ce contrat. G déclarée doit être exactement symétrique en binaire64 et positive définie ; condition numérique maximale 10⁶ pour G gauche, G droite et A. G_droite dérivée est symétrisée pour corriger l'arrondi du produit, jamais une G déclarée. Les paramètres sont volontairement bornés pour cette première version. Une transformation singulière/mal conditionnée est refusée sans reconstruction implicite. Les distances sont évaluées en coordonnées métriques par Cholesky ; une mise à l'échelle globale uniquement numérique est possible pour éviter les carrés extrêmes (l'unité originale est restaurée). Une distance zéro entre lignes distinctes après ce calcul déclenche le refus, et les vrais doublons sont comptés. Le résidu affine utilise la norme stable hypot pour éviter un zéro numérique lorsque toutes ses coordonnées sont très petites ; un résidu non nul représenté qui s'effondre à zéro est refusé. Ce sont des garde-fous numériques, pas des bornes d'arrondi rigoureuses.

La qualification du préfixe entier de chaque coordonnée est faite avant la sélection : valeur non finie, résolution instrumentale/machine insuffisante ou représentation trop grossière par rapport à l'étendue (plancher de représentation >10⁻⁶ de l'étendue) entraîne un refus nommé. Une coordonnée constante n'est pas une preuve de dimension nulle. Aucun blanchiment empirique ne sert de métrique physique. La métrique F3 historique repose sur des colonnes standardisées : elle n'est pas paramétrée par G et peut coïncider numériquement dans certains cas, mais aucune équivalence n'est établie.

### Voisins et marges d'incertitude

Le rapport renvoie les nombres de lignes où les deux distances les plus proches sont séparées de ≤32 ULP, comme **diagnostic numérique** : pas de nouvelle tolérance ni modification de TwoNN/LB. Pour chaque côté, si une borne métrique externe (r) pour l'erreur par occurrence a été déclarée, une distance représentée a un intervalle conditionnel ([max(0,d-2r),d+2r]). Les deux distances proches ne sont ordonnées avec séparation que si leur premier plafond est inférieur au second plancher ; un recouvrement n'est pas une preuve d'inversion de voisinage, car les erreurs peuvent être corrélées. Le nombre de paires dont les intervalles gauche/droite ne se recouvrent pas est également retourné. Ces calculs sont conditionnels aux **distances représentées supposées exactes et aux bornes déclarées correctes** : ils ne certifient pas les erreurs d'arrondi, ne sont pas des IC ni une p-valeur. Avec `error_radius:null,error_provenance:null`, le diagnostic numérique reste possible, mais aucune séparation d'intervalles n'est inventée. Le moteur nomme alors l'information manquante, par exemple mesure indépendante de l'erreur métrique, identification stable des occurrences, conversion d'unités, ou support de résolution.

## 2. D variable et références conditionnelles sans changer l'universelle

Dans `metrology_alignment`, on peut parallèlement ajouter :
```json
"reference_grid": true,
"conditional_references": [
  {
    "id": "micro-question",
    "role": "xA",
    "window": "micro",
    "representation": "raw",
    "field": "TwoNN",
    "R": 2.5,
    "provenance": "reference locale externe",
    "question": "Dimension locale a micro-echelle",
    "physical_D": null
  },
  {
    "id": "macro-question",
    "role": "xA",
    "window": "macro",
    "representation": "raw",
    "field": "TwoNN",
    "R": 3.25,
    "provenance": "reference macro externe",
    "question": "Dimension locale a macro-echelle",
    "physical_D": {"value": 3.5, "provenance": "dimension externe declaree, non inferee"}
  }
]
```

Sur un H8 mono, le rôle est `signal`. 1..32 déclarations ; ID unique ; références numériques strictement positives (y compris fractionnaires), bornées à 10⁶ pour cette interface ; fenêtres et rôles doivent exister. Les seules familles actuellement compatibles avec ce calcul numérique sont les dimensions intrinsèques locales TwoNN et LevinaBickel, déjà qualifiées par le contrat S116 (valeurs disponibles positives, m construit connu, d≤m, ordre non explicitement non qualifié, R≤m). Les autres estimateurs des 29 restent présents, mais on ne leur impose pas une dimension. `f3_probe` peut désigner le résultat auxiliaire brut de S134 quand il existe ; `trend` ou `residual` nécessite l'ancienne option de représentation. Une référence au-dessus de m ou un support absent donne un refus/une information manquante, sans remplacer R, extrapoler ou écrêter d. Une égalité de référence ne constitue pas une preuve de point critique.

Le résultat conserve (d_{obs}) par rôle/window/representation/question, le m construit, R et sa provenance, ainsi qu'une déclaration externe D éventuelle séparée. Il calcule seulement l'offset représenté (d_{obs}-R), sans division n, sans prétendue dimension spatiale et sans score d'optimisation. D externe est contextualisé, pas calculé ni assimilé à d ; une déclaration fractionnaire doit être physiquement significative pour le demandeur et n'est pas validée par l'outil. La grille historique R1…10 et les références fractionnaires supplémentaires coexistent, sans sélectionner un meilleur R ni prétendre contrôler une multiplicité d'hypothèses. La référence 4 reste intacte.

## Limites et acquisition complémentaire

Le résultat associe des besoins explicites à la question : exposition/occurrences stables pour comparer un nuage, calibrateur indépendant pour la transformation ou l'incertitude, rôle/échelle/support métrologiquement qualifié pour le d local, dimension physique indépendante si l'interprétation est physique. Ces besoins ne sont pas des preuves que telle acquisition conduira à une réponse. Le catalogue inverse historique peut recevoir des déclarations indépendantes et des coûts ; ce module ne les construit ni ne les déplace automatiquement, ne repondère pas les 29, ne produit pas de prior, ne simule pas d'intervention causale. Aucun nouveau verdict n'est injecté dans C7, MC ou C10.

## Rejeu et vérification

```bash
python audit.py --parent TLog_V3_6_7_Universel_Candidate.py --candidate TLog_V3_6_8_Universel_Candidate.py --out audit_replay.json --examples replay_examples
```

Les exemples et l'audit sont synthétiques. Le fichier parent est l'archive S134 figée. Les sources R0/R1 et leur contre-audit numérique ont été conservées dans la sauvegarde privée : la correction R2 du résidu affine très petit provient d'un défaut réel détecté indépendamment, et n'est pas une modification de la théorie. Les résultats ne constituent pas une adoption physique, même si toutes les assertions sont vertes.

### Bilan R2

- 359/359 tests unifiés, 408/408 tests complets ; contrôle de sceau, registre, théorie, sections et empreinte brute.
- 209 assertions ciblées, notamment neuf combinaisons de dimension de coordonnées 2/3/4 et n=48/96/512, oracle indépendant de distances quadratiques, sélection d'IDs exacte, changement d'ordre, refus, marges déclarées, résidus tiny/large, chemins CLI mono/multiflux strict JSON.
- Régressions historiques S134 264/264, S132 6 057/6 057 et S130 3 679/3 679, soit 10 000 assertions au total, sans modifier leurs observations ou leurs méthodes. Pour S130, la comparaison des sections inclut à nouveau S57, inchangée en S136.
- CI standalone local sous `python -O`, verrou de dépendances existant vérifié : 359/359. Fichiers d'intégration GitHub append-only prêts (`verify-s136-candidate`), aucun succès GitHub affirmé par ce rapport.

Les tests S134 et S132 proviennent des campagnes historiques scellées et se rejouent avec leurs scripts d'audit et témoins ; S130 est disponible dans l'archive de sauvegarde (script historique, liste des sections intentionnellement modifiées adaptée). Les originaux ne sont pas modifiés.
