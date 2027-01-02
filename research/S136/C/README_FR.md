# S136-C — Une courbe courte ne répond pas à toutes les questions
**Verdict.** Une courte courbe peut laisser la dimension intrinsèque, le mécanisme et la réponse prospective indéterminés pour des raisons différentes. Il faut sélectionner les prochaines acquisitions suivant la question, non compléter un scalaire manquant par hypothèse. Les acquisitions indépendantes fixes surpassent ici le MC joint, tandis que les priorités ciblées améliorent leurs propres questions. Une stratégie qui retire structurellement les actions redondantes peut réduire le coût de planification sans suppression de preuves.

## Modèle synthétique
Cinq profils géométriques D=(d_micro,d_méso,d_macro): (2,2,2), (2,3,4), (2,4,2), (4,3,2), (2,2,4); log-masse continue par segments, les pentes déclarées sont les dimensions effectives du modèle. Gain de pente g∈{-1,0,1} sur le flux principal, mesure auxiliaire indépendante du gain. Le contrôle c donne F_s(c)=d_s+h(c), avec h(c)=c (LIN) ou c² (NONLIN). À c=0 ou +1, les deux mécanismes sont exactement aliassés; seul le contraste négatif N les sépare dans le modèle. La réponse future cible est F_macro(-1), c'est un contre-factuel du simulateur, pas une prédiction physique ni médicale. Les phases signe(d_s−3) utilisent une référence conditionnelle de travail pour cette expérience, ni modification du 4 historique ni diagnostic de chaos. Les dimensions et mécanismes sont explicitement déclarés, aucune dimension inventée à partir de quatre lectures.
A chaque action, deux réplicats de deux points, intercept commun de bloc, nuisance pente ±.04, bruit de lecture indépendant. On calcule le contraste des deux points d'un même flux, jamais la moyenne des 29 estimateurs. Axe de log-échelle, contrôle c, flux principal ou indépendant et cible du SCM distincts. C7 réfutation/open catalogue, C8 alias et absence, C9 calibration du gain/résolution, C10 choisir le prochain flux ou arrêter. C1–C6 et 29 estimateurs historiques inchangés.
Oracle F : mesure indépendante de la cible sous −1 après acquisition; archivée uniquement pour vérifier les réponses conditionnelles, exclue de TOUTES les politiques, y compris aléatoire. L'oracle ne sert ni au modèle, ni au planificateur, ni à calibrer les prédictions. Les bornes sont des déclarations exactes aux microticks, avec U possible, L intersection, K contenance totale. Nécessaire = singleton de U, éventuellement sans K; certifié = nécessaire+L/K et catalogue complet. UNKNOWN explicitement conservé pour catalogue incomplet.

## Ce que la courbe courte ne permet pas de savoir
30 états, SHORT (deux points et répétitions) donne seulement 5 profils exacts. Quatre états permettent d'identifier D, aucun n'identifie M ou la cible future; SHORT+REPEAT et SHORT+P n'augmentent pas le nombre de profils, 59 paires inter-mécanismes restent aliassées. À l'inverse SHORT+MID+LONG distingue D et gain sur les 30 états **du catalogue discret**, même sans étalon G dans cette construction; M et future restent inconnus. SHORT+LONG+G+N donne future et M mais D pour seulement6/30. SHORT+MID_I+LONG_I+N identifie les six questions sur30/30 états exacts. Ce n'est pas une preuve que tout système réel appartient à ce catalogue.
Sur les groupes réservés valides, après SHORT seul, D/phase sont nécessaires seulement32/240 par contexte; M/future/joint 0/240, gain160/240. Il reste en moyenne 7.87 hypothèses et 3.93 profils D possibles. La répétition de la même signature ne crée pas la pente méso manquante; le contrôle +1 ne distingue pas les lois linéaire/quadratique.

## Campagne primaire, planification depuis menu vide
80 groupes (DEV8, CAL24, HELD32, stress16), 2400 mondes, 960 HELD. Maximum16 lectures et 1100 unités acquisition+planification (une unité par candidat-action; coût déclaré, non CPU ni coût monétaire réel). Après lecture, identifient les leviers D/M/future, possibilité d'arrêt quand score≤0. Les fixes et MC n'ont pas connaissance de la vérité et ne consultent pas F. La sélection principale *part de zéro* : REPEAT parfois premier remplace SHORT comme même type de mesure; ne pas confondre avec répétition d'une courbe déjà disponible. La seconde réserve SHORT-R1 ci-dessous teste directement cette situation.

