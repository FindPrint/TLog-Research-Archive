# S132-C — Distinguer une référence critique et un mécanisme
**Verdict :** une référence dimensionnelle fractionnaire ou égale à 4 peut émerger exactement d'une loi spécifiée, mais la référence ne suffit pas à identifier le mécanisme. Une mesure dynamique indépendante est complémentaire lorsque les profils sont confondus; elle peut être inutile ou détériorer un certificat si sa résolution ou sa qualification est insuffisante. Les préférences MC pour une question ne sont pas démontrées universelles.

## Deux modèles conditionnels
- RG canonique quartique déclaré : k=4−D, d log(u)/d log b=k−u avec coefficient non linéaire fixé à1. L'exposant linéaire S=k dans la limite u→0; l'expérience idéale de changement d'amplitude u=.25→.75 donne une différence H=−.5.
- Réponse spectrale isotrope déclarée : Jq(T)∝T^(q+1−(D+β)/a), Rq=(q+1)a−β. S=(Rq−D)/a; l'exposant pour une réponse linéaire ne dépend pas de l'amplitude, H=0.
La phase conventionnelle est signe(R−D); ni cette convention ni les résultats ne caractérisent généralement saturation/chaos/stabilité. D est la dimension géométrique déclarée, a l'exposant de transport, β le poids d'excitation, q l'ordre du moment; aucun estimateur fractal n'est ici forcé à une dimension. Le triplet a,β,q pour RG décrit une voie de mesure auxiliaire, pas un paramètre déterminant R du RG. H est une intervention idéale dans le modèle connu, pas une preuve causale observationnelle ni une acquisition réelle.
36 états : deux mécanismes × six triplets × D∈{3.5,4,4.5}. R spectral 2.5,4,4.5,5.5; R RG toujours4. 64 groupes disjoints (16 CAL,32 HELD,16 STRESS), 2304 mondes appariés. Source V3.6.5 gelée. C7 explicite nul/open catalogue, C8 observabilité, C9 bornes métrologiques, C10 acquisition. Les C1–C6 et les 29 estimateurs historiques ne sont pas modifiés; pas de calcul des 29 sur quatre lectures.

## Résultat algébrique: ce qui est identifiable dans ce catalogue
Nombre d'états (sur36) dont chaque question est identifiable par profil exact, sans bruit ni qualification d'instrument :
| Observations | R | Mécanisme | Phase | D | Joint |
|--|--:|--:|--:|--:|--:|
| O |0|0|0|0|0|
| D+A+B+Q |12|0|20|36|0|
| D+A+B+Q+S |36|28|36|36|28|
| S |18|11|36|18|11|
| D+S |36|14|36|36|14|
| D+S+H |36|36|36|36|36|
| D+A+S+H |36|36|36|36|36|

D+A+B+Q laisse 18 paires croisant mécanismes. Même en ajoutant S, quatre paires inter-mécanismes subsistent. Par exemple a=1,β=0,q=3 donne R=4 spectral et RG; pour le même D, S=4−D est identique, y compris hors du point critique. Quand D=4, S=0 pour tous les mécanismes dont R=4. Le cas R=4.5 est également partagé par deux triplets de transport/excitation distincts. Mesurer la réponse H à l'amplitude les départage dans le modèle. Dans ce catalogue fini, D+S identifie R dans 36/36 cas, mais cette propriété dépend de la discrétisation des candidats, non d'une identité universelle : si le transport ou la forme de loi est inconnu, D+S ne détermine pas R en général. Le contraste de H n'est pas universel et peut être masqué par une erreur instrumentale/dépendance non déclarée.

## Réserve HELD : budgets et diagnostics
Même budget maximal 16 lectures et 1200 unités (acquisition + planification). Une unité de planification est une convention par candidat-action, distincte du temps CPU et de coût réel. Scores MC approximatifs ne prunent jamais le catalogue réel. U compatible, L intersection exacte, K contenance de boîte. Une réponse exige U projeté unique avec L/K, absence UNKNOWN et catalogue déclaré complet. Aucune de ces conditions ne prouve que le monde réel appartient au catalogue. Tous intervalles primaires arithmétique Fraction exacte (décimales sérialisées); audit indépendant sur grille de 1200 ticks, Decimal et points intérieurs. Aucun défaut de frontière du type S131-C R0.

| Politique | R /1152 | M /1152 | Phase /1152 | D /1152 | Joint /1152 | Lectures | Coût total |
|--|--:|--:|--:|--:|--:|--:|--:|
| FIX_DABQ |47|0|79|142|0|16|640|
| FIX_DASH |89|82|89|89|82|16|800|
| FIX_DSH |146|140|150|150|136|12|620|
| GREEDY |246|227|246|246|227|16|1036.8|
| MC4 |229|195|233|237|195|16|787.9|
| MC8 |268|242|269|268|242|16|874.8|
| MC8_REF |281|192|229|227|173|16|844.9|
| MC8_MECH |287|255|198|178|138|16|871.7|
| OBS |0|0|0|0|0|4|100|
| RANDOM |138|112|115|127|71|16|677.5|

