# S104-D — C7/C8, null conditionnel et acquisition à coût égal
**Statut : expériences synthétiques et démonstrations finies conditionnelles.** Aucun résultat physique universel, aucune reclassification de C1–C8, aucune calibration de la référence 4. V3.4.5 est inchangée. Les six champs C7 sont des témoins synthétiques corrélés, pas les 29 estimateurs H8.

## 1. C7 : la loi d'assignation est une condition de validité, pas un résultat de l'estimateur

Seize groupes répartis en deux strates mesurées, six champs, 600 mondes indépendants par scénario. Dans le modèle à assignation aléatoire conditionnelle, il existe exactement C(8,6) × C(8,2) = 784 assignations admissibles, contre C(16,8)=12 870 pour le modèle non stratifié inadapté. Pour chaque champ, la position de l'observation est calculée dans la distribution exacte; maxT compare à la statistique maximale sur six champs pour chaque assignation. Aucun rééchantillonnage Monte Carlo. La dépendance entre champs n'est pas supprimée.

| Scénario | Conditionnel maxT, groupes avec au moins un rejet | Conditionnel Holm | Conditionnel sans correction | Non stratifié maxT |
|---|---:|---:|---:|---:|
| Nul simple | 43/600 (7,17 %) | 31/600 | 135/600 | 37/600 |
| Nul avec confusion déclarée | 27/600 (4,50 %) | 12/600 | 118/600 | 169/600 |
| Effet sur deux champs | 366/600 (61,00 %) | 323/600 | 531/600 | 118/600 |
| Sélection sur cause cachée, nul causal | 495/600 (82,50 %) | 464/600 | 594/600 | 0/600 |

Sur l'alternative, maxT détecte au moins un champ réellement modifié dans 358/600 groupes (59,67 %) ; 20/600 groupes rejettent au moins un des quatre champs sans effet. Le test non stratifié détecte seulement 2/600 groupes avec un vrai champ modifié. Un résultat négatif sous un modèle inadapté (0/600 dans la dernière ligne) ne certifie nullement son adéquation.

**La porte empirique du nul simple est en échec** : 43/600, borne binomiale unilatérale 95 % = 9,14 %. Les critères gelés (taux ≤ 5 % et borne ≤ 7,5 %) ne passent pas. Il est incorrect de redéfinir cette porte après coup.

Un audit mathématique supplémentaire des calendriers déjà inspectés énumère 940 800 décisions d'assignation (784 × 1 200 mondes nuls). Pour chaque calendrier, la proportion maximale des assignations reconnues significatives est exactement 39/784 = 4,97449 %. La preuve générale est élémentaire : sous nul aigu et loi uniforme connue sur N assignations, le rang inclusif du maximum permet au plus floor(αN) assignations rejetées (les égalités ne peuvent qu'en diminuer le nombre). Le taux empirique 43/600 est rare mais compatible avec le niveau conditionnel exact : probabilité conditionnelle d'au moins 43 rejets = 0,011714. Cette vérification **ne remplace pas la porte empirique**, elle distingue fluctuation finie et défaut de programmation. L'enveloppe conditionnelle suppose la loi d'assignation connue; elle ne s'applique pas à la sélection cachée. La preuve porte sur le nul global aigu ; un contrôle FWER fort avec effets sur certains champs exigerait des hypothèses supplémentaires, non établies ici.

## 2. C8-R0 : la complémentarité n'est pas automatique

108 candidats finis formés de 4 familles et 27 combinaisons de nuisance. Les deux facteurs sont la forme de réponse A (linéaire/quadratique) et le signe de réponse B. Trois mesures initiales A0,A1,B0; une quatrième à choisir parmi A2,B1,B2. Les quatre stratégies ont le même coût.

Pour chaque candidat et chaque extra, il existe un partenaire d'une autre famille qui est exactement identique sur les quatre coordonnées observées (324 contrôles exacts). A2 mesure seulement la forme; B1/B2 seulement le signe. Aucun diagnostic exclusif n'est possible dans ce catalogue, même sans bruit. Les quatre stratégies donnent 0 exclusif correct sur les 1 200 mondes nominaux. Le vrai modèle n'est jamais exclu lorsque les bornes dures déclarées sont respectées. Cet exemple est un témoin analytique d'identifiabilité, pas un défaut de l'information transversale.

### Marginal n'est pas simultané

La loi de bruit entière fixée avant essais satisfait P(|e|≤2)=0,95, P(|e|≤3)=0,995, P(|e|≤5)=1. Pour six coordonnées *potentielles* et une sélection dépendante des trois premières, le contrat commun de rayon 3 protège l'ensemble des six par l'inégalité de l'union : P(tous les intervalles valides)≥1−6×0,005=97 %. Il n'est pas nécessaire de présumer que les six erreurs sont indépendantes pour cette borne; leur loi marginale doit cependant être correcte. Le test utilise une intersection sur les contraintes de la même famille, pas un ajustement séparé d'une famille à chaque point.

Pour R0 nominal, rayon 2, vrai modèle/famille exclu entre 143 et 149/1 200 selon stratégie (11,92–12,42 %). Avec rayon 3, entre 6 et 11/1 200 (0,50–0,92 %). Rayon 5 : 0/1 200. Les critères de résolution des intervalles passent, mais la séparation échoue absolument (0 diagnostic exclusif). Sous biais B caché ou dérive de forme, la garantie ne s'applique plus : greedy rayon3 exclut la vérité 470 et 558 fois sur 1 200 respectivement.

## 3. C8-R1 : un contrat de mesure mixte peut lever un alias

