# TLog V3.4.0 candidate — prise en main H8

**L'outil est un seul fichier Python**, sans campagne embarquée, sans réseau ni
installation automatique. Python 3.10+, NumPy et SciPy. Cette version présente
en premier l'hypothèse de travail C1–C8, pas une loi physique validée.
V3.3.2 et les interfaces historiques restent intactes. Ne pas confondre
les classes H8 imprimées par `--h8` et les quatre identifiants H4 imprimés
par les anciennes commandes.

## Un parcours principal

```sh
python TLog_V3_4_0_Universel_Candidate.py --doctor
python TLog_V3_4_0_Universel_Candidate.py --verify
python TLog_V3_4_0_Universel_Candidate.py --h8 --help
python TLog_V3_4_0_Universel_Candidate.py --h8 --input request.json --output rapport.json
# --analyze est exactement le même appel.
```

Le fichier de sortie doit être nouveau. Le programme refuse d'écraser
une entrée ou une sortie préexistante. Sans --output, le rapport JSON
strict sort sur stdout. Les messages d'erreur sont sur stderr.

Un exemple entièrement local, créant une série fictive (non scientifique) :

```python
import json, math
from pathlib import Path
n = 128
request = dict(
    schema="tlog-h8-v1",
    values=[math.sin(i/8) + 0.2*math.cos(i/3) for i in range(n)],
    axis=list(range(n)),
    axis_kind="time", axis_unit="s", value_unit="V",
    order="ordered", expected_step=1,
    clock_provenance="axe artificiel de l'exemple",
    source="fixture logicielle", backend="native",
    windows=[
        {"name":"micro","start":0,"stop":48},
        {"name":"meso","start":0,"stop":80},
        {"name":"macro","start":0,"stop":128},
    ],
)
with Path("request.json").open("x", encoding="utf8") as f:
    json.dump(request, f, ensure_ascii=False, allow_nan=False, indent=2)
```

Les fenêtres demi-ouvertes [start, stop) sont des positions de lectures
nommées par l'utilisateur. Micro, méso et macro ne sont pas une fréquence,
une durée ou une dimension automatiquement établie. La cadence, l'unité
et la provenance sont des déclarations, pas une preuve d'horloge.
Le mode `backend="f3"` est explicite et peut donner des estimands
différents derrière les mêmes noms. Il ne s'agit pas d'un vote natif/F3.

## Votre CSV existant — sans réimplémenter le lecteur

Pour un CSV avec colonnes `t` et `signal`, utiliser le lecteur CSV strict
déjà présent dans le monolithe. L'exemple ci-dessous est une conversion
locale vers le contrat H8, non une nouvelle route de lecture :

```python
import importlib.util, json, math, sys
from pathlib import Path
p = Path("TLog_V3_4_0_Universel_Candidate.py")
spec = importlib.util.spec_from_file_location("tlog", p)
tlog = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = tlog
spec.loader.exec_module(tlog)
values, axis = tlog._v33_series_csv("donnees.csv", "signal", "t")
# Le lecteur garde les positions manquantes et les coordonnées décimales
# sous forme de chaînes. Une mesure non finie reste un slot null, non tassé.
values = [v if v is not None and math.isfinite(v) else None for v in values]
request = dict(
    schema="tlog-h8-v1", values=values, axis=axis,
    axis_kind="time", axis_unit="s", value_unit="V",
    order="ordered", expected_step=0.01,
    clock_provenance="REMPLACER par la provenance réellement connue",
    source="REMPLACER par la source instrumentale",
    backend="native",
    windows=[{"name":"micro","start":0,"stop":64},
             {"name":"meso","start":0,"stop":128},
             {"name":"macro","start":0,"stop":256}],
)
# Adapter explicitement cadence, unité, colonnes et bornes à votre acquisition.
with Path("request.json").open("x", encoding="utf8") as f:
    json.dump(request, f, allow_nan=False)
```

Pour un simple axe de rang, utiliser `axis_kind="index"`, `axis_unit="index"`
et ne pas lui donner une horloge fictive. Pour une échelle déclarée, utiliser
`axis_kind="scale"` et son unité ; aucun temps physique n'en découle.
Les nuages véritablement non ordonnés peuvent être analysés descriptivement
avec `axis_kind="unordered", order="unordered"`, mais les champs dépendant
de l'ordre ne sont pas des dynamiques qualifiées. La route historique
`--s80-f3-cloud` reste préférable pour la géométrie d'un nuage direct.
Les axes de contrôle externe multivariés ont leurs routes existantes
`--multiaxis` et `--s19-axis` ; H8 ne convertit pas ces contrôles en temps.

