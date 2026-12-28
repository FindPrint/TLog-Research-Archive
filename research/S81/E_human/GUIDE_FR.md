# Guide humain TLog — S81-E

**Version auditée : V3.2.6-candidate-s80, SHA-256 0165f55e785885c918767c5fb1de9d397d46f2832e40a0f13d13eb947437b636.** Cette version technique candidate n'est pas une preuve de TLog et ne remplace pas automatiquement la référence historique. Ce guide ne modifie ni les lois ni les 29 champs. Il explique comment utiliser les instruments séparément dans **un seul fichier Python**.

## 1. Démarrage en cinq minutes

1. Télécharger le fichier Python correspondant à la version publiée et son empreinte.
2. Installer Python ≥3.10 avec NumPy et SciPy dans un environnement isolé. Ne pas supposer qu'une installation plus récente garantit à l'identique toutes les décimales.
3. Dans le dossier du fichier, vérifier puis inspecter les capacités. Utiliser un nom simple pour le chemin de sortie. Les commandes suivantes sont des commandes de terminal, pas du code Python.

```sh
python -m pip install numpy scipy
python TLog_V3_2_6_Universel_Candidate.py --doctor
python TLog_V3_2_6_Universel_Candidate.py --verify
python TLog_V3_2_6_Universel_Candidate.py --help-all
python TLog_V3_2_6_Universel_Candidate.py --capabilities
python TLog_V3_2_6_Universel_Candidate.py --selftest-unified
```

Le test complet (`--selftest-all`) peut prendre davantage de temps. Un succès vérifie les contrats logiciels; il ne certifie aucune conclusion physique. Pour vérifier l'empreinte sous Windows PowerShell : `Get-FileHash .\TLog_V3_2_6_Universel_Candidate.py -Algorithm SHA256`. Sous Linux/macOS, `shasum -a 256 TLog_V3_2_6_Universel_Candidate.py`.

## 2. Choisir la bonne entrée avant de calculer

| Votre observation | Déclaration | Route conseillée |
|---|---|---|
| Une série temporelle mesurée | ordre, axe réel, pas effectivement connu, unité, résolution | `--qualify`, puis `--qualified-battery` ou F1/F2 |
| Une prévision à un instant précis | préfixe de données réellement disponible, cutoff exclusif | `--prospective` |
| Un nuage de points sans chronologie | coordonnées, ordre unordered, pas de Theiler temporel | `--s80-f3-cloud` |
| Un seuil sur un axe externe | contrôle explicitement distingué des cibles; échanges justifiés | `--mode axe` ou `--multiaxis` |
| Avant/autour/après un seuil externe | position du seuil, fenêtres, temps, références, nuls | `--loupe` |
| Plusieurs flux cadencés différemment | temps, provenance, support et budget | `--s57-multiflux` |
| Série exploratoire avec périodicité | hypothèse de nul périodique explicite | `--periodic-exploratory --help` |
| Analyse exploratoire rapide de plusieurs colonnes | cibles explicites, contrôle si nécessaire | `--f3` / `--blackbox` |

Ne jamais convertir artificiellement l'ordre des points d'un nuage en chronologie. Ne jamais nommer une dimension « spatiale » si elle est en fait une dimension effective de plongement. Une variable de contrôle n'est pas automatiquement un temps, un paramètre causal ou une intervention.

## 3. Exemples de fichiers et commandes

Le petit fichier `demo.py` de ce kit crée des données **synthétiques**, sans données personnelles, pour reproduire les appels. Exécuter `python demo.py` une seule fois dans un dossier propre. Les résultats ne sont pas des preuves scientifiques; ils aident à comprendre l'interface.

### 3.1 Série temporelle

`demo_series.csv` contient les colonnes t,x,y et 128 mesures.  Le pas de simulation est d'une seconde. Le seuil 64 est connu par construction du fichier; ne pas réutiliser cette date pour revendiquer une détection aveugle.

