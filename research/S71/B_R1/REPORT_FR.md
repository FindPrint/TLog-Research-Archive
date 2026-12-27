# S71-B-R1 — complexité structurale, information et ordre des classes

## Statut scientifique
L'ancienne S71-B a été interrompue par une réinitialisation cloud pendant DEV; **aucun résultat HELD de cette première campagne n'est restauré ni revendiqué**. S71-B-R1 est un nouveau banc, avec protocole et code autonomes gelés avant calcul, et un nouveau namespace SeedSequence 7191001. Source V3.2.5 R3 SHA e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc, théorie et monolithe intacts. 48 groupes DEV et 64 groupes HELD, graines et IDs distincts au sein de ce banc. Les résultats ne sont pas à agréger comme des réplications conjointement indépendantes avec les autres bancs. Toutes données sont synthétiques. Modèles ajustés avant HELD, DEV seal complet dans DEV_SEAL.json. Aucun changement de seuil, protocole ou estimateur. Le rapport est descriptif de ces résultats, sans causalité ni preuve de phase physique.

## 1. Huit mécanismes et trois notions indépendantes
La complexité structurale **STRUCT** désigne ici q=3 sources latentes configurées indépendamment plutôt que q=1. Elle ne mesure pas une dimension effective estimée par les séries. Une composante de quasipériodicité contient deux fréquences; q compte les composantes indépendamment initialisées et non le nombre de pics spectraux. L'information **INFO** est un débit symbolique du générateur connu, positif ou nul, pas une entropie estimée sur le même signal. L'entropie asymptotique de la mesure d'équilibre/rotation est nulle dans les modèles réguliers; il ne s'agit pas d'une mesure empirique d'une entropie commune sur les états nonstationnaires. La divergence non bornée n'a pas de débit stationnaire comparable : INFO manquant pour ces seuls groupes.

| Mécanisme | Vérité dynamique indépendante | Débit par source DEV / HELD (nats/pas) |
|---|---|---:|
| Hopf radial µ<0 | attraction, état borné | 0 / 0 |
| Hopf µ=0 | seuil analytique, relaxation algébrique | 0 / 0 |
| Hopf µ>0 | orbite entretenue, période régulière | 0 / 0 |
| quasipériodique | rotation régulière, zéro entropie métrique de la rotation | 0 / 0 |
| carte logistique par conjugaison doublings / tripling | chaos déterministe borné, λ positif a.e. dans le modèle invariant | ln2 / ln3 |
| symboles indépendants IID | aléa stochastique, pas chaos déterministe | ln2 / ln3 |
| divergence exponentielle linéaire | non bornée, amplification mais pas folding compact | non défini |
| symboles Markov | mémoire et innovation stochastiques | .500402 / .890048 |

La famille de Hopf r'=µr−.08r³ donne un équilibre zéro stable pour µ<0, une relaxation algébrique au seuil µ=0 et une orbite stable non nulle de rayon sqrt(µ/.08) pour µ>0, avec composante de rotation. Les valeurs paramétriques DEV et HELD sont distinctes. Cela définit la transition par le mécanisme et non par une dimension ou un seuil trouvé après réserve. Les trajectoires de la carte chaotique ont un codage symbolique issu de 960 chiffres initiaux indépendants par composante (arithmétique entière, seulement 512 pas retenus); leurs symboles sont exactement ceux des 512 premiers chiffres. L'entropie et l'exposant mathématiques sont des propriétés du modèle idéal, pas une preuve asymptotique tirée de la trajectoire finie discrétisée. Une carte chaotique de faible dimension peut avoir le même débit symbolique qu'un processus IID, à q égal. Un code déterministe à branches uniformes et une suite IID ont même loi de mots de longueur finie sur ces symboles (16 mots à longueur4 pour K2,81 pour K3, probabilités égales); observer les seuls symboles ne permet pas d'identifier universellement l'origine déterministe ou stochastique. Le modèle Markov stationnaire a un débit exact h(s)+(1−s)ln(K−1), plus faible malgré une source d'incertitude. Deux composantes supplémentaires peuvent accroître le débit total sans changer le débit par source, tandis que la rotation quasipériodique à q3 a richesse structurelle et débit nul.

