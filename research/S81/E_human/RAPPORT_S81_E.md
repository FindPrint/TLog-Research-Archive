# S81-E — Audit humain, architecture et interface du monolithe

## Périmètre et méthode

Source gelée **TLog_V3_2_6_Universel_Candidate.py**, SHA-256
`0165f55e785885c918767c5fb1de9d397d46f2832e40a0f13d13eb947437b636`.
Inspection indépendante du constructeur S81-D, aucune modification de la source auditée. Les résultats de ce volet concernent la lisibilité, les chemins logiciels et les contrats d'interface. Ils ne certifient ni la théorie physique ni tous les algorithmes de l'intérieur du monolithe. Les cas exécutés sont des entrées synthétiques.

### Rejouer

```sh
python static_audit.py CHEMIN_MONOLITHE.py dossier_resultats
python dynamic_audit.py CHEMIN_MONOLITHE.py dossier_resultats
python extra_cli.py CHEMIN_MONOLITHE.py dossier_resultats/extra_cli.json
```

Les trois scripts ne modifient pas la source. Les tests CLI travaillent dans des dossiers temporaires, contrôlent les collisions de chemins et l'empreinte de l'entrée. Le JSON conservé contient les codes de retour et la validité syntaxique stricte. Les délais ou les chemins temporaires peuvent varier; il ne s'agit pas d'une comparaison intégrale à l'octet près des sorties de tests. Aucun package nouveau n'est requis pour le monolithe : les imports non standard observés sont NumPy et SciPy. 

## 1. Architecture réellement présente

21 014 lignes, 334 définitions de fonctions/classes de premier niveau (pas 334 moteurs), 762 relations directes appelant une autre définition de premier niveau. Aucun nom de définition de premier niveau n'est déclaré deux fois. Les 21 sections ont une délimitation explicite. Le legacy 07B est bien absent du fichier actif; il est annoncé archivé. La carte issue de l'AST ne représente pas tous les appels dynamiques (variables, dictionnaires, callbacks, fonctions imbriquées, méthodes), donc ne prouve ni l'absence de code mort ni la couverture fonctionnelle.

| Section | Rôle auditée par inventaire et chemins critiques | Définitions |
|---|---|---:|
| 01 | Théorie et contrats, textes scellés, référence hypothétique | 0 |
| 02 | Prétraitements/continuïté, T_log, intégrale d'échelle, plongement | 19 |
| 02A | Contrats d'observation, précision numérique, unités/axe, support des 29 champs | 13 |
| 03 | Estimateurs natifs, registre C1–C4, gardes numériques | 41 |
| 04 | IAAFT, permutation, bootstrap, C4 et stress | 9 |
| 05 | F1/F2, triangulation historique, qualification | 11 |
| 06 | Scans d'axes, agrégation, nul lisse, arbre de moments, multi-flux | 34 |
| 07A | Outils discrets/joint/exact et ablations expérimentales; CSV spécifique | 8 |
| 08 | Tests, manifeste, CLI natif, protection des chemins | 13 |
| 09 | F3 : 29 champs, supports et nuls spécialisés, rapport exploratoire | 58 |
| 10 | Inventaire, routeur, tests unifiés | 4 |
| 11 | Axes multiples, relations descriptives et conditionnement | 27 |
| 12 | Loupe, fenêtres, nuls, familles, ablations et relations | 26 |
| 13 | Nul périodique exploratoire | 8 |
| 14 | Chargeurs d'extensions, JSON atomique, registre de tests | 10 |
| 15 | Qualification S55 des spectres et axes | 13 |
| 16 | Qualification S57, croissance et batterie | 8 |
| 17 | Support de flux, budgets et alignements explicites | 14 |
| 18 | Préfixe prospectif et variantes Theiler séparées | 10 |
| 19 | D2 et séparation qualifiés S62 | 4 |
| 20 | Nuage S80 non ordonné et support canonique | 4 |

Voir **functions.csv** pour les lignes, longueur, docstrings et appels de chaque définition; **dependency_edges.csv** pour les flèches directes et **static.json** pour les métriques et candidats à revue. Ces inventaires couvrent toutes les sections, pas chaque combinaison d'entrée de chaque estimateur. La nouvelle qualification géométrique S80 est une route dédiée (pas une substitution cachée dans la chronologie F3). Le moteur F3 et le natif restent structurellement différents et leurs résultats ne sont pas présumés équivalents.