| Politique | D correct/960 | M correct | Future correcte | Joint correct | Lectures moy. | Coût moy. |
|---|---:|---:|---:|---:|---:|---:|
| FIX_RED |464|0|0|0|16|600|
| FIX_MATCH |853|0|0|0|16|600|
| FIX_FRAME |776|0|0|0|16|660|
| FIX_CAUSAL |110|549|549|110|16|720|
| FIX_IND |705|705|705|705|16|840|
| GREEDY |671|578|578|578|12.53|914.1|
| MC4 |642|514|502|502|12.98|698.1|
| MC8 |632|628|628|628|13.35|846.0|
| MC8_D |909|0|0|0|8.95|568.8|
| MC8_M |172|714|60|4|5.56|442.4|
| MC8_F |419|664|664|242|10.28|679.5|
| MC8_OBS |598|0|0|0|7.53|442.7|
| RANDOM |441|225|204|135|16|747.5|

Toutes réponses correctes et toutes vérités retenues HELD. Portes préétablies (bootstrap groupe stratifié, IC98.75%): MC8–FIX_IND joint −8.02pp [−9.79;−6.25] échec; GREEDY–FIX_RED +60.21pp [59.27;61.04]; MC8_D–MC8 D +28.85pp [25.94;31.98]; MC8_M–MC8_OBS M +74.38pp [73.13;75.00]. 3/4 portes. MC8 n'est pas supérieur au fixe indépendant; les priorités réussissent sur leur question au détriment des autres. 
FIX_MATCH remplace G par mesure macro à coût EXACTEMENT identique à FIX_RED (600,16 lectures): D853 vs464, +40.52pp IC95 secondaire [39.58;41.35]. Il ne résout pas M, ni future. MC8_F cible future664, vs MC8628 (+3.75pp, CI95 secondaire [1.25;6.25]), avec coût679.5 vs846; cela n'est pas une porte primaire. Les 3890 réponses futures certifiées de toutes les politiques sont compatibles avec F indépendant, pour 3890/3890, MAE physique oracle ~.02 unité dans les politiques principales. La compatibilité n'est pas une validation prospective hors modèle.
Pourquoi? FIX_IND acquiert MID_I et LONG_I indépendamment du gain, puis N. Greedy/MC tendent à choisir MID/LONG principaux moins coûteux, ce qui amplifie les problèmes de gain ou de boîtes outer. En missing, MC8 232/240 vs FIX_IND237/240; en outer MC8162/240 vs233/240. En wide, N δ=.09 > rayon .06: aucun joint certifié même si la nécessité est établie. MC8_D privilégie les étapes géométriques, n'acquiert jamais N; MC8_M choisit souvent N seul, d'où connaissance de M mais pas de D/future. MC8_F combine surtout LONG+N, parce que la cible future dépend de d_macro et du mécanisme, pas du profil méso complet. MC8_OBS interdit N/P, M non identifiable. Les rôles d'une acquisition dépendent de la question, aucun poids unique ne combine ces réponses.
 
## Falsification primaire
Gain caché MID/LONG +1: FIX_IND118/120 joints corrects (zéro faux) ; MC8 64/120 faux joints, GREEDY70/120 faux. Intervention N modifiée +2 pour LIN, imitant NONLIN: FIX_IND59/120 faux joints, MC859/120; l'oracle F indépendant rejette toutes ces futures fausses (MC8 56 compatibles/115 certifiées, FIX_IND59 compatibles/118). Les mesures causales déclarées ne garantissent donc pas la causalité réelle si le mécanisme d'intervention est mal qualifié. Profil absent (2,3,2) substitué à (2,3,4): FIX_IND8/120 faux joints, MC821/120 faux joints dont21 futures fausses. Des modèles incorrects peuvent partager une partie des labels et même une prévision future correcte; cela ne prouve pas le D. Incomplétude explicitement déclarée UNKNOWN: toutes réponses bloquées. 
CAL group-max rang24/24 α=.05 ; HELD32/32 groupes couverts, stress4/16. Cela ne constitue pas un intervalle de contenance K ni une garantie pour un biais caché.

