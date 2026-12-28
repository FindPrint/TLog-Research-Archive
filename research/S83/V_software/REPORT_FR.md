# S83-V logiciel — revue indépendante de V3.3.0 candidate

**Périmètre :** contrôles logiciels indépendants, pas une nouvelle validation scientifique. La candidate évaluée est `TLog_V3_3_0_Universel_Candidate.py`, SHA-256 `84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3`. Parent exact V3.2.7 SHA-256 `c4e57f77765be01bc916511a8594363372b2fee77524cb815d8f1f5c23a5bdd7`. Les fichiers d'origine sont intacts. Le ZIP de revue ne contient pas une seconde copie du monolithe.

## Verdict logiciel

| Famille | Contrôles réussis |
|---|---:|
| Architecture, intégrité, cinq anciennes routes, erreurs et interfaces | 36/36 |
| Deux nouvelles routes, paramètres, causalité de calcul, support, CLI et types | 84/84 |
| Calcul numérique complémentaire et contrôles d'identifiabilité | 8/8 |
| **Total des contrôles de revue principaux** | **128/128** |

Aucune anomalie bloquante reproduite sur ces octets exacts. Les nombres sont des assertions ou contrats logiciels, pas des observations scientifiques indépendantes ni des tests physiques.

## Structure et non-régression

- 334 définitions globales (fonctions et classes) dans le parent, 362 dans la candidate, aucun nom dupliqué ou supprimé. **331/334 anciennes définitions** AST inchangées; seules `main`, `v25_manifest` et `v30_capabilities` diffèrent.
- 23 enregistrements historiques (routes et autotests) préservés exactement au niveau AST des expressions; ajout de deux routes et deux autotests. **21 mutations séquentielles des tables supprimées**, table statique centrale sans mutation postérieure. Aucune ancienne route écrasée.
- Contrôle indépendant des 24/24 sections depuis leurs octets, sceau intégral, chaînes théoriques originale et V2.4 et empreinte du registre identiques. `--verify` est cohérent avec le SHA brut évalué.
- Fichier autonome copié dans un dossier isolé; `--help-all` et aide propre aux nouvelles routes, cinq anciens points d'entrée ont une sortie JSON égale après exclusion limitée des métadonnées de version, empreinte, chemin et durée. Aucun accès à des résultats de campagne nécessaire dans ce test.
- Refus sans traceback d'entrées inexistantes/malformées, alias direct/physique/symbolique, et de sortie vers le fichier source. Nouvelles routes : création exclusive des sorties, test de non-écrasement d'un fichier ordinaire, JSON strict (y compris clé dupliquée, NaN, débordement/sous-flux, requête tronquée).

## Détrendage explicitement qualifié

- Comparaison indépendante de la régression affine par sommes de différences centrées avec la tendance du moteur, en rétrospectif et dans chacune des fenêtres strictement passées. Test des supports exacts, reconstruction ancrée et conservation des valeurs brutes.
- Les résultats des 18 premières observations restent **exactement identiques dans les champs JSON comparés** lorsque les observations futures ou leur axe changent radicalement, y compris ajout d'une valeur manquante dans le suffixe admis. L'étiquette rétrospective ne revendique pas cette propriété.
- Les duplications/inversions de coordonnées, discontinuités de cadence ou valeurs manquantes ne sont pas compactées; nouveaux débuts de fenêtre documentés. Batteries brute/tendance/résidu sur la même tranche de support contigu; refuse une concaténation de supports disjoints.
- Un nul fourni reçoit la même transformation; divergence de support explicite et absence de p-value fabriquée. Entrée CSV et JSON comparables sur fixture régulière.
- Grands offsets : sur un signal autour de 10^12, comparaison du résidu aux différences décodées centrées; refus de l'étendue non représentable ±10^308 et de la variation non résolue à la résolution déclarée. Les indices entiers au-delà de 2^53 sont traités par origine décimale, sans déclarer résolue une précision déjà perdue.

