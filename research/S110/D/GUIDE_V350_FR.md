# TLog V3.5.0 candidate — qualification métrologique C8

**Instrument scientifique candidat, non loi physique démontrée.** Ce fichier Python autonome constitue une évolution technique de la V3.4.6, pas une promotion des résultats de S109. Le code théorique original, les 29 estimateurs et leurs noms, les familles C1–C6, les nuls C7, la référence historique 4 et les anciennes interfaces sont conservés. Les extensions sont statiques, dans la section 03A H8 du monolithe ; aucun chargement d'un second moteur, aucun entraînement, aucun téléchargement, aucun résultat de campagne embarqué.

## 1. Exécuter

Python 3.10+ avec NumPy et SciPy (voir `--doctor` et le verrou du dépôt pour les reproductions exactes).

```sh
python TLog_V3_5_0_Universel_Candidate.py --verify
python TLog_V3_5_0_Universel_Candidate.py --selftest-all
python TLog_V3_5_0_Universel_Candidate.py --h8 --input example_observability_request.json
python TLog_V3_5_0_Universel_Candidate.py --analyze --input example_observability_request.json --output rapport.json --figures-dir figures_nouvelles
```

Les sorties JSON et le dossier de figures demandés doivent être **nouveaux** ; le code refuse l'écrasement. Le dossier contient des SVG statiques, le manifeste SHA-256 et le hash du rapport JSON canonique (sans recalcul). Le JSON est l'autorité numérique. Un manifeste final absent signifie que l'export est incomplet. Les sorties ne sont pas une prédiction, un diagnostic, un test clinique ou une causalité.

## 2. Une option dans H8, pas un moteur concurrent

Les deux schémas historiques `tlog-h8-v1` (source unique) et `tlog-h8-multiflux-v1` (rôles sur support commun) peuvent recevoir **un seul objet opt-in au niveau de la requête** :

```json
{
  "schema": "tlog-h8-observability-v1",
  "atlas": { "schema": "tlog-h8-response-atlas-v1" }
}
```

L'exemple minimal ci-dessus ne demande que l'atlas. La clé qui contient cet objet est `observability` ; on peut ajouter `envelope` et `reference` avec les objets complets documentés ci-dessous. Les trois composants sont optionnels mais au moins un doit être fourni ; un `cutoff` exclusif est obligatoire dans la requête H8. Sans option, les anciens rapports restent identiques (hors identité de version). Cette option n'altère ni `scale_contract` (S94–S104), ni `references`, ni les champs H8 historiques. Elle ne définit aucune nouvelle famille de nuls ; la correction des tests C7 reste celle du contrat historique.

`observability` est rendu séparément dans le rapport, avec `external_support_link_to_h8_verified: false`. Une déclaration externe peut être mathématiquement recevable même si le signal H8 (ou le support conjoint) est refusé : elle ne réhabilite pas ce dernier. Les valeurs externes ne sont pas déduites des 29 ancres, des fenêtres, du nombre de points n ou de l'axe H8. Aucune interpolation temporelle ou géométrique n'est supposée.

## 3. A — enveloppes de tension exactes entre échelles observées

Fixer l'échelle logarithmique `t = ln(b/b0)`, et une grandeur relative externe exacte `X(t)` (par exemple le logarithme d'un rapport sans dimension dont la définition et la provenance sont déclarées). Les points exacts et les bornes **établies indépendamment** sont des hypothèses fournies par l'utilisateur. Ne pas calculer la borne V à partir des seuls points observés et l'appeler une borne physique.

L'exemple suivant est un objet `observability.envelope` complet :

```json
{
  "schema": "tlog-h8-c8-envelope-v1",
  "available_at_exclusive": 96,
  "coordinate_definition": "ln(b/b0) déclaré indépendamment",
  "coordinate_provenance": "étalon d'échelle du protocole",
  "value_definition": "logarithme relatif X aux nœuds",
  "value_provenance": "mesures externes exactes du cas mathématique",
  "variation_bound": "5",
  "variation_provenance": "borne totale établie séparément",
  "variation_independence_declared": true,
  "lipschitz_bound": "2",
  "lipschitz_provenance": "borne établie séparément",
  "lipschitz_independence_declared": true,
  "points": [{"t": 0, "x": 0}, {"t": 2, "x": 2}, {"t": 4, "x": 1}],
  "queries": [{"t": 1, "threshold": 3}, {"t": 3, "threshold": 1}]
}
```

