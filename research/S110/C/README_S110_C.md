# S110-C — Atlas signé et visualisation C8

## Contribution

Un contrat opt-in, sans nouvel estimateur ni calcul statistique. L'entrant dans `observability.atlas` est `{"schema":"tlog-h8-response-atlas-v1"}`. Pour un rapport conjoint, il est possible de déclarer des paires `"complementary_pairs":[{"roles":["axis_role","flux_role"],"basis":"provenance et raison de la complémentarité"}]` ; au maximum 28, sans doublon non orienté ni rôle inconnu. Le statut reste DECLARED_COMPLEMENTARITY_NOT_VERIFIED, même si le déclarant le présume. Les indicateurs d'alias du H8 sont conservés. Aucun gain d'information, d'indépendance ou de causalité n'est déduit de la déclaration.

- `registry_fields` conserve les 29 entrées et leurs classes ; les contrats typed réellement utilisés par le backend sont exportés à chaque endpoint.
- `roles` contient les représentations et fenêtres, C1/C4 déclarés/proxies séparément, les 29 valeurs natives, catégories, refus et masques C7/C8, et la qualification temporelle de chaque champ.
- `profiles` conserve exactement les profils signés du H8 conjoint (données avant/après, signe, valeur nulle, delta natif, statuts) et les enrichit des masques des deux endpoints. Sur un rapport individuel, l'unique constructeur canonique de profils signés est réutilisé pour comparer les valeurs déjà calculées ; aucun appel aux estimateurs ni aux nuls.
- `qualified_native_delta` ne signifie qu'une différence numérique de la même mesure, même contrat, support déclaré complet et axe non unordered ; elle ne certifie ni un estimand stable, ni un signal physique. Le delta brut reste accessible dans les cas refusés ou non qualifiés. Aucun score de moyenne inter-ancres.
- `cross_field_profiles` conserve uniquement les paires de champs déjà demandées explicitement et évalue leurs liens connus par le registre. Opposition Hurst / DFA ou Beta / dimension brute : redondance algébrique lorsque les deux fenêtres produisent les deux valeurs. La porte spectrale et le repli RS natif restent conditionnels ; RS en F3 est un témoin distinct. Une source de calcul partagée n'est pas une seconde observation indépendante. Pour des rôles différents, aucune égalité physique ou indépendance n'est inférée du nom d'estimateur.
- `role_orientation_profiles` et `role_sign_vectors` renvoient aux tableaux originaux H8 inchangés. On ne transforme jamais la taille et l'ordre de deux fenêtres imbriquées à fin commune en un délai temporel ; même pour une horloge déclarée, le programme ne mesure aucun lead, retard ou lien causal. Les champs temporaux historiques d'une liste unordered restent visibles mais aucun delta n'est qualifié sur cette vue.
- L'ancien rapport reste inchangé sans opt-in, ainsi que le moteur V3.4.6: ce module est une réorganisation du rapport, intégrée au monolithe unique V3.5.0.

Il ne s'agit pas d'un test de prédiction, d'un modèle de régime, d'une nouvelle calibration des nuls ou d'un test de la référence 4.

## Export SVG

Cinq pages supplémentaires pour la fixture combinée A/B/C : enveloppes C8 à échelles finies (signes explicitement tranchés sous hypothèses ou ambigus, bornes rationnelles textuelles exactes), identifiabilité de la référence, qualification atlas, réponses et dépendances. Les labels tronqués possèdent un titre XML complet ; aucune courbe ou interpolation non mesurée. Les tableaux d'échelle sont des résultats conditionnels, pas un diagramme physique. Les couleurs sont des codes de statut, pas une intensité d'un phénomène. L'export ne prend pas d'autre donnée que le rapport JSON déjà produit.

## Contrôles

Suite figée avant exécution (GEL.sha256), 5 888 assertions sur la V3.4.6 et le snippet, 5 892 sur la route intégrée de la candidate. Quatre rapports réels calculés par le moteur sur des fixtures synthétiques : conjoint temps / échelle, individuel temps / non ordonné ; les deux premiers exportent chacun 116 profils (=4×29), les deux autres 29. Chacun des profils et orientations reprend ses valeurs originelles. Refus joint et paire de complémentarité inverse dupliquée sont testés, ainsi que les nuls externes nommés, la fuite de suffixe et la non-mutation des rapports. La fixture temporelle conjointe sans nul contient 47 signes positifs, 40 négatifs, 5 zéros, 24 signes indisponibles (dont 4 catégories). Les catégories restent explicites.

Le test combiné A+B+C (SVG_FIXTURE_GEL.sha256) passe sur la candidate gelée : 12 SVG en tout, dont 5 nouveaux, XML valide, rejeu exact, statut conditionnel non assimilé au physique, refus de caractère XML interdit. Les fonctions d'analyse ont été remplacées par une fonction qui échoue pendant le test de l'export : le rendu arrive néanmoins à son terme, sans re-estimation. Déclarations futures refusées sans fuite de contenu dans le rapport ni dans les images. Les exemples SVG ont été rendus avec Inkscape et inspectés visuellement, ce qui a donné lieu à une correction R1 d'espacement et de légende de l'orientation inverse (voir REVISION.md). Les 5 888/5 892 assertions et les quatre empreintes d'atlas sont strictement identiques entre R0 et R1 ; seuls les SVG ont changé. Les cinq nouvelles pages sont rejouées exactement sur la candidate R1 SHA-256 8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be. Les aperçus PNG (non contractuels) proviennent exclusivement de ces SVG. L'archive R0 complète est conservée dans R0.

Ces contrôles portent sur le logiciel, pas sur une performance empirique. Aucun nouveau corpus, seuil S109 réajusté ou critère physique démontré. Les tests natifs de chaque instrument et les anciens tests sont séparément exécutés par l'intégrateur. 

## Rejeu

Depuis la racine de la zone de recherche :
```
cd s110/C
sha256sum -c GEL.sha256
python test_atlas.py --monolith ../../s104/E/TLog_V3_4_6_Universel_Candidate.py
python test_atlas.py --integrated --monolith ../D/R1/TLog_V3_5_0_Universel_Candidate.py --output integrated_results_R1.json
python test_combined_svg.py --monolith ../D/R1/TLog_V3_5_0_Universel_Candidate.py
```
Adapter les chemins --monolith à l'emplacement de vos fichiers. Il faut les deux monolithes correspondants, inchangés, disponibles en tant qu'artefacts séparés ; cette archive ne contient pas de second moteur. Le code du snippet doit être uniquement importé dans le contexte du monolithe, et non exécuté comme un outil autonome.