## Calibration scalaire

Vérification analytique **dans un modèle connu par construction**, avec une fixture originale de la revue (12 groupes TRAIN, 6 groupes HOLDOUT, 1 cible avec dimension seulement géométrique déclarée; échelles distinctes). Vérités c=.7, d_c=3.4, a=.35. Résultats :

| Paramètre | Inféré |
|---|---:|
| c | 0.7000000000000001 |
| d_c | 3.4000000000000004 |
| a | 0.3500000000000002 |
| Max MAE log, HOLDOUT | 4.16e-16 |
| MAE inverse D, HOLDOUT | 7.01e-9 |
| D_dyn cible (vérité 3,7) | 3.7000000015592627 |
| d_geometry distinct déclaré | 3.71 |

- Altérer HOLDOUT fait échouer les portes sans modifier l'ajustement TRAIN; la cible n'a plus de D_dyn. Altérer seulement d_geometry cible ne change ni les paramètres, ni le D_dyn inféré. Changer d'unité numérique u -> 2u et les bornes du coefficient a -> a/2 préserve c, d_c et l'inversion conditionnelle.
- Refus du D unique, des courbes fixes, de la condition numérique trop mauvaise, des identités et acquisitions dupliquées même renommées, des données non positives, axes non croissants, résidu déclaré comme couplage, absence de déclaration d'indépendance et extrapolation cible.
- **Pas de certification physique.** Même une source textuellement identique pour géométrie et couplage ne prouve pas dépendance ni indépendance; le champ de diagnostic la signale et la sortie reste `DECLARED_ONLY_NOT_VERIFIED`. Pas de formule universelle ni d'intervalle d'incertitude physique calibré, pas de d_c=4 injecté. Les limites du modèle, l'erreur de la valeur d'ancrage et le couplage caché restent hors portée.

## Relecture honnête de la fixture initiale

Le protocole a été rédigé avant réception du code candidat. Le premier script CLI introduisait par inadvertance un u0=.60 à D=3.1 : c(d_c-D)/a=.60, donc point fixe exact. La candidate refuse justement cette courbe non informative, ce qui bloque aussi la création de la sortie attendue. La première exécution a donc 72/74 (deux échecs de fixture). Conservée dans `ROUTES_R0.json` et `audit_routes_R0a_constant_fixture.py`. Correction **du témoin logiciel** seul : remplacer .60 par .57, sans toucher au code ni aux prédicats des tests; dix assertions sur la calibration positive deviennent alors exécutables. Cette deuxième exécution a 84/84. Aucun benchmark HELD scientifique modifié. Le contrôle explicite de refus constant reste dans `audit_extra_numeric.py`. La feuille pré-test référence la version originale du script, maintenant conservée sous le nom ci-dessus.

## Rejouer

Dans un environnement Python avec NumPy/SciPy compatibles, conserver les deux monolithes séparément, leurs SHA bruts conformes, puis :

```sh
python audit_common.py --parent /CHEMIN/V3.2.7.py --candidate /CHEMIN/V3.3.0.py --output common.json
python audit_routes.py --candidate /CHEMIN/V3.3.0.py --output routes.json
python audit_extra_numeric.py --candidate /CHEMIN/V3.3.0.py --output numeric.json
```

Le script/audit génère les fixtures et n'utilise aucune donnée humaine, aucun réseau ni aucune donnée expérimentale privée. Le contrôle de base préalable 29/29 sur le parent, conservé dans `BASELINE_COMMON.json`, était une version initiale plus courte de la revue; les contrôles finaux sont les trois scripts ci-dessus. Les résultats/empreintes ne garantissent pas portabilité exhaustive, sécurité hostile ni validité scientifique. L'écriture exclusive par lien physique est limitée aux systèmes de fichiers compatibles et le refus sûr ailleurs est intentionnel. Les modes préfixes valent pour les requêtes admissibles et le budget déclaré; un document complet malformé n'est pas un flux streaming validé.
