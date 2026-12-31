# F25-S7 — Pilotes sur données quantiques mesurées

Les données de cette section ne sont pas des simulations d'Ising. Les deux pilotes sont des contrôles de validité externe des **observations relationnelles**. Aucun estimateur TLog natif n'a été ajusté ou réexécuté; le monolithe précédent reste gelé. Il ne s'agit ni d'une découverte de phase, ni d'une validation universelle de l'intrication.

## 1. Acquisition et périmètre

* Zenodo 7697376, data/code de *Reconstructing Complex States of a 20-Qubit Quantum Simulator*, archive 538.4 MB MD5 d9151c52956280eab3824153bc6134b2, https://doi.org/10.5281/zenodo.7697376 : interrogations API et range HTTP 403 (trafic inhabituel). Non téléchargé, non testé.
* Delft DOI https://doi.org/10.4121/uuid:6e19e9b2-4a2d-40b5-8dd3-a660bf3c0a31 : API 404 et alternative timeout. ETH DOI https://doi.org/10.3929/ethz-b-000624026 : redirection HTTP puis timeout sur hôte HTTPS. Non testés.
* Source réussie, auteurs Darin Peev et Yordan Sivkov, *Simple Experimental Evaluation of a Quantum Computer via Tomography and GHZ States*, page éditeur https://www.mdpi.com/2673-4591/122/1/5, dépôt https://github.com/quantum-tomography/quantum-tomography-GHZ commit 129f88939d1b6b8fc1d8c28f6eadf74e3f3a2571, licence MIT © Darin Peev 2025 incluse. SHA Git blob et SHA256 vérifiés. Le notebook GHZ est conservé dans son état exact; aucun code du dépôt n'a été exécuté. Les quatre notebooks de tomographie Bell disponibles contiennent uniquement les matrices reconstruites, pas les comptages bruts par base; non utilisés. Les cellules supplémentaires de GHZ sont incohérentes avec le résultat ciblé (127 bits et dictionnaires saisis manuellement), exclues.
* Le résultat GHZ 9 bits ciblé est celui effectivement conservé dans la cellule index 3, 2000 tirs, 125 chaînes distinctes; cellule index 1 indique 22 oct. 2024 11:24 UTC, 2000 tirs/9 bits; cellule index 0 décrit l'usage d'ibm_brisbane. Les deux chaînes idéales représentent 644/2000=32.2%, distinct du 6.65% rapporté pour n=9 dans l'article. Nous n'attribuons pas cette archive à la figure publiée et ne prétendons pas reproduire celle-ci.
* Données Bell photoniques indépendantes : J. B. Altepeter, D. F. V. James et P. G. Kwiat, *Quantum State Tomography*, figure 7b p.30, https://research.physics.illinois.edu/QI/Photonics/tomography-files/tomo_chapter_2004.pdf . Neuf réglages, quatre détecteurs, 36 poids de comptage corrigés par les auteurs des coïncidences accidentelles et de l'efficacité des détecteurs. Ce ne sont plus des entiers de tirs bruts indépendants, malgré leur présentation sous forme numérique entière. Les valeurs factuelles et étiquettes ont été recoupées avec le notebook secondaire https://github.com/liscidini-group/thresholdqst/blob/main/bell_state_test.ipynb, cell5; seul le tableau de données factuelles de la publication primaire est livré, et non le notebook tiers.

## 2. GHZ 9 bits : réserve de tirs

Une seule acquisition, base Z uniquement. Pas d'ordre temporel ni d'identifiants de tirs. Division hypergéométrique des agrégats en 1000 tirs disjoints d'apprentissage et 1000 de réserve, sous hypothèse d'échangeabilité. Pas de nouvelle acquisition indépendante. Vingt autres divisions fixées avant analyse, sensibilités et non réplications indépendantes. Protocole SHA 69129ce572416a0bd3517c6b5766bbd04f41feb29481ca7b74f48cb294390459.

