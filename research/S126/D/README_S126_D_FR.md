# S126-D — Réponses cardiaques à deux tâches déclarées, catalogue multi-échelle

**Porte de support franchie ; porte d'adoption en échec.** Les réponses de 29 champs calculés sur des intervalles cardiaques ne constituent pas automatiquement une signature transférable de tâche, encore moins de mécanisme physiologique. Le comparateur direct est meilleur dans le petit lot réservé. Aucun diagnostic, criticité ou référence universelle 4 établi ; V3.6.3 intact.

## Source primaire et qualification

Vollmer, M., Bläsing, D., Reiser, J. E., Nisser, M., Buder, A. (2023). *Simultaneous physiological measurements with five devices at different cognitive and physical loads*, version 1.0.2, PhysioNet, [DOI 10.13026/wce5-fj54](https://doi.org/10.13026/wce5-fj54). Article original : Bläsing et al. (2022), *PLOS ONE* 17(10), e0274994, [DOI 10.1371/journal.pone.0274994](https://doi.org/10.1371/journal.pone.0274994). Jeu ouvert [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Les [instructions de téléchargement](https://physionet.org/content/simultaneous-measurements/1.0.2/) autorisent explicitement le compartiment public S3. L'accès HTTP direct a expiré ; l'option publique S3 documentée a fonctionné. Les 39 fichiers nécessaires (entêtes, annotations auxiliaires et annotations de battements) sont vérifiés par les SHA-256 du manifeste PhysioNet officiel. Aucun waveform ECG brut lu ou distribué ; aucune donnée ou résultat par personne inclus dans **les deux** ZIP. Les noms des fichiers publics et leurs empreintes permettent seulement au lecteur de télécharger la source autorisée lui-même.

Le jeu provient de 13 volontaires sains portant cinq appareils simultanément. Les ECG ont été alignés et certains rééchantillonnés à 256 Hz ; des experts ont annoté les battements sur ces signaux. Nous utilisons les annotations R expertes, et non des estimations indépendantes par appareil. Leurs horodatages reposent sur un alignement partagé ; plusieurs appareils sur un sujet ne sont pas plusieurs unités indépendantes.

Les deux événements utilisés sont les boutons Faros bruts annotés FAROS_Marker/Walking et FAROS_Marker/2-Back, non les corrections manuelles qui peuvent utiliser HR et accélérométrie. Les corrections éventuellement présentes servent uniquement de garde d'écart temporel et de limites, jamais de classe cible. Le décodage indépendant vérifie l'exemple MATLAB des auteurs (indices 1-based) et les 42 413 battements annoncés.

Protocole source : repos debout, marche sur tapis, tâche cognitive auditive 2-back debout puis marche sur pente. L'ordre est fixe et non randomisé. Les marquages délimitent des **tâches** ; ils ne démontrent ni charge physiologique égale, ni mécanisme critique, ni stress causal isolé, ni régime C1–C10. La transition comporte un contexte antérieur distinct (repos ou marche). Aucun modèle ne reçoit l'identité du sujet, le rang séquentiel de la tâche ou l'horodatage absolu comme entrée. La tâche est reconnue après sa déclaration, pas anticipée.

Une source physique de deux réservoirs avait également été considérée (Gómez-González et al., DOI 10.1038/s41597-026-07686-2 ; Zenodo v2 DOI 10.5281/zenodo.23529910), mais l'API Zenodo retourne HTTP 403. Aucun accès détourné, téléchargement brut ou score n'a été tenté sur cette source.

## Gel et périmètre

Protocole et SHA-256 écrits avant lecture des annotations de battements réservées, après qualification des métadonnées et marqueurs. Découpage par personnes : six TRAIN (12 événements), trois CAL (6 événements), quatre HELD (8 événements). Les 26 événements à deux classes sont admissibles. Chaque événement exige un bouton brut unique, un éventuel marqueur manuel homologue à ≤15 s, support temporel suffisant, intervalles positifs adjacents de type1 et compris entre 0,25 et 2 secondes (garde technique déclarée, pas seuil clinique). Aucun battement supprimé pour fabriquer des écarts réguliers.

Le relevé PRE contient les 128 intervalles adjacents terminés au moins 20 s avant le bouton, bornés par l'événement précédent et une zone de 240 s. POST contient les 128 premiers intervalles débutant au moins 20 s après le bouton, bornés par l'événement suivant et une zone de 240 s. Les longueurs 48/80/128 sont des fenêtres emboîtées sur ces mêmes relevés, pas six acquisitions indépendantes. On conserve les mesures en secondes par intervalle RR sur l'axe d'indice de battement, **pas une série à cadence uniforme** ; l'ordre F3 reste non qualifié en temps physique. Durées HELD :

| Intervalles | PRE (s) | POST (s) |
|---:|---:|---:|
| 48 | 31,05 | 29,71 |
| 80 | 51,77 | 48,18 |
| 128 | 83,44 | 76,16 |

Un nombre égal de battements n'est donc pas une durée physique égale. Cette différence dépend elle-même du rythme cardiaque.

## Catalogues et abstention

Pour chaque fenêtre PRE/POST, les 29 champs F3 sont calculés via V3.6.3 : 156 batteries, 4 524 slots typés. Les profils utilisent les différences signées POST−PRE de chaque entrée numérique disponible aux deux vues, à chacune des trois échelles. Rien n'est moyenné entre dimensions ou estimateurs. Le catalogue retient les coordonnées complètes sur TRAIN dont l'étendue dépasse 32 ULP ; une valeur absente produit un refus de profil. Distance = maximum des écarts absolus coordonnée par coordonnée, normalisés par étendue TRAIN. La distance d'une classe est le minimum sur ses profils TRAIN. La borne empirique de classe est le maximum des distances au vrai label CAL ; une classe est retenue seulement si sa distance ne dépasse pas cette borne.

Le comparateur direct utilise la même règle avec différences de moyenne RR, écart-type, RMSSD, lag1, médiane, minimum et maximum. Une règle complémentaire prédit marche si le RR moyen macro diminue, 2-back s'il augmente, abstention à zéro. Ce témoin simple n'est pas une propriété physiologique universelle.

Même bilan de battements fournis dans les deux catalogues. Le calcul F3 et la construction de 71 coordonnées mobilisent plus de calcul que les 21 coordonnées directes ; aucun coût physique de l'instrumentation, des cinq dispositifs, des annotations expertes et du bouton externe n'est estimé. Aucune disponibilité instantanée de l'expertise ECG présumée.

Porte : minimum de 5/2/3 sujets complets TRAIN/CAL/HELD ; vrai label inclus ≥90 %, ≥50 % de singletons, erreur conditionnelle ≤10 %, taux de singletons corrects au moins égal à la règle du signe RR. Trois sujets CAL offrent une référence empirique très faible, non un intervalle de confiance conformal. Pas de p-valeur ni pseudo-réplication.

## Résultats sur huit événements HELD (quatre sujets)

| Méthode | Vrai label inclus | Ensembles vides | Ambigus | Singletons corrects | Singletons faux |
|---|---:|---:|---:|---:|---:|
| F3 signé, 71 coordonnées | 2/8 | 5 | 2 | 0 | 1 |
| Direct RR, 21 coordonnées | 4/8 | 4 | 2 | 2 | 0 |
| Signe RR moyen | 4/8 | 0 | 0 | 4 | 4 |

Le support est complet, la porte d'adoption échoue. Le catalogue direct ne démontre pas non plus une couverture fiable : la moitié de ses ensembles sont vides. Le taux d'erreur nul de ses deux singletons est très imprécis. F3 produit un singleton faux ; l'abstention ne garantit donc pas la sécurité de classification. Aucun de ces résultats ne permet un classement par pathologie ou régime physique.

## Pourquoi ? Diagnostic exploratoire, sans modifier les portes

En regardant seulement le profil TRAIN le plus proche, **sans la règle d'abstention**, les 21 coordonnées directes donnent 7/8 labels uniques corrects ; F3 donne 3/8 labels uniques corrects (5/8 vrais labels inclus si on conserve les égalités). Ce diagnostic après coup n'est pas une nouvelle méthode confirmée ni une autorisation de forcer une décision. Distance au catalogue et règle de transfert/abstention sont deux obstacles distincts.

Parmi les six événements F3 où la bonne classe est rejetée, la coordonnée réalisant l'écart normalisé maximal du plus proche prototype de la bonne classe est MFA_Dim à 128 (2), MultifractalDeltaAlpha à 80 (2), GraphDimension à 80 (1) et LevinaBickel à 128 (1). Tous les champs sont maintenus ; ceci n'autorise aucun retrait post-hoc. La distance maximale est sensible à un seul estimand instable ou non transférable ; les étendues TRAIN avec seulement six sujets peuvent sous-estimer la dispersion instrumentale et physiologique. Les écarts pourraient relever de la cadence, résolution, diversité des volontaires ou réponse à la tâche ; aucun mécanisme unique démontré.

Le signe RR réussit 3/4 marches mais 1/4 tâches 2-back, contredisant une règle uniforme de sens. L'ordre fixe peut mélanger récupération, anticipation, rythme préalable et réponse ; ce banc ne les sépare pas. Les comparateurs directs exploitent un estimand proche du rythme cardiaque, alors qu'une géométrie locale n'a pas nécessairement la même stabilité. Il faudrait un nouveau protocole équilibrant l'ordre des tâches et mesurant séparément le retour à l'équilibre. Pas de nouvelle classe physique ni de modification moteur.

## Rejeu

Depuis le kit :
- python fetch_source.py DATA
- OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py --data DATA --core /chemin/TLog_V3_6_3_Universel_Candidate.py --output results.json --detailed LOCAL_NOT_FOR_REDISTRIBUTION.json
- python audit.py --data DATA --detail LOCAL_NOT_FOR_REDISTRIBUTION.json --result results.json --output audit.json

696 assertions indépendantes : décodeur MIT alternatif, preuve des horodatages de l'exemple source, 39 empreintes, cohérence des intervalles, découpage par groupe, distances, bornes CAL et décisions. Les résultats agrégés et le détail de travail sont rejoués exactement, mais le détail individuel ainsi que les fichiers de la source restent hors des deux archives. Les artefacts de rejeu ne sont que des agrégats et empreintes, pas des trajectoires. Exactitude dans le même environnement, sans garantie bit à bit universelle.