Les huit axes (BOUND, CRIT, STRUCT, INFO, CHAOS, DIV, STOCH, OSC) sont des vérités connues et multivaluées, pas huit états exclusifs. Dans HELD : 56/64 bornés, 8 critiques, 32 q3, 24 INFO positifs sur 56 définis, 8 chaotiques, 8 divergents, 16 stochastiques et 16 oscillations régulières entretenues/quasipériodiques. Les huit axes **ne sont pas huit degrés de liberté indépendants** : BOUND=1−DIV, INFO=CHAOS∨STOCH là où défini par construction. Cette redondance est préfixée et conservée dans le score Brier moyen, qui pondère donc certaines notions deux fois; les scores par axe sont également fournis. Aucune conclusion sur l'ordre par simple somme d'étiquettes.

## 2. Un code exclusif à quatre ou cinq symboles ne décrit pas toutes ces vérités
H4 et H5 sont ici des **codes d'expérience forcés**, non une lecture définitive des classes historiques. H4 place les réguliers bornés et le chaos borné dans C1, le seuil dans C2, la divergence dans C3 et les processus stochastiques dans C4 comme témoin. H5 strict donne C1 aux réguliers q1, C2 au seuil, C3 aux réguliers q3, C4 à la carte chaotique, C5 au témoin stochastique. Nul n'est pas équivalent à stochasticité et C5 n'est pas un régime physique. H5 strict exclut la divergence : **8/64 hors code**, couverture 87,5%. Pour le duel commun à couverture égale, la divergence est explicitement forcée dans C4, créant une collision testée, non une définition attribuée à l'auteur. Le code ordinal utilise C1…C4 plus un marqueur C5 séparé; il ne fait pas du nul le cinquième rang.

Sur les sept axes communs définis pour tous (INFO exclu dans ce diagnostic), il existe 12 tuples distincts sur 64 groupes. Même un décodeur optimal qui connaîtrait sans erreur le symbole et n'aurait pas d'autre information peut reconstruire exactement au maximum 24/64 tuples pour H4 forcé, 32/64 H5 forcé, 32/56 parmi H5 strict couverts. Tout code à 4/5 symboles et décodeur tuple-déterministe est borné respectivement à 32/64 et 36/64 sur ces groupes (somme des 4/5 fréquences des tuples les plus fréquents). Ce sont des bornes de compression descriptive sous cette définition de reconstruction, pas des bornes générales sur la prédiction probabiliste. Le code H5 forcé réduit certaines collisions et en introduit une critique : 8 groupes en chaos borné et 8 groupes divergents en C4, avec q1/q3 dans chacun.

L'ordre C1→C4 ne préserve pas la richesse structurale : proportion de q3 : 0%,50%,100%,50%. La criticité est au niveau C2 mais coexiste avec q1 et q3. C3 de complexité structurale est ici associé à un débit par source nul, tandis que le débit positif apparaît au niveau C4 pour le chaos (non défini pour divergence) et dans le témoin stochastique C5 hors ordre. Ce n'est pas une preuve absolue contre toute conception de « complexité entre criticité et divergence » : c'est un contre-exemple à sa lecture unidimensionnelle/exclusive pour les vérités opérationnelles choisies. Le nombre de modes, le taux d'information, l'attraction, le confinement et l'instabilité ne constituent pas automatiquement un axe universel.

## 3. 29 champs, H4/H5 et capacité
Deux flux synchronisés, q1 redondance latente malgré erreurs indépendantes, 3 supports n64/128/256 de la même trajectoire (stride2, pas de copies). 672 batteries sur 112 groupes, 19 488 objets champ, auxquels s'ajoutent 40 répétitions instrumentales conditionnelles DEV, 1 160 objets champ. Qualification des valeurs, catégories, unités, types, supports, refus et avertissements conservée individuellement. Aucune moyenne dimensionnelle. 137 représentations d'axes avec 28 groupes typés et ajouts/retraits individuels par champ, classe ou type (catégorie et masques restent base; certains modèles sont donc identiques par conception). Les 3 codes et les 137 représentations donnent 140 vecteurs prédictifs de 8 probabilités sur 64 groupes, 71 680 valeurs dont 70 560 correspondent à des vérités définies. Six transferts entre supports et régressions continues q, débit par source et total documentés.

