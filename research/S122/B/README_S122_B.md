# S122-B — Même dimension de retour, dynamiques orientées différentes

## Verdict

Deux dynamiques de Markov opposées peuvent avoir **exactement le même noyau de retour diagonal** à toutes les échelles et pourtant des courants opposés. L'information nécessaire à leur direction ne réside donc pas dans la seule dimension spectrale, la forme ou la puissance. Une mesure orientée et un axe d'observation qualifié sont décisifs. La direction devient rigoureusement non identifiable si l'on omet l'axe discriminant ou si l'orientation du capteur est inconnue.

Les 29 champs et les contrastes signés apportent un gain local pour le drift long, pas pour les tourbillons ni de façon universelle. Le comparateur courant+phase est plus efficace sur les deux mécanismes, mais il se trompe systématiquement si le capteur est reflété sans déclaration. Ce résultat ne valide aucun régime physique universel, ni le seuil 4 pour la direction, ni une causalité sur des données réelles.

## 1. Modèle indépendant et protocole

Protocole gelé avant calcul : SHA256 `e3474f5f1f7ad1e66696fa79f37a4db1a83f2d6a4cc81fbae7839b45d4076a58`. Géométrie : tore carré L=8 ou12, indices physiques déclarés x,y. Processus discret stationnaire uniforme, cinq transitions autorisées ; probabilités de base 8/16 de rester, 2/16 pour chacun des quatre voisins. Deux mécanismes :

- **drift**, courant net le long de l'axe x : on ajoute signe/16 à la transition +x et soustrait signe/16 à −x ;
- **vortex**, courant sur des plaquettes disjointes 2×2 : on augmente la transition cyclique locale et diminue sa réciproque de signe/16, courant global nul mais circulation locale non nulle.

Pour chaque mécanisme, signe −1,0,+1, 8 blocs DEV et 8 HELD indépendants pour chaque géométrie, une chaîne par signe/bloc, tirage stationnaire uniforme initial, 256 positions (255 transitions). 192 chaînes, dont 96 HELD distinctes. Les trois fenêtres 64/128/256 sont des préfixes emboîtés, non trois expériences indépendantes. Les variantes de mesure sont appariées aux chaînes HELD, non des chaînes nouvelles. Les blocs indépendants par mécanisme et partition sont 16 (2 géométries ×8 blocs). Les deux géométries sont présentes en DEV et HELD, il n'y a pas de revendication de transfert à une géométrie jamais vue.

Les axes et flux sont explicités : temps = tick de Markov simulé, sans horloge physique externe ; espace = cos et sin des angles x,y sur le tore, cos et sin de la phase interne de plaquette. Les observations fréquentielles sont les puissances DFT relatives sur les bandes de fréquence positive (<1/16, 1/16…1/4, 1/4…1/2 cycles/tick), et les parties imaginaires normalisées des spectres croisés cos/sin. Le profil de forme emploie moyennes, dispersions et quantiles de chaque flux, sans mélange entre ancres. Les cibles imposées sont Qdir (− contre +, nonréversibles seulement) et Qnoneq (0 contre ±). Il ne s'agit pas de crises ou de criticité observées dans la nature.

Addendum d'implémentation fixé avant mesures : les variantes HELD bruit/résolution/réflexion sont calculées aux trois préfixes afin que le modèle long signé puisse utiliser les mêmes différences d'échelle que sur le brut, sans lire de futur ni modifier son apprentissage. La campagne de retournement reste limitée à la fenêtre256 et aux deux premiers blocs HELD préfixés.

## 2. Témoin mathématique : les retours ne codent pas l'orientation

En distribution stationnaire uniforme, le renversement P* d'une transition P est la transposée. Les matrices à signe opposé satisfont exactement, en numérateurs entiers, P_−=P_+^T. Il en résulte, pour tout entier n≥0 :

(P_−^n)_xx = ((P_+^n)^T)_xx = (P_+^n)_xx.