### Propreté et lisibilité : constat, pas slogan

Les grandes responsabilités sont visibles via les titres de section, une vraie amélioration par rapport à l'ancien legacy embarqué. Les sections de calcul usuelles, notamment 03 et 18, n'ont aucune ligne de plus de 100 caractères selon la mesure brute. Les lignes longues de théorie/docstrings ne sont pas assimilables à du code minifié. La dette demeure : fonctions géantes (self_test 734 lignes, loupe 608, multiaxis 586, axe_externe 416, s10_ablation 401, qualify_observation 361, v25_main_core 295), préfixes de campagnes historiques mélangés au vocabulaire métier, et plusieurs dialectes d'interface. Les tests logiciels eux-mêmes sont difficiles à relire sans découpage logique.

Le catalogue statique identifie 13 noms sans référence AST interne par leur nom nu : `load_series`, `_weighted_mean_var`, `_signed_d_block`, `_signed_d_intervals`, `_smooth_matrix`, `v25_group_balanced_scan`, `v25_isolated_axis_resolution`, `build_benchmark_signals`, `f3_generate_lorenz`, `f3_generate_ar1`, `f3_map_tdcnw_card`, `s46_ma_markdown`, `_s57_mf_key`. **Ne pas les supprimer** sans inventaire des scripts de recherche/API publiques et tests historiques. Les fonctions wrappers `_signed_d_block` et `_signed_d_intervals` utilisent désormais l'arbre stable; les paramètres cumulés historiques du premier sont ignorés, vraisemblablement pour compatibilité. `smooth_surrogate_matrix` documente l'abandon de `smooth_window/block_len` au profit des fractions physiques. F1 accepte `seed` mais ne l'utilise pas dans le calcul déterministe historique. `f3_diagnose_mtw_sensitivity` accepte `seed` et `**kwargs` sans les exploiter : documenter ou refuser explicitement, mais ne pas modifier silencieusement une API existante.

## 2. Défauts vérifiés et corrections suggérées

| Priorité | Reproduction et résultat V3.2.6 | Correction minimale |
|---|---|---|
| P1 | `--audit-output fichier --input données --qualify` en première position est rejeté comme route historique (rc 1), alors que le même drapeau en dernière position donne rc 0 et un JSON. | Autoriser exactement le drapeau, y compris la syntaxe `--audit-output=...`, dans le filtre du routeur natif. |
| P1 | `--f3 fichier_inexistant --json` produit un traceback FileNotFoundError, au lieu de l'erreur d'usage contextualisée. | Capturer les erreurs attendues lors du chargement F3 et les restituer via le parseur; ne pas absorber tous les bogues internes. |
| P1 | CSV mal fermé `x,y\n"broken,2\n` dans `--s80-f3-cloud` produit un traceback `_csv.Error: unexpected end of data`. | Ajouter l'exception CSV aux erreurs attendues. |
| P2 | Aide `--loupe` et `--multiaxis` annonce V3.1.0 alors que la distribution est V3.2.6. | Injecter VERSION; conserver les versions des backends séparées. |
| P2 | `--f3 --selftest --report` est une combinaison ambiguë : le flux de test retourne avant la génération du rapport HTML. | Documenter ou refuser explicitement la combinaison. |
| P2 | Exemple loupe seulement 2 flux, 128 points, 2 largeurs 32 et 48, nul désactivé : **22 522 557 octets** de sortie JSON stricte; même entrée multiaxis simple : 27 157 octets. | Conserver l'export complet et sa structure; proposer à terme un résumé explicitement séparé et index de navigation, sans perdre les cellules et statuts. |
| P2 | Langues et dialectes incohérents des routes : mode natif `--input`, F3 positional, `--output` fichiers JSON généralement mais F3 `--report` HTML; option historique acceptée pour refuser; versions doubles. | Guide unique et table des routes, puis alias stables testés; ne pas supprimer les anciennes commandes. |

Les trois premiers défauts et le libellé de version ont été transmis au constructeur S81-D. La décision d'intégrer un correctif appartient au volet logiciel et à ses tests de régression; l'audit ne revendique pas de source candidate corrigée. Le gros export n'est pas en soi un bogue numérique.

### Vérifications positives / limites

