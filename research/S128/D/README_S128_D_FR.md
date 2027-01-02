# S128-D — l'incertitude instrumentale ne suffit pas à identifier le référentiel ni le mécanisme

**Verdict :** la correction de référentiel est utile sous son modèle déclaré, et destructrice sous un marqueur désaligné ou non qualifié. La calibration simultanée par groupes améliore ici la couverture marginale mais échoue à sa porte nominale préétablie. Une contenance robuste géométrique peut être entièrement fausse pour un mécanisme latent si l'observation est indiscernable d'un autre système. V3.6.4 reste intacte.

## Montage

Quatre familles synthétiques, 80 apprentissages DEV, 156 CAL et 160 HELD indépendants. Six stress sur les mêmes 160 groupes (960 présentations appariées, pas 960 groupes indépendants). Quatre rôles/externalités, deux échelles : axis et contrôle sont des marqueurs déclarés ; cible et flux mesurent chacun le latent plus un déplacement de référentiel. Deux erreurs instrumentales bornées ±0,02 donnent une borne de pire cas ±0,04 pour une différence (sans hypothèse d'indépendance). Ces bornes sont externes et vraies pour les erreurs simulées de lecture, **mais elles ne mesurent pas l'erreur de modèle**, le biais caché ni le désalignement du référentiel.

La correction cible−axe / flux−contrôle est explicite dans la campagne, jamais effectuée automatiquement par TLog. Centre/dispersion appris sur DEV seulement, quantile CAL 36/39 par groupe maximum ou par coordonnée. Calibration gelée avant HELD ; marges statistiques déclarées distinctes des bornes instrumentales. Quatre configurations de flux : données brutes ciblées, brutes + marqueurs, corrigées ciblées, corrigées + marqueurs. Un comparateur modèle fixe (rayon .45 sur coordonnées corrigées) est déclaré sans calibration. Les huit configurations CAL et le comparateur sont évalués via 8 640 appels effectifs au catalogue inverse/contrat d'incertitude V3.6.4, avec MC séparé (8 tirages, aucun prior physique, aucune décision).

## Résultats

| Méthode, 160 HELD | Vraie valeur ponctuelle dans boîte | Vraie hypothèse possible | Vraie contenance statistique |
| --- | ---: | ---: | ---: |
| CORRECTED marginal nominal | 106 | 136 | 86 |
| CORRECTED groupes nominal | 134 | 149 | 115 |
| RAW_ALL groupes nominal | 149 | 149 | 145 |
| CORRECTED groupes déplacement commun | 134 | 149 | 115 |
| RAW_ALL groupes déplacement commun | 16 | 18 | 16 |
| CORRECTED_ALL groupes déplacement commun | 28 | 32 | 22 |

Le rang par groupe améliore la couverture de lecture ponctuelle corrigée de 66,25% à 83,75%, mais manque la porte G1 nominale de 85% (134/160 contre seuil 136). Ce résultat fini ne réfute pas la propriété conditionnelle de couverture marginale du rang sous échangeabilité ; il interdit de promouvoir la méthode sur ce banc. Ajouter les marqueurs bruts aux lectures déjà corrigées fait perdre une grande part de l'invariance au déplacement commun. La meilleure configuration n'est donc pas toujours la plus riche en flux.

**G2 passe :** sous déplacement commun +1,2, la correction ciblée conserve 149/160 vraies hypothèses possibles, contre 18/160 pour RAW_ALL groupes, mais le déplacement est ici celui exactement postulé par le modèle de correction. Un marqueur déplacé de +0,7 donne 160/160 hors catalogue corrigé. La correction ne possède aucune validité universelle hors son contrat.

**G3 passe :** le générateur construit deux mondes appariés présentant exactement les mêmes valeurs instrumentales et requêtes, mais des signes latents opposés et un biais compensateur caché. Tous les 1 440 résultats inverse/MC complets sont identiques au sein des paires. Sur 1 264 paires donnant un singleton forcé, 1 261 bonnes décisions sur 2 528 décisions appariées (49,88%). Les deux mondes sont observationnellement indiscernables, y compris avec toutes les coordonnées. Le comparateur boîte modèle fixe fournit 158/160 contenances robustes vraies nominalement et **158/160 contenances robustes fausses** dans le monde caché opposé, aucune vraie. La géométrie est correcte ; la proposition physique ne l'est pas.

**G4 passe :** la permutation cachée axis↔target et control↔flux donne 146/160 singletons faux dans CORRECTED groupes. Lorsque le support permuté est explicitement déclaré incompatible, la projection d'incertitude conserve tous les candidats comme inconnus (160/160). La V3.6.4 garde le résultat inverse et MC historiques séparés : leurs ensembles peuvent rester discriminants sous la déclaration historique erronée. Ce n'est pas une contradiction du nouveau composant, mais une raison de ne pas interpréter les anciens comptages sans le diagnostic d'incertitude.

**G5 passe :** aucune boîte statistique n'est qualifiée de contenance robuste instrument/modèle. Le classe MC H3 est inconnue, pas l'ensemble vide ; le MC ne décide rien et n'infère pas un mécanisme causal. La contenance statistique ne prouve pas une couverture conjointe si scopes CAL différents.

## Les 29 estimateurs réellement calculés

Témoin secondaire indépendant : 16 groupes de séries temporelles synthétiques, deux flux et deux préfixes 64/128, 5 présentations par série (320 batteries F3, 9 280 champs). Réponses brutes, corrigées et alias exactement identique, valeurs et statuts individuels conservés. Sur les 1 856 comparaisons par présentation :

- Brut nominal/transfert : 1 559/1 614 numériques conjointement disponibles changent de plus de 32 ULP (55 restent dans la tolérance), 178 indisponibles, 64 catégories égales.
- Correction nominale/transfert : 17/1 624 numériques changent de plus de 32 ULP (1 607 dans la tolérance), 168 indisponibles, 64 catégories égales.
- Résidu maximal de soustraction 4,44e-16 : des changements d'estimateurs persistent même à cette échelle d'arrondi, sans preuve de changement de mécanisme.
- 64 paires d'entrées F3 brutes strictement identiques dans l'alias ont toutes les 29 valeurs/statuts identiques.

La correction explicite est utile pour la stabilité de certains estimateurs sous ce transfert précis ; aucune moyenne des ancres, aucune calibration de dimension automatique, aucun certificat physique. Les 29 ne peuvent résoudre une paire identique de signaux observés ; une observation indépendante complémentaire ou un modèle instrumenté devient nécessaire.

## Reproduction

Le protocole et les graines ont été figés avant les mesures, contrôle R0 conservé (erreur de variable locale à l'écriture finale, jamais de score HELD lu). R1 corrige exclusivement ce défaut de sérialisation ; calibration R0 et R1 byte-identiques.

Six fichiers de calcul et le contre-audit sont exactement reproduits ; 93 600 contrôles intégrés à la simulation, **140 336 assertions indépendantes** (8 640 lignes, 32 cellules CAL, 54 agrégats, 1 440 paires alias, réponses des 29). Exemple CLI réel JSON identique à la sortie importée. Aucun fichier individuel réel, aucune source tierce.

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py --core /chemin/TLog_V3_6_4_Universel_Candidate.py --out /tmp/replay_s128d
    python audit.py --run /tmp/replay_s128d
    python plot.py --results /tmp/replay_s128d/results.json --out comparison.png

Monolithe gelé d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d. Quatre portes sur cinq, G1 refusée. Aucune validation physique universelle ni référence 4 démontrée.