Les trois clés Lipschitz sont optionnelles **ensemble**. La déclaration d'indépendance doit être explicitement vraie pour chaque borne utilisée ; cela n'est pas une vérification matérielle de l'indépendance. Les coordonnées doivent être strictement croissantes ; les nœuds et requêtes sont bornés à un maximum de 128 chacun. Une requête ne peut extrapoler au-delà des nœuds. Les points d'intervalle X incertains (par exemple `x_lower`, `x_upper`) sont explicitement refusés : l'extension actuelle n'implémente pas le problème d'optimisation à nœuds incertains de l'annexe théorique.

Soient V la borne déclarée et Vmin = somme des amplitudes de différences adjacentes des nœuds exacts. Pour une requête intérieure s entre deux nœuds (a,A), (b,B), posons h = (V − Vmin)/2. La borne exacte de faisabilité marginale est :

`X(s) ∈ [min(A,B) − h, max(A,B) + h]`.

Si une borne de Lipschitz L est déclarée, intersecter cet intervalle avec les deux cônes `[A ± L(s-a)]` et `[B ± L(b-s)]`. L'incompatibilité des nœuds et des bornes est refusée. Les nœuds exacts donnent la valeur déclarée elle-même. L'enveloppe fournit le signe strict relativement au seuil choisi ainsi que les tensions du premier nœud vers la requête, de la requête vers le dernier nœud, et entre ses voisins lorsqu'elle est intérieure. Le résultat est conditionnel aux hypothèses : ce n'est ni un intervalle de confiance, ni une qualification physique.

Dans l'exemple, Vmin=3, h=1, la requête t=1 a une enveloppe [0,2] après intersection des cônes ; tout X(t=1) compatible est inférieur au seuil 3. La requête t=3 admet [0,3], donc un signe relatif à 1 indéterminé. Les valeurs exactes JSON sont des objets `{"numerator":"n","denominator":"d"}`, jamais arrondies. Les chaînes décimales explicites sont interprétées exactement ; un flottant JSON est le rationnel exact du binary64 déjà décodé (pas le décimal original). Préférer les chaînes décimales pour les mesures exprimées en base dix. Booléens, valeurs non finies, tailles hors budget et syntaxes non prévues sont refusés.

**Marginal n'est pas conjoint.** Illustration analytique : si X(0)=X(3)=0 et V=2, les requêtes t=1 et t=2 admettent chacune séparément [-1,1]. Mais X(1)=+1 et X(2)=−1 simultanément imposerait une variation totale d'au moins 1+2+1=4. Il ne faut donc pas fabriquer une trajectoire en combinant les extrémités individuelles. L'outil ne certifie jamais leur réalisabilité conjointe (`joint_extrema_certified: false`). Ce contrat ne distingue pas, à partir de nœuds finis identiques, sauts, évolution absolument continue ou variation singulière. Il ne reconstruit pas un chemin.

## 4. B — références, alias exact et étalon indépendant déclaré

Exemple de `observability.reference` :

```json
{
  "schema": "tlog-h8-reference-identifiability-v1",
  "model_structure": "free_log_scale_coefficient",
  "model_provenance": "modèle additif non restreint déclaré",
  "dimension": {
    "kind": "dimension", "estimand": "géométrie déclarée",
    "unit": "dimensionless", "provenance": "étalon A",
    "bound_status": "declared_external_bound", "lower": "3.8", "upper": "4.2",
    "available_at_exclusive": 96
  },
  "anchor": {
    "kind": "dimension", "estimand": "géométrie déclarée",
    "unit": "dimensionless", "provenance": "étalon B distinct",
    "bound_status": "declared_external_bound", "lower": "4.8", "upper": "5.2",
    "available_at_exclusive": 96, "independence_declared": true
  }
}
```

Le modèle déclaré `free_log_scale_coefficient` possède une composante libre en ℓ = ln(b/b0). Dès lors `T_R=(D-R)ℓ` et `a T_R+cℓ = a T_R' + [c+a(R'−R)]ℓ`. Cette reparamétrisation est exacte pour tout R réel ; aucun score d'un tel modèle seul ne départage les références, même hors échantillon. Une autre structure `fixed_scale_free_intercept` indique l'alias pour une même ℓ fixe avec intercept libre. Pour `fixed_log_scale_coefficient` ou `unspecified`, l'identifiabilité n'est pas établie par cette identité. Le logiciel n'examine ni un modèle arbitraire ni ses données, il qualifie **la structure explicitement déclarée**.