- `_require_clean_series` contient maintenant explicitement le refus `unresolved_resolution` : ancienne critique ne décrit pas V3.2.6.
- La section F3 imprime déjà les traces PASS/FAIL sur stderr; ne pas réintroduire l'ancien bug de stdout non JSON.
- Les drapeaux de lecture/qualification sont distincts. L'absence et la constante restent visibles comme refus, sans compactage ni substitution de zéro.
- Les alias exacts, liens physiques, liens symboliques en sortie et collisions entre sorties sont contrôlés pour la route native et la nouvelle route S80. Aucun test d'attaque concurrente ou de course TOCTOU n'est revendiqué.
- `s46_write_json` effectue une écriture temporaire puis remplacement atomique; `_v25_emit`, le natif et les sorties HTML F3 utilisent encore des écritures directes. La protection en entrée n'est pas une protection face à une interruption d'écriture. Choisir un nouveau chemin; une refonte éventuelle doit conserver les anciennes structures, encodage et retours.
- La politique des codes de retour n'est pas uniforme : valeur 0 peut signifier « rapport descriptif produit », valeur 2 peut signifier « contrat refusé ». Le consommateur doit lire status/numeric_ready/qualification. Une qualification ne veut pas dire détection de régime.

Le banc CLI a exécuté 51 appels (dont 23 aides spécifiques) ; les deux appels supplémentaires multiaxis et loupe sont documentés séparément. Tous les appels aux aides se terminent avec le code 0. Pour F3 selftest, le JSON est valide et les neuf traces sont sur stderr ; le rapport HTML demandé dans cette combinaison n’est effectivement pas créé.

## 3. Améliorations recommandées, ordre prudent

**Maintenant (sans toucher aux calculs)** : table de routes générée par les capacités et les signatures existantes; aide exacte; exemples réalistes français/anglais, erreurs courtes, strict JSON pour les sorties machine, description claire des codes et drapeaux; test des alias, refus et ordre des arguments. Une sortie lisible humainement doit être dérivée de la sortie canonique (pas un deuxième calcul). Les écritures atomiques généralisées peuvent arriver dans une candidate distincte après comparaison des sorties et des erreurs.

**Étape d'architecture** : conserver une distribution unique autonome avec blocs internes cohérents (lecture/contrat, calcul numérique, registre typé, nuls, relations multiscalaires, rapports/CLI/tests). Ne pas lancer un reformatage global ou une suppression en maintenant uniquement quelques fixtures; il faut tester séparément les API historiques et toutes les projections. Uniformiser les préfixes dans les nouvelles fonctions, expliciter unités et estimands, et conserver des alias stables pour les anciens noms. Séparer la présentation HTML/graphique de la computation, sans dépendance obligatoire supplémentaire. Chaque écran/image doit référencer les valeurs exactes, fenêtre, support et provenance; le rendu ne constitue pas une nouvelle observation.

**Étape scientifique séparée** : conserver les 29 mesures individuellement et par famille sans fabriquer une dimension moyenne. Garder H8 distinct de C1–C4, associer C7 aux nuls et C8 à l'observabilité dans la formulation candidate, sans renommer automatiquement les anciennes classes. Le moteur doit rester agnostique du domaine. Calibration par conditions déclarées (axe, chronologie, interaction, espace physique, multi-échelle, résolution) et abstention si non transférable; ne pas forcer 4 ni conclure à partir de la seule valeur de T_log. Distinguer condition observée, hypothèse testée, preuve disponible et autorisation d'usage scientifique.

## 4. Livrables

- GUIDE_FR.md et GUIDE_EN.md : parcours utilisateurs; demo.py crée des entrées synthétiques.
- static_audit.py, static.json, functions.csv, dependency_edges.csv : inventaire reproductible.
- dynamic_audit.py et dynamic.json : sorties des contrôles CLI.
- extra_cli.py / extra_cli.json : mesure reproductible des deux sorties d'extension.
- help.txt : aide native capturée.
- MANIFEST.sha256 : empreintes du volet, pas de données individuelles ni de copie du monolithe.

**Conclusion** : l'objectif d'un seul .py autonome est compatible avec une architecture interne structurée. La priorité visible par le novice n'est plus une fusion aveugle, mais des contrats nommés, une documentation concise, des sorties lisibles et une révision par couches qui ne détruit pas la comparabilité. Les mesures et l'interprétation restent deux couches différentes.