```sh
python TLog_V3_2_6_Universel_Candidate.py --input demo_series.csv --column x --axis-kind time --axis-column t --axis-unit s --expected-step 1 --clock-provenance simulation --qualify --output qualification.json
python TLog_V3_2_6_Universel_Candidate.py --qualified-battery --input demo_series.csv --column x --order ordered_time --dt 1 --clock-provenance simulation --backend f3 --output batterie.json
python TLog_V3_2_6_Universel_Candidate.py --input demo_series.csv --column x --mode voie1 --output f1.json
```

Qualifier ne veut pas dire certifier. Lire les clés `status`, `numeric_ready`, `axis_contract`, la provenance, les valeurs manquantes et le support. Consulter les champs (et leurs unités/statuts) de la batterie plutôt qu'une seule étiquette de conclusion.

### 3.2 Analyse multiscalaire

```sh
python TLog_V3_2_6_Universel_Candidate.py --loupe --input demo_series.csv --columns x,y --split 64 --widths 32,48 --timestamp-column t --timestamp-unit s --null-family none --refs 2,4,8 --output loupe.json
python TLog_V3_2_6_Universel_Candidate.py --multiaxis --input demo_series.csv --columns x,y --exchangeability undeclared --n-null 0 --no-derived --output axes.json
```

`--split 64` est l'indice à base 0 de la première observation après le seuil; `--widths` est une liste de largeurs en observations. Pour une cadence irrégulière, ne pas appeler « 48 secondes » une fenêtre de 48 points sans vérifier les horodatages. Sans nul déclaré, le rapport est descriptif. Ne pas choisir `iid` ou `--exchangeable` par simple commodité. Les modèles nuls, les fenêtres, références, familles, tests d'ajout/retrait et comparaisons doivent être fixés avant les réserves.

### 3.3 Nuage non ordonné

```sh
python TLog_V3_2_6_Universel_Candidate.py --s80-f3-cloud --input demo_cloud.npy --columns x1,x2,x3 --order unordered --seed 0 --max-points 420 --k 10 --theiler 0 --output cloud.json
```

Les NPY utilisent x1,x2,... selon les coordonnées. Cette route utilise un multiensemble canonique plutôt qu'un sous-échantillon déterminé par l'ordre des lignes. **Elle ne produit que TwoNN et Levina–Bickel descriptifs**, pas les 29 champs. Elle refuse un Theiler positif : aucune distance temporelle n'existe entre les lignes indépendantes. Les doublons demeurent des observations et sont tracés, pas crédités comme nouveaux instruments.

### 3.4 Prospectif

```sh
python TLog_V3_2_6_Universel_Candidate.py --prospective --input demo_prefix.json --output prefixe.json
```

Le JSON déclare `values`, `cutoff` (nombre de positions disponibles, exclusif), `order`, `dt` et la provenance. Le suffixe n'entre pas dans le calcul. Il est incorrect de fournir des observations arrivées après la décision. Les variantes Theiler explicites sont séparées des champs historiques; elles ne changent pas les résultats antérieurs par magie.

### 3.5 Voie F3

```sh
python TLog_V3_2_6_Universel_Candidate.py --f3 demo_series.csv --targets x,y --fast --n-null 2 --json --report f3.html > f3.json
```

Deux substituts servent uniquement à la démonstration accélérée, pas à une inférence à 5 %. Les rapports F3 sont JSON et HTML échappé (résumé JSON en HTML), **pas des graphiques interactifs**. En l'absence de `--json`, F3 émet seulement le résumé `version/status/verdict`. Les colonnes cibles doivent être nommées : sinon toutes celles hors contrôle sont interprétées comme cibles, y compris un éventuel temps numérique. Ne pas prendre une avance de score pour une causalité.

## 4. Le dictionnaire des mesures

Le registre historique a 29 champs (28 numériques, 1 catégoriel); classes C1/C2/C3/C4 : 7/5/6/11.