Les diagnostics numériques sur n=1,2,8,64,256 donnent en outre un écart diagonal maximal exactement nul dans les quatre géométries/mécanismes. Le cas réversible signe0 satisfait P=P*. Les courants stationnaires orientés sont pourtant −0,125,0,+0,125 par tick. Pour les deux signes non réversibles, la production d'entropie stationnaire est identique ≈0,137326536 nats/tick ; elle est nulle pour le réversible. Ainsi ni le noyau diagonal ni cette production d'entropie scalaire ne donnent le signe du courant.

En départ stationnaire, la probabilité d'un chemin sous P et celle du chemin inversé sous P* sont égales : audit exact de leurs produits de numérateurs sur les 192 chemins, dénominateur commun. La même propriété est établie par conjugaison sous réflexion d'un axe. L'identité de retour ne suppose pas ici d'assimiler une rencontre asynchrone ordinaire d'une chaîne non réversible à P^(s+t) : cette identification exige des hypothèses supplémentaires.

Le tore est fini, et le plateau de retour est 1/L². Aucune dimension de retour asymptotique infinie n'est inférée de ce banc. Le résultat démontré est plus fort qu'« une dimension semble insuffisante » : **tout fonctionnel du seul retour diagonal est identique pour P et P*, quels que soient sa formule, ses échelles et son exactitude**. Il ne peut identifier le courant opposé.

## 3. Direction et intervention : comparateurs directs

La moyenne des incréments orientés x (drift) et la différence des traversées cycliques avant/arrière de plaquette (vortex) sont des comparateurs physiques. Les déplacements antipodaux ambigus sur le tore sont refusés ; pour les données bruitées, la circulation locale n'utilise que les pas observés stationnaires ou de voisinage. Si le grossissement supprime la phase de plaquette, le courant local est déclaré non disponible, jamais remplacé par zéro.

Sur HELD Qdir, 32 chemins par mécanisme :

| Vue | Drift correct / admissible | Vortex correct / admissible |
|---|---:|---:|
| Brut64 | 31/32 | 32/32 |
| Brut128 | 32/32 | 32/32 |
| Brut256 | 32/32 | 32/32 |
| Bruit de coordonnée (10 %), 256 | 32/32 | 32/32 |
| Grossissement par bins de taille2, 256 | 32/32 | refus 0/32 |
| Orientation réfléchie cachée, 256 | 0/32 | 0/32 |

Le dernier résultat est fondamental : l'observable continue d'avoir un signe précis, mais c'est le signe **du capteur**. Sans sa convention, l'inférence physique doit s'abstenir. Par ailleurs, même sous P0 réversible, une estimation de courant empirique est non nulle dans 15/16 chemins drift et 16/16 vortex à256 : le signe d'un courant bruité seul ne prouve pas la non-réversibilité. Il faut une évaluation de sa magnitude incertaine et du nul.

## 4. Les 29 estimations, le signe et les modèles sur réserves

V3.6.1 gelée, SHA `b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732`. 8 784 appels F3 sur les vues propres et appariées (6 flux × fenêtres), 254 736 entrées typées, 8 207 batteries disponibles descriptivement et577 refusées en préqualification :

- 217 308 AVAILABLE_POINT ;
- 8 207 AVAILABLE_CATEGORY ;
- 12 485 NON_ESTIMABLE ;
- 16 733 REFUSED_PREFLIGHT ;
- 3 AVAILABLE_ZERO.

Toutes les valeurs d'origine, catégories, statuts et unités sont archivés. Les valeurs nulles authentiques restent telles quelles dans les données ; la représentation de modélisation préfixée utilise les valeurs numériques AVAILABLE_POINT et un indicateur du statut (les trois AVAILABLE_ZERO ont donc leur statut distinct, sans les transformer en observations inventées). Les différences numériques signées sont calculées uniquement entre mêmes estimands AVAILABLE_POINT de même unité : cos/sin d'un même axe et changements de tailles64→128→256, jamais de dimension moyenne inter-ancre. Les catégories ne deviennent pas des différences numériques. La standardisation médiane/MAD et la garde de dispersion32 ULP sont calculées exclusivement sur DEV ; aucun remplissage à partir de HELD, standardisation bornée±8.