## SHORT-R1 : réserve prospective secondaire, SHORT déjà acquis
Nouvelle graine13615121 et protocole corrigé gelé AVANT cette réserve, 8 CAL/16 HELD (480 mondes), aucun réemploi des données primaires. Même modèle et boîte, mêmes budgets; SHORT obligatoirement débité 120 et4 lectures puis choix à partir de ses U/L/K réels, budget restant980/12. Retirer structurellement les deux options REPEAT et P du menu (mêmes réponses nominales déjà disponibles ou constante), sans effacer les données; comparer GREEDY_PRUNED/MC8_PRUNED. Aucun nouveau stress dans cette réserve. 
| Politique | D correct/480 | M correct | Future correcte | Joint correct | Lectures moy. | Coût moy. |
|---|---:|---:|---:|---:|---:|---:|
| FIX_RED |237|0|0|0|16|600|
| FIX_MATCH |436|0|0|0|16|600|
| FIX_IND |355|355|355|355|16|840|
| GREEDY |326|326|326|326|13.07|677.2|
| GREEDY_PRUNED |326|326|326|326|13.07|653.6|
| MC8 |338|326|326|326|13.5|767.6|
| MC8_PRUNED |338|326|326|326|13.5|721.7|
| MC8_D |470|0|0|0|9.36|501.6|
| MC8_M |132|359|48|48|8.03|466.6|
| MC8_F |267|358|358|163|11.33|655.1|
| MC8_OBS |289|0|0|0|8.04|394.5|

Nécessaire D480/480 MC8 mais certifié338/480, dû aux boîtes insuffisamment résolues ou non contenantes. Toute réponse vraie sur HELD; 15/16 groupes couverts par CAL8 (rank8/8 α=.125). Portes secondaires préétablies IC98.333%: MC8–FIX_IND joint −6.04pp [−6.67;−5.00]; MC8_D–MC8 D +27.50pp [20.83;31.67]; MC8_PRUNED–MC8 joint exactement0 [0;0]. 1/3 porte. Aucune supériorité du MC sur fixe indépendant. Audit SHORT-R1 indépendant 365425 assertions, 16 appels V367; 240 tests de SHORT obligatoire et 240 tests du prochain choix identique lorsque U/K initial est identique dans le groupe; 2684 futures certifiées compatibles avec F. Le retrait structurel ne change aucune trajectoire d'acquisition ni nombre de certifications pour GREEDY ou MC8 dans ces observations, tout en réduisant le coût de planification 23.6 et45.9 unités respectivement. Comparaison 480/480 chemins, labels possibles et réponses exactement identiques; économie 6–32 unités greedy et32–48 MC, coût d’acquisition inchangé. Ce n'est pas une preuve statistique de non-infériorité universelle (aucune marge définie, même catalogue). Le retrait est justifié par absence d'information nouvelle attendue dans le catalogue et non par exclusion arbitraire de vrais états ou suppression des originaux. Si la mesure courte était bruitée ou incomplète autrement, une répétition pourrait aider; elle n'est pas intrinsèquement inutile. 
Le bon design dans ce banc est conditionnel à la question : FIX_IND pour maximiser réponse jointe; MC8_D pour D presque entier à faible coût; MC8_F pour cible future (358 contre326 MC8 à coût moindre), MC8_M pour le mécanisme. Aucune méthode universellement meilleure; la priorité et le coût d'erreur/abstention comptent. Les choix doivent rester falsifiables sur données nouvelles.

## Audit et rejeu
V3.6.7 SHA 37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75 intacte; API réelle finite_inverse_catalog et scope C9/MC/C10, causal_inference=NOT_ESTABLISHED. Audit primaire 1 193 347 assertions, 32 appels V367, 288 contrôles de frontières/milieux, 100 qualifications C10, 26 concordances conditionnelles/3 conflits/2 support non résolu/1 complétude non établie. Aucun contrat physique nouveau dans le monolithe.
Rejouer les deux dossiers de façon séparée avec leurs GEL.sha256. 
`python run.py --core /chemin/TLog_V3_6_7_Universel_Candidate.py --output evidence_replay.json`
`python analyze.py --evidence evidence_replay.json --output summary_replay.json`
`python audit.py --core /chemin/TLog_V3_6_7_Universel_Candidate.py --evidence evidence_replay.json --summary summary_replay.json --output audit_replay.json`
Dans SHORT_R1 : `python pruning.py --evidence evidence_replay.json --output pruning_replay.json`. Dans dossier primaire seulement: `python describe.py --evidence evidence_replay.json --output descriptive_replay.json`. Comparaison des JSON par cmp. Sources gelées et rejeux dans privé. Aucun changement monolithe, données synthétiques, aucune publication.