L'examen analytique de R0 avant lecture de ses résultats a motivé un gel indépendant R1 : deux contextes décrivent des transferts instrumentaux différents. Dans chacun, une mesure particulière apporte les deux facteurs, mais le meilleur canal change selon le contexte. Les quatre familles ont alors des réponses distinctes à cette mesure quand nuisance connue (216 contrôles exacts).

Sur 1 600 mondes nominaux, rayon3 :

| Acquisition supplémentaire | Exclusif correct | Vérité exclue |
|---|---:|---:|
| A2 fixe | 332 (20,75 %) | 22 (1,375 %) |
| B1 fixe | 0 (0 %) | 12 (0,75 %) |
| B2 fixe | 366 (22,875 %) | 15 (0,9375 %) |
| Greedy minimax | 517 (32,3125 %) | 20 (1,25 %) |

La stratégie adaptative passe les comparaisons gelées face aux **fixes indépendants du contexte** : gain sur meilleur fixe B2 = 9,4375 points, IC percentile bootstrap apparié 99 % [7,125 ; 11,8128] points. Mais l'étape suivante est cruciale : le contexte est déjà déclaré dans le contrat et le comparateur simple qui l'exploite n'avait pas été préspécifié. En réassemblant les résultats disponibles, sa performance posthoc est 698/1 600 (43,625 %). On ne peut donc pas conclure à une supériorité du greedy.

Sous contexte inversé, greedy exclut la vérité numérique dans 606/1 600 cas (37,875 %) ; sous gain caché de +8 sur la mesure mixte, 779/1 600 (48,6875 %). Le succès nominal n'établit pas l'identifiabilité d'un contexte latent.

## 4. C8-R2 : nouvelle réserve et distinction entre contexte faux/inconnu

R2 utilise des graines indépendantes et un protocole gelé après R1. 1 600 mondes nominaux nouveaux, mêmes observations comparées sous trois états du contrat : contexte exact, contexte opposé fourni à tort, contexte honnêtement déclaré inconnu. Dans ce dernier cas, le test conserve l'union de deux catalogues; un candidat doit respecter toutes les contraintes dans un seul et même contexte.

Rayon 3 :

| État du contexte | Méthode | Exclusif correct | Exclusion de la vraie famille |
|---|---|---:|---:|
| Exact | Règle simple par contrat | 734/1600 (45,875 %) | 21/1600 (1,3125 %) |
| Exact | Greedy | 537/1600 (33,5625 %) | 18/1600 (1,125 %) |
| Faux | Règle simple par contrat | 322/1600 (20,125 %) | 618/1600 (38,625 %) |
| Faux | Greedy | 260/1600 (16,25 %) | 579/1600 (36,1875 %) |
| Inconnu (union) | A2 fixe | 235/1600 (14,6875 %) | 16/1600 (1,00 %) |
| Inconnu (union) | Greedy | 161/1600 (10,0625 %) | 12/1600 (0,75 %) |

La règle simple de contexte est supérieure au greedy sur cette nouvelle réserve : écart greedy−simple = −12,3125 points, IC99 % [−14,3125 ; −10,1872] points. Même conclusion avec borne dure rayon5 (−13,3125 points). Le critère de gain greedy échoue. Tous les contrats simultanés nominalement incertains passent les critères de non-exclusion (y compris borne unilatérale binomiale 95 %), et toutes les bornes dures ont 0 exclusion. Le prix de l'honnêteté du contrat incertain est davantage d'ambiguïté. Il ne faut pas confondre une mesure capable de rendre deux facteurs identifiables *sous contrat déclaré* et une mesure capable d'identifier son propre contrat.

## 5. Ce que cela justifie pour TLog

- C7 doit expliciter quel groupe, quel mécanisme d'assignation et quel sous-ensemble de permutations est valide. Les six champs ne sont pas indépendants, et l'application brute d'un nul générique ou sans correction peut multiplier les alertes.
- C8 doit séparer les enveloppes pointwise vs simultanées, maintenir la même hypothèse/les mêmes nuisances pour toutes les coordonnées et surtout distinguer le modèle d'instrument certifié du modèle potentiellement faux. Un ensemble de compatibilité honnête n'est pas une certification du mécanisme.
- Préserver les observations complémentaires et leurs orientations plutôt que les moyenner. L'acquisition peut être utile, mais une règle simple fondée sur un contrat vérifié peut surpasser l'optimisation combinatoire.
- Aucun changement du monolithe conseillé à partir de ces seuls tests synthétiques. Aucune nouvelle règle de référence 4, et aucun transfert automatique à des observations réelles ou aux 29 estimateurs.

## 6. Rejeu
Python avec NumPy 2.3.5 et SciPy 1.17.0, un thread BLAS. Protocoles et gels préalables inclus. Le fichier incident décrit le défaut de sérialisation corrigé sans changement des calculs. Le code initial est conservé. Exécuter dans un répertoire neuf contenant les scripts :
```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python s104_d.py --output replay_fixed
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python s104_d_r1.py --output replay_r1
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python s104_d_r2.py --output replay_r2
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit_c7_exact.py --records replay_fixed/c7_worlds.json --output C7_EXACT_REPLAY.json
diff -qr results_fixed replay_fixed
diff -qr results_r1 replay_r1
diff -qr results_r2 replay_r2
cmp C7_EXACT_AUDIT.json C7_EXACT_REPLAY.json
```
Aucun jeu humain ni aucune donnée de tiers ne sont présents. Tous les mondes, paramètres de candidats, décisions, codes, protocoles, résultats, et empreintes sont inclus.