Toutes les réponses sont correctes dans les conditions déclaré-valides; 1152/1152 états vrais retenus. Les abstentions restent majoritaires. MC8–FIX_DASH +13.89pp joint IC98.75% [11.55;16.41]; GREEDY–FIX_DASH +12.59pp [9.72;15.45]. MC8_REF–MC8 R +1.128pp [−1.389;3.385]; MC8_MECH–MC8 M +1.128pp [−1.215;3.733]. Deux portes sur quatre. Les gains par priorité ne sont pas confirmés; la priorité mécanisme détériore les autres questions (joint138 vs242).
Comparaisons secondaires mêmes groupes, IC95 non ajusté : MC8–greedy +1.302pp [0.087;2.691], MC8–FIX_DSH +9.201pp [7.205;11.200]. Ces contrastes descriptifs ne constituaient pas les portes préétablies. Coût MC8 acquisition698.8 + planification176, contre exact acquisition717.5 + planification319.3; le coût de planification déclaré explique une partie de leur différence. La stratégie simple DSH économise quatre lectures et 255 unités vs MC8, avec moins de joints résolus. Une préférence opérationnelle dépend du coût réel des acquisitions, de la question posée et de la gravité de l'abstention.

### Pourquoi davantage d'acquisition n'est pas toujours mieux
FIX_DASH ajoute A, sans garantir davantage de K. FIX_DSH joint136 vs82 pour DASH. En wide, H a demi-largeur .08 > rayon .04, donc aucun K lorsqu'il est imposé; DSH et DASH zéro joint, alors que MC8 53/288 en sélectionnant d'autres informations (notamment S/Q/A). Dans DSH, H réduit U en 176/288 nominal, wide et outer, mais peut détruire K : nominal47/288, wide106/288, outer32/288, missing76/288; L disparaît aussi 144/288 en missing. Les acquisitions H et B sélectionnées par MC8 réduisent U dans 404 et 65 cas respectivement, mais H fait perdre K dans 72 cas, dépendants de l'historique. Ces chiffres conditionnels aux choix ne sont pas des effets causaux comparatifs des acquisitions. 
Limite du plan gelé : les stratégies ne peuvent pas choisir explicitement STOP. O marginal sans information est acquis par MC8 dans 396/1152 cas (score≤0 à chaque fois), jamais en première position pour MC8/greedy. Les variantes de priorité l'acquièrent parfois premier à score nul. C'est un coût de remplissage de budget, non une nouvelle source d'information et non le défaut de frontière flottante corrigé précédemment. Un futur protocole devrait comparer STOP volontaire lorsque le gain attendu est nul ou négatif, sans relire cette réserve pour choisir un seuil.

## Stress / falsifications
H caché biaisé +.5 dans RG (rend son centre identique à celui spectral) produit 6/144 faux joints MC8, 5/144 greedy, 19/144 FIX_DSH. B caché produit zéro faux joint pour les trois ici mais ne valide pas la détection générique. SPEC β+.25 hors catalogue : MC8 1 faux joint/144 mondes mixtes (72 SPEC hors catalogue, 72 RG inchangés), DSH2/144; catalogues incomplets déclarés bloquent toutes les certifications et conservent UNKNOWN. Enveloppe CAL group-max rang16/16, 32/32 groupes HELD, 4/16 stress couverts; échangeabilité supposée pour mélange nominal, pas pour stress. La qualification statistique ne devient pas K.
L'API réelle V3.6.5 renvoie causal_inference=NOT_ESTABLISHED. Aucun résultat ne prouve le seuil 4 universel ni la causalité physique. Une nouvelle acquisition physique indépendante devrait qualifier D, dispersion a, excitation β, moment q, support, et tester changement de pente sous intervention d'amplitude avec contrôle de biais et effets non linéaires concurrents (notamment hors modèles déclarés).

## Rejeu
`sha256sum -c GEL.sha256` avant exécution.
`python run.py --core /chemin/TLog_V3_6_5_Universel_Candidate.py --output evidence_replay.json`
`python analyze.py --evidence evidence_replay.json --output summary_replay.json`
`python describe.py --evidence evidence_replay.json --output descriptive_replay.json`
`python audit.py --core /chemin/TLog_V3_6_5_Universel_Candidate.py --evidence evidence_replay.json --summary summary_replay.json --output audit_replay.json`
Les quatre JSON sont comparés par cmp, source gelée incluse dans archive privée. Toutes données synthétiques, aucune donnée individuelle tierce, pas de modification monolithe.
