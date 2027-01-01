# S107-B — Banc hydraulique réel : géométrie, mesures temporelles et réglage de vanne

**Statut :** étude rétrospective sur un véritable banc expérimental, une seule installation. Ni diagnostic futur de panne, ni loi physique de dimension, ni validation externe sur un second banc. V3.4.6 et les théories originales inchangées. Les valeurs 73/100 sont des annotations des réglages expérimentaux de vanne (voir source), pas des classes TLog.

## 1. Qualification, gel et plan de mise à l'épreuve

Source [UCI Condition monitoring of hydraulic systems](https://archive.ics.uci.edu/dataset/447/condition+monitoring+of+hydraulic+systems) (Helwig, Pignanelli, Schütze, 2015 ; DOI [10.24432/C5CW21](https://doi.org/10.24432/C5CW21), CC BY 4.0). L'éditeur documente 2 205 cycles de 60 secondes, des signaux à 100/10/1 Hz, des réglages imposés de quatre composants et leurs annotations. Seuls les deux capteurs PS1/PS2 (pression en bar 100 Hz) et le profil sont sélectionnés. L'éditeur documente un temps commun au cycle, mais aucune colonne horodatage matériel ; des phases simultanées à résolution plus fine ne sont pas indépendamment vérifiées. Les autres réglages, capteurs virtuels, étiquettes et flag de stabilité ne sont jamais des caractéristiques des modèles. Voir [SOURCE](SOURCE.md).

Le protocole a été scellé avant téléchargement (`GEL_PROTOCOL.sha256`), le code avant lecture des données (`GEL.sha256`). Éligibilité : parmi les cycles avec indicateur de stabilité = 0, retenir seulement vanne 100 versus 73. Pour chaque triplet de nuisance (refroidisseur, fuite de pompe, pression d'accumulateur), il faut au moins quatre cycles admissibles de chacun des deux réglages de vanne. Les triplets sont ordonnés par SHA-256 et répartis 50/20/30 % (arrondis bas TRAIN et CAL). Les deux cycles choisis par classe et triplet sont aux positions quartile et trois-quarts de leur liste d'indices, aucun choix sur les signaux. Chaque triplet regroupe **toutes** ses occurrences, pas de séparation aléatoire de lignes.

| Lot | Triplets disjoints | Cycles (2×2 par triplet) |
|---|---:|---:|
| TRAIN | 18 | 72 |
| CAL | 7 | 28 |
| HELD | 11 | 44 |
| Total | 36 | 144 |

Le sceau de la sélection, calculé avant la lecture analytique des signaux : `de1bc49708c57bbc60185090a2fa85fdca2872bdff84a9d127580d39613238ed`. Les indices sont reconstruits localement depuis le profil officiel. Le gel des ajustements TRAIN, vérifié avant CAL et HELD : `f23764a6dd1fe2ba1eac7694e180e245e035f9654e33b38379370da55c7e8e1e`. Aucun réglage sur CAL ou HELD. Le résultat est un test de transfert à des **combinaisons de nuisance inconnues** sur le même banc, pas un essai prospectif sur un autre banc. Les 44 cycles ne valent pas 44 indépendances; les 11 triplets sont l'unité de bootstrap (il peut encore exister des dépendances entre triplets). Le document UCI indique que la vanne est déjà une cible facile, et des méthodes antérieures la classaient parfaitement.

## 2. Lectures comparables

Les deux voies sont anti-repliées puis décimées à 5 Hz par `scipy.signal.resample_poly(1,20,padtype='line')` sur le cycle complet. Trois fenêtres emboîtées de 75/150/300 points (15/30/60 s) sont extraites ensuite. **Le filtre peut utiliser des valeurs ultérieures aux préfixes**, donc les lectures ne sont pas des prédictions causales/alertes précoces. Les comparateurs voient le même budget source; aucun gain n'est obtenu par acquisition supplémentaire. Les deux pressions ont la même unité, mais leur métrique physique exacte et leurs résolutions ne sont pas certifiées.

- **U_LINEAR** : marges (moyenne et écart-type à l'intérieur d'une seule voie, étendue, IQR et quantiles), covariance et corrélation entre voies. Pas de moyenne des ancres ou dimensions.
- **U_NONLINEAR** : ajout de six corrélations transformées (quadratiques et valeurs absolues centrées).
- **U_GEOMETRY** : ajoute cinq mesures directes de nuage (LB, TwoNN natifs et F3, PCA95), rapport de valeurs propres et trois quantiles de distance, avec statuts d'admissibilité. Le natif travaille en métrique euclidienne brute, F3 possède une métrique standardisée ; ils ne sont pas réassimilés.
- **T_RAW** : lecture marges+ordre, 300 points distincts par voie, soit 600 pour les deux, et trois préfixes emboîtés (redondance des fenêtres intrinsèque), corrélations retardées et incréments.
- **T_29** : T_RAW enrichi des 29 sorties F3 historiques séparées selon chacune des deux voies et chacun des trois préfixes, avec les refus et catégories explicites.
- **J_SIMPLE** : U_NONLINEAR + T_RAW. **J_FULL** : J_SIMPLE + géométrie directe + 29. Les variantes **J_C2/C3/C5/C6** ajoutent une seule famille historique à J_SIMPLE; C1 (étendue/IQR) et C4 (retards) sont les proxies descriptifs déjà présents, pas une qualification de régime. C7/C8 sont les contrats de nullité et de métrologie, pas des nombres à fusionner aux ancres.

Toutes les lectures sont testées par les mêmes deux modèles fixés (LR L2, ExtraTrees), normalisation robuste sur TRAIN exclusivement, sélection de variables par disponibilité et dispersion, masques de statut distincts. Les nuages sont triés uniquement pour la représentation canonique en calcul géométrique sans chronologie ; les 29 utilisent les séries ordonnées originales. Le programme vérifie explicitement égalité des géométries et des descripteurs non ordonnés après inversion des lignes de chaque préfixe.

## 3. Résultats réservés

Toutes les 22 combinaisons de méthode et modèle atteignent 44/44 (100 %) de classification. Ce score ne constitue pas un progrès nouveau sur cette tâche facile. Le score de Brier (probabilités, plus petit = meilleur), calculé sans refit, distingue encore les modèles :

| Lecture | LR | ExtraTrees |
|---|---:|---:|
| U_LINEAR | .041672 | .011522 |
| U_NONLINEAR | .015565 | .013826 |
| U_GEOMETRY | .012705 | .015037 |
| T_RAW | .000708 | .000041 |
| T_29 | .000418 | .000088 |
| J_SIMPLE | .000642 | .000136 |
| J_FULL | .000366 | .000246 |
| J_C2 | .000476 | .000095 |
| J_C3 | .000614 | .000108 |
| J_C5 | .000567 | .000091 |
| J_C6 | .000479 | .000207 |

**0/3 portes prédéfinies réussies.** L'ajout géométrique par rapport au non-linéaire améliore LR de 18,37 % (IC99 de la différence absolue de Brier [−.004859 ; .011891], contient zéro) et dégrade ET de 8,76 % (IC [−.003857 ; .002676]). Le passage T_RAW→T_29 réduit l'erreur LR de 40,97 % (IC99 strictement positif [+0.00000683 ; +0.00052587]) mais augmente l'erreur ET de 117,09 % (IC inclut zéro). J_SIMPLE→J_FULL réduit l'erreur LR de 43,06 % (IC99 strictement positif [+0.00000453 ; +0.00052116]) mais dégrade ET de 80,82 % (IC inclut zéro). Les pourcentages sont relatifs à des Brier très faibles, les différences absolues petites. Aucun des trois gains n'est confirmé sur les deux familles de modèles. L'exploration des sous-familles ne certifie aucune d'elles. Les intervalles sont descriptifs par contraste sur 10 000 rééchantillonnages appariés de triplets, non une correction de multiplicité globale. La porte exige les deux modèles.

Le comparateur temporel simple T_RAW est très fort, et seul l'accès à la chronologie permet les caractéristiques ordonnées. La géométrie directe sans temps est informative, mais le recul du Brier LR ne reproduit pas le résultat S106-B dans deux modèles. Les mesures directes sont une hypothèse complémentaire, pas une nécessité démontrée. La lecture J_FULL ne peut pas être attribuée à LB isolément; l'analyse d'ablation synthétique A est distincte.

## 4. C7/C8 : qualification et fragilité

Les 864 batteries historiques demandées (144 cycles × 3 préfixes × 2 voies) produisent 25 056 sorties : 24 691 disponibles, dont 864 catégorielles, 365 non estimables (338 SpectralDimension, 23 GraphDimension, deux DFA_Dim et deux Hurst). Le registre possède les 29 sorties encore séparées ; les statuts de refus ne sont pas transformés en zéros. Les familles rapportent C2 6 046 disponibles / 2 refus ; C3 4 320 / 0 ; C5 5 161 / 23 ; C6 9 164 disponibles (incluant 864 catégories) / 340 refus. La disponibilité est un contrat numérique, pas la validité d'une dimension physique.

C7 **non qualifié** : aucun mécanisme de randomisation contrôlée documenté permettant une permutation valide des groupes, aucune certification d'échangeabilité des calibrateurs et de la réserve provenant du même dispositif. Avec sept triplets CAL, même un rang par groupe aurait une résolution minimale 1/8, supérieure à .05. Les scores CAL sont seulement descriptifs ; aucune p-valeur de régime ou causalité publiée, et aucun contrôle de fausses alertes n'est revendiqué. Le modèle reconnaît le réglage stable de vanne annoté, pas un regime C1–C6 réel.

C8 : 44 cycles HELD × deux perturbations de phase nominale ±1 point de la grille décimée (=±0,2 s). Le décalage circulaire est une **perturbation de test**, pas une correction de synchronisation réelle. À 300 points, les neuf mesures directes restent numériquement disponibles sur toutes les 88 paires. Cependant les LB et TwoNN changent à chaque déphasage, médianes absolues : natif LB .05855, TwoNN .12465 ; F3 LB .04042, TwoNN .11933. Le PCA95 entier reste égal dans 88/88 paires et les quantiles de distance changent systématiquement. Aucun seuil universel n'en résulte. La qualité temporelle de l'appariement conditionne la géométrie ; ne pas choisir la phase à partir de la performance réservée.

## 5. Reproduction

Rejeu intégral de l'exécution déterministe et audit arithmétique indépendant des agrégats, split et hashes. L'audit ne reproduit pas un autre dispositif. 5 255 assertions. Les sources ne sont pas redistribuées ; seul le lecteur ayant obtenu le ZIP officiel peut reconstituer ses données localement. Le fichier d'audit n'importe pas le programme principal et ne publie pas les lignes.

```bash
sha256sum -c SHA256SUMS.txt
sha256sum -c GEL.sha256
sha256sum -c GEL_PROTOCOL.sha256
sha256sum -c AUDIT_GEL.sha256
python fetch_source.py source.zip --sha256 24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2
export TLOG_V346="/chemin/TLog_V3_4_6_Universel_Candidate.py"
python study.py --source source.zip --output results_reproduction.json
cmp results.json results_reproduction.json
python audit.py --source source.zip --results results.json --output audit_reproduction.json
python test_csv.py
# Export local facultatif d'un seul cycle, index 1..2205 (aucun label dans ce CSV):
python convert_local_csv.py source.zip 1 mon_cycle.csv
MPLCONFIGDIR=/tmp/s107b-mpl python figure.py
```

Télécharger V3.4.6 autonome depuis [S104](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s104-physical-identifiability-evidence/TLog_V3_4_6_Universel_Candidate.py). SHA-256 exigé : `1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb`. Aucun placeholder de données, aucun modèle sérialisé exécutable. Python 3.12.16 / NumPy 2.3.5 / SciPy 1.17.0 / sklearn 1.8.0 / matplotlib 3.10.8 ; exactitude de rejeu dans cette configuration, pas garantie bit à bit sur toutes bibliothèques et architectures.

**Décision scientifique :** 0/3 portes, aucun motif d'adoption générale de la géométrie supplémentaire, des 29 ou d'une combinaison de familles dans le moteur sur la seule base de ce banc. Le transfert à d'autres réglages du même banc est facile, mais le même résultat ne démontre ni universalité ni prédiction de défaillance. V3.4.6 reste gelée.