- **C1** historique saturation : Higuchi, Katz, Petrosian, Sevcik, BoxCounting, DFA_Dim, PermutationEntropy.
- **C2** historique criticité : CorrelationD2, InformationD1, TwoNN, VisibilityGraph, FisherInfo.
- **C3** historique divergence : LevinaBickel, PCAIntrinsic95, LocalPCA, GraphDimension, MFA_Dim, LZ76_Witness.
- **C4** historique nul : SpectralBeta, SpectralR2, SpectralDimension, SpectralDimensionBruteInfo, SpectralRegime, Hurst, HurstRS_Raw, SampleEn, MaxLyapunov, MultifractalDeltaAlpha, SingularityFmax.

Ces noms reflètent les rôles postulés, pas des propriétés vérifiées de chacun. La géométrie estimée et les témoins dynamiques ne sont ni interchangeables ni tous dimensionnels. `Hurst=2−DFA_Dim` et certaines dimensions spectrales dérivent d'autres champs. Ne pas traiter ces différences comme des observations indépendantes.

Le cadre **H8** proposé dans les campagnes (confinement, saturation-rugosité, transition, ralentissement, complexité, chaos, nuls, observabilité) reste une taxonomie candidate **distincte du registre C1–C4 effectif**, sans ordre linéaire imposé ni adoption physique. Ne pas renommer les champs historiques en C1–C8 lors de l'export.

## 5. Lecture critique d'un rapport

1. Observer d'abord les statuts et supports; `null` ne signifie ni zéro, ni absence de signal; `NON_ESTIMABLE...` ne signifie pas « régime normal ».
2. Conserver la valeur de chaque champ, son unité, son échelle, ses paramètres et le moteur. Les variantes native/F3 ne sont pas supposées numériquement égales.
3. Distinguer `n_nominal`, points retenus, effectifs après dépendance et taille physique (L). Ne pas appeler l'un « l'autre ». Distinguer m (plongement), τ (délai), w (fenêtre en points), poids explicites et (d) effectif.
4. T_log=(d−4)ln(n) : pour n>1, son signe est exclusivement celui de d−4. Référence 4 est une hypothèse; à n fixe l'indice ne fournit pas une information indépendante de d. `scale_tension` décrit les variations du logarithme d'une grandeur relative à une référence, sans prouver une énergie ou un régime.
5. Contradictions : comparer aux mêmes nuls, dans les mêmes conditions d'instrument. Ne pas confondre un désaccord dérivé des champs existants avec une information acquise par un deuxième instrument indépendant.
6. Interprétation finale : conserver `physical_qualification: NOT_ESTABLISHED` et l'incertitude. La causalité, la criticité physique, un événement futur ou une validation du seuil exigent des références indépendantes, une expérience qualifiée et des réserves.

## 6. Export et sécurité pratique

Toutes les commandes ne partagent pas exactement les mêmes conventions (voir `--help` de la route). Les routes extensions acceptent généralement `--output fichier.json`; F3 utilise `--json` et redirection de stdout, `--report fichier.html`. Toujours écrire dans un dossier distinct; ne jamais rediriger stdout vers l'entrée (la redirection du shell peut tronquer **avant** que Python démarre). Le garde-fou logiciel contrôle les chemins et alias des arguments déclarés, pas les redirections externes ni une course d'écriture concurrente. Les anciens exports par `write_text` ne sont pas tous atomiques. Garder les entrées originales et les états de non-estimabilité.

Guide de dépannage : code de retour 2 peut signifier arguments erronés ou qualification refusée; vérifier stderr **et** JSON. Un code 0 peut signifier rapport construit avec statut descriptif/refus, pas succès scientifique. `--doctor` donne les dépendances installées; Python/NumPy/SciPy, source, configuration, entrée et empreintes doivent être consignés. En cas d'échec, joindre la commande, la version et le message sans communiquer de données individuelles privées.