La pondération H4 utilise les 7/5/6/11 classes originales; H5 candidate B-R1 utilise 6/5/10/1/7 : PermutationEntropy, SampleEn, les deux témoins multifractals sont déplacés vers le groupe structure/complexité, MaxLyapunov est seul témoin candidat de chaos, les autres témoins C4-originaux forment C5. Ce choix ne prouve aucun rôle physique; MaxLyapunov est un proxy d'instrument, pas une preuve de chaos. Les mêmes champs numériques standardisés (28, dont alias algébriques explicitement présents), catégorie et masques sont accessibles aux deux pondérations ; seul le poids de chaque bloc change. **B-R1 n'est pas S71-C** : C propose 5/4/7/3/10 entrées brutes, regroupe MaxLyapunov avec PermutationEntropy et SampleEn, conserve DFA et multifractals dans le groupe nul, et retire trois alias numériques dans son analyse primaire à 25 numériques. La pénalisation (Ridge alpha fixé dans C, df effectif ajusté dans B-R1), les données et les cibles sont également différentes. Aucun résultat de l'un n'est une réplication directe de l'autre ou d'une partition H5 fixée unique.

Ridge : total des degrés de liberté des coefficients pénalisés exactement4 (écart maximal 1e−15) dans les quatre représentations primaires et les trois modèles de codes; les intercepts et espaces de prédiction diffèrent, donc il ne s'agit pas d'une égalité absolue de capacité ou d'identité des modèles. Les codeurs sont décodés vers les mêmes axes, avec proportions conditionnelles DEV. Les codes one-hot utilisent respectivement 4/5 sorties; l'ordinal deux sorties (rang, marqueur); aucun seuil appris sur HELD. Les blocs de champs et masques ne fournissent pas de nouvelles observations indépendantes.

## 4. Quatre portes gelées, aucune confirmée
| Modèle | Brier axes HELD | NLL |
|---|---:|---:|
| Base brute sans masks/catégorie | .147096 | .452184 |
| Base simple + masks/catégorie | .147163 | .452374 |
| Base + 29 séparés | .148894 | .457265 |
| H4 pondération blocs | .147409 | .453327 |
| H5 pondération blocs | .148066 | .455134 |
| H4 code one-hot forcé | .140475 | .429947 |
| H5 code one-hot forcé | .148595 | .458522 |
| H5 ordinal + marqueur | .163338 | .596046 |

| Duel (gain = comparateur − candidat) | Gain Brier | IC bootstrap stratifié | Holm | Verdict |
|---|---:|---|---:|---|
| 29 vs base | −.001731 | [−.003152,−.000199] |1|échec|
| H5 poids vs H4 poids | −.000657 | [−.000808,−.000514] |1|échec|
| Axes base vs H5 ordinal | +.016175 | [.009071,.023122] |.065532|échec|
| H5 code forcé vs H4 code | −.008120 | [−.009307,−.007005] |1|échec|

0/4 portes conjonctives : seuil gain≥.01, IC>0, Holm p<.05, NLL non dégradée, et gain non négatif dans chaque mécanisme, couverture≥90%. Couverture de vérité des axes 98,4375% (INFO divergence absent, 64/64 groupes évalués). Le test des signes est un contrôle à hypothèse de symétrie des gains, pas une règle physique universelle. Les 64 groupes sont indépendants au sein de ce banc; les vues, axes et modèles ne le sont pas. Le modèle à axes séparés surpasse localement l'ordinal en score moyen, mais échoue Holm et surtout **perd −.10505 au sous-groupe critique Hopf µ0**. H4 code a le meilleur Brier moyen dans cette configuration malgré une borne de reconstruction de tuples plus basse : le score probabiliste moyen et la reconstruction conjointe exacte ne sont pas la même question. Il serait donc erroné d'adopter automatiquement H4, H5 ou axes non ordonnés en général, ou de prétendre que la structure physique est identifiée.