1 152 ajustements, LR et ExtraTrees, sur DEV ; indépendance de HELD par blocs L×8. Chaque champ individuel et chaque famille C2,C3,C5,C6, six couples de familles, tous les champs et les contrastes orientés sont évalués. Le JSON conserve les scores et contributions par bloc. Aucun meilleur champ n'est choisi sur HELD ni test de supériorité statistique ajusté pour multiplicité.

**Qdir fenêtre longue256 : Brier plus bas préférable.**

| Mécanisme | Modèle | Forme+puissance | +29 | +29 et signés | Courant+phase (direct) |
|---|---|---:|---:|---:|---:|
| Drift | LR | 0,3492 | 0,2808 | 0,2306 | **0,0281** |
| Drift | ET | 0,2533 | 0,2357 | 0,2182 | **0,0542** |
| Vortex | LR | 0,3193 | 0,4213 | 0,4895 | **0,0391** |
| Vortex | ET | 0,2534 | 0,2707 | 0,2640 | **0,0430** |

L'ajout des 29 et des contrastes a une utilité locale sur le drift de grande fenêtre (mais pas aux courtes), se dégrade sur les tourbillons. Le comparateur direct physique + phase gagne nettement sur la direction. Qnoneq également, mais de manière moins parfaite : à256, Brier direct LR/ET 0,0579/0,0747 (drift) et0,0782/0,0833 (vortex). La direction et la distinction stationnaire/réversible ne sont pas la même tâche.

Nombre de comparaisons favorables au modèle enrichi par rapport à forme+puissance, sur six combinaisons mécanisme×fenêtre (par tâche/apprenant) :

| Famille | Qdir LR | Qdir ET | Qnoneq LR | Qnoneq ET |
|---|---:|---:|---:|---:|
| C2 | 1 | 3 | 3 | 6 |
| C3 | 2 | 5 | 1 | 6 |
| C5 | 1 | 3 | 0 | 3 |
| C6 | 1 | 4 | 3 | 5 |
| C2+C3 | 2 | 2 | 2 | 6 |
| C2+C5 | 1 | 2 | 5 | 6 |
| C2+C6 | 1 | 3 | 4 | 5 |
| C3+C5 | 2 | 3 | 0 | 4 |
| C3+C6 | 2 | 4 | 0 | 6 |
| C5+C6 | 2 | 4 | 1 | 5 |
| Tous29 | 1 | 3 | 3 | 5 |
| Tous29+signés | 2 | 3 | 3 | 5 |

Il n'existe pas de chaîne « meilleure famille » universelle. La réponse dépend du mécanisme, de la tâche et du modèle de décision. La sélection a posteriori d'une famille prometteuse ne représente pas une validation indépendante.

## 5. Aliases rigoureuses et transport du modèle

Drift P+ et P− sont conjuguées par réflexion x→−x mod L, qui préserve chaque observation de y. Les vortex sont conjugués par réflexion y→L−1−y qui préserve x et inverse la circulation locale. L'état initial uniforme reste invariant. Les lois des observations projetées sont donc **identiques**, pas simplement proches. En contexte d'orientation inconnue ou axe manquant, aucune fonction de ces seules observations ne permet d'identifier uniformément le signe.

Le modèle projection+29 donne une exactitude apparente ET0,719 (drift256, 32 chemins) et0,562 (vortex256) dans ce tirage fini. Cependant les caractéristiques et prédictions sont vérifiées exactement identiques pour chaque chemin HELD et sa réflexion qui conserve l'axe observé. Si on interprète la réflexion comme trajectoire physique de P* (même acquisition déclarée), son étiquette physique est opposée. Sur chaque paire de contre-étiquettes à observation identique, la moyenne d'exactitude est donc exactement 1/2 et le Brier équilibré (p²+(1−p)²)/2 ≥1/4. Ceci est une borne mathématique, pas une chance empirique testée après sélection. Un 71,9 % sur une petite réserve ne peut donc pas devenir un mécanisme physique distinct. On doit conserver l'abstention lorsque la direction n'est pas identifiable.

Le transfert des modèles longs est effectué sans refit sur les mêmes chemins HELD bruités/grossis/réfléchis. Exemple ET courant+phase : exactitude1,00 et1,00 sur brut drift/vortex ; avec bruit1,00/0,938 ; grossissement1,00/0,406 ; réflexion0/0. L'apparente robustesse avec bruit ne répare pas une erreur d'orientation ou une phase spatiale disparue. La projection peut rester valide pour une autre question, jamais pour le signe omis.