NLL (nats par observation, plus bas = meilleur), comparaison à mêmes observations:
| Modèle | NLL joint 9 bits | TV moyenne 36 paires | TV moyenne 84 triples |
|---|---:|---:|---:|
| Uniforme | 6.23832 | .34642 | .52264 |
| Produit de marginales | 6.15017 | .30987 | .51661 |
| Arbre de Chow-Liu | 3.26213 | .05655 | .09883 |
| MaxEnt pairwise exact | 2.98900 | .01855 | .03758 |
| Histogramme joint lissé | 3.09294 | .01865 | .03147 |

Toutes les alternatives relationnelles battent le produit sur 20/20 autres divisions. MaxEnt moins produit NLL −3.16117 (IC conditionnel au modèle entraîné et à l'échangeabilité [−3.28401,−3.04182]); MaxEnt moins arbre −.27314; histogramme moins MaxEnt +.10395 IC[+.04319,+.16374]. Brier joint MaxEnt .86427, histogramme .86288 (l'ordre de préférence dépend du score). Pas de bootstrap de systèmes : 1 seule acquisition. Corrélations des mesures réellement observées, mais non certification quantique : GHZ cohérent et mélange incohérent des chaînes 00…0/11…1 ont des distributions Z identiques malgré leur intrication différente. Les modèles peuvent également capturer les imperfections classiques de la mesure et de la préparation. MaxEnt est un modèle probabiliste classique, pas un nouvel hamiltonien physique, ni une mesure de TLog.

Audit: 21 splits, 120 sous-ensembles par split, conservation des comptages, toutes probabilités/NLL reproduites exactement, entrée source Git hash/sha confirmée, contrôle de loi synthétique produit séparé, pas de fuite de test.

## 3. Bell photonique : réserve de bases intégrales

**Aucune division pseudo-tirs des poids corrigés.** Neuf folds leave-one-setting-out, chaque fois huit réglages entraînement/un réglage tenu à part; normalisation par somme des poids corrigés, comparaison de prédiction des quatre issues tenues à part, chaque réglage de même poids. Identifiabilité limitée (corrélation absente non mesurée) et hypothèse d'état commun par réglage. Les modalités de correction empêchent d'interpréter ces poids comme effectifs bruts ou d'en déduire des IC multinomiaux. Tomographie MLE descriptive par facteur de Cholesky physique, cross-entropie des fréquences normalisées; zéro corrélation manquante pour inversion Pauli+PSD.

| Prédiction | NLL moyenne 9 bases | TV moyenne | TV alignées | TV croisées |
|---|---:|---:|---:|---:|
| Uniforme | 1.38629 | .17868 | .49145 | .02229 |
| Produit marginal | 1.38596 | .17561 | .49125 | .01779 |
| Inversion linéaire+PSD | 1.29497 | .12513 | .33023 | .02258 |
| Tomographie MLE | 1.17355 | .02593 | .00738 | .03520 |

MLE récupère bien la structure alignée tenue à part, grâce à la contrainte physique PSD et aux autres bases, mais **perd sur les six bases croisées**, moins informatives ici, que le produit prédit mieux. Ce n'est pas une garantie d'identifiabilité pour tout état; les bases se recouvrent entre folds. MLE toutes bases donne recouvrement avec préparation Bell φ− .986863, proche de .9868 publié; ce n'est pas une vérité indépendante, ni une estimation validée de l'intrication. 9/9 optimisations convergées, contrôle mutation des valeurs de la base tenue à part.

## 4. Rejouer

Depuis S7/quantique, avec ../frozen.py SHA b3428a63dc914ba7d9e20d23a239d350f60e14d0b9989dded1084b53c54bfc2c :
```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python run.py > execution.log
python audit.py > audit.log
python bell.py > bell_execution.log
python bell_audit.py > bell_audit.log
```
GHZ nécessite `input/contents1/GHZ_test_N_qubits.ipynb` et `input/LICENSE.txt`, source brute publiée conservée. `results.json` contient 21 paires d'histogrammes train/test, distributions prédites, scores par sous-ensemble et provenance. SHA source d'origine 625f3e701feee9eb405b784fd5f38baba630cdcbfd668ab4158011e6fc5e917b; SHA résultats 9bffec05a60f3f887808cf44d100bdee9be50b48d3f58b26f64d1c322be4021b. Bell nécessite `bell_counts.json` et `bell_protocol.json`. Aucun besoin de réseau au rejeu, aucun code externe exécuté.
