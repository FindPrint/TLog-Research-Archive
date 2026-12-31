# F25-S22 quantique — géométrie réelle et information résiduelle

Deux analyses réelles distinctes, non confirmatoires. **Aucune nouvelle acquisition par nous**; une vraie nouvelle *source* Oxford publiée est exploitée pour la première fois dans la série F25. S9 est une réanalyse nouvelle de données déjà utilisées, donc pas une validation indépendante de source. Aucune inférence de causalité, intrication ni nouvelle phase.

## A. Oxford / QuEra Aquila : nouveau corpus effectivement mesuré
Source Scholin et al. (2026), *Dataset for Randomised measurements of a disorder-induced entanglement transition in a neutral atom quantum processor*, [Oxford ORA](https://ora.ox.ac.uk/objects/uuid:aef9c980-3beb-400a-909f-07908c4e6e68), [article](https://arxiv.org/abs/2604.24854), [code auteur](https://github.com/oscars47/RydSFF). Archive 884061755 octets, SHA256 144d9b8e7941e708e19696889d62c93681a16688d887e8138eab85ad12394538, 765449 membres (expérimental et simulé clairement séparés par dossier). Le serveur a ignoré la demande Range (HTTP200); téléchargement complet HTTP200 réussi. Les deux archives annexes (métadonnées et résultats traités) ont été vérifiées par SHA, leurs noms/schémas lus sans pickle ni code externe. Pas de redistribution: les termes ORA sont référencés mais aucune licence CC spécifique aux données n'a été confirmée. Les fichiers ZIP complets ne sont pas embarqués; les URLs, SHA, CRC des membres sélectionnés, indices de tirs et provenance sont préservés.

Protocole ox_protocol.json gelé avant calcul des scores; sélection lexicographique de 30 fichiers JSON chacun de 13 dossiers full_expt, soit 390 circuits. 390 tâches distinctes (identité hachée). Validation device ARN Aquila, géométrie alignée de 6 atomes, espacement 10 µm constant, registre complet, aucun décodeur parallèle, résultats de tirs individuels réels (shot_outputs pre_sequence/post_sequence). 154 à 199 tirs éligibles par circuit, 100 sélectionnés aléatoirement (préchargement complet). 39000 tirs, 21000 développement/18000 réservés; 7 groupes de réglage DEV, 6 autres held, aucune réutilisation d'identité de tâche. Quelques groupes partagent une date d'acquisition; indépendance temporelle non établie, intervalle bootstrap conditionnel par groupe seulement. Leurs mesures randomisées diffèrent entre circuits: l'objet prédictif est la valeur enregistrée, non l'état physique sous-jacent. Cible = nombre de deux atomes centraux absents en post (0..2), proxy de détection/excitation/perte; quatre sites extérieurs observés, même budget de quatre bits, pas de cible accessible au modèle. Pas de reconstruction quantique.

| Modèle | MAE held groupes égaux | RMSE |
|---|---:|---:|
| Prior DEV | .559034 | .721293 |
| Comptage | .555127 | .719660 |
| Voisinage géométrique/local | .555123 | .719689 |
| Sites bruts | .555341 | .720077 |
| Paires | .555243 | .720268 |
| Table saturée 16 motifs | .555351 | .720504 |

Le comparateur local améliore très modestement le prior (gain .003911, IC par groupe [.002290,.005148] présenté dans l'autre sens pour prior vs local dans le JSON). Le comptage est pratiquement égal, RMSE légèrement moindre. Aucun gain des approches riches: paire, gain vs local −.000120 [−.000404,.000150]; saturée −.000228 [−.000593,.000096]. Conditions variées de mesure: ne pas confondre absence de gain prédictif groupé et absence de corrélations/entanglement. Pas de native F1/F2/Tlog: quatre sites observés non contigus séparés par la cible, série trop courte, pas d'ordre temporel des tirs.

## B. Ancienne source S9 / Rydberg ladder : nouvelle tâche spatiale
Source Springer DOI10.1038/s41467-025-55947-2, ZIP exact SHA7803b3c91199dd10b5e023f1d106dcf72f437d5227bbd74a738fd5c34f47c59e, lecteur inerte S9 inchangé (restauré depuis monolithe S21, pas de pickle exécutant les classes originales). 45 fichiers de tailles L21/33/45 audités; 5 exclus pour groupes ambigus/incomplets, 1 pour <128 tirs, 39 valides. 15 fichiers DEV L21, 15 L33 et 9 L45 réservés, 4992 tirs à 128/fichier, 1920 DEV et3072 held. Site/shot/run, SORTED=1 intégral, coordonnées x/y constantes vérifiées; deux jambes physiquement alignées en échelle, centre 3 barreaux masqués (6 sites à prédire), 6 barreaux à gauche +6 droite (24 sites observés), même budget. Cible = nombre des 6 sites absents après préparation, proxy non tomographique. Ni pseudo-temps ni concaténation artificielle à travers le centre manquant; paires, voisinages, ordre spatial de période 2/3 et composantes construits séparément sur chacun des côtés. Modèles DEV alpha ridge choisi par validation laissant un fichier de côté, jamais d'ajustement held. Les noms de réglages alpha sont connus et partagés par les modèles de régression (pas cible).

| Modèle | MAE | RMSE |
|---|---:|---:|
| Prior DEV | .512337 | .586639 |
| Alpha seul | .445499 | .541622 |
| Comptage | .440440 | .538228 |
| Géométrie physique locale | .346247 | .464562 |
| Sites bruts | .347224 | .468478 |
| Géométrie + sites bruts | .350536 | .471167 |
| Géométrie + multi-échelle/domaines | .350502 | .468235 |
| Géométrie + multi-échelle + sites bruts | .353901 | .472472 |
| Paires | .346322 | .483148 |

Géométrie physique améliore nettement comptage, mais l'enrichissement multi-échelles et domaines dégrade légèrement MAE: gain −.004255 [−.007463,−.001437], 7/24 fichiers favorables. Le modèle par paires est au même MAE mais RMSE supérieure. Pas de preuve d'information supplémentaire au-delà du bon comparateur physique. IC descriptifs bootstrap fichiers, pas indépendance intégrale ni correction multiple. Pas de native F1/F2: chaque segment physique observé 6 points seulement, ne pas aplatir une échelle à deux jambes en pseudo-série.

## Autres sources
Figshare MIS Kim (déjà réellement analysé S20) URL originale HTTP403; géométrie multi-échelle S21 demeure non exécutée. Zenodo 14979884 (Kibble-Zurek) et 15103785 (Aquila 10 atomes) API HTTP403. Aucun contournement ni contact. Voir sources.json. S8 était candidat historique mais pas analysé faute d'alignement géométrie directement certifié dans ses seuls JSON.

## Rejeu
S22/frozen.py = parent S21 vérifié. Dans ce répertoire, python extract.py restaure sources S9 et candidat historique S8 à partir des payloads exacts, empreintes vérifiées. `OPENBLAS_NUM_THREADS=1 python ladder.py; OPENBLAS_NUM_THREADS=1 python score.py` : 3/3 artefacts reproduits octet pour octet, voir ladder_replay.log. Oxford: télécharger raw et task_metadata de sources.json vers ox_full.zip et ox_tasks.zip, vérifier SHA du résultat; `OPENBLAS_NUM_THREADS=1 python ox_run.py`. Archive non extraite sur disque, uniquement accès aux membres JSON sélectionnés et CRC vérifié à la lecture. Le SHA du ZIP entier et SHA des membres sont inclus dans ox_results.json, aucun identifiant de compte et aucune ARN brute redistribuée. Les résultats et ledger sont des agrégats/indices au lieu des tirs bruts Oxford. Limites: cette petite chaîne et cette tâche de prédiction ne valident pas la théorie T_log.
Rejeu Oxford indépendant dans un second répertoire achevé: ox_results.json identique octet pour octet (390 circuits, 39000 tirs, ledger et scores). Rejeu S9 multi-échelle 3/3 fichiers identiques. Aucun fichier Oxford complet ni bruts de tirs Oxford n'est inclus; la source doit être re-téléchargée au besoin.