## Comment lire le rapport

| H8 | Ce qui est calculé / retenu |
|---|---|
| C1 confinement | mesures déclarées de retour, fuite ou bornes ; pas de dimension inventée. |
| C2 saturation/rugosité | 7 champs de l'ancien C1. |
| C3 géométrie/transition | 5 champs de l'ancien C2. |
| C4 ralentissement/réponse | mesures déclarées de relaxation ou susceptibilité ; absence explicite sinon. |
| C5 complexité | 6 champs de l'ancien C3. |
| C6 chaos/divergence | 11 champs de l'ancien C4, tous témoins descriptifs, pas des preuves de chaos. |
| C7 nuls | références statistiques distinctes pour chacun des 29 champs. |
| C8 métrologie | type, unité, support, disponibilité, dépendances algébriques et limites de chaque champ. |

Les classes 2/3/5/6 regroupent les 29 champs sans les agréger : leurs
`field_names` pointent vers `representations.<nom>.fields.<estimand>`.
C7 et C8 concernent tous les champs ; elles ne forment pas des dimensions.
Chaque fiche conserve `historical_class` et `h8_class`. Vérifier `status`,
`known_support`, `support_qualification` (si disponible), `typed_contract`
et `temporal_qualification`. Un compte PCA est un compte, une entropie
une entropie, un régime spectral une catégorie. La plupart des estimateurs
ne disposent pas d'un support interne entièrement exporté ; le nombre de
lectures n'est jamais présenté comme nombre indépendant.

Les axes C1/C4 peuvent recevoir des déclarations externes, par exemple :

```json
{"direct_measures":[{"window":"macro","rubric":"C4","quantity":"susceptibilite",
"value":1.2,"unit":"unité déclarée","provenance":"mesure indépendante documentée"}],"proxies":true}
```

Cet extrait s'ajoute à la requête principale ; la déclaration ne prouve
pas la mesure. `proxies=true` propose seulement étendue observée et
autocorrélation lag1 sur temps régulier déclaré. C1 n'est pas certifié
borné et C4 n'est pas certifié critique. Aucune classe ne détermine
automatiquement les autres.

## C7 : choisir son nul, jamais un nul universel

Ajouter une liste `nulls` (absente par défaut). Exemple conditionnel
d'une permutation (le modèle est une hypothèse, pas une affirmation):

```json
{"nulls":[{"model":"permutation","hypothesis":"échangeabilité des slots sous H0","B":19,"seed":123}]}
```

IAAFT exige un ordre régulier déclaré et une tolérance spectrale :
`{"model":"iaaft","hypothesis":"marginale et spectre comme référence approximative","B":19,"seed":123,"max_spectral_relative_error":0.1}`.
Une mauvaise tolérance refuse la famille entière, pas seulement les
substituts désavantageux. La réalisation du substitut n'établit pas
la validité du modèle physique. Les p-rangs bilatérales gardent les
ex aequo, le plus-un et le plancher réel `min(1,2/(B+1))` ; Holm corrige
la famille de TOUS les tests numériques déclarés, sans retirer les refus.
Avec 19 tirages, le plus petit p bilatéral possible est 0,1, avant Holm.
Une p-valeur IAAFT est exploratoire et non une preuve de calibration
ou de causalité.

Pour un modèle externe (AR, périodique, physique, etc.), fournir vous-même
des séries nulles avec axe identique par slot, provenance et hypothèse :
```python
request["nulls"] = [{
  "model":"external",
  "hypothesis":"référence constante à comparer descriptivement",
  "provenance":"modèle déclaré et non ajusté ici",
  "exchangeability_declared":False,
  "series":[{"values":[0.0]*n, "axis":list(range(n)),
             "provenance":"trajectoire déterministe de référence"}]
}]
```
Une référence déterministe n'a pas une p-valeur. Si le modèle est un
ensemble d'au moins deux réalisations et que l'échangeabilité est
explicitement déclarée, le rang est conditionnel à cette hypothèse,
jamais certifié. Les axes externes doivent correspondre exactement ;
la déclaration des unités et de la lignée instrumentale reste à vérifier.
La constante peut être non estimable pour un nombre de champs : ne pas
faire de zéro artificiel. Pour une comparaison informative, utiliser
des trajectoires admissibles avec provenance.