| Cible continue MAE | Base | +29 | H4 poids | H5 poids |
|---|---:|---:|---:|---:|
| q (composantes initialisées) | .9816 | .9351 | .9597 | .9601 |
| débit/source (nats/pas) | .3633 | .3995 | .3800 | .3850 |
| débit total (nats/pas) | .7253 | .7823 | .7491 | .7640 |

Le vecteur des 29 réduit localement l'erreur q de 4,7 % mais dégrade le débit/source et total; ce sont des résultats secondaires non corrigés par les quatre tests principaux. Le modèle constant q2 aurait MAE1 sur le banc équilibré : les gains de structure sont faibles. Les transferts short→long et long→short restent asymétriques : long→short Brier .152061→.150568, short→long .147954→.154131. Aucun seuil physique ne peut être transposé sur ces observations. Les métriques de tous les champs/partitions et axes sont conservées dans HELD_RESULTS.json; aucune sélection a posteriori.

## 5. Nul comme qualification, pas régime
40 nouvelles erreurs instrumentales sur 8 états DEV fixés (5 par état, A milieu), sans changement de physique ni nouvel état indépendant. Variation absolue médiane descriptive TwoNN .47464, LB .04828, MaxLyapunov .004965, D2 .03289, Hurst et DFA .003466 chacune. SpectralDimension ne renvoie une valeur qualifiée sur aucune paire. Ces variations ne sont pas des distances de dimensions comparables; elles diagnostiquent la sensibilité de chaque mesure. Aucun seuil de rejet/stationnarité/causalité et aucun FPR n'en sont déduits. Les champs indisponibles sont conservés (HELD SpectralDimension 0/384, MaxLyapunov 256/384, GraphDimension 383/384, MFA_Dim 382/384), catégorie spectral séparée; non estimabilité ≠ valeur nulle, ni preuve de mécanisme. La procédure de modèles nuls spécifiques temporels est une question distincte, pas déduite d'une répétition instrumentale.

À même état, modifier n64→128 change autour de r4 le signe LB dans 27/128 paires et TwoNN 28/128, puis n128→256 dans 16/128 et 14/128. Les valeurs r2/4/8, disponibilités et signes sont diagnostiqués séparément. Une observation plus longue peut modifier le d estimé; à d fixé, n>1 reste un facteur positif. Aucun r modifié, aucun diagnostic de criticité par d seul.

## 6. Intégrité et décision
2 800 vérifications indépendantes de supports, identités et vérités, 280 re-calculs Brier/NLL exacts (écart 0), contrôle des signes et p bruts des quatre gates; 12 tuples et bornes de reconstruction recomputés sans réajuster un modèle. Rejeu intégral 1 worker versus primaire 2, mêmes graines, **10/10 fichiers identiques à l'octet près**, y compris tous les modèles numériques JSON. Cette reproductibilité ne constitue pas de nouvelles réalisations. Aucune donnée individuelle ou modèle pickle dans le ZIP.

**Conclusion :** la séparation des sources de complexité, information, chaos et criticité est une question pertinente et falsifiable. H5 reste une proposition de partition, non un cinquième régime validé, et aucun remplacement H4/H5 ni adoption d'un arrangement n'est justifié ici. Les axes simultanés sont une façon de représenter les vérités construites, mais n'ont pas non plus réussi la totalité des critères préfixés. Les expériences de S71-C ont une définition différente des groupes, ne pas les agréger comme réplication spécifique H5. Les résultats négatifs, limites et codes forcés restent visibles. Théorie et monolithe inchangés.

## Reproduction
Depuis ce dossier, avec SOURCE chemin du monolithe exact annoncé au début :
```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONHASHSEED=0
sha256sum -c FREEZE.sha256
python run.py --source "$SOURCE" --out reproduced --stage DEV --workers 1
python run.py --source "$SOURCE" --out reproduced --stage HELD --workers 1
python summarize.py reproduced
for f in primary/*.json; do cmp "$f" "reproduced/${f#primary/}"; done
```
Le ZIP contient les données synthétiques, le code, les états de calibration et tous les résultats, pas un monolithe supplémentaire. L'ancienne campagne interrompue conserve son propre protocole sous sa propre provenance.