## 6. Retournement temporel et dépendances algébriques

24 chemins HELD (sous-ensemble préfixé) sont retournés temporellement à fenêtre256. Pour chaque flux réel :

- la forme (moyennes, quantiles, variance) est invariante à erreur numérique max2,22e−16 ;
- la puissance réelle DFT est invariante, écart max4,44e−16 ;
- la partie imaginaire des spectres croisés normalisés entre cos/sin change de signe, écart résiduel max2,22e−16 ;
- le courant change exactement de signe (écart0).

Le spectre croisé orienté est donc différent d'une densité spectrale de puissance scalaire. Cette différence ne prouve pas une causalité dans un système inconnu : l'axe et le temps doivent être déclarés.

Dans les 4 176 entrées F3 comparées entre les chemins et leurs inversions : 1 959 numériques égales à32 ULP, 1 957 modifiées, 144 catégories égales, 116 indisponibles ou de statut différent. Certains estimateurs répondent au renversement même si les mesures de forme et de puissance sont identiques. Être sensible à une orientation n'implique pas qu'on puisse reconnaître de manière fiable le sens physique causal. En outre la relation SpectralDimensionBruteInfo=(5−SpectralBeta)/2 est vérifiée dans les 288 emplacements éligibles de ces paires, erreur0 : leurs différences ne représentent pas deux informations indépendantes.

## 7. Identification conditionnelle et contrôles

- **C8** : la direction a un témoin d'invariance exacte sous projection/réflexion ; une caractéristique robuste peut produire la même valeur sous des réalités différentes, même avec un bon score sur une petite réserve.
- **C9** : la résolution et l'orientation du capteur sont des conditions de métrologie ; un courant observé fiable n'est pas une direction physique sans cette qualification.
- **C10** : l'acquisition de cos et sin avec un axe orienté et la phase relative peut fournir l'information manquante, pas nécessairement un nouvel estimateur. Coarsening peut la supprimer.
- C1–C6 sont des axes compatibles ; absence de preuve d'une classe universelle. C7 exige un nul de réversibilité stationnaire approprié, distinct du simple test signe≠0. La référence 4 issue de S119–S121 est une référence conditionnelle de retour/intersection, **pas une référence de direction**.

Audit indépendant : 6 214 assertions, reconstruction exacte des 192 chaînes depuis graines, probabilités de chemins en entier exact sous P/P*, comparaison des courants directement et des scores par blocs. Le générateur réexécute ses 40 contrôles exacts ; les matrices de transition, paramètres et résultats sont conservés. Les figures SVG et résultats modèle sont rejouables. Aucune expérience réelle indépendante n'a été lancée, et aucun monolithe n'est modifié.

## Reproduction et fichiers

L'archive publique contient les scripts, le protocole initial/addendum, les deux SVG, les agrégats, plus **toutes les données synthétiques** paths.npz et measurements.json. Les données sont simulées, ni des enregistrements humains, ni des sources tierces. Les durées d'exécution et tailles n'entrent pas dans les résultats. 

```sh
python generate.py --protocol protocol.json --out paths.npz --oracle oracle.replay.json
cmp oracle.json oracle.replay.json
python measure.py paths.npz /path/TLog_V3_6_1_Universel_Candidate.py --out measurements.json --summary measurement_summary.replay.json --workers 4
cmp measurement_summary.json measurement_summary.replay.json
python analyze.py measurements.json --out results.replay.json --workers 2
cmp results.json results.replay.json
python audit.py paths.npz oracle.json measurements.json results.json --out audit.replay.json
cmp audit.json audit.replay.json
python plots.py results.json figures.replay
sha256sum -c SHA256SUMS
```

Les chemins d'exemple supposent un dossier courant avec les scripts publics, et les entrées synthétiques régénérées ou copiées depuis le dossier private/ de l'archive. Aucun seuil n'est relâché après inspection. Dépendances Python, NumPy, scikit-learn, matplotlib et dépendances du monolithe gelé.