Pour limiter les calculs : 4096 slots par fenêtre, au plus 99 réalisations
par famille, et budget conjoint de 192 batteries / 200 000 slots-batteries.
Cette limite est une garde de ressources, pas une règle statistique.
Il est donc possible que la résolution des p soit insuffisante :
le rapport ne transforme pas cette limite en succès.

## Brut, tendance, résidu et références physiques

Sans option, aucun détrendage. Pour une comparaison des trois vues :

```json
{"detrend":{"method":"causal_rolling_affine","min_support":8,"window":32}}
```

Les trois vues utilisent un même support externe contigu. Un warm-up
n'est pas une observation : le support commun peut être plus court que
la fenêtre demandée. Si aucun bloc commun unique n'est disponible, la
comparaison est refusée ; les valeurs initiales sont conservées dans
votre fichier d'entrée. Refaire un appel sans `detrend` pour décrire
la fenêtre brute entière, sans mélange de supports. Chaque nul reproduit
le même traitement et doit garder exactement les mêmes slots communs.
Le traitement peut enlever de la physique réelle. `cutoff` explicite est
une borne exclusive de lecture, jamais un accès au futur ni une preuve
de causalité. Le mode rétrospectif est refusé avec cutoff.

Les références sont séparées dans `references` :
- historique 4, hypothèse fixe non démontrée ;
- statistique C7 par champ et par modèle nul ;
- calibrage scalaire `flow_calibration` optionnel, via le contrat existant
  `tlog-flow-calibration-v1` (mêmes exigences d'ancres D externes,
  interaction déclarée, couplage brut positif TRAIN/HOLDOUT disjoints) ;
- comparateur nommé `reference_model={"name":"...","provenance":"..."}`
  déclaré seulement, aucune exécution automatique du modèle ;
- dimension et taille définies par l'utilisateur, par exemple
  `dimension_reference={"d":3,"definition":"dimension géométrique mesurée",
  "n":16,"n_definition":"rapport d'échelle sans dimension",
  "provenance":"mesure externe"}`, donnent T_log descriptif avec référence
  4. Aucune tension n'est automatiquement fabriquée pour les champs
  non dimensionnels ni pour un estimand non qualifié.

La calibration du flot ne remplace jamais automatiquement 4. Un rejet
de nul ne prouve ni criticité ni chaos. Aucune moyenne inter-ancre, aucun
classement physique, aucune prédiction ou décision validée n'est émis.

## Structure du fichier et compatibilité

La section **03A H8_ANALYSE_PRINCIPALE** suit immédiatement le registre
des 29 estimateurs (03). Elle contient un seul contrat d'analyse et des
fonctions lisibles : registre, support, représentation, batterie existante,
C1/C4, C7, références, orchestration, CLI, tests. Elle n'introduit pas
un moteur supplémentaire ni un wrapper dynamique. Les calculs historiques
de 02–23 restent accessibles pour reproduire les expériences. Le dispatcher
est la même table statique (23), avec une seule fonction pour les deux
noms H8. Les anciennes routes sont reproduites, pas réécrites.
Les deux textes historiques sont inchangés ; H8 S75 est référencé par
son empreinte séparée et n'est pas présenté comme théorie démontrée.

### Important : support intérieur du rang (R1)

La révision R1 conserve le calcul du rang mais expose, pour chaque champ,
`observed_internal_support`, `null_internal_support` et
`internal_support_comparison`. Même si les slots extérieurs sont les mêmes,
le choix adaptatif du délai tau, du plongement m, des vecteurs ou des
paires peut varier. Un p-rang est celui de **la statistique du pipeline
adaptatif**, sous l'hypothèse déclarée, jamais un test d'un estimand
à support intérieur fixe. Même des métadonnées exportées identiques ne
certifient pas que tous les voisins, échelles ou échantillons internes
sont identiques. Le rapport contient donc toujours
`fixed_internal_support_certified=false` et
`fixed_internal_support_p=null`. Il montre les supports réellement
exportés, pas des informations internes inventées. Les champs dont
le backend ne publie pas le support demeurent partiellement observables.

R2 précise aussi que le support externe identique signifie les mêmes
slots **et le même masque de valeurs finies**. Une référence externe
qui manque d'une valeur là où l'observation est finie est refusée
(`NULL_FINITE_MASK_DIFFERS`) ; aucune p-valeur n'en est imputée.