L'ancre externe et la dimension ne sont jamais ajustées à la cible. Les entrées `dimension` et `anchor` sont optionnelles. Le statut `not_established` doit omettre les bornes. Seules des quantités de même type (`dimension` non négative ou `log_scale_exponent` signé), estimand identique, unité dimensionless et provenance distincte avec indépendance déclarée donnent un contraste calibré conditionnel. Le code n'atteste pas que les provenances correspondent à des capteurs réellement distincts. Les bornes sont des entiers JSON ou des chaînes rationnelles/décimales exactes (pas de flottant, pas de booléen). Pour `D ∈ [Dlo,Dhi]` et `R ∈ [Rlo,Rhi]`, `D−R ∈ [Dlo−Rhi,Dhi−Rlo]`. Dans l'exemple : [-7/5,-3/5]. Le signe est négatif pour ℓ>0, positif pour ℓ<0, zéro pour ℓ=0. Les résultats de cet exemple ne sont pas physiques.

Les hypothèses fixes 2, 3, 4, 5 et 6 sont comparées séparément, si la dimension est déclarée bornée ; l'intersection de l'intervalle d'ancre calibrée avec ces références discrètes est listée. Aucun candidat n'est automatiquement sélectionné, même si un seul entier est compatible. La référence 4 demeure `HYPOTHESIS_NOT_UNIVERSAL`. Aucun ajustement, aucune p-valeur, aucun changement de la formule historique ou du seuil n'est effectué.

## 5. C — atlas de réponses, et affichages

Objet atlas minimal `{"schema":"tlog-h8-response-atlas-v1"}`. En requête multiflux, déclarer facultativement `complementary_pairs`: liste (maximum 28) de paires d'éléments de rôle **distincts** et une base textuelle, exemple `{"roles":["a","z"],"basis":"mesure transversale complémentaire déclarée"}`. Cette déclaration n'est pas une preuve d'indépendance ; elle est conservée comme métadonnée. Les paires de champs orientées restent celles de `profile_pairs` du contrat multiflux historique. Aucune paire n'est optimisée sur la cible.

L'atlas réutilise les profils H8 signés existants (et le même calcul canonique de signes côté source unique). Les valeurs, unités, catégories, signes, classes et refus restent séparés. Un signe opposé entre Hurst et DFA peut provenir de leur relation algébrique, et le code distingue ce type de dépendance des seules sources de calcul partagées. Les masques C7/C8 des extrémités sont documentés ; une p-valeur d'extrémité ne qualifie pas un contraste inter-familles. Les différences d'un même champ sont descriptives, non comparables entre estimands/unités. Un axe non ordonné ou un support refusé ne devient pas un axe temporel. Les fenêtres changent de support : micro→méso→macro n'est pas une avance, une cascade ou un délai causal. Aucun score supplémentaire, aucun mélange de 29 valeurs, aucune nouvelle estimation.

Les figures supplémentaires `observabilite-*.svg` sont des pages statiques qui affichent les valeurs rationnelles, résultats conditionnels et refus, signaux disponibles/ambigus, référence non identifiable, classes et relations explicites. Les libellés longs possèdent un titre complet ; un code couleur ne prétend pas représenter une intensité physique. Les bornes exactes sont des étiquettes, non un axe flottant approximatif. L'export n'est pas une prédiction, une nouvelle classification ni une réévaluation des estimateurs.

## 6. Disponibilité et limites

Le cutoff H8 borne les slots déclarés disponibles. A vérifie d'abord `available_at_exclusive` commun à sa déclaration ; B qualifie celle de chaque paquet. Si un paquet est futur, aucune valeur de ce paquet n'est interprétée ou réexportée dans le rapport de référence/enveloppe. Un suffixe du flux après le cutoff n'est jamais utilisé. Ces contrôles sont des vérifications de cohérence déclarative, non une authentification d'heure, d'échelle et d'acquisition. En particulier, aucune confiance n'est ajoutée si les bornes, les étalons ou la chronologie sont inventés. C7 et C8 ne transforment pas un signal calculé en preuve expérimentale.

Les tests S110 sont des preuves de comportement logiciel sur cas mathématiques et fixtures synthétiques. Les données réelles étudiées en S109 ne sont pas utilisées pour ajuster cet instrument. Ni C1–C8 ni la référence 4 ne sont promus comme une partition physique universelle. Les résultats historiques négatifs, la V3.4.6 et le cadre théorique original demeurent dans le dépôt. Cette édition porte un statut *candidate*.
