# S123 — Acquisition conditionnelle de référentiel

54 mondes exhaustifs A,C,I∈{-1,0,1}, s∈{-1,+1}. Deux flux antagonistes mesurés m1=s(A+C+I), m2=s(-A+C+I). Une lecture red est la copie exacte de m1; orient mesure s; ref et col décrivent des repères hypothétiques indépendants dans la convention physique, non des capteurs réels. Cinq questions distinctes, budgets additionnels 0–4, cinq conditions (nominal, bruit borné, biais ref caché, orientation inversée cachée, repères déclarés absents). Le plan n'accède pas à la vérité. Le résultat est un ensemble fini compatible avec les bornes déclarées; publier une réponse uniquement si tous ses membres partagent le label. Un ensemble vide ou ambigu conduit à une abstention.

## Résultats exacts, plafond de deux acquisitions

| Question et condition | Redondant d'abord | Simple préfixé | Glouton | MC glouton | Optimal nominal |
|---|---:|---:|---:|---:|---:|
| A intrinsèque, nominal |18/54|54/54|54/54|54/54|54/54|
| C+I, nominal |18/54|54/54|42/54|42/54|54/54|
| Triplet, nominal |0/54|42/54|4/54|12/54|42/54|
| Triplet, bruit borné |0/54|8/54|4/54|8/54|n/a|

A plafond 4, triplet nominal 54/54 pour toutes les politiques; simple coût moyen 2,148 contre 2,593 MC, 3,296 glouton; MC 59,704 opérations de prédiction de plan par monde contre 107,852 glouton (unités déclarées, pas temps CPU). La DP optimale maximise la couverture, ne minimise pas le coût moyen, les ex-aequo de l'option optimale sont déterministes; ne pas interpréter sa dépense comme optimum de coût. Sur bruit borné, triplet à plafond 4 : simple 35/54, MC 29/54 et glouton25/54, zéro faux résultat; la couverture plus élevée n'est pas toujours celle du plan le plus sophistiqué. Sans repères, A et C+I restent identifiables avec m2 et orientation, mais seulement 12/54 triplets certifiables même après toutes les acquisitions (cas extrêmes de la grille finie). Aucun modèle ne récupère un degré de liberté absent.

## Faux certificats conditionnels sous mauvaise calibration

Sous orientation inversée cachée, A nominalement identifiable donne 18/54 corrects, 36 faux avec simple/glouton/MC. Sous biais ref caché, I donne 0 corrects/50 faux/4 abstentions avec simple; le glouton et MC donnent 4 corrects/50 faux, en exploitant parfois les limites du modèle. Le mot « certificat » désigne la logique DANS les hypothèses, jamais une preuve physique indépendante de leur validité. Quand la perturbation est réellement dans la borne déclarée, toutes les vraies hypothèses sont conservées; quand elle est cachée hors de ces bornes, une réponse unique peut être erronée. L'optimisation du coût ne répare pas une calibration fausse.

**V3.6.1 réel** : route inverse-catalog sur quatre témoins, 180 assertions, deux replays stricts. Dans la configuration A=1,C=I=0,s=1 le brut m1 laisse12 candidats; red laisse12; m2 réduit à6 sans identifier A; orient réduit à3 et identifie A=+1; ref à1 et triplet, col redondant. Orientation cachée inversée produit un résultat conditionnel A=-1 dans le contrat exact (vraie hypothèse exclue), avec causalité toujours NOT_ESTABLISHED. Si catalogue déclaré incomplet aucun certificat logique activé, même avec état unique. La procédure statistique du banc est un modèle fini de points, et V3.6.1 applique un contrat rectangulaire déclaré; aucun résultat physique ou causal indépendant. Pour une mesure réelle, des intervalles calibrés et un repère auditable sont indispensables.

57 608 assertions sur 35 100 décisions, 125 cellules de conditions/question/budget, replays identiques; voir protocole et GEL_INVERSE_R1. R0 préservé (graine des plans dépendait indûment de la vérité simulée); corrigé avant consultation des scores, aucun seuil modifié. Les plans R1 dépendent uniquement des informations accessibles. Les versions de code et sorties R0 sont archivées comme témoin de défaut, pas un résultat scientifique. 
