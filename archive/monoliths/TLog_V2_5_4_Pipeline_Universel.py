#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TLog V2.5.4-experimental — outil universel statique.
Auteur de la théorie : TagPrint / Zackary Drasse-Ménard.
Qualification observation et support en section 02A, CLI native stricte par défaut;
politique historique explicitement disponible. Noyau numérique et 07B inchangés.
"""
from __future__ import annotations

_TLOG_SECTION_SHA256 = {'01 THEORIE_ET_CONTRATS': '23b29d15cc0580a6fb1c35576aed03e57f62ed2bd19ff78e65eb077eae461437', '02 NUMERIQUE_ET_PRETRAITEMENT': '57ca34d38fe5feda89f25222e0e34fb44ebfb46d7fd9dec475c8ee8c2418ee3b', '02A QUALIFICATION_OBSERVATION_SUPPORT': 'c49569fa744ef9f4f9ecfaee904914f5d030f2078a716f89eb4ed4f621dd82fb', '03 REGISTRE_ESTIMATEURS': 'd3abe90f16fa837ee606721a791b519e37b93beb6da176e18d8836811f1ad880', '04 NULS_INCERTITUDE_C4': 'e3f935a98bc7175028f3a569fd68575d2fe34788976359347236338d4df1e757', '05 TRIANGULATION_VOIES': 'acfc812c375f1cb5dc7de834d341e9d472fd55fb5fcdbcefcdce81da88b5487c', '06 AXES_MULTI_FLUX': '29bf577c8801a123a651efd40f6c8775a9b519fdfeb19333d6d9462edc30b815', '07A EXTENSIONS_EXPERIMENTALES': '2589c507f65fa9d8e4d31f6f00da77ab27eb6536e9dd20e258d33ebfd71191ef', '07B COMPATIBILITE_V6_2_GELEE': '9ebde60aecd44472eea59863052e5b3495519516d7e859d53ca6dbe7e121d5f3', '08 TESTS_LOGICIELS_ET_INTERFACE': '4847dd8c047e43f22b200dcb5cc4bce0faaa3312cfff3de7399ece7a1a59aed4'}
_TLOG_LEGACY_FROZEN_SHA256 = '9ebde60aecd44472eea59863052e5b3495519516d7e859d53ca6dbe7e121d5f3'
_TLOG_REGISTRY_SHA256 = 'a7883ac114aa59b8f3256b2f4598ab0e1abae945109bb774a9b911a64e64fcd2'

# === BEGIN TLOG 01 THEORIE_ET_CONTRATS ===
import threading as _tlog_threading


import argparse


import csv


import hashlib


import json


import math


import pathlib


import sys


from concurrent.futures import ThreadPoolExecutor


import time


from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union


import numpy as np


from scipy import signal as sp_signal


from scipy.spatial import cKDTree


from scipy.spatial.distance import pdist


VERSION = "2.5.4-experimental"


THEORY_SHA256_PROVIDED = (
    "faab22711c3cca45ac2f630422955b57f10b3d4522b8638a599e174a68afc146"
)


THEORY_SHA256_V14_REF = (
    "a9cf6880aa0a51697b21fdc49af921af845c13ba4728e68028251e4b82657df5"
)


PHI = (1.0 + math.sqrt(5.0)) / 2.0


THEILER_FACTOR_DEFAULT = 1.0 / PHI


HARMONIC_PROB_DEFAULT = 0.45


AXE_AGGREGATIONS = ("mean", "topk")


AXE_TOPK_DEFAULT = 10


AXE_DETAIL_TOP_DEFAULT = 20


AXE_MIN_GROUP_FRAC_DEFAULT = 0.08


AXE_DENSITY_CORRECTIONS = ("none", "flag", "inverse_density", "uniformize")


AXE_DENSITY_CORRECTION_DEFAULT = "inverse_density"


AXE_DENSITY_RATIO_FLAG = 2.0


AXE_WEIGHT_CAP_DEFAULT = 10.0


AXE_LOCAL_WINDOW_FRACS_DEFAULT = (0.08, 0.12, 0.18, 0.25)


NAMED_EXCLUSIONS: Dict[str, str] = {
    "KolmogorovExact": (
        "Incomputable en général ; LZ76 est fourni uniquement comme témoin "
        "algorithmique non dimensionnel et n'entre jamais dans les ancres d."
    ),
    "DANCo": (
        "Exclu : calibration de correction angulaire/courbure non validée "
        "de façon reproductible dans le banc de tests."
    ),
    "HomologiePersistante": (
        "Exclue comme estimateur de dimension : aucune calibration validée "
        "en tant que coordonnée dimensionnelle."
    ),
}


AVEUGLEMENT_VOIE1 = (
    "LIMITE VOIE 1 (loupe de surface) : cette lecture repose sur une dimension "
    "estimée à paramètres fixes, sans validation par modèles nuls ni incertitude. "
    "Une force invisible à cette échelle (nouvelle interaction, structure d'axe "
    "externe) ne sera vue qu'une fois la rupture consommée. Ne pas utiliser comme "
    "verdict de régime."
)


C1_FLOOR_NAMES = ("Higuchi", "Katz", "Petrosian", "Sevcik", "BoxCounting", "DFA_Dim")


C1_WITNESS_NAMES = ("PermutationEntropy",)


C2_SUPPORT_NAMES = ("InformationD1", "TwoNN", "VisibilityGraph", "FisherInfo")


C3_LOCAL_NL_NAMES = ("LevinaBickel",)


C3_LINEAR_NAMES = ("PCAIntrinsic95", "LocalPCA", "MFA_Dim")


C3_GRAPH_NAMES = ("GraphDimension",)


C3_NAMES = C3_LOCAL_NL_NAMES + C3_LINEAR_NAMES + C3_GRAPH_NAMES


C4_WITNESS_NAMES = (
    "SpectralBeta",
    "Hurst",
    "SampleEn",
    "MaxLyapunov",
    "MultifractalDeltaAlpha",
    "SingularityFmax",
)


from functools import lru_cache


THEORY_V24 = r'''CLASSE 1 : MÉTHODES DE SATURATION (d < 4)

Objectif : Mesurer la dimension "de base", la structure stable, le "sol" du système.

1. Higuchi Fractal Dimension (HFD)
   - Description : Mesure la rugosité du signal via la longueur de courbe à différentes échelles.
   - Plage typique : 1.0 - 2.0
   - Pourquoi c'est une ancre de saturation : Bornée par la topologie des séries temporelles.

2. Katz Fractal Dimension
   - Description : Ratio distance totale / extension maximale du signal.
   - Plage typique : 1.0 - 2.0
   - Pourquoi c'est une ancre de saturation : Simple, rapide, pour signaux stationnaires.

3. Petrosian Fractal Dimension
   - Description : Basée sur les changements de signe de la dérivée.
   - Plage typique : 1.0 - 1.5
   - Pourquoi c'est une ancre de saturation : Très rapide, pour détection en temps réel.

4. Sevcik Fractal Dimension
   - Description : Approximation de la dimension de Hausdorff pour courbes.
   - Plage typique : 1.0 - 2.0
   - Pourquoi c'est une ancre de saturation : Alternative simple à Higuchi.

5. Box-Counting (Dimension de Minkowski)
   - Description : Compte les boîtes nécessaires pour couvrir la courbe.
   - Plage typique : 1.0 - 2.0
   - Pourquoi c'est une ancre de saturation : Méthode classique, intuitive.

6. DFA + Hurst (d = 2 - H)
   - Description : Calcule l'exposant de Hurst après détreding, puis déduit d.
   - Plage typique : 1.0 - 2.0
   - Pourquoi c'est une ancre de saturation : Robustesse aux tendances non-stationnaires.

7. Entropie Permutée
   - Description : Complexité basée sur l'ordre des motifs.
   - Plage typique : 0.0 - 1.0 (normalisé)
   - Pourquoi c'est une ancre de saturation : Mesure l'ordre/désordre séquentiel.

Philosophie : Ces méthodes donnent la dimension minimale, la structure sous-jacente stable.

CLASSE 2 : MÉTHODES DE CRITICITÉ (d ≈ 4)

Objectif : Mesurer la dimension de transition, la complexité apparente des interactions actuelles.

1. Dimension de Corrélation (D₂)
   - Description : Mesure la densité de points dans l'espace des phases.
   - Pourquoi c'est une ancre de criticité : Capture la complexité dynamique immédiate.

2. Algorithme de Grassberger-Procaccia
   - Description : Implémentation pratique de D₂.
   - Pourquoi c'est une ancre de criticité : Standard pour l'analyse de chaos déterministe.

3. Dimension d'Information (D₁)
   - Description : Basée sur l'entropie de Shannon.
   - Pourquoi c'est une ancre de criticité : Mesure la complexité informationnelle.

4. Visibility Graph
   - Description : Transforme la série en réseau et mesure sa dimension fractale.
   - Pourquoi c'est une ancre de criticité : Capture les propriétés de transition.

5. Two-Nearest Neighbors (TwoNN)
   - Description : Estimation par plus proches voisins.
   - Pourquoi c'est une ancre de criticité : Méthode statistique robuste pour dimension modérée.

6. DANCo
   - Description : Combine l'estimateur MLE avec une correction du biais de courbure.
   - Pourquoi c'est une ancre de criticité : Haute fidélité pour systèmes modérément complexes.

7. Fisher Information Metric
   - Description : Utilise la géométrie de l'information.
   - Pourquoi c'est une ancre de criticité : Sensible aux transitions de phase.

Philosophie : Ces méthodes visent d ≈ 4. Si elles convergent vers 4, le système est à un point critique.
CLASSE 3 : MÉTHODES DE DIVERGENCE (d > 4)

Objectif : Capturer la dimension maximale, les degrés de liberté cachés, le potentiel d'explosion.

1. Estimateur de Levina-Bickel (MLE)
   - Description : Maximum Likelihood Estimation via plus proches voisins.
   - Pourquoi c'est une ancre de divergence : Peut révéler des dimensions élevées cachées.

2. PCA intrinsèque
   - Description : Nombre de composantes pour 95% de la variance.
   - Pourquoi c'est une ancre de divergence : Capture la dimension apparente en multivarié.

3. Local PCA
   - Description : PCA appliquée localement.
   - Pourquoi c'est une ancre de divergence : Détecte les variations locales de dimension.

4. Dimension de Graphe (Cluster-Growing)
   - Description : Compte comment le nombre de nœuds accessibles croît avec la distance topologique.
   - Pourquoi c'est une ancre de divergence : Non bornée, peut être très élevée.

5. Homologie Persistante
   - Description : Utilise la topologie algébrique pour trouver des "trous" dans les données.
   - Pourquoi c'est une ancre de divergence : Mesure la topologie complexe.

6. Mixture de Facteurs (MFA)
   - Description : Modélisation par sous-espaces multiples.
   - Pourquoi c'est une ancre de divergence : Adaptée aux données hétérogènes.

7. Dimension Algorithmique (Kolmogorov)
   - Description : Complexité de la description la plus courte.
   - Pourquoi c'est une ancre de divergence : Non bornée théoriquement.

Philosophie : Ces méthodes cherchent les degrés de liberté cachés. Si elles donnent d > 6, le système présente une haute dimensionnalité effective (ce qui n'implique pas nécessairement du chaos déterministe de basse dimension).
CLASSE 4 : MÉTHODES NULL (Point de Référence)

Objectif : Donner une mesure de base indépendante, ancrage spectral.

1. Pente spectrale (β)
   - Description : Décroissance en fréquence P(f) ∝ f^{-β}.
   - Comment elle sert de référence : Mesure universelle de structure temporelle.

2. Exposant de Hurst (H)
   - Description : Persistance/anti-persistance.
   - Comment elle sert de référence : Référence standard pour auto-similarité.

3. Entropie d'échantillon (Sample Entropy)
   - Description : Complexité/prédictibilité.
   - Comment elle sert de référence : Mesure de régularité indépendante.

4. Coefficient de Lyapunov maximal (λ)
   - Description : Sensibilité aux conditions initiales.
   - Comment elle sert de référence : Référence de stabilité dynamique.

5. Indice de multifractalité (Δα)
   - Description : Largeur du spectre multifractal.
   - Comment elle sert de référence : Mesure d'hétérogénéité structurelle.

6. Spectre de singularités
   - Description : Distribution des dimensions locales.
   - Comment elle sert de référence : Signature complète des échelles.

Philosophie : Ces méthodes ne donnent pas directement d pour T_log, mais une signature spectrale pour calibrer et valider.

TITRE : Le Paramètre de Tension Logarithmique


T_log : Un Indicateur de Régimes Dynamiques


AUTEUR : TagPrint


DATE : ∞


RÉSUMÉ :

Ce document introduit le paramètre T_log, une mesure heuristique conçue pour classifier la dynamique de systèmes complexes.
Inspiré par les concepts de dimension critique en physique statistique, T_log évalue si un système tend vers la **saturation (stabilité)**,
la **criticité (transition)** ou la **divergence (instabilité)** en fonction de sa taille (n) et de sa dimension effective (d).
Sa formulation simple permet de caractériser l'état d'un système et d'anticiper son évolution, avec des applications potentielles
dans des domaines variés allant des réseaux sociaux à la cosmologie.



1.

INTRODUCTION


L'analyse des systèmes complexes requiert des indicateurs pour caractériser leur état dynamique.
Les systèmes évoluent rarement de manière linéaire ; ils traversent des régimes distincts de stabilité, de transition rapide ou de croissance chaotique.
Le paramètre T_log est proposé comme un outil simple pour identifier ces régimes en se basant sur deux propriétés fondamentales :
la taille du système et sa structure dimensionnelle.


2.

FORMULATION MATHÉMATIQUE

Le paramètre de tension est défini par :

T_log(n, d) = (d - 4) * log(n)

Où :
- d : La dimension effective (ou fractale) du système.
- n : La taille de l'échantillon ou du système (nombre de points).
- 4 : La dimension critique (d_crit), point de référence où T_log est nul.

Le signe de T_log dépend de la position de d par rapport à d_crit = 4.

Précaution d'échelle sur log(n) :
Pour un même système à dimension effective constante (ex. d = 4,1), la valeur
numérique de T_log augmente mécaniquement avec le nombre de points observés n
(ex. +0,46 pour n = 100, +0,92 pour n = 10 000, +1,38 pour n = 1 000 000),
simplement parce que la durée ou la finesse d'enregistrement est plus grande.
En conséquence, l'amplitude de T_log(n, d) ne doit être comparée qu'entre séries
de taille d'échantillon n comparable (ou après normalisation par log(n), qui
revient à comparer directement d - 4).


3.

LA GRAMMAIRE DE LA MANIFESTATION

T_log permet de diagnostiquer l'état structurel et énergétique d'un système selon trois régimes fondamentaux :

- Saturation (Stabilité / Confinement) :
Condition : T_log < 0 (quand d < 4)
Action : L'énergie est BLOQUÉE/CONFINÉE. Tendance à l'ordre stable.
Signification : La taille (n) domine la complexité (d). Le système est contraint à une structure de basse dimension,
favorisant la stabilité et le confinement énergétique (ex : Soleil, Fluctuations des marchés calmes).

- Criticité (Équilibre / Transition) :
Condition : T_log ≈ 0 (quand d ≈ 4)
Action : L'énergie est libérée de manière optimale, critique. Tendance à la transition.
Signification : Équilibre parfait entre la taille (n) et la complexité (d). Le système est au seuil de transition (point de bascule).

- Divergence (Haute dimensionnalité / Degrés de liberté élevés) :
Condition : T_log > 0 (quand d > 4)
Action : De nombreux degrés de liberté actifs sont présents.
Signification : La dimension effective (d) dépasse le seuil de référence d_crit = 4.
IMPORTANT : d > 4 mesure une HAUTE DIMENSIONNALITÉ (prolifération de variables ou
de modes actifs), et NON le « chaos » en général. Un système parfaitement chaotique
de basse dimension reste strictement sous 4 : par exemple la carte logistique (d ≈ 1,00),
la carte de Hénon (d ≈ 1,26) ou l'attracteur de Lorenz (d ≈ 2,05). Inversement, un
bruit non structuré ou un nuage haute dimension dépasse 4 sans dynamique chaotique.


4.


AVANTAGES ET LIMITES


Avantages :
- Simplicité :
Facile à calculer une fois n et d connus.

- Généralité :
Conceptuellement indépendant de la nature spécifique du système.

- Pouvoir interprétatif :
Fournit une classification qualitative immédiate des dynamiques.

Limites :
- Heuristique :
La formule n'est pas dérivée d'un principe premier pour tous les domaines ; c'est un modèle inspiré de la physique.

- Dépendance à d :
L'utilité du paramètre repose entièrement sur une définition et une mesure robuste de la dimension effective d.

- Universalité à prouver :
La pertinence de la référence d=4 doit être validée empiriquement dans chaque domaine d'application.


---


Voie 1 : L'Hypothèse de la "Dimension fixe" (La Loupe de Surface)
Dans cette approche, on accepte que la donnée (série temporelle) soit une projection simplifiée du système.


Philosophie :


On considère que même si le système global est multidimensionnel, le signal mesuré (par ex: le taux de PM2.5) contient
une "empreinte" suffisante pour mesurer son intensité entre différentes villes ou périodes et comprendre sa dynamique (par ex: pm2.5 vs ville).
Le but n'est plus de prédire la vraie tension ultime du système (par ex: climatique), mais de surveiller sa résilience. Ou plutôt sa tension.


Le risque :


Le risque est l'aveuglement. Si la "corde" (le signal PM2.5) casse à cause d'une force invisible à cette échelle (ex: une nouvelle interaction chimique complexe),
le modèle de base fixé avec un d fixe ne le verra qu'une fois la rupture consommée. 


---


Voie 2 : La "Triangulation d'Échelle" (La Loupe Multidimensionnelle) La Stratégie des "Trois Ancres" (Saturation, Criticité, Divergence)


Cette voie refuse de se contenter d'une seule mesure de $d$ et cherche à capturer la "vraie tension".


Philosophie :


On considère que pour valider scientifiquement le régime du système, il faut tester si la complexité des régimes la tension à travers les régimes.
À l'aide d'ajout de plusieurs méthodes, ainsi reflétant différent régime du système (saturation, critique, divergence).


2. La Phase Holographique (Avant le $T_{log}$ finale)

C'est l'étape de la "loupe multiple". Avant de dire quoi que ce soit sur le systèmes/datas étudié, projetez les données sur trois ancres
(Saturation, Transition, Divergence). Ce que vous voyez : Non pas un point, mais un spectre. Cela ne porte pas sur une simple comparaison de méthodes,
mais sur un système dynamique. Vous ne cherchez pas la convergence (que tous les $d$ disent la même chose), vous cherchez à capturer le système
entre plusieurs feux. La Stratégie des "Trois Ancres" (Saturation, Criticité, Divergence).


Il faut forcer le système à révéler sa tension en calculant :

Une Ancre de Saturation ($d_{bas}$) : Utiliser une méthode type Higuchi ou Katz (bornée entre 1 et 2). Elle représente la structure stable, le "sol" du système.
Une Ancre de Transition ($d_{moyen}$) : Utiliser la PCA ou la Dimension d'Information. Une dimension se rapprochant de la criticité. Elle capte la complexité
apparente des interactions actuelles.
Une Ancre de Divergence ($d_{haut}$) : Utiliser un estimateur type Levina-Bickel ou la dimension de Lyapunov sur
l'espace des phases. Elle va chercher les degrés de liberté cachés, là où le système pourrait "exploser".
Une Ancre spectrale ($d_{null}$) : Elle est conçue pour servir de "contrepoids" ou de validation aux méthodes (M1), (M2) et (M3).
L'important est que d_null soit indépendant conceptuellement des trois ancres principales, tout en étant calculable sur les mêmes données.
La dimension spectrale/signalétique offre cette indépendance tout en restant fondamentale.


On calibre des $d$ de différentes natures : 


C'est le point le plus important : on ne conclut rien tant que la robustesse n'est pas prouvée. Avant de parler d'hologramme ou de tension,
chaque $d$ calculé (HFD, PCA, Levina-Bickel, etc.) doit passer par des tests de stress (bruit, perte de données, sensibilité aux paramètres, etc).
Enfin savoir si le signal est "réel" : Intégrer des modèles nuls, et des analyses de falsification. 


Pour vérifier que votre `d_null` est bien défini, il doit passer ces tests :
1. **Invariance d'échelle** : Rester stable sous changement d'unités
2. **Monotonie** : Varier de manière cohérente avec la complexité
3. **Interprétabilité** : Avoir une signification physique claire
4. **Robustesse** : Résister au bruit de mesure

Ce n'est qu'une fois que l'on sait que chaque méthode est "solide" (qu'elle ne produit pas qu'un seul signal aléatoire) que l'on peut penser à la triangulation.


2.1. La non-convergence comme Signal, pas comme Erreur

Je rejette l'idée que les ancres (les différents $d$) doivent être "proches" pour que le système soit cohérent. Si une méthode de base dimension (saturation)
donne $d=1.5$ et une méthode de haute dimension (divergence) donne $d=8$, cet écart n'est pas un "flou" à corriger ou à éliminer par un seuil. C'est la
signature réelle de la complexité du système à cet instant $t$. Dire que le système est en "mutation" seulement si l'image est floue est une conclusion hâtive.
Le système est cet hologramme de tensions multiples. Vouloir rapprocher les points, c'est falsifier la nature intrinsèque des données. D'où l'important d'une bonne
préparations, vérification et nettoyage des données. La Vraie Tension : Elle ne se trouve pas dans un point moyenné, mais dans l'étendue totale du spectre
couvert par les différents $d$. La Triangulation sans perte : Au lieu de chercher à produire un chiffre unique qui rassurerait l'observateur, la triangulation
doit servir à cartographier l'incertitude. Si vous avez trois régimes ($d$ bas, moyen, haut), la "tension" est le champ de force qui existe entre eux.


Application :  doit vérifier que chaque méthode calcule un signale réelle et pas fictif du système. La Voie 2 cherche à prouver
scientifiquement que la tension mesurée n'est pas un mirage en calibrant le système sur plusieurs dimensions.




3. La Triangulation (Le Spectre de Tension)

Calcule un $T_{log}$ final avec incertitude.


La triangulation ne doit pas être un prétexte pour lisser la donnée, mais elle reste une étape nécessaire pour extraire la "substance" du système.
C'est là que réside la subtilité : trianguler n'est pas moyenner. La triangulation est l'acte de faire interagir les régimes pour voir ce qu'ils révèlent
ensemble, sans pour autant sacrifier la singularité de chaque mesure.


"Vecteur de Tension" comme approche géométrique pour la triangulation. ​L'idée de traiter les d comme un vecteur. ​


Principe :


On définit un point de référence (le système au repos) ou encore l'approche spectrale.
Chaque ancre (d_{sat}, d_{crit}, d_{div}) (d_null) devient une coordonnée dans un espace à 4 dimensions. 


La Triangulation comme "Confrontation de Vérités"


Si on ne fait que l'étaler (le spectre), on a une collection de mesures. Si on triangule, on cherche la tension structurelle. 
Imaginez trois cordes tirant un objet dans trois directions (les trois régimes). L'objet ne va pas au "centre" (moyenne),
il se déplace là où la tension est la plus forte. Le $T_{log}$ final devient alors la mesure de cette force résultante. C'est cela
qui rend le signal "réel" :  il est la tension, le point d'équilibre (ou de rupture) des méthodes et régimes testées.


Pourquoi la méthode de "moyennes" sont incorrectes ici ? Car elles partent du principe que l'écart entre les mesures est une "erreur". Dans les systèmes
complexes, l'écart entre un $d$ de base et un $d$ de haute dimension est l'information la plus précieuse. Moyenner, c'est considérer que le système
doit se comporter de manière ordonnée. Trianguler sans moyenner, c'est accepter que le système puisse être simultanément simple et chaotique. 
On vérifie la robustesse de chaque "loupe" (Test de stress). On étale les résultats pour voir le spectre (L'image holographique). On triangule pour définir la
Tension Globale, qui n'est pas une moyenne, mais la mesure de l'écartement et de la puissance des régimes en présence. C'est ainsi que l'on obtient un
$T_{log}$ qui a une chance de conclure sur un régime global de manière fiable. On ne cherche pas à réduire le bruit, on cherche à comprendre ce que le
bruit nous dit de la structure.




CONCLUSION


Le paramètre T_log est proposé comme un puissant outil heuristique pour l'analyse des systèmes complexes.
En reliant la taille (n) et la structure (d) d'un système, il offre un cadre unifié pour identifier les régimes de saturation, de criticité et de divergence.
Bien que son universalité nécessite des validations empiriques approfondies, il constitue un point de départ prometteur pour analyser
et anticiper les transitions structurelles dans des contextes variés.

---
NOTE DE VERSION V2.4.0 (Alignement théorie / implémentation) :
- Clarification : d > 4 signifie « haute dimensionnalité » (degrés de liberté actifs),
  et non « chaos » en général (Lorenz, Hénon et Logistique sont chaotiques avec d < 3).
- Comparabilité de log(n) : comparer l'amplitude T_log uniquement à taille n comparable.
- Axe externe : mode nul `smooth_surrogate` activé par défaut afin d'éviter les faux
  positifs sur tendances lisses continues (le mode `permute` reste disponible en ablation).
- Détection de plateau D2 : autorisation du délai tau=1 dans `ami_tau` pour les cartes
  discrètes à décorrélation rapide, et borne de fiabilité finie d'Eckmann-Ruelle
  (d_max = 2 * log10(n)) empêchant les faux plateaux de saturation à grand m.
'''


from importlib import metadata as _v25_metadata


THEORY_ORIGINAL = r'''CLASSE 1 : MÉTHODES DE SATURATION (d < 4)

Objectif : Mesurer la dimension "de base", la structure stable, le "sol" du système.

1. Higuchi Fractal Dimension (HFD)
   - Description : Mesure la rugosité du signal via la longueur de courbe à différentes échelles.
   - Plage typique : 1.0 - 2.0
   - Pourquoi c'est une ancre de saturation : Bornée par la topologie des séries temporelles.

2. Katz Fractal Dimension
   - Description : Ratio distance totale / extension maximale du signal.
   - Plage typique : 1.0 - 2.0
   - Pourquoi c'est une ancre de saturation : Simple, rapide, pour signaux stationnaires.

3. Petrosian Fractal Dimension
   - Description : Basée sur les changements de signe de la dérivée.
   - Plage typique : 1.0 - 1.5
   - Pourquoi c'est une ancre de saturation : Très rapide, pour détection en temps réel.

4. Sevcik Fractal Dimension
   - Description : Approximation de la dimension de Hausdorff pour courbes.
   - Plage typique : 1.0 - 2.0
   - Pourquoi c'est une ancre de saturation : Alternative simple à Higuchi.

5. Box-Counting (Dimension de Minkowski)
   - Description : Compte les boîtes nécessaires pour couvrir la courbe.
   - Plage typique : 1.0 - 2.0
   - Pourquoi c'est une ancre de saturation : Méthode classique, intuitive.

6. DFA + Hurst (d = 2 - H)
   - Description : Calcule l'exposant de Hurst après détreding, puis déduit d.
   - Plage typique : 1.0 - 2.0
   - Pourquoi c'est une ancre de saturation : Robustesse aux tendances non-stationnaires.

7. Entropie Permutée
   - Description : Complexité basée sur l'ordre des motifs.
   - Plage typique : 0.0 - 1.0 (normalisé)
   - Pourquoi c'est une ancre de saturation : Mesure l'ordre/désordre séquentiel.

Philosophie : Ces méthodes donnent la dimension minimale, la structure sous-jacente stable.

CLASSE 2 : MÉTHODES DE CRITICITÉ (d ≈ 4)

Objectif : Mesurer la dimension de transition, la complexité apparente des interactions actuelles.

1. Dimension de Corrélation (D₂)
   - Description : Mesure la densité de points dans l'espace des phases.
   - Pourquoi c'est une ancre de criticité : Capture la complexité dynamique immédiate.

2. Algorithme de Grassberger-Procaccia
   - Description : Implémentation pratique de D₂.
   - Pourquoi c'est une ancre de criticité : Standard pour l'analyse de chaos déterministe.

3. Dimension d'Information (D₁)
   - Description : Basée sur l'entropie de Shannon.
   - Pourquoi c'est une ancre de criticité : Mesure la complexité informationnelle.

4. Visibility Graph
   - Description : Transforme la série en réseau et mesure sa dimension fractale.
   - Pourquoi c'est une ancre de criticité : Capture les propriétés de transition.

5. Two-Nearest Neighbors (TwoNN)
   - Description : Estimation par plus proches voisins.
   - Pourquoi c'est une ancre de criticité : Méthode statistique robuste pour dimension modérée.

6. DANCo
   - Description : Combine l'estimateur MLE avec une correction du biais de courbure.
   - Pourquoi c'est une ancre de criticité : Haute fidélité pour systèmes modérément complexes.

7. Fisher Information Metric
   - Description : Utilise la géométrie de l'information.
   - Pourquoi c'est une ancre de criticité : Sensible aux transitions de phase.

Philosophie : Ces méthodes visent d ≈ 4. Si elles convergent vers 4, le système est à un point critique.
CLASSE 3 : MÉTHODES DE DIVERGENCE (d > 4)

Objectif : Capturer la dimension maximale, les degrés de liberté cachés, le potentiel d'explosion.

1. Estimateur de Levina-Bickel (MLE)
   - Description : Maximum Likelihood Estimation via plus proches voisins.
   - Pourquoi c'est une ancre de divergence : Peut révéler des dimensions élevées cachées.

2. PCA intrinsèque
   - Description : Nombre de composantes pour 95% de la variance.
   - Pourquoi c'est une ancre de divergence : Capture la dimension apparente en multivarié.

3. Local PCA
   - Description : PCA appliquée localement.
   - Pourquoi c'est une ancre de divergence : Détecte les variations locales de dimension.

4. Dimension de Graphe (Cluster-Growing)
   - Description : Compte comment le nombre de nœuds accessibles croît avec la distance topologique.
   - Pourquoi c'est une ancre de divergence : Non bornée, peut être très élevée.

5. Homologie Persistante
   - Description : Utilise la topologie algébrique pour trouver des "trous" dans les données.
   - Pourquoi c'est une ancre de divergence : Mesure la topologie complexe.

6. Mixture de Facteurs (MFA)
   - Description : Modélisation par sous-espaces multiples.
   - Pourquoi c'est une ancre de divergence : Adaptée aux données hétérogènes.

7. Dimension Algorithmique (Kolmogorov)
   - Description : Complexité de la description la plus courte.
   - Pourquoi c'est une ancre de divergence : Non bornée théoriquement.

Philosophie : Ces méthodes cherchent les dimensions cachées. Si elles donnent d > 6, le système a un potentiel chaotique élevé.
CLASSE 4 : MÉTHODES NULL (Point de Référence)

Objectif : Donner une mesure de base indépendante, ancrage spectral.

1. Pente spectrale (β)
   - Description : Décroissance en fréquence P(f) ∝ f^{-β}.
   - Comment elle sert de référence : Mesure universelle de structure temporelle.

2. Exposant de Hurst (H)
   - Description : Persistance/anti-persistance.
   - Comment elle sert de référence : Référence standard pour auto-similarité.

3. Entropie d'échantillon (Sample Entropy)
   - Description : Complexité/prédictibilité.
   - Comment elle sert de référence : Mesure de régularité indépendante.

4. Coefficient de Lyapunov maximal (λ)
   - Description : Sensibilité aux conditions initiales.
   - Comment elle sert de référence : Référence de stabilité dynamique.

5. Indice de multifractalité (Δα)
   - Description : Largeur du spectre multifractal.
   - Comment elle sert de référence : Mesure d'hétérogénéité structurelle.

6. Spectre de singularités
   - Description : Distribution des dimensions locales.
   - Comment elle sert de référence : Signature complète des échelles.

Philosophie : Ces méthodes ne donnent pas directement d pour T_log, mais une signature spectrale pour calibrer et valider.

TITRE : Le Paramètre de Tension Logarithmique


T_log : Un Indicateur de Régimes Dynamiques


AUTEUR : TagPrint


DATE : ∞


RÉSUMÉ :

Ce document introduit le paramètre T_log, une mesure heuristique conçue pour classifier la dynamique de systèmes complexes.
Inspiré par les concepts de dimension critique en physique statistique, T_log évalue si un système tend vers la **saturation (stabilité)**,
la **criticité (transition)** ou la **divergence (instabilité)** en fonction de sa taille (n) et de sa dimension effective (d).
Sa formulation simple permet de caractériser l'état d'un système et d'anticiper son évolution, avec des applications potentielles
dans des domaines variés allant des réseaux sociaux à la cosmologie.



1.

INTRODUCTION


L'analyse des systèmes complexes requiert des indicateurs pour caractériser leur état dynamique.
Les systèmes évoluent rarement de manière linéaire ; ils traversent des régimes distincts de stabilité, de transition rapide ou de croissance chaotique.
Le paramètre T_log est proposé comme un outil simple pour identifier ces régimes en se basant sur deux propriétés fondamentales :
la taille du système et sa structure dimensionnelle.


2.

FORMULATION MATHÉMATIQUE

Le paramètre de tension est défini par :

T_log(n, d) = (d - 4) * log(n)

Où :
- d : La dimension effective (ou fractale) du système.
- n : La taille de l'échantillon ou du système (nombre de points).
- 4 : La dimension critique (d_crit), point de référence où T_log est nul.

Le signe de T_log dépend de la position de d par rapport à d_crit = 4.


3.

LA GRAMMAIRE DE LA MANIFESTATION

T_log permet de diagnostiquer l'état structurel et énergétique d'un système selon trois régimes fondamentaux :

- Saturation (Stabilité / Confinement) :
Condition : T_log < 0 (quand d < 4)
Action : L'énergie est BLOQUÉE/CONFINÉE. Tendance à l'ordre stable.
Signification : La taille (n) domine la complexité (d). Le système est contraint à une structure de basse dimension,
favorisant la stabilité et le confinement énergétique (ex : Soleil, Fluctuations des marchés calmes).

- Criticité (Équilibre / Transition) :
Condition : T_log ≈ 0 (quand d ≈ 4)
Action : L'énergie est libérée de manière optimale, critique. Tendance à la transition.
Signification : Équilibre parfait entre la taille (n) et la complexité (d). Le système est au seuil de transition (point de bascule).

- Divergence (Instabilité / Explosion) :
Condition : T_log > 0 (quand d > 4)
Action : L'énergie est AMPLIFIÉE/LIBÉRÉE. Tendance au chaos.
Signification : La complexité (d) domine la taille (n). Le système est en prolifération chaotique,
favorisant une instabilité structurelle (ex : Processus chaotiques, Tsunami).


4.


AVANTAGES ET LIMITES


Avantages :
- Simplicité :
Facile à calculer une fois n et d connus.

- Généralité :
Conceptuellement indépendant de la nature spécifique du système.

- Pouvoir interprétatif :
Fournit une classification qualitative immédiate des dynamiques.

Limites :
- Heuristique :
La formule n'est pas dérivée d'un principe premier pour tous les domaines ; c'est un modèle inspiré de la physique.

- Dépendance à d :
L'utilité du paramètre repose entièrement sur une définition et une mesure robuste de la dimension effective d.

- Universalité à prouver :
La pertinence de la référence d=4 doit être validée empiriquement dans chaque domaine d'application.


---


Voie 1 : L'Hypothèse de la "Dimension fixe" (La Loupe de Surface)
Dans cette approche, on accepte que la donnée (série temporelle) soit une projection simplifiée du système.


Philosophie :


On considère que même si le système global est multidimensionnel, le signal mesuré (par ex: le taux de PM2.5) contient
une "empreinte" suffisante pour mesurer son intensité entre différentes villes ou périodes et comprendre sa dynamique (par ex: pm2.5 vs ville).
Le but n'est plus de prédire la vraie tension ultime du système (par ex: climatique), mais de surveiller sa résilience. Ou plutôt sa tension.


Le risque :


Le risque est l'aveuglement. Si la "corde" (le signal PM2.5) casse à cause d'une force invisible à cette échelle (ex: une nouvelle interaction chimique complexe),
le modèle de base fixé avec un d fixe ne le verra qu'une fois la rupture consommée. 


---


Voie 2 : La "Triangulation d'Échelle" (La Loupe Multidimensionnelle) La Stratégie des "Trois Ancres" (Saturation, Criticité, Divergence)


Cette voie refuse de se contenter d'une seule mesure de $d$ et cherche à capturer la "vraie tension".


Philosophie :


On considère que pour valider scientifiquement le régime du système, il faut tester si la complexité des régimes la tension à travers les régimes.
À l'aide d'ajout de plusieurs méthodes, ainsi reflétant différent régime du système (saturation, critique, divergence).


2. La Phase Holographique (Avant le $T_{log}$ finale)

C'est l'étape de la "loupe multiple". Avant de dire quoi que ce soit sur le systèmes/datas étudié, projetez les données sur trois ancres
(Saturation, Transition, Divergence). Ce que vous voyez : Non pas un point, mais un spectre. Cela ne porte pas sur une simple comparaison de méthodes,
mais sur un système dynamique. Vous ne cherchez pas la convergence (que tous les $d$ disent la même chose), vous cherchez à capturer le système
entre plusieurs feux. La Stratégie des "Trois Ancres" (Saturation, Criticité, Divergence).


Il faut forcer le système à révéler sa tension en calculant :

Une Ancre de Saturation ($d_{bas}$) : Utiliser une méthode type Higuchi ou Katz (bornée entre 1 et 2). Elle représente la structure stable, le "sol" du système.
Une Ancre de Transition ($d_{moyen}$) : Utiliser la PCA ou la Dimension d'Information. Une dimension se rapprochant de la criticité. Elle capte la complexité
apparente des interactions actuelles.
Une Ancre de Divergence ($d_{haut}$) : Utiliser un estimateur type Levina-Bickel ou la dimension de Lyapunov sur
l'espace des phases. Elle va chercher les degrés de liberté cachés, là où le système pourrait "exploser".
Une Ancre spectrale ($d_{null}$) : Elle est conçue pour servir de "contrepoids" ou de validation aux méthodes (M1), (M2) et (M3).
L'important est que d_null soit indépendant conceptuellement des trois ancres principales, tout en étant calculable sur les mêmes données.
La dimension spectrale/signalétique offre cette indépendance tout en restant fondamentale.


On calibre des $d$ de différentes natures : 


C'est le point le plus important : on ne conclut rien tant que la robustesse n'est pas prouvée. Avant de parler d'hologramme ou de tension,
chaque $d$ calculé (HFD, PCA, Levina-Bickel, etc.) doit passer par des tests de stress (bruit, perte de données, sensibilité aux paramètres, etc).
Enfin savoir si le signal est "réel" : Intégrer des modèles nuls, et des analyses de falsification. 


Pour vérifier que votre `d_null` est bien défini, il doit passer ces tests :
1. **Invariance d'échelle** : Rester stable sous changement d'unités
2. **Monotonie** : Varier de manière cohérente avec la complexité
3. **Interprétabilité** : Avoir une signification physique claire
4. **Robustesse** : Résister au bruit de mesure

Ce n'est qu'une fois que l'on sait que chaque méthode est "solide" (qu'elle ne produit pas qu'un seul signal aléatoire) que l'on peut penser à la triangulation.


2.1. La non-convergence comme Signal, pas comme Erreur

Je rejette l'idée que les ancres (les différents $d$) doivent être "proches" pour que le système soit cohérent. Si une méthode de base dimension (saturation)
donne $d=1.5$ et une méthode de haute dimension (divergence) donne $d=8$, cet écart n'est pas un "flou" à corriger ou à éliminer par un seuil. C'est la
signature réelle de la complexité du système à cet instant $t$. Dire que le système est en "mutation" seulement si l'image est floue est une conclusion hâtive.
Le système est cet hologramme de tensions multiples. Vouloir rapprocher les points, c'est falsifier la nature intrinsèque des données. D'où l'important d'une bonne
préparations, vérification et nettoyage des données. La Vraie Tension : Elle ne se trouve pas dans un point moyenné, mais dans l'étendue totale du spectre
couvert par les différents $d$. La Triangulation sans perte : Au lieu de chercher à produire un chiffre unique qui rassurerait l'observateur, la triangulation
doit servir à cartographier l'incertitude. Si vous avez trois régimes ($d$ bas, moyen, haut), la "tension" est le champ de force qui existe entre eux.


Application :  doit vérifier que chaque méthode calcule un signale réelle et pas fictif du système. La Voie 2 cherche à prouver
scientifiquement que la tension mesurée n'est pas un mirage en calibrant le système sur plusieurs dimensions.




3. La Triangulation (Le Spectre de Tension)

Calcule un $T_{log}$ final avec incertitude.


La triangulation ne doit pas être un prétexte pour lisser la donnée, mais elle reste une étape nécessaire pour extraire la "substance" du système.
C'est là que réside la subtilité : trianguler n'est pas moyenner. La triangulation est l'acte de faire interagir les régimes pour voir ce qu'ils révèlent
ensemble, sans pour autant sacrifier la singularité de chaque mesure.


"Vecteur de Tension" comme approche géométrique pour la triangulation. ​L'idée de traiter les d comme un vecteur. ​


Principe :


On définit un point de référence (le système au repos) ou encore l'approche spectrale.
Chaque ancre (d_{sat}, d_{crit}, d_{div}) (d_null) devient une coordonnée dans un espace à 4 dimensions. 


La Triangulation comme "Confrontation de Vérités"


Si on ne fait que l'étaler (le spectre), on a une collection de mesures. Si on triangule, on cherche la tension structurelle. 
Imaginez trois cordes tirant un objet dans trois directions (les trois régimes). L'objet ne va pas au "centre" (moyenne),
il se déplace là où la tension est la plus forte. Le $T_{log}$ final devient alors la mesure de cette force résultante. C'est cela
qui rend le signal "réel" :  il est la tension, le point d'équilibre (ou de rupture) des méthodes et régimes testées.


Pourquoi la méthode de "moyennes" sont incorrectes ici ? Car elles partent du principe que l'écart entre les mesures est une "erreur". Dans les systèmes
complexes, l'écart entre un $d$ de base et un $d$ de haute dimension est l'information la plus précieuse. Moyenner, c'est considérer que le système
doit se comporter de manière ordonnée. Trianguler sans moyenner, c'est accepter que le système puisse être simultanément simple et chaotique. 
On vérifie la robustesse de chaque "loupe" (Test de stress). On étale les résultats pour voir le spectre (L'image holographique). On triangule pour définir la
Tension Globale, qui n'est pas une moyenne, mais la mesure de l'écartement et de la puissance des régimes en présence. C'est ainsi que l'on obtient un
$T_{log}$ qui a une chance de conclure sur un régime global de manière fiable. On ne cherche pas à réduire le bruit, on cherche à comprendre ce que le
bruit nous dit de la structure.




CONCLUSION


Le paramètre T_log est proposé comme un puissant outil heuristique pour l'analyse des systèmes complexes.
En reliant la taille (n) et la structure (d) d'un système, il offre un cadre unifié pour identifier les régimes de saturation, de criticité et de divergence.
Bien que son universalité nécessite des validations empiriques approfondies, il constitue un point de départ prometteur pour analyser
et anticiper les transitions structurelles dans des contextes variés.




'''
# === END TLOG 01 THEORIE_ET_CONTRATS ===

# === BEGIN TLOG 02 NUMERIQUE_ET_PRETRAITEMENT ===
# Les préfixes _v25_legacy_* des sections 02–06 désignent les bases natives
# historiques encapsulées par les gardes V2.5, PAS la branche v6.2 de 07B.
# Noms, signatures et comportement conservés pour compatibilité.
def _finite(val: Any) -> Optional[float]:
    try:
        v = float(val)
        return v if math.isfinite(v) else None
    except (ValueError, TypeError, OverflowError):
        return None


def clean_json(obj: Any) -> Any:
    """Convertit récursivement un objet en JSON strict (NaN/Inf -> None)."""
    if isinstance(obj, dict):
        return {str(k): clean_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [clean_json(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return [clean_json(v) for v in obj.tolist()]
    if isinstance(obj, (bool, np.bool_)):
        return bool(obj)
    if isinstance(obj, (int, np.integer)):
        return int(obj)
    if isinstance(obj, (float, np.floating)):
        return _finite(obj)
    return obj


def tension_formula(d: Optional[float], n: float, ref: float = 4.0) -> Optional[float]:
    """Formule théorique T_log(n, d) = (d - d_ref) * log(n)."""
    dv, nv, rv = _finite(d), _finite(n), _finite(ref)
    if dv is None or nv is None or rv is None or nv <= 1.0:
        return None
    return (dv - rv) * math.log(nv)


def scale_tension(
    r: Sequence[float], q: Sequence[float], reference: Sequence[float]
) -> Dict[str, Any]:
    """Tension logarithmique locale et cumulative entre échelles r (issue de V1.3.0)."""
    ra, qa, refa = [np.asarray(a, dtype=float) for a in (r, q, reference)]
    if (
        ra.ndim != 1
        or ra.shape != qa.shape
        or ra.shape != refa.shape
        or len(ra) < 2
        or any(not np.all(np.isfinite(a) & (a > 0)) for a in (ra, qa, refa))
        or not np.all(np.diff(ra) > 0)
    ):
        raise ValueError(
            "Tableaux 1D positifs, finis, de même taille et échelles strictement croissantes requis"
        )
    lr = np.log(ra)
    ratio = np.log(qa) - np.log(refa)
    local = np.diff(ratio) / np.diff(lr)
    return {
        "local": local.tolist(),
        "cumulative": float(ratio[-1] - ratio[0]),
        "log_ratio": ratio.tolist(),
        "scale": ra.tolist(),
    }


def _gap_segments(missing_indices: List[int]) -> List[List[int]]:
    if not missing_indices:
        return []
    segs: List[List[int]] = []
    start = prev = missing_indices[0]
    for idx in missing_indices[1:]:
        if idx == prev + 1:
            prev = idx
        else:
            segs.append([start, prev])
            start = prev = idx
    segs.append([start, prev])
    return segs


def _v25_legacy_prepare(
    x: Union[Sequence[float], np.ndarray], min_len: int = 20
) -> Dict[str, Any]:
    """Audit strict de continuité (hérité de v8 v8461_prepare_series_with_continuity).

    Ne compacte JAMAIS silencieusement les trous NaN/Inf.
    """
    arr = np.asarray(x, dtype=float)
    if arr.ndim != 1:
        raise ValueError(f"Série 1D attendue, reçu {arr.ndim}D")
    n = int(arr.size)
    mask = np.isfinite(arr)
    missing = np.flatnonzero(~mask).tolist()
    zero_count = int(np.sum(arr[mask] == 0.0)) if mask.any() else 0
    is_const = bool(mask.all() and n > 0 and np.ptp(arr) == 0.0)
    if not mask.all():
        status = "non_estimable_gap"
    elif n < min_len:
        status = "insufficient_data"
    elif is_const:
        status = "constant"
    else:
        status = "ok"
    return {
        "status": status,
        "array": arr,
        "n_obs": n,
        "n_finite": int(mask.sum()),
        "missing_indices": missing,
        "gap_segments": _gap_segments(missing),
        "zero_count": zero_count,
        "is_constant": is_const,
    }


def v25_resolution_contract(x, resolution=None, numerical_ulps=32.0):
    """Résolution en unités du flux. Garde de représentation flottante relative,
    distincte d'une résolution instrumentale. Sans spécification instrumentale,
    ne certifie ni précision physique ni absence de variation.
    """
    a=np.asarray(x,float)
    if resolution is not None and (not math.isfinite(float(resolution)) or float(resolution)<0):
        raise ValueError("resolution doit être finie non négative")
    if not math.isfinite(float(numerical_ulps)) or numerical_ulps<0:
        raise ValueError("numeric_ulps invalide")
    good=a.size>0 and bool(np.isfinite(a).all())
    mag=float(np.max(abs(a))) if good else None
    ulp=float(np.spacing(mag)) if mag is not None else None
    if ulp is not None and not math.isfinite(ulp):ulp=np.finfo(float).eps*mag
    floor=float(ulp*numerical_ulps) if ulp is not None else None
    span=float(np.ptp(a)) if good else None
    lim=max(float(resolution or 0),floor or 0)
    return {"span":_finite(span),"resolution_declared":resolution,"numerical_ulps":numerical_ulps,
            "representation_floor":_finite(floor),"effective_floor":_finite(lim),
            "unresolved":bool(span is not None and math.isfinite(span) and 0<span<=lim),
            "resolution_source":"declared_and_representation" if resolution is not None else "representation_only"}


def prepare_series_with_continuity(x,min_len=20,resolution=None):
    info=_v25_legacy_prepare(x,min_len)
    r=v25_resolution_contract(x,resolution)
    if info["status"]=="ok" and r["unresolved"]:info["status"]="unresolved_resolution"
    info["resolution_contract"]=r
    return info


def _require_clean_series(x: Union[Sequence[float], np.ndarray], min_len: int = 20) -> np.ndarray:
    info = prepare_series_with_continuity(x, min_len=min_len)
    if info["status"] == "non_estimable_gap":
        raise ValueError(
            f"Trous non finis aux indices {info['missing_indices']} "
            f"(segments={info['gap_segments']}) — refus strict, aucune compaction."
        )
    if info["status"] == "insufficient_data":
        raise ValueError(f"Série trop courte (n={info['n_obs']} < {min_len}).")
    if info["status"] == "constant":
        raise ValueError("Série constante (variance nulle).")
    return info["array"]


def _zscore(x):
    """Division relative après centrage; aucune coupure d'amplitude absolue."""
    a=np.asarray(x,float)
    if not a.size:return a.copy()
    c=a-a[0]
    scale=float(np.max(abs(c)))
    if scale==0.0:return np.zeros_like(a)
    if not math.isfinite(scale):raise ValueError("Etendue non finie: revoir unités")
    y=c/scale;sd=float(np.std(y))
    return (y-float(np.mean(y)))/sd if sd>0 else np.zeros_like(y)
def hodges_lehmann(vals: Sequence[Optional[float]]) -> Optional[float]:
    clean = sorted(v for v in vals if v is not None and math.isfinite(v))
    if not clean:
        return None
    if len(clean) == 1:
        return float(clean[0])
    pairs = [0.5 * (clean[i] + clean[j]) for i in range(len(clean)) for j in range(i, len(clean))]
    return float(np.median(pairs))


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> Tuple[Optional[float], Optional[float]]:
    """Intervalle de confiance de Wilson (hérité de v8)."""
    if n <= 0:
        return None, None
    p = k / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n) / denom
    return max(0.0, center - half), min(1.0, center + half)


def benjamini_hochberg(pvalues: Sequence[float]) -> List[float]:
    """Correction FDR Benjamini-Hochberg (héritée de v8)."""
    m = len(pvalues)
    if m == 0:
        return []
    arr = np.asarray(pvalues, dtype=float)
    order = np.argsort(arr)
    ranked = arr[order]
    qvals = np.empty(m, dtype=float)
    prev = 1.0
    for i in range(m - 1, -1, -1):
        val = ranked[i] * m / float(i + 1)
        prev = min(prev, val)
        qvals[i] = prev
    out = np.empty(m, dtype=float)
    out[order] = np.clip(qvals, 0.0, 1.0)
    return out.tolist()


def effective_sample_size(x: np.ndarray, max_lag: Optional[int] = None) -> Dict[str, Any]:
    """Taille d'échantillon effective n_eff via somme positive d'autocorrélations (v1)."""
    n = len(x)
    if n < 8:
        return {"n": n, "n_eff": float(n), "tau_int": 1.0}
    z = _zscore(x)
    ml = min(max_lag if max_lag is not None else n // 4, n - 2)
    if ml < 1:
        return {"n": n, "n_eff": float(n), "tau_int": 1.0}
    f = np.fft.rfft(z, n=1 << int(math.ceil(math.log2(2 * n))))
    ac = np.fft.irfft(f * np.conj(f))[: ml + 1]
    ac = ac / (ac[0] if ac[0] > 0 else 1.0)
    # Tronquer au premier passage négatif (Bartlett/Geyer initial positive)
    pos_sum = 0.0
    for k in range(1, ml + 1):
        if ac[k] <= 0.0:
            break
        pos_sum += float(ac[k])
    tau_int = max(1.0, 1.0 + 2.0 * pos_sum)
    n_eff = max(2.0, n / tau_int)
    return {"n": n, "n_eff": float(n_eff), "tau_int": float(tau_int)}


def ami_tau(x: np.ndarray, max_tau: Optional[int] = None, bins: int = 16) -> int:
    """Délai optimal par premier minimum de l'information mutuelle moyenne (AMI)."""
    n = len(x)
    mt = max(2, min(max_tau if max_tau is not None else min(40, n // 10), n // 4))
    if mt <= 2:
        return 1
    z = _zscore(x)
    lo, hi = float(np.min(z)), float(np.max(z))
    if not (hi > lo):
        return 1
    edges = np.linspace(lo, hi, bins + 1)
    q = np.clip(np.digitize(z, edges[1:-1]), 0, bins - 1)
    mis: List[float] = []
    for tau in range(1, mt + 1):
        a = q[:-tau]
        b = q[tau:]
        joint = np.bincount(a * bins + b, minlength=bins * bins).reshape(bins, bins).astype(float)
        joint /= joint.sum()
        pa = joint.sum(axis=1, keepdims=True)
        pb = joint.sum(axis=0, keepdims=True)
        denom = pa * pb
        mask = (joint > 0) & (denom > 0)
        mi = float(np.sum(joint[mask] * np.log(joint[mask] / denom[mask])))
        mis.append(mi)
    # V2.4.0 : autoriser tau=1 pour les cartes discrètes à décorrélation rapide
    if len(mis) >= 2 and mis[0] <= mis[1]:
        return 1
    ac1 = float(np.corrcoef(z[:-1], z[1:])[0, 1]) if n > 4 else 0.0
    if math.isfinite(ac1) and (ac1 < 0.0 or abs(ac1) < 0.35):
        return 1
    for i in range(1, len(mis) - 1):
        if mis[i] <= mis[i - 1] and mis[i] <= mis[i + 1]:
            return i + 1
    return int(np.argmin(mis)) + 1


def takens_embedding(
    x: np.ndarray, m: int, tau: int, boundaries: Optional[Sequence[int]] = None
) -> Tuple[np.ndarray, np.ndarray]:
    """Reconstruire l'espace des phases de Takens en excluant les raccords de blocs."""
    n = len(x)
    span = (m - 1) * tau
    if n <= span + 2:
        return np.empty((0, m), dtype=float), np.empty(0, dtype=int)
    max_s = n - span
    starts = np.arange(max_s, dtype=int)
    if boundaries:
        keep = np.ones(max_s, dtype=bool)
        for b in boundaries:
            lo = max(0, int(b) - span)
            hi = min(max_s, int(b))
            if hi > lo:
                keep[lo:hi] = False
        starts = starts[keep]
    if len(starts) == 0:
        return np.empty((0, m), dtype=float), starts
    cols = [x[starts + k * tau] for k in range(m)]
    return np.column_stack(cols), starts


def _choose_embed_params(x: np.ndarray, m_target: int = 5) -> Tuple[int, int]:
    tau = ami_tau(x)
    n = len(x)
    m = m_target
    while m > 2 and n - (m - 1) * tau < max(40, 6 * m):
        m -= 1
    if n - (m - 1) * tau < 20:
        tau = 1
        m = min(3, max(2, n // 15))
    return m, tau


def load_series(path: Union[str, pathlib.Path], column: Optional[str] = None) -> np.ndarray:
    p = pathlib.Path(path)
    sfx = p.suffix.lower()
    if sfx == ".npy":
        return np.asarray(np.load(p), dtype=float)
    if sfx == ".json":
        data = json.loads(p.read_text(encoding="utf-8-sig"))
        return np.asarray(data, dtype=float)
    if sfx == ".csv":
        with open(p, newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        if not rows:
            raise ValueError("CSV vide.")
        try:
            float(rows[0][0])
            header, data_rows = None, rows
        except ValueError:
            header, data_rows = rows[0], rows[1:]
        if header and column is not None:
            j = header.index(column)
        else:
            j = 0
        vals = []
        for r in data_rows:
            if not r:
                continue
            cell = r[j].strip()
            vals.append(float("nan") if cell == "" else float(cell))
        return np.asarray(vals, dtype=float)
    return np.asarray(np.loadtxt(p), dtype=float)


# === END TLOG 02 NUMERIQUE_ET_PRETRAITEMENT ===

# === BEGIN TLOG 02A QUALIFICATION_OBSERVATION_SUPPORT ===
_OBS_SUPPORT_REGISTRY = {
    'Higuchi': {'class': 'C1', 'role': 'C1 plancher, dimension de courbe heuristique', 'support': 'n brut; km=max(4,min(16,n//8)); pour k, m=0..k-1, indices arange(m,n,k); len>=2; moyennes des longueurs, ks effectivement retenus.', 'guards': 'n>=20; longueur positive finie; >=3 échelles.', 'normalization': '_zscore sur tout n; normalisation (n−1)/((len(idx)−1)k²).', 'dependence': 'Différences recouvrantes entre k et sous-suites; pas n indépendant.', 'method': 'higuchi_fd', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '2be4aca54b7749865d6adc53257b13c6d3682eeb0a8f21a78a71a8340affe6f4'},
    'Katz': {'class': 'C1', 'role': 'C1 plancher sauf n_obs>200 (témoin conservé), géométrie planaire', 'support': "n et n−1 segments; distance maximale au premier point sur axe d'indice dt=1.", 'guards': 'n>=10 interne; L,d,a>0; abs(log10(d/a))>1e−12.', 'normalization': '_zscore entier; temps=indice, pas cadence physique.', 'dependence': 'n grand, longueur et diamètre fortement dépendants; exclusion ancre lorsque n_obs>200.', 'method': 'katz_fd', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '5b803df3c7579553d0af00b067f33c31a16c5c793af20c5fae04b45c149906d7'},
    'Petrosian': {'class': 'C1', 'role': 'C1 plancher, proxy de complexité dérivée', 'support': 'n−1 différences; enlève signes nuls pour compter transitions entre signes non nuls, mais formule garde n nominal.', 'guards': 'n>=10; si moins de deux signes non nuls retourne 1 (si fonction appelée); dénominateur non nul.', 'normalization': 'Aucune standardisation; signe des différences.', 'dependence': 'Suppression des signes nuls locale, pas suppression de lignes de série; transitions peuvent être espacées.', 'method': 'petrosian_fd', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': 'd86dc63a2419693f24df67ef0f4647d2cb6cd23132a9a46d978dc8fd3148285c'},
    'Sevcik': {'class': 'C1', 'role': 'C1 plancher, approximation de dimension de courbe', 'support': 'n points, n−1 segments; x mis dans carré unité avec pas horizontal 1/(n−1).', 'guards': 'n>=10; étendue<=1e−12 retourne 1; L>0.', 'normalization': "Min-max amplitude avec seuil absolu d'étendue.", 'dependence': "Support complet mais sensible à l'unité d'amplitude via garde; pas de temps réel.", 'method': 'sevcik_fd', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '631735fee1e9c8ba34f37ce114b6f11ac5977e8d846d08591c65a4a89f197c77'},
    'BoxCounting': {'class': 'C1', 'role': "C1 plancher, pente d'occupation de boîtes", 'support': 'n points normalisés; tailles distinctes geomspace(4,max(8,n//4),8) entières; comptage cases occupées.', 'guards': 'n>=20; étendue<=1e−12 retourne 1; >=3 échelles.', 'normalization': 'Min-max amplitude et axe indice dans [0,1].', 'dependence': 'Échelles imbricables et observation répétée, pas de CI individuel.', 'method': 'box_counting_fd', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '362258eb517eb5a24d4ba35b9d9e811aa81619dbf4551bc65562f323d1ec0e88'},
    'DFA_Dim': {'class': 'C1', 'role': 'C1 plancher, proxy dimension via exposant DFA sous hypothèses fGn/fBm', 'support': 'n; série intégrée centrée; pour w unique géométrique 4..max(8,n//4), 12 candidats; segments floor(n/w), reste n%w non utilisé par échelle (mais moyenne globale utilise n); échelles fit réelles.', 'guards': 'n>=32; chaque w >=4, >=2 segments; fluctuation positive finie, >=3 échelles; H clamp [0,01;0,99]; d=2−H.', 'normalization': 'Centrage puis cumul; tendance linéaire segment; pas zscore préalable.', 'dependence': 'Partage dfa_alpha avec Hurst; échelles et segments pas indépendants; hypothèses physiques non établies.', 'method': 'dfa_dimension', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '69c716589e5ced7b161e904adbc1d04dce95976fcecd8abc06f9c92496899e7b'},
    'PermutationEntropy': {'class': 'C1', 'role': 'C1 témoin séquentiel, non dimension', 'support': 'ordre3, retard1; n−2 triplets contigus; comptage motifs puis Shannon/log(3!).', 'guards': 'n>=ordre*retard+5; clamp [0,1].', 'normalization': 'Rangs argsort; égalités selon comportement argsort, pas de politique explicite de ties.', 'dependence': 'Fenêtres se recouvrent; n−2 motifs non indépendants.', 'method': 'permutation_entropy', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': 'b4852dbd18be8174eb720dbc1ab0055ea918d460504b40c7b4ecb5207eb142fd'},
    'CorrelationD2': {'class': 'C2', 'role': 'C2 dimension corrélation conditionnelle, plateau distinct du soutien', 'support': 'n zscore; m=2..10, tau AMI; V=n−(m−1)tau si n>span+2, sinon 0; cap400 vecteurs répartis; distance entre starts>span, distance>1e−12; comptage paires et grille 120 rayons A2 ou 100 D; plateau.', 'guards': '>=24 vecteurs; >=200 paires positives; A2 >=15 rayons valides, fenêtres locales>=5 points, >=4 pentes; stabilité pente>0,2 et variation<=0,15 sur >=4; D >=8 points C∈[0,02;0,25]; plateau >=3 m contigus variation<=0,25, borne 2log10(n nominal), rejette m0>=8 et d>=0,78 m0; sinon None.', 'normalization': '_zscore entier; distances Euclide; Theiler=(m−1)tau.', 'dependence': 'Paires partagent des vecteurs, vecteurs se recouvrent; cap/paires ≠ n_eff; D2 Voie2 distinct (m14, cap600) et bootstrap/nuls cap300.', 'method': 'correlation_d2', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': 'ea218693bcececdfca803f2c272280f40e8bc505239e5d086cc8b03170aa28a2'},
    'InformationD1': {'class': 'C2', 'role': 'C2 soutien HL, pente entropie de boîtes phase', 'support': 'n zscore; choix m cible4, tau AMI; V vecteurs; huit eps geomspace 0,15..1,5; cellules floor(mat/eps), entropie.', 'guards': '>=30 vecteurs; H>0 finie, >=3 échelles.', 'normalization': '_zscore entier, embedding et boîtes.', 'dependence': 'Entropies sur mêmes vecteurs et échelles; dépendance par chevauchement.', 'method': 'information_d1', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '5c8c4e9c4c5603e8c45f9a854a0e007606df6c1ca2ad6707b4ae102e76e53d0d'},
    'TwoNN': {'class': 'C2', 'role': 'C2 soutien HL, également témoin C3 non linéaire', 'support': 'n zscore; m cible6, V vecteurs; requête k=3 (self+r1+r2), r1>1e−12 r2>r1; N_orig ratios valides; tri, garde max(10,round(.9*N_orig)); F=i/(N_orig+1).', 'guards': '>=20 vecteurs, >=15 ratios valides; dénominateur régression>1e−12, d>0.', 'normalization': '_zscore entier; ratios des distances et régression log.', 'dependence': 'Voisins partagés, aucune exclusion temporelle spécifique ici; N_keep pas n_eff.', 'method': 'two_nn_series', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '78e0307bb9a12132e42d005f6abe6433fd143dd59e3c38f746c9184b8d344b17'},
    'VisibilityGraph': {'class': 'C2', 'role': 'C2 soutien HL, proxy topologique de queue degré', 'support': 'n, si n>220 sélection indices linspace(0,n−1,220).astype(int); graphe visibilité naturel sur les m indices de prélèvement (j−i), degrés positifs, CCDF par degrés distincts.', 'guards': 'n>=20; >=10 degrés positifs, >=3 degrés distincts; pente clamp [0,5;10].', 'normalization': 'Pas zscore; pente selon index du sous-échantillon.', 'dependence': "Prélèvement transversal, j−i n'est pas temps d'origine; degré dépend de tous les autres points; proxy non dimension absolue.", 'method': 'visibility_graph_dimension', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': 'e056f99fb81d5c8f20c6886e136fe87132f648d22960a33d1af67561f95473a5'},
    'FisherInfo': {'class': 'C2', 'role': 'C2 témoin, information discrète de densité, non dimension', 'support': 'zscore n; 16 bins densité puis normalisation histogramme; 15 différences adjacentes sqrt(p).', 'guards': 'n>=20 interne; dénominateur sum(hist)>0 sinon 1.', 'normalization': '_zscore entier, histogramme renormalisé.', 'dependence': 'Comptes de bins soumis à n et corrélation; pas de signal causal/échelle physique.', 'method': 'fisher_information_metric', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': 'f4fd7f5f505201c1f29e04deed7318d446a326f3c32904d9af941b9c250dcc46'},
    'LevinaBickel': {'class': 'C3', 'role': 'C3 local non linéaire et ancre primaire', 'support': 'n zscore; m cible8, V vecteurs; k10 voisins hors self, kk=min(k,V−2); r1,rk>1e−12; moyennes logs k−1 ratios et filtre inv_d>1e−12; médiane.', 'guards': "V>=max(20,k+3); >=10 voisins d'origine valides; >=5 inv_d positifs; logs ratio clip 1+1e−12.", 'normalization': '_zscore entier; distance Euclide.', 'dependence': 'Voisinages recouvrants, pas de Theiler dans ce calcul; ancre ne garantit pas divergence physique.', 'method': 'levina_bickel_series', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '5560e8a9096bf84dff8024883b44ce0104f796708e9bc58da42d37b5f88f0619'},
    'PCAIntrinsic95': {'class': 'C3', 'role': 'C3 sous-ancre linéaire globale HL', 'support': 'n zscore; m cible8, V vecteurs; SVD centrée et cumul énergie s², nombre composantes pour 95%.', 'guards': 'V>=10, m>=2, énergie>1e−12.', 'normalization': '_zscore entier puis centrage du nuage.', 'dependence': 'Vecteurs recouvrants, seuil 95% heuristique; nombre de composantes, pas dimension intrinsèque garantie.', 'method': 'pca_intrinsic_95', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '82934f8cee276c71e61e4ae7e103e43def2307308e0244dd9907be56de39bc29'},
    'LocalPCA': {'class': 'C3', 'role': 'C3 sous-ancre linéaire globale HL', 'support': "n zscore; m cible8, V; kk=min(24,V−1) voisins (requête inclut centre); jusqu'à30 centres régulièrement répartis; SVD chaque voisinage et médiane dimensions valides.", 'guards': 'V>=max(40,k+2); énergie locale>1e−12; au moins un voisinage valide.', 'normalization': '_zscore entier puis centrage local.', 'dependence': 'Centres et voisinages recouvrants, nombre de composantes à 95%, pas n_eff.', 'method': 'local_pca_dimension', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': 'd47804c87511b76a89ede4b76f0693053c12bf748d455627d18a6623ead20860'},
    'GraphDimension': {'class': 'C3', 'role': 'C3 sous-ancre topologique', 'support': 'n zscore; m cible6, V>=30; max180 vecteurs linspace; rayon=1,6×médiane distances voisins hors self (requête k=min(8,Vcap−1)); BFS 10 sources max, profondeur6; shells cumulés h=1..5.', 'guards': 'Rayon>1e−12; >=3 h avec groupe >1 par source, au moins une pente.', 'normalization': '_zscore entier; rayon data-dépendant.', 'dependence': 'Mêmes points/graphes, sources et voisins chevauchent; proxy topologique.', 'method': 'graph_cluster_dimension', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': 'cd7a20b17cfdef07622c039c92e0a272d98163d1b2e0581fa1d09bce0f5b1780'},
    'MFA_Dim': {'class': 'C3', 'role': 'C3 sous-ancre linéaire globale HL, mélange simplifié', 'support': 'n zscore; m cible6, V; SVD globale proj PC1; 3 groupes quantiles déterministes avec dernier bord inclus; SVD sur chaque groupe, médiane dimensions valides.', 'guards': 'V>=45; groupe>=10; énergie>1e−12; au moins un valide.', 'normalization': '_zscore entier, centrage global puis local.', 'dependence': 'Pas de modèle MFA probabiliste ajusté; partition issue des mêmes données.', 'method': 'mfa_dimension', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '5aaa4afb23c44c398e9758c947a0312060d9fbf44b7c0dc9d7fd9c2f42d8f56b'},
    'LZ76_Witness': {'class': 'C3', 'role': 'C3 témoin algorithmique NON dimension', 'support': 'n>=16; chaîne binaire seuil médiane v>=med; nombre phrases c, normalisation c log2(n)/n.', 'guards': 'n>=16 interne; résultat fini; exceptions capturées par _safe.', 'normalization': 'Pas zscore; binarisation par médiane et ties=1.', 'dependence': 'Complexité de chaîne, pas Kolmogorov exact/ni dimension.', 'method': 'lz76_complexity', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '85682d86a1b2f41bb170c9cb785277e1ab4437829d7a1ded6143e68b1689509e'},
    'SpectralBeta': {'class': 'C4', 'role': 'C4 témoin pente beta (fit partagé)', 'support': "n zscore; periodogram Hann detrend linear, fs implicite 1; fréquences positives jusqu'à0,45×max freqs, PSD>1e−15; bande active si dynamique>5 logs et >=8 actifs; n_points_fit.", 'guards': 'n>=32; >=8 bins admissibles; pente finie; regime séparé.', 'normalization': '_zscore entier puis Hann/detrend; cadence en cycles/échantillon.', 'dependence': 'Même fit que R2/dimensions/régime; bins non preuves indépendantes.', 'method': 'spectral_beta_detail', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '3655c34fda3e342637010d43686fe4ade7c5a86eb7d1e049b94cd2b802a6d142'},
    'SpectralR2': {'class': 'C4', 'role': 'C4 qualité ajustement log-log (non dimension)', 'support': "même support et régression que SpectralBeta; R² de l'ajustement.", 'guards': 'n>=32 et >=8 bins; ss_tot<=1e−12 donne R²=0.', 'normalization': 'Identique SpectralBeta.', 'dependence': 'Même fit, aucune information indépendante supplémentaire.', 'method': 'spectral_beta_detail', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '3655c34fda3e342637010d43686fe4ade7c5a86eb7d1e049b94cd2b802a6d142'},
    'SpectralDimension': {'class': 'C4', 'role': 'C4 d_null_spectral conditionnel fBm/power-law', 'support': 'même support SpectralBeta; (5−beta)/2 seulement si modèle déclaré applicable.', 'guards': 'beta entre 1 et3 et R²>=0,50, autres branches donnent None.', 'normalization': 'Identique SpectralBeta.', 'dependence': 'Dimension conditionnelle au modèle fBm, pas vérité physique ni ancre de régime.', 'method': 'spectral_beta_detail', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '3655c34fda3e342637010d43686fe4ade7c5a86eb7d1e049b94cd2b802a6d142'},
    'SpectralDimensionBruteInfo': {'class': 'C4', 'role': 'C4 valeur brute diagnostique non physique', 'support': 'même support SpectralBeta; (5−beta)/2 si beta disponible.', 'guards': 'beta fini; aucune exigence R² élevée.', 'normalization': 'Identique SpectralBeta.', 'dependence': 'Relation algébrique exacte avec beta ; non dimension physique.', 'method': 'spectral_beta_detail', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '3655c34fda3e342637010d43686fe4ade7c5a86eb7d1e049b94cd2b802a6d142'},
    'SpectralRegime': {'class': 'C4', 'role': 'C4 champ catégoriel, non numérique', 'support': 'même support SpectralBeta; étiquette selon beta et R².', 'guards': 'n<32 ou <8 bins → non_estimable; sinon bruit_plat, lisse_exponentiel_ou_periodique, stationnaire_ou_bruit_colore_faible, non_powerlaw_r2_faible, powerlaw_fbm selon branches.', 'normalization': 'Identique SpectralBeta.', 'dependence': 'Catégorie du même fit; pas mesure indépendante ni classe fondamentale.', 'method': 'spectral_beta_detail', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '3655c34fda3e342637010d43686fe4ade7c5a86eb7d1e049b94cd2b802a6d142'},
    'Hurst': {'class': 'C4', 'role': 'C4 témoin mémoire, exposant conditionnel', 'support': 'n; dfa_alpha mêmes segments et échelles que DFA_Dim, H=alpha ou alpha−1 clamp [0,01;0,99]; si DFA None repli Hurst R/S.', 'guards': 'DFA>=32 et >=3 échelles; si indisponible R/S requiert n>=40 et >=3 échelles valides.', 'normalization': 'DFA centrage cumul detrend; R/S brut.', 'dependence': 'Redondance algébrique exacte H=2−DFA_Dim quand DFA valide; repli distinct; mémoire pas dimension.', 'method': 'hurst_exponent', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '6beed771678bd4b0af127e6038336a15bc36507c8080ba78fada7ba3eb4f3175'},
    'HurstRS_Raw': {'class': 'C4', 'role': 'C4 témoin R/S classique, biais sur fBm intégré', 'support': 'n>=40; fenêtres géométriques 8..max(16,n//2), 10 distinctes; floor(n/w) segments, reste exclu; sd>1e−12; rapports R/S et moyennes par échelle.', 'guards': '>=2 segments potentiels; au moins une valeur valide par échelle; >=3 échelles positives finies.', 'normalization': 'Centre chaque segment; ratio étendue cumulée/sd, seuil sd absolu.', 'dependence': 'Échelles chevauchent; biais connu mentionné, pas n_eff.', 'method': 'hurst_rs_raw', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '4b40a6024b47bd2932de6e0778cdfbe7b9e54da12c03b05d9b8beaef37dcfa33'},
    'SampleEn': {'class': 'C4', 'role': 'C4 témoin entropie échantillon', 'support': 'n complet zscore puis prefixe min(n,400); m2, seuil r=.2 sd(prefixe); templates n_used−1 et n_used−2, paires Chebyshev query_pairs (sans Theiler); B,A.', 'guards': 'n_used>=m+10; r<=1e−12 donne 0; si A ou B nul None.', 'normalization': '_zscore avant cap; r calculé sur préfixe.', 'dependence': 'Suffixe peut influencer normalisation/guard bien que templates préfixes; templates recouvrants et dépendance.', 'method': 'sample_entropy', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '0dcd60573152b411ff280337fc9023de405c5037ce5384d78afa769ecbe54a15'},
    'MaxLyapunov': {'class': 'C4', 'role': 'C4 témoin divergence locale Rosenstein, pente par pas', 'support': "n complet zscore, m cible5/tau; V vecteurs; theiler=max(1,round(tau*m*1/phi)); limit=min(V−15,350), recherche voisins parmi prefixe; k_q=min(limit,max(20,2theiler+5)), starts diff>theiler; suivi jusqu'à15 pas (vecteurs ultérieurs).", 'guards': 'V>=50; V−15>theiler+10; >=15 voisins valides; >=10 distances positives par pas, >=4 pas valides.', 'normalization': '_zscore entier; distances Euclide, log distances; pente par indice, non par temps physique.', 'dependence': 'Trajectoires et paires chevauchent; suffixe modifie tau/normalisation; pas de Lyapunov physique par seconde sans dt.', 'method': 'max_lyapunov', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': '49dfa806657df29a162f1b05fb6ed3436f0ea361e5f9b3eb755d1e9164c1ee1a'},
    'MultifractalDeltaAlpha': {'class': 'C4', 'role': 'C4 témoin largeur MFDFA simplifiée', 'support': 'n complet série cumulée centrée; six q [-3,-2,-1,1,2,3], w géométriques 8..max(16,n//4) huit distincts, >=6, floor(n/w) segments; résidu variance>1e−12, >=2 valides; hq par >=3 échelles; gradient tau_q=q hq−1, largeur alpha.', 'guards': 'n>=64; >=3 fenêtres; >=2 segments potentiels/valides, fq positif fini; >=4 q valides; Delta_alpha=max(0,max−min).', 'normalization': 'Centrage intégré et detrend local, seuil variance absolu.', 'dependence': 'Même fit que SingularityFmax; échelles et q redondants, pas de spectre certifié.', 'method': 'multifractal_spectrum', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': 'd7563f20104949108372036b725dde75192d730ded4be128324f8edb6c4c9ad1'},
    'SingularityFmax': {'class': 'C4', 'role': 'C4 témoin hauteur maximale MFDFA', 'support': 'même support et calcul q,hq,alpha que MultifractalDeltaAlpha; f_alpha=q alpha−tau_q; maximum.', 'guards': 'Mêmes gardes que DeltaAlpha; valeur finie.', 'normalization': 'Identique MultifractalDeltaAlpha.', 'dependence': 'Deux sorties de la même analyse MFDFA; pas une seconde observation indépendante.', 'method': 'multifractal_spectrum', 'source_parent_sha256': 'fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2', 'source_parent_function_sha256': 'd7563f20104949108372036b725dde75192d730ded4be128324f8edb6c4c9ad1'},
}

# Contrats d'acquisition explicites. Aucun accès réseau, aucune inférence physique.
# Les fonctions historiques load_series, _load_table, estimator_battery restent intactes.
_OBS_MISSING = ("", "na", "nan", "null")
_OBS_POLICIES = ("strict", "legacy")


class ObservationInputError(ValueError):
    """Erreur structurée de fichier; aucun calcul numérique partiel."""
    def __init__(self, reason, message, line=None, column=None):
        super().__init__(message)
        self.reason=reason; self.line=line; self.column=column


def _obs_numeric(cell, line=None, column=None):
    if isinstance(cell, bool):
        raise ObservationInputError("BOOLEAN_NOT_NUMERIC","Booléen non accepté",line,column)
    if cell is None:return float("nan")
    if isinstance(cell,str):
        cell=cell.strip()
        if cell.lower() in _OBS_MISSING:return float("nan")
    try:return float(cell)
    except (ValueError,TypeError,OverflowError):
        raise ObservationInputError("INVALID_NUMERIC_CELL","Cellule non numérique",line,column) from None


def _obs_is_numeric(cell):
    try:_obs_numeric(cell);return True
    except ObservationInputError:return False


def _obs_row_digest(row):
    return hashlib.sha256(json.dumps(row,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")).hexdigest()


def _obs_array_digest(a):
    a=np.ascontiguousarray(a,dtype="<f8")
    return {"sha256":hashlib.sha256(a.tobytes()).hexdigest(),"shape":list(a.shape),
            "encoding":"little-endian float64 C order; shape separately recorded"}


def _obs_csv(raw,header_policy):
    import io
    try:txt=raw.decode("utf-8-sig")
    except UnicodeDecodeError:raise ObservationInputError("INVALID_ENCODING","CSV UTF-8 requis") from None
    if header_policy not in ("auto","yes","no"):raise ValueError("csv_header invalide")
    reader=csv.reader(io.StringIO(txt,newline=""),strict=True)
    rows=[];line_recs=[];last=0;physical_lines=txt.splitlines()
    try:
        for row in reader:
            start=last+1;end=reader.line_num;last=end
            if not row:raise ObservationInputError("BLANK_ROW","Rangée complètement vide; manque ambigu",start)
            if end!=start:raise ObservationInputError("MULTILINE_ROW","Rangée CSV multiligne ambiguë",start)
            # All-whitespace single unquoted row is ambiguous (quoted explicit "" remains valid).
            physical=physical_lines[start-1] if start<=len(physical_lines) else ""
            if not physical.strip():raise ObservationInputError("BLANK_ROW","Rangée blanche; manque ambigu",start)
            rows.append(row);line_recs.append((start,end))
    except csv.Error as exc:
        raise ObservationInputError("MALFORMED_CSV",f"CSV mal formé : {exc}",reader.line_num or 1) from None
    if not rows:raise ObservationInputError("EMPTY_INPUT","CSV vide",1)
    width=len(rows[0])
    for row,(start,end) in zip(rows,line_recs):
        if len(row)!=width:raise ObservationInputError("RAGGED_ROW",f"{len(row)} cellules au lieu de {width}",start)
    first=rows[0]
    if header_policy=="auto":
        flags=[_obs_is_numeric(c) for c in first]
        if all(flags):
            if all(c.strip().lower() in _OBS_MISSING for c in first):
                raise ObservationInputError("AMBIGUOUS_HEADER","Première rangée uniquement manquante; préciser --csv-header no/yes",line_recs[0][0])
            has_header=False
        elif not any(flags):has_header=True
        else:raise ObservationInputError("AMBIGUOUS_HEADER","Première rangée mixte; préciser --csv-header yes/no",line_recs[0][0])
    else:has_header=header_policy=="yes"
    names=[v.strip() for v in first] if has_header else [f"col_{j+1}" for j in range(width)]
    if any(not n for n in names):raise ObservationInputError("EMPTY_HEADER","Nom de colonne vide",line_recs[0][0])
    if len(set(names))!=len(names):raise ObservationInputError("DUPLICATE_HEADER","Noms de colonne dupliqués après trim",line_recs[0][0])
    header_record={"line":line_recs[0][0],"sha256_decoded_cells":_obs_row_digest(first)} if has_header else None
    if has_header:rows=rows[1:];line_recs=line_recs[1:]
    if not rows:raise ObservationInputError("NO_DATA_ROWS","En-tête sans observations")
    trace=[{"original_row_index":i,"physical_line":start,"physical_line_end":end,
            "sha256_decoded_cells":_obs_row_digest(row)} for i,(row,(start,end)) in enumerate(zip(rows,line_recs))]
    return names,rows,trace,header_record


def _obs_non_csv(raw,suffix):
    import io
    if suffix==".npy":
        try:a=np.load(io.BytesIO(raw),allow_pickle=False)
        except (ValueError,TypeError,OSError):raise ObservationInputError("MALFORMED_NPY","NPY numérique sans pickle requis") from None
        if not isinstance(a,np.ndarray) or a.dtype.kind not in "fiu":
            raise ObservationInputError("INVALID_ARRAY_DTYPE","Tableau numérique réel requis")
        if a.ndim not in (1,2):raise ObservationInputError("INVALID_ARRAY_SHAPE","Tableau 1D ou 2D requis")
        if a.ndim==1:a=a[:,None]
        a=np.asarray(a,float)
        rows=a.tolist()
    elif suffix==".json":
        from decimal import Decimal
        try:data=json.loads(raw.decode("utf-8-sig"),parse_float=Decimal)
        except (UnicodeError,ValueError):raise ObservationInputError("MALFORMED_JSON","Tableau JSON requis") from None
        if not isinstance(data,list) or not data:raise ObservationInputError("INVALID_ARRAY_SHAPE","JSON liste non vide requis")
        if isinstance(data[0],list):
            if not data[0] or any(not isinstance(r,list) or len(r)!=len(data[0]) for r in data):raise ObservationInputError("RAGGED_JSON","JSON 2D rectangulaire requis")
            rows=data
        else:
            if any(isinstance(r,(list,dict)) for r in data):raise ObservationInputError("RAGGED_JSON","JSON 1D homogène requis")
            rows=[[r] for r in data]
    elif suffix==".txt":
        try:txt=raw.decode("utf-8-sig")
        except UnicodeDecodeError:raise ObservationInputError("INVALID_ENCODING","TXT UTF-8 requis") from None
        rows=[]
        for i,line in enumerate(txt.splitlines(),1):
            if not line.strip():raise ObservationInputError("BLANK_ROW","Rangée TXT vide",i)
            cells=line.split(",") if "," in line else line.split()
            rows.append(cells)
        if rows and any(len(r)!=len(rows[0]) for r in rows):
            i=next(i for i,r in enumerate(rows,1) if len(r)!=len(rows[0]))
            raise ObservationInputError("RAGGED_ROW","TXT non rectangulaire",i)
    else:raise ObservationInputError("UNSUPPORTED_FORMAT","Formats stricts : .csv/.npy/.json/.txt")
    if not rows or not rows[0]:raise ObservationInputError("EMPTY_INPUT","Aucune observation")
    names=[f"col_{j+1}" for j in range(len(rows[0]))]
    trace=[{"original_row_index":i,"physical_line":i+1 if suffix==".txt" else None,
            "physical_line_end":i+1 if suffix==".txt" else None,"sha256_decoded_cells":None} for i in range(len(rows))]
    return names,rows,trace,None


def _obs_axis_coordinates(tokens,trace,name,axis_format,relative_numeric=False):
    import datetime,re
    from decimal import Decimal,InvalidOperation,localcontext
    if axis_format=="numeric":
        vals=[]
        if relative_numeric:
            # Decimal retains integer epoch ns > 2^53; subtract exact origin before float.
            exact=[]
            for v,t in zip(tokens,trace):
                try:
                    if isinstance(v,bool):raise ValueError()
                    text=str(v).strip()
                    if len(text)>128:raise ValueError()
                    d=Decimal(text)
                    if not d.is_finite() or abs(d.adjusted())>300 or abs(d.as_tuple().exponent)>300:raise ValueError()
                    exact.append(d)
                except (InvalidOperation,ValueError,TypeError):
                    raise ObservationInputError("INVALID_TIMESTAMP","Temps numérique fini explicite requis; précision bornée",t["physical_line"],name) from None
            with localcontext() as ctx:
                ctx.prec=1000
                vals=[float(d-exact[0]) for d in exact]
            if not np.isfinite(vals).all():raise ObservationInputError("TIME_OFFSET_NONFINITE","Temps relatif non représentable")
            # Verify order from exact timestamps, not from float rounding alone.
            if any(b<=a for a,b in zip(exact,exact[1:])):
                raise ObservationInputError("DUPLICATE_OR_NONINCREASING_TIME","Horodatages numériques exacts dupliqués/décroissants")
            if len(vals)>1 and not np.all(np.diff(vals)>0):
                raise ObservationInputError("TIMESTAMP_PRECISION_LOSS","Pas distincts non représentables après soustraction d origine")
            return np.asarray(vals,float),{"numeric_origin_exact":str(exact[0]),"coordinates_relative_origin":True,
                    "precision_note":"exact Decimal subtraction of decoded tokens before float; source binary/JSON float precision may already be limited"}
        for v,t in zip(tokens,trace):
            n=_obs_numeric(v,t["physical_line"],name)
            if not math.isfinite(n):raise ObservationInputError("INVALID_AXIS_COORDINATE","Coordonnée manquante ou non finie",t["physical_line"],name)
            vals.append(n)
        return np.asarray(vals,float),None
    if axis_format!="iso8601":raise ValueError("axis_format invalide")
    parsed=[]
    for v,t in zip(tokens,trace):
        try:
            if not isinstance(v,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:[.,][0-9]{1,6})?(?:Z|[+-][0-9]{2}:[0-9]{2})",v.strip()):raise ValueError()
            dat=datetime.datetime.fromisoformat(v.strip().replace("Z","+00:00"))
            if dat.tzinfo is None or dat.utcoffset() is None:raise ValueError()
            parsed.append(dat.astimezone(datetime.timezone.utc))
        except (ValueError,TypeError,OverflowError):
            raise ObservationInputError("INVALID_TIMESTAMP","ISO8601 T et fuseau explicite requis, au maximum 6 décimales",t["physical_line"],name) from None
    return np.array([(z-parsed[0]).total_seconds() for z in parsed],float),{"origin_utc_if_iso":parsed[0].isoformat(),"coordinates_relative_origin":True,"precision_note":"ISO8601 microsecond precision, no truncation"}


def _obs_axis_contract(coords,kind,unit,clock,tolerance,gap_limit,expected_step,origin,explicit_index):
    out={"kind":kind,"unit":unit,"clock_provenance":clock,"explicit_index":explicit_index,
         "regularity_tolerance_relative":tolerance,"declared_gap_limit":gap_limit,
         "declared_expected_step":expected_step,"origin":origin,
         "gap_policy":"no interpolation or sorting; for time, strictly increasing and regular; optional absolute gap limit",
         "physical_time_qualified":False,"declared_time_grid_eligible":False,"clock_independently_verified":False,"chronology_claim":"NOT_ESTABLISHED",
         "axis_count":None,"strictly_increasing":None,"duplicate_count":None,"regular":None,
         "observed_median_step":None,"min_step":None,"max_step":None,"duration":None,
         "issues":[]}
    if coords is not None and not np.isfinite(coords).all():
        out["axis_count"]=len(coords);out["issues"].append("NONFINITE_AXIS")
    elif coords is not None:
        out["axis_count"]=len(coords);out["coordinate_sha256"]=_obs_array_digest(coords)
        out["duplicate_count"]=int(len(coords)-len(np.unique(coords)))
        if len(coords)>1:
            d=np.diff(coords);out.update(strictly_increasing=bool(np.all(d>0)),
                observed_median_step=float(np.median(d)),min_step=float(np.min(d)),max_step=float(np.max(d)),
                duration=float(coords[-1]-coords[0]))
    if kind=="time":
        if not unit or not clock:out["issues"].append("TIME_UNIT_AND_CLOCK_REQUIRED")
        if coords is None:out["issues"].append("TIME_AXIS_REQUIRED")
        elif len(coords)<2:out["issues"].append("TIME_AXIS_TOO_SHORT")
        else:
            d=np.diff(coords)
            if not np.isfinite(d).all():out["issues"].append("AXIS_DIFFERENCE_NONFINITE")
            if not np.all(d>0):out["issues"].append("DUPLICATE_OR_NONINCREASING_TIME")
            ref=float(expected_step if expected_step is not None else np.median(d))
            out["regular"]=bool(ref>0 and np.isfinite(d).all() and np.all(np.abs(d-ref)<=tolerance*abs(ref)))
            if not out["regular"]:out["issues"].append("IRREGULAR_TIME_GRID")
            if gap_limit is not None and np.any(d>gap_limit):out["issues"].append("DECLARED_GAP_LIMIT_EXCEEDED")
        out["chronology_claim"]="DECLARED_TIME_GRID_ONLY" if not out["issues"] else "TIME_GRID_REFUSED"
        out["declared_time_grid_eligible"]=not out["issues"]
    elif kind=="index":
        out["chronology_claim"]="EXPLICIT_ORDINAL_INDEX_NOT_TIME"
        if coords is not None and len(coords)>1 and not out["strictly_increasing"]:out["issues"].append("DUPLICATE_OR_NONINCREASING_INDEX")
    elif kind=="external_control":
        out["chronology_claim"]="EXTERNAL_CONTROL_NOT_TIME"
        out["gap_policy"]="original input order preserved; native scan may sort a control copy and handle ties"
        out["duration"]=None
    elif kind=="point_cloud":
        out["chronology_claim"]="UNORDERED_POINTS_NOT_TIME"
    else:out["chronology_claim"]="UNDECLARED_ORDER_NOT_PHYSICAL_TIME"
    return out


def qualify_observation(path, *, mode="voie2", column=None, control=None,
                        axis_kind=None, axis_column=None, axis_format="numeric", axis_unit=None,
                        clock_provenance=None, axis_tolerance=1e-6, gap_limit=None,
                        expected_step=None, resolution=None, csv_header="auto", column_units=None):
    """Strict ingestion + provenance. No native estimation, no sorting/row compaction.
    Returns an array (or None if parse failed), labels, and JSON-ready report.
    Metadata is declarative; only time-grid consistency, not physical truth, is checked.
    """
    p=pathlib.Path(path);report={"input_policy":"strict","mode":mode,"source":str(p),"raw_file_sha256":None,
      "raw_file_bytes":None,"status":"REFUSED","issues":[],"numeric_ready":False,"rows":[],"header":None,
      "trace_policy":"physical CSV/TXT line numbers; JSON/NPY original array row index; no rows dropped",
      "axis_contract":None,"preflight":None,"selected_array":None}
    data=None;labels=None
    try:
        if mode not in ("voie1","voie2","axe","nuage"):raise ValueError("mode invalide")
        for k,v in (("axis_tolerance",axis_tolerance),("gap_limit",gap_limit),("expected_step",expected_step),("resolution",resolution)):
            if v is not None and (not math.isfinite(float(v)) or float(v)<0 or (k in ("gap_limit","expected_step") and float(v)<=0)):
                raise ObservationInputError("INVALID_METADATA",k+" invalide")
        if axis_tolerance is None:raise ObservationInputError("INVALID_METADATA","axis_tolerance requis")
        kind=axis_kind or ("external_control" if mode=="axe" else ("point_cloud" if mode=="nuage" else "unspecified"))
        if kind not in ("time","index","external_control","point_cloud","unspecified"):raise ObservationInputError("INVALID_AXIS_KIND","Sémantique axe inconnue")
        if mode=="axe" and (kind!="external_control" or (axis_column is not None and axis_column!=control)):
            raise ObservationInputError("AXIS_MODE_MISMATCH","Mode axe nécessite contrôle externe, non temps")
        if mode=="nuage" and (kind!="point_cloud" or axis_column is not None):
            raise ObservationInputError("AXIS_MODE_MISMATCH","Nuage non chronologique")
        if mode in ("voie1","voie2") and kind=="point_cloud":raise ObservationInputError("AXIS_MODE_MISMATCH","Série attendue")
        if kind=="unspecified" and axis_unit is not None:raise ObservationInputError("AXIS_SEMANTICS_REQUIRED","Unité d axe sans sémantique déclarée")
        if kind=="unspecified" and axis_column is not None:raise ObservationInputError("AXIS_SEMANTICS_REQUIRED","Déclarer la sémantique de la colonne axe")
        if kind=="time" and axis_column is None:raise ObservationInputError("TIME_AXIS_REQUIRED","Colonne temporelle explicite obligatoire")
        if kind=="external_control" and mode!="axe" and axis_column is None:raise ObservationInputError("CONTROL_AXIS_REQUIRED","Colonne contrôle explicite obligatoire")
        if kind!="time" and (gap_limit is not None or expected_step is not None or clock_provenance is not None or axis_format!="numeric"):
            raise ObservationInputError("TIME_METADATA_WITHOUT_TIME","Métadonnées temporelles sans sémantique temps")
        if kind=="time" and axis_format=="iso8601" and axis_unit!="s":
            raise ObservationInputError("ISO8601_UNIT_SECONDS_REQUIRED","ISO8601 est converti en secondes relatives; --axis-unit s requis")
        if mode in ("axe","nuage") and resolution is not None:raise ObservationInputError("MULTIVARIATE_RESOLUTION_AMBIGUOUS","Une résolution scalaire ne peut qualifier plusieurs flux; préciser le contrat par flux hors analyse")
        if mode=="axe" and (not control or column is not None):raise ObservationInputError("AXIS_SELECTION_INVALID","Mode axe exige --control seul")
        if mode=="nuage" and (control is not None or column is not None):raise ObservationInputError("CLOUD_SELECTION_INVALID","Nuage utilise toutes colonnes, pas --column/--control")
        raw=p.read_bytes();report["raw_file_sha256"]=hashlib.sha256(raw).hexdigest();report["raw_file_bytes"]=len(raw)
        if p.suffix.lower()==".csv":names,rows,trace,hdr=_obs_csv(raw,csv_header)
        else:names,rows,trace,hdr=_obs_non_csv(raw,p.suffix.lower())
        report.update(rows=trace,header=hdr,columns=names,n_nominal=len(rows),format=p.suffix.lower())
        axis_name=control if mode=="axe" else axis_column
        if axis_name is not None and axis_name not in names:raise ObservationInputError("UNKNOWN_AXIS_COLUMN","Colonne axe introuvable",column=axis_name)
        coords=None;origin=None
        if axis_name is not None and kind=="external_control":
            coords=np.asarray([_obs_numeric(r[names.index(axis_name)],t["physical_line"],axis_name) for r,t in zip(rows,trace)],float)
        elif axis_name is not None:
            coords,origin=_obs_axis_coordinates([r[names.index(axis_name)] for r in rows],trace,axis_name,axis_format,relative_numeric=(kind=="time"))
        elif kind=="index":coords=np.arange(len(rows),dtype=float)
        report["axis_contract"]=_obs_axis_contract(coords,kind,("sample_index" if kind=="index" and axis_unit is None else axis_unit),clock_provenance,
            float(axis_tolerance),gap_limit,expected_step,origin,kind=="index" and axis_name is None)
        report["axis_contract"]["source_column"]=axis_name
        if coords is not None:report["axis_contract"]["coordinates"]=[float(v) if np.isfinite(v) else None for v in coords]
        if mode in ("voie1","voie2"):
            avail=[n for n in names if n!=axis_name]
            if column is None:
                if len(avail)!=1:raise ObservationInputError("AMBIGUOUS_SIGNAL_COLUMN","Sélection --column requise si plusieurs flux")
                column=avail[0]
            if column not in avail:raise ObservationInputError("UNKNOWN_OR_AXIS_SIGNAL","Colonne signal inconnue ou égale à axe",column=column)
            labels=[column]
        else:
            labels=list(names)
            if mode=="axe" and len(labels)<2:raise ObservationInputError("NO_TARGET_FLUX","Contrôle plus au moins un flux requis")
        values=[]
        for row,t in zip(rows,trace):
            values.append([_obs_numeric(row[names.index(n)],t["physical_line"],n) for n in labels])
        data=np.asarray(values,dtype=float)
        if mode in ("voie1","voie2"):data=data[:,0]
        report.update(selected_columns=labels,selected_array=_obs_array_digest(data))
        if column_units is not None and (not isinstance(column_units,dict) or any(k not in names or not isinstance(v,str) or not v.strip() for k,v in column_units.items())):
            raise ObservationInputError("INVALID_COLUMN_UNITS","Unités par colonne doivent être chaînes non vides pour colonnes connues")
        units={n:(column_units or {}).get(n) for n in names}
        if axis_name is not None and axis_unit is not None and units.get(axis_name) is not None and axis_unit!=units[axis_name]:
            raise ObservationInputError("AXIS_UNIT_CONFLICT","Unité axe et unité de colonne contradictoires",column=axis_name)
        if axis_name is not None and axis_unit is not None:units[axis_name]=axis_unit
        declared=[units[n] for n in labels if units[n] is not None]
        report["column_units"]={"declared":units,"mixed_declared_units":len(set(declared))>1,"units_complete":all(units[n] is not None for n in labels),"physical_comparability":"NOT_ESTABLISHED"}
        arr=data[:,None] if data.ndim==1 else data
        missing=np.argwhere(~np.isfinite(arr))
        report["nonfinite_cells"]=[{"original_row_index":int(i),"physical_line":trace[int(i)]["physical_line"],"column":labels[int(j)],"kind":"nan" if np.isnan(arr[i,j]) else "inf"} for i,j in missing]
        report["n_finite_rows"]=int(np.isfinite(arr).all(axis=1).sum())
        issues=list(report["axis_contract"]["issues"])
        if mode=="nuage" and report["column_units"]["mixed_declared_units"]:issues.append("MIXED_CLOUD_UNITS_RAW_DISTANCE_NOT_QUALIFIED")
        if missing.size:issues.append("NONFINITE_INPUT_REFUSED_WITHOUT_COMPACTION")
        if data.ndim==1:
            info=prepare_series_with_continuity(data,min_len=20 if mode=="voie1" else 40,resolution=resolution)
            report["preflight"]={k:v for k,v in info.items() if k!="array"}
            if info["status"]!="ok":issues.append(info["status"])
        else:
            report["preflight"]={"n_obs":len(data),"columns":[{"name":n,"resolution_contract":v25_resolution_contract(data[:,j])} for j,n in enumerate(labels)]}
            if mode=="nuage" and len(data)<50:issues.append("insufficient_cloud_data")
            if mode=="axe" and len(data)<20:issues.append("insufficient_axis_data")
            if mode=="axe" and coords is not None and len(coords)>0 and np.ptp(coords)==0:issues.append("constant_control")
        report["issues"]=list(dict.fromkeys(issues))
        report["numeric_ready"]=not report["issues"]
        report["status"]="READY_DESCRIPTIVE" if report["numeric_ready"] else "REFUSED"
        if report["numeric_ready"] and report["axis_contract"]["declared_time_grid_eligible"]:
            report["status"]="READY_DECLARED_REGULAR_TIME"
    except ObservationInputError as exc:
        report["issues"].append(exc.reason)
        report["error"]={"reason":exc.reason,"message":str(exc),"physical_line":exc.line,"column":exc.column}
    except (OSError,ValueError,TypeError,OverflowError) as exc:
        report["issues"].append("INPUT_OR_METADATA_ERROR");report["error"]={"reason":"INPUT_OR_METADATA_ERROR","message":str(exc)}
    return {"values":data,"labels":labels,"report":report}


def observation_support_metadata(x, *, resolution=None, d2_method="A2", battery=None,
                                 preflight_allowed=True, cadence_metadata=None):
    """Research support metadata, no runtime tracing. Counts exact from deterministic
    preprocessing or explicitly labeled candidates. Internal retained counts unknown
    unless exported by a native deterministic helper. Per-field n_eff not inferred."""
    a=np.asarray(x,float)
    if a.ndim!=1:raise ValueError("Support 29 réservé à un flux 1D")
    info=prepare_series_with_continuity(a,20,resolution);n=len(a)
    allowed=bool(preflight_allowed and info["status"]=="ok")
    if allowed:
        batt=estimator_battery(a,d2_method=d2_method,resolution=resolution) if battery is None else battery
        if tuple(batt)!=V25_BATTERY_NAMES:raise ValueError("Registre batterie incohérent")
        z=_zscore(a)
        tau=ami_tau(z)
        def emb(target):
            m,t=_choose_embed_params(z,m_target=target);span=(m-1)*t
            return {"m":m,"tau":t,"vectors":n-span if n>span+2 else 0,"span":span,"count_basis":"deterministic native preprocessing re-evaluated"}
        emb4,emb5,emb6,emb8=(emb(k) for k in (4,5,6,8))
        d2=[{"m":m,"tau":tau,"vectors_before_cap":n-(m-1)*tau if n>(m-1)*tau+2 else 0,
             "cap":400,"theiler":(m-1)*tau,"pairs_positive_after_theiler":None} for m in range(2,11)]
        for q in d2:q["vectors_enter_distance_stage"]=min(q["vectors_before_cap"],400) if q["vectors_before_cap"]>=24 else 0
        spectral=spectral_beta_detail(a)
        ns=min(n,400);r=.2*float(np.std(z[:ns],ddof=0))
        lyv=emb5["vectors"];theiler=max(1,int(round(emb5["tau"]*emb5["m"]*THEILER_FACTOR_DEFAULT)))
        ly_limit=min(lyv-15,350) if lyv>=50 and lyv-15>theiler+10 else 0
        dfa_scales=np.unique(np.geomspace(4,max(8,n//4),12).astype(int)).tolist() if n>=32 else []
        rs_scales=np.unique(np.geomspace(8,max(16,n//2),10).astype(int)).tolist() if n>=40 else []
        mf_scales=np.unique(np.geomspace(8,max(16,n//4),8).astype(int)).tolist() if n>=64 else []
        def segments(scales):return [{"w":w,"full_segments_candidate":n//w,"unused_tail_candidate":n%w} for w in scales]
        details={
          "Higuchi":{"k_max_preprocessing":max(4,min(16,n//8)),"accepted_scales":None},
          "Katz":{"adjacent_segments":n-1},
          "Petrosian":{"nonzero_difference_signs":int(np.count_nonzero(np.diff(a))),"nominal_formula_n":n},
          "Sevcik":{"adjacent_segments":n-1 if np.ptp(a)>1e-12 else 0},
          "BoxCounting":{"candidate_scales":np.unique(np.geomspace(4,max(8,n//4),8).astype(int)).tolist() if np.ptp(a)>1e-12 else [],"occupied_boxes_per_scale":None},
          "DFA_Dim":{"candidate_segments_by_scale":segments(dfa_scales),"retained_scales":None},
          "PermutationEntropy":{"templates":n-2},
          "CorrelationD2":{"dimensions":d2,"finite_size_bound_n_nominal":n,"plateau_support_actual":None},
          "InformationD1":{**emb4,"retained_eps_count":None},
          "TwoNN":{**emb6,"retained_neighbor_ratios":None},
          "VisibilityGraph":{"points_after_deterministic_cap":min(n,220),"positive_degree_count":None},
          "FisherInfo":{"histogram_bins":16},
          "LevinaBickel":{**emb8,"valid_neighbors":None},
          "PCAIntrinsic95":{**emb8,"retained_components":batt["PCAIntrinsic95"]},
          "LocalPCA":{**emb8,"candidate_centers":min(30,emb8["vectors"]) if emb8["vectors"]>=40 else 0,"valid_centers":None},
          "GraphDimension":{**emb6,"vectors_after_cap_if_minimum_met":min(180,emb6["vectors"]) if emb6["vectors"]>=30 else 0,"valid_sources":None},
          "MFA_Dim":{**emb6,"candidate_groups":3 if emb6["vectors"]>=45 else 0,"retained_groups":None},
          "LZ76_Witness":{"binary_chain_length":n},
          "Hurst":{"DFA_candidate_segments":segments(dfa_scales),"actual_DFA_or_RS_fallback":None},
          "HurstRS_Raw":{"candidate_segments_by_scale":segments(rs_scales),"valid_segments":None},
          "SampleEn":{"normalized_full_input_n":n,"prefix_points":ns,"r":r,"templates_m":ns-1 if r>1e-12 and ns>=12 else 0,"templates_m_plus1":ns-2 if r>1e-12 and ns>=12 else 0,"pairs_A":None,"pairs_B":None},
          "MaxLyapunov":{**emb5,"search_candidates":ly_limit,"theiler":theiler,"max_follow_steps":15,"valid_neighbors":None},
        }
        for k in ("SpectralBeta","SpectralR2","SpectralDimension","SpectralDimensionBruteInfo","SpectralRegime"):
            details[k]={"fit_bins":spectral["n_points_fit"],"fit_bin_basis":"native spectral helper explicitly re-evaluated","shared_fit":"spectral"}
        for k in ("MultifractalDeltaAlpha","SingularityFmax"):
            details[k]={"candidate_segments_by_scale":segments(mf_scales),"candidate_q":[-3,-2,-1,1,2,3] if n>=64 else [],"retained_q":None,"shared_fit":"MFDFA"}
    else:
        batt={k:None for k in V25_BATTERY_NAMES};details={}
    fields={}
    for k in V25_BATTERY_NAMES:
        row=_OBS_SUPPORT_REGISTRY[k]
        fields[k]={"value":batt[k],"class":row["class"],"role":row["role"],"status":"NOT_EXECUTED_PREFLIGHT" if not allowed else ("NA_INTERNAL" if batt[k] is None else ("CATEGORICAL" if k=="SpectralRegime" else "AVAILABLE_POINT")),
                   "n_nominal":n,"n_finite":info["n_finite"],"source_contract":row,"known_support":details.get(k),
                   "n_eff_independent":None,"interval_per_field":None}
    return {"schema":"tlog-observation-support-v1","engine_version":VERSION,"input":_obs_array_digest(a),
            "n_nominal":n,"preflight":{k:v for k,v in info.items() if k!="array"},"execution_allowed":allowed,
            "fields":fields,"input_level_ess_diagnostic":effective_sample_size(a) if allowed else None,
            "ess_scope":"input autocorrelation diagnostic only, never per-field ESS or replacement of theoretical n",
            "support_scope":"known deterministic preprocessing and native spectral fit; data-dependent counts not exported remain null; no dynamic tracing",
            "cadence_metadata_not_used_by_estimators":cadence_metadata}
# === END TLOG 02A QUALIFICATION_OBSERVATION_SUPPORT ===

# === BEGIN TLOG 03 REGISTRE_ESTIMATEURS ===
# Champs historiques du noyau V2.5. Le registre n'est pas une déclaration
# que tous les champs sont des estimateurs dimensionnels indépendants.
def higuchi_fd(x: np.ndarray, k_max: Optional[int] = None) -> Optional[float]:
    """Dimension fractale de Higuchi (HFD), plage typique [1, 2]."""
    z = _zscore(x)
    n = len(z)
    if n < 20:
        return None
    km = k_max if k_max is not None else max(4, min(16, n // 8))
    lk = []
    ks = []
    for k in range(1, km + 1):
        lm = []
        for m in range(k):
            idx = np.arange(m, n, k)
            if len(idx) < 2:
                continue
            diff = np.abs(np.diff(z[idx]))
            norm = (n - 1.0) / ((len(idx) - 1.0) * k * k)
            lm.append(float(np.sum(diff) * norm))
        if lm:
            val = float(np.mean(lm))
            if val > 0 and math.isfinite(val):
                lk.append(math.log(val))
                ks.append(math.log(1.0 / k))
    if len(ks) < 3:
        return None
    return _finite(np.polyfit(ks, lk, 1)[0])


def katz_fd(x: np.ndarray) -> Optional[float]:
    """Dimension fractale de Katz CORRIGÉE planaire (dt=1, amplitude standardisée, v1)."""
    n = len(x)
    if n < 10:
        return None
    z = _zscore(x)
    dy = np.diff(z)
    L = float(np.sum(np.sqrt(1.0 + dy * dy)))
    if L <= 0:
        return None
    dx = np.arange(n, dtype=float)
    d = float(np.max(np.sqrt(dx * dx + (z - z[0]) ** 2)))
    if d <= 0:
        return None
    a = L / (n - 1.0)
    if a <= 0:
        return None
    denom = math.log10(d / a)
    if abs(denom) <= 1e-12:
        return None
    return _finite(math.log10(L / a) / denom)


def petrosian_fd(x: np.ndarray) -> Optional[float]:
    """Dimension fractale de Petrosian (changements de signe de la dérivée)."""
    n = len(x)
    if n < 10:
        return None
    dy = np.diff(x)
    signs = np.sign(dy)
    signs = signs[signs != 0]
    if len(signs) < 2:
        return 1.0
    n_delta = int(np.sum(signs[1:] != signs[:-1]))
    denom = math.log10(n) + math.log10(n / (n + 0.4 * n_delta))
    if abs(denom) <= 1e-12:
        return None
    return _finite(math.log10(n) / denom)


def sevcik_fd(x: np.ndarray) -> Optional[float]:
    """Dimension fractale de Sevcik (approximation Hausdorff pour courbes)."""
    n = len(x)
    if n < 10:
        return None
    rng = float(np.max(x) - np.min(x))
    if rng <= 1e-12:
        return 1.0
    yn = (x - float(np.min(x))) / rng
    dx = 1.0 / (n - 1.0)
    L = float(np.sum(np.sqrt(dx * dx + np.diff(yn) ** 2)))
    if L <= 0:
        return None
    return _finite(1.0 + math.log(L) / math.log(2.0 * (n - 1.0)))


def box_counting_fd(x: np.ndarray, n_scales: int = 8) -> Optional[float]:
    """Dimension de Minkowski (box-counting) sur la courbe normalisée [0, 1]^2."""
    n = len(x)
    if n < 20:
        return None
    rng = float(np.max(x) - np.min(x))
    if rng <= 1e-12:
        return 1.0
    yn = (x - float(np.min(x))) / rng
    tn = np.linspace(0.0, 1.0, n)
    scales = np.unique(np.geomspace(4, max(8, n // 4), n_scales).astype(int))
    lns, lnc = [], []
    for s in scales:
        ix = np.clip((tn * s).astype(int), 0, s - 1)
        iy = np.clip((yn * s).astype(int), 0, s - 1)
        cnt = len(set(zip(ix.tolist(), iy.tolist())))
        if cnt > 0:
            lns.append(math.log(s))
            lnc.append(math.log(cnt))
    if len(lns) < 3:
        return None
    return _finite(np.polyfit(lns, lnc, 1)[0])


def dfa_alpha(x: np.ndarray, min_win: int = 4, max_win: Optional[int] = None) -> Optional[float]:
    """Exposant DFA d'ordre 1 sur la série intégrée et centrée."""
    n = len(x)
    if n < 32:
        return None
    mw = max_win if max_win is not None else max(min_win + 4, n // 4)
    if mw <= min_win:
        return None
    y = np.cumsum(x - float(np.mean(x)))
    wins = np.unique(np.geomspace(min_win, mw, 12).astype(int))
    wins = wins[wins >= 4]
    if len(wins) < 3:
        return None
    lw, lf = [], []
    for w in wins:
        n_seg = n // w
        if n_seg < 2:
            continue
        t = np.arange(w, dtype=float)
        t_c = t - t.mean()
        denom = float(np.sum(t_c * t_c))
        seg_vars = []
        for s in range(n_seg):
            seg = y[s * w : (s + 1) * w]
            seg_c = seg - seg.mean()
            slope = float(np.sum(t_c * seg_c)) / denom
            resid = seg_c - slope * t_c
            seg_vars.append(float(np.mean(resid * resid)))
        f = math.sqrt(float(np.mean(seg_vars)))
        if f > 0 and math.isfinite(f):
            lw.append(math.log(w))
            lf.append(math.log(f))
    if len(lw) < 3:
        return None
    return _finite(np.polyfit(lw, lf, 1)[0])


def dfa_dimension(x: np.ndarray) -> Optional[float]:
    """Dimension DFA CORRIGÉE fGn/fBm (v1) :
    - alpha <= 1 (bruit fractionnaire fGn) -> H = alpha, d = 2 - H
    - alpha > 1  (mouvement brownien fractionnaire fBm) -> H = alpha - 1, d = 2 - H = 3 - alpha
    """
    a = dfa_alpha(x)
    if a is None:
        return None
    h = a if a <= 1.0 else (a - 1.0)
    h = max(0.01, min(0.99, h))
    return _finite(2.0 - h)


def permutation_entropy(x: np.ndarray, order: int = 3, delay: int = 1) -> Optional[float]:
    """Entropie permutée normalisée dans [0, 1] (témoin séquentiel)."""
    n = len(x)
    if n < order * delay + 5:
        return None
    m = order
    idx = np.arange(n - (m - 1) * delay)[:, None] + np.arange(m)[None, :] * delay
    perms = np.argsort(x[idx], axis=1)
    weights = np.array([m**i for i in range(m)], dtype=np.int64)
    codes = perms @ weights
    _, counts = np.unique(codes, return_counts=True)
    p = counts / counts.sum()
    pe = -float(np.sum(p * np.log(p)))
    pe_norm = pe / math.log(math.factorial(m))
    return _finite(np.clip(pe_norm, 0.0, 1.0))


def _d2_distances(
    mat: np.ndarray, starts: np.ndarray, theiler: int, cap: int = 600
) -> Tuple[Optional[np.ndarray], int]:
    n = len(mat)
    if n > cap:
        idx = np.linspace(0, n - 1, cap).astype(int)
        mat = mat[idx]
        starts = starts[idx]
    if len(mat) < 24:
        return None, 0
    d_all = pdist(mat, metric="euclidean")
    # Masque d'exclusion de Theiler sur les indices de départ
    s_i, s_j = np.triu_indices(len(starts), k=1)
    mask = np.abs(starts[s_j] - starts[s_i]) > int(theiler)
    d = d_all[mask]
    d = d[d > 1e-12]
    if d.size < 200:
        return None, int(d.size)
    return d, int(d.size)


def _stable_window_median(loc: np.ndarray, tol: float = 0.15, min_len: int = 4) -> Optional[float]:
    best: Optional[Tuple[int, int]] = None
    L = len(loc)
    for a in range(L):
        for b in range(a + min_len, L + 1):
            w = loc[a:b]
            if np.all(w > 0.2) and (float(np.max(w)) - float(np.min(w))) <= tol:
                if best is None or (b - a) > (best[1] - best[0]):
                    best = (a, b)
    if best is None:
        return None
    return float(np.median(loc[best[0] : best[1]]))


def _d2_slope_A2(
    mat: np.ndarray, starts: np.ndarray, theiler: int, cap: int = 600
) -> Tuple[Optional[float], int]:
    """Pente Grassberger-Procaccia variante A2 (réparation clause b sinus de V1.4.1).

    Grille fine de 120 rayons (quantiles [0.0005, 0.30]), pentes locales par
    régression sur largeur log fixe 0.40, plus longue fenêtre stable, AUCUN repli.
    """
    d, npairs = _d2_distances(mat, starts, theiler, cap=cap)
    if d is None:
        return None, npairs
    r_lo, r_hi = np.quantile(d, [0.0005, 0.30])
    if not (r_hi > r_lo > 0):
        return None, npairs
    radii = np.exp(np.linspace(math.log(r_lo), math.log(r_hi), 120))
    cnt, _ = np.histogram(d, bins=np.concatenate(([0.0], radii)))
    C = np.cumsum(cnt) / d.size
    ok = (C > 0) & (C < 1)
    radii, C = radii[ok], C[ok]
    if len(radii) < 15:
        return None, npairs
    lr, lc = np.log(radii), np.log(C)
    width = 0.40
    # Calcul vectorisé des fenêtres locales de largeur log 0.40
    left = np.searchsorted(lr, lr - width * 0.5, side="left")
    right = np.searchsorted(lr, lr + width * 0.5, side="right")
    loc: List[float] = []
    for i in range(len(lr)):
        a, b = int(left[i]), int(right[i])
        if b - a >= 5:
            loc.append(float(np.polyfit(lr[a:b], lc[a:b], 1)[0]))
    if len(loc) < 4:
        return None, npairs
    return _stable_window_median(np.asarray(loc)), npairs


def _d2_slope_regD(
    mat: np.ndarray, starts: np.ndarray, theiler: int, cap: int = 600
) -> Tuple[Optional[float], int]:
    """Témoin D (V1.4.1) : OLS de ln C(r) sur ln r pour C in [0.02, 0.25]."""
    d, npairs = _d2_distances(mat, starts, theiler, cap=cap)
    if d is None:
        return None, npairs
    r_lo, r_hi = np.quantile(d, [0.0005, 0.50])
    if not (r_hi > r_lo > 0):
        return None, npairs
    radii = np.exp(np.linspace(math.log(r_lo), math.log(r_hi), 100))
    cnt, _ = np.histogram(d, bins=np.concatenate(([0.0], radii)))
    C = np.cumsum(cnt) / d.size
    sel = (C >= 0.02) & (C <= 0.25)
    if int(sel.sum()) < 8:
        return None, npairs
    return float(np.polyfit(np.log(radii[sel]), np.log(C[sel]), 1)[0]), npairs


def d2_curve(
    x: np.ndarray,
    tau: Optional[int] = None,
    boundaries: Optional[Sequence[int]] = None,
    cap: int = 600,
    method: str = "A2",
    m_max: int = 14,
) -> Tuple[Dict[int, Optional[float]], int]:
    """Courbe D2(m), m = 2..m_max. method='A2' (défaut V2.0.0) ou 'D' (témoin)."""
    if method not in ("A2", "D"):
        raise ValueError(f"Méthode D2 inconnue : {method!r}")
    slope_fn = _d2_slope_A2 if method == "A2" else _d2_slope_regD
    z = _zscore(x)
    tau_base = ami_tau(z) if tau is None else max(1, int(tau))
    curve: Dict[int, Optional[float]] = {}
    for m in range(2, m_max + 1):
        mat, starts = takens_embedding(z, m, tau_base, boundaries=boundaries)
        if len(mat) < 24:
            curve[m] = None
            continue
        slope, _ = slope_fn(mat, starts, theiler=(m - 1) * tau_base, cap=cap)
        curve[m] = _finite(slope)
    return curve, tau_base


def find_plateau(
    curve: Dict[int, Optional[float]],
    tol: float = 0.25,
    min_len: int = 3,
    n_obs: Optional[int] = None,
) -> Tuple[Optional[Tuple[int, float]], List[Dict[str, Any]]]:
    """Détecte le plus long plateau stable (variation <= tol, longueur >= min_len).

    V2.4.0 : lorsque `n_obs` est fourni, applique la borne de fiabilité finie
    d'Eckmann-Ruelle (`d_max = 2 * log10(n_obs)`) et rejette les faux plateaux
    de saturation en haut de courbe (m0 >= 8 et d >= 0.78 * m0).
    """
    d_er_max = (2.0 * math.log10(float(n_obs))) if (n_obs is not None and n_obs >= 20) else None
    ms = sorted(k for k, v in curve.items() if v is not None and math.isfinite(v))
    wins: List[Dict[str, Any]] = []
    best: Optional[Tuple[int, int, float]] = None
    for i in range(len(ms)):
        for j in range(i + min_len, len(ms) + 1):
            sub_m = ms[i:j]
            if sub_m[-1] - sub_m[0] != len(sub_m) - 1:
                break
            vals = [float(curve[m]) for m in sub_m]  # type: ignore[arg-type]
            span = max(vals) - min(vals)
            if span <= tol:
                med = float(np.median(vals))
                if d_er_max is not None and med > d_er_max:
                    continue
                if sub_m[0] >= 8 and med >= 0.78 * sub_m[0]:
                    continue
                wins.append({"m0": sub_m[0], "m1": sub_m[-1], "len": len(sub_m), "d": med, "span": span})
                if best is None or len(sub_m) > best[1] or (len(sub_m) == best[1] and span < best[2]):
                    best = (sub_m[0], len(sub_m), span)
    if best is None:
        return None, wins
    m0 = best[0]
    match = [w for w in wins if w["m0"] == m0 and w["len"] == best[1]][0]
    return (int(m0), float(match["d"])), wins


def correlation_d2(x: np.ndarray, method: str = "A2") -> Optional[float]:
    """Dimension de corrélation scalaire (plateau A2 ou repli None sans invention)."""
    curve, _ = d2_curve(x, cap=400, method=method, m_max=10)
    win, _ = find_plateau(curve, n_obs=len(x))
    return _finite(win[1]) if win is not None else None


def information_d1(x: np.ndarray) -> Optional[float]:
    """Dimension d'information D1 via entropie de Shannon multi-échelles."""
    z = _zscore(x)
    m, tau = _choose_embed_params(z, m_target=4)
    mat, _ = takens_embedding(z, m, tau)
    if len(mat) < 30:
        return None
    eps_list = np.geomspace(0.15, 1.5, 8)
    le, lh = [], []
    for eps in eps_list:
        q = np.floor(mat / eps).astype(np.int64)
        _, counts = np.unique(q, axis=0, return_counts=True)
        p = counts / counts.sum()
        h = -float(np.sum(p * np.log(p)))
        if h > 0 and math.isfinite(h):
            le.append(math.log(eps))
            lh.append(h)
    if len(le) < 3:
        return None
    return _finite(-np.polyfit(le, lh, 1)[0])


def visibility_graph_dimension(x: np.ndarray, max_points: int = 220) -> Optional[float]:
    """Dimension estimée à partir de la queue des degrés du graphe de visibilité naturel."""
    n = len(x)
    if n < 20:
        return None
    if n > max_points:
        idx = np.linspace(0, n - 1, max_points).astype(int)
        y = x[idx]
    else:
        y = x
    m = len(y)
    deg = np.zeros(m, dtype=int)
    for i in range(m - 1):
        max_slope = -math.inf
        for j in range(i + 1, m):
            slope = (y[j] - y[i]) / (j - i)
            if slope > max_slope:
                deg[i] += 1
                deg[j] += 1
                max_slope = slope
    pos = deg[deg > 0]
    if len(pos) < 10:
        return None
    vals, cnts = np.unique(pos, return_counts=True)
    if len(vals) < 3:
        return None
    # Pente log-log de la survie CCDF P(K >= k)
    ccdf = np.cumsum(cnts[::-1])[::-1] / cnts.sum()
    ok = ccdf > 0
    if int(ok.sum()) < 3:
        return None
    gamma = -float(np.polyfit(np.log(vals[ok]), np.log(ccdf[ok]), 1)[0])
    return _finite(max(0.5, min(10.0, gamma)))


def two_nn_points(P: np.ndarray, trim: float = 0.10) -> Optional[float]:
    """Estimateur TwoNN CORRIGÉ NON BIAISÉ (Facco et al. 2017 + correction v1).

    Utilise le dénominateur `N_orig + 1` (et non `N_trim + 1`) après troncature
    des 10 % plus grands ratios mu = r2 / r1 pour éviter le biais positif.
    """
    P = np.asarray(P, dtype=float)
    if P.ndim != 2 or len(P) < 20:
        return None
    # Déduplication légère contre r1 == 0
    tree = cKDTree(P)
    dists, _ = tree.query(P, k=3)
    r1, r2 = dists[:, 1], dists[:, 2]
    ok = (r1 > 1e-12) & (r2 > r1)
    if int(ok.sum()) < 15:
        return None
    mu = np.sort(r2[ok] / r1[ok])
    n_orig = len(mu)
    n_keep = max(10, int(round((1.0 - trim) * n_orig)))
    mu_t = mu[:n_keep]
    # Correction v1 : dénominateur n_orig + 1
    F = np.arange(1, n_keep + 1, dtype=float) / float(n_orig + 1)
    x_reg = np.log(mu_t)
    y_reg = -np.log(1.0 - F)
    denom = float(np.sum(x_reg * x_reg))
    if denom <= 1e-12:
        return None
    d = float(np.sum(x_reg * y_reg)) / denom
    return _finite(d) if d > 0 else None


def two_nn_series(x: np.ndarray) -> Optional[float]:
    z = _zscore(x)
    m, tau = _choose_embed_params(z, m_target=6)
    mat, _ = takens_embedding(z, m, tau)
    return two_nn_points(mat)


def fisher_information_metric(x: np.ndarray, bins: int = 16) -> Optional[float]:
    """Information de Fisher discrète sur la densité empirique (sensibilité transitions)."""
    z = _zscore(x)
    if len(z) < 20:
        return None
    hist, _ = np.histogram(z, bins=bins, density=True)
    p = hist / (hist.sum() if hist.sum() > 0 else 1.0)
    sp = np.sqrt(p)
    fim = 4.0 * float(np.sum(np.diff(sp) ** 2))
    return _finite(fim)


def levina_bickel_cloud(P: np.ndarray, k: int = 10) -> Optional[float]:
    """Estimateur MLE de Levina-Bickel (nuage de points)."""
    P = np.asarray(P, dtype=float)
    n = len(P)
    if P.ndim != 2 or n < max(20, k + 3):
        return None
    kk = min(k, n - 2)
    tree = cKDTree(P)
    dists, _ = tree.query(P, k=kk + 1)
    r = dists[:, 1:]
    rk = r[:, -1:]
    ok = (r[:, 0] > 1e-12) & (rk[:, 0] > 1e-12)
    if int(ok.sum()) < 10:
        return None
    r_ok = r[ok, :-1]
    rk_ok = rk[ok]
    logs = np.log(np.clip(rk_ok / np.maximum(r_ok, 1e-12), 1.0 + 1e-12, None))
    inv_d = np.mean(logs, axis=1)
    pos = inv_d > 1e-12
    if int(pos.sum()) < 5:
        return None
    return _finite(float(np.median(1.0 / inv_d[pos])))


def levina_bickel_series(x: np.ndarray, k: int = 10) -> Optional[float]:
    z = _zscore(x)
    m, tau = _choose_embed_params(z, m_target=8)
    mat, _ = takens_embedding(z, m, tau)
    return levina_bickel_cloud(mat, k=k)


def pca_intrinsic_95(P_or_x: np.ndarray, variance_threshold: float = 0.95) -> Optional[float]:
    """Nombre de composantes PCA expliquant 95 % de la variance."""
    arr = np.asarray(P_or_x, dtype=float)
    if arr.ndim == 1:
        z = _zscore(arr)
        m, tau = _choose_embed_params(z, m_target=8)
        mat, _ = takens_embedding(z, m, tau)
    else:
        mat = arr
    if mat.ndim != 2 or len(mat) < 10 or mat.shape[1] < 2:
        return None
    mc = mat - np.mean(mat, axis=0, keepdims=True)
    _, s, _ = np.linalg.svd(mc, full_matrices=False)
    ev = s * s
    tot = float(ev.sum())
    if tot <= 1e-12:
        return None
    cum = np.cumsum(ev) / tot
    return float(int(np.searchsorted(cum, variance_threshold) + 1))


def local_pca_dimension(x: np.ndarray, k: int = 24, n_centers: int = 30) -> Optional[float]:
    """Dimension locale PCA médiane sur des voisinages de l'espace des phases."""
    z = _zscore(x)
    m, tau = _choose_embed_params(z, m_target=8)
    mat, _ = takens_embedding(z, m, tau)
    n = len(mat)
    if n < max(40, k + 2):
        return None
    kk = min(k, n - 1)
    tree = cKDTree(mat)
    centers = np.linspace(0, n - 1, min(n_centers, n)).astype(int)
    dims = []
    for c in centers:
        _, idx = tree.query(mat[c], k=kk)
        loc = mat[idx]
        loc = loc - loc.mean(axis=0, keepdims=True)
        _, s, _ = np.linalg.svd(loc, full_matrices=False)
        ev = s * s
        tot = float(ev.sum())
        if tot > 1e-12:
            dims.append(int(np.searchsorted(np.cumsum(ev) / tot, 0.95) + 1))
    return _finite(np.median(dims)) if dims else None


def graph_cluster_dimension(x: np.ndarray, max_points: int = 180) -> Optional[float]:
    """Dimension de graphe par croissance de voisinage topologique (cluster-growing)."""
    z = _zscore(x)
    m, tau = _choose_embed_params(z, m_target=6)
    mat, _ = takens_embedding(z, m, tau)
    if len(mat) < 30:
        return None
    if len(mat) > max_points:
        mat = mat[np.linspace(0, len(mat) - 1, max_points).astype(int)]
    tree = cKDTree(mat)
    dists, _ = tree.query(mat, k=min(8, len(mat) - 1))
    r_ref = float(np.median(dists[:, 1:]) * 1.6)
    if r_ref <= 1e-12:
        return None
    # BFS sur le graphe géométrique à rayon r_ref depuis quelques sources
    from collections import deque

    adj = [tree.query_ball_point(mat[i], r_ref) for i in range(len(mat))]
    sources = np.linspace(0, len(mat) - 1, min(10, len(mat))).astype(int)
    slopes = []
    for s in sources:
        dist = {int(s): 0}
        q = deque([int(s)])
        while q:
            u = q.popleft()
            if dist[u] >= 6:
                continue
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
        shells = [sum(1 for d in dist.values() if d <= h) for h in range(1, 6)]
        hs = [h for h, c in zip(range(1, 6), shells) if c > 1]
        cs = [c for c in shells if c > 1]
        if len(hs) >= 3:
            slopes.append(float(np.polyfit(np.log(hs), np.log(cs), 1)[0]))
    return _finite(np.median(slopes)) if slopes else None


def mfa_dimension(x: np.ndarray, n_clusters: int = 3) -> Optional[float]:
    """Dimension par mixture de sous-espaces locaux (MFA simplifié par k-means 1D/phase)."""
    z = _zscore(x)
    m, tau = _choose_embed_params(z, m_target=6)
    mat, _ = takens_embedding(z, m, tau)
    n = len(mat)
    if n < 45:
        return None
    # Partition déterministe par quantiles de la première composante principale
    mc = mat - mat.mean(axis=0, keepdims=True)
    _, _, vt = np.linalg.svd(mc, full_matrices=False)
    proj = mc @ vt[0]
    qs = np.quantile(proj, np.linspace(0.0, 1.0, n_clusters + 1))
    dims = []
    for i in range(n_clusters):
        if i < n_clusters - 1:
            sel = (proj >= qs[i]) & (proj < qs[i + 1])
        else:
            sel = (proj >= qs[i]) & (proj <= qs[i + 1])
        sub = mc[sel]
        if len(sub) < 10:
            continue
        sub = sub - sub.mean(axis=0, keepdims=True)
        _, s, _ = np.linalg.svd(sub, full_matrices=False)
        ev = s * s
        tot = float(ev.sum())
        if tot > 1e-12:
            dims.append(float(np.searchsorted(np.cumsum(ev) / tot, 0.95) + 1))
    return _finite(np.median(dims)) if dims else None


def lz76_complexity(x: np.ndarray) -> Optional[float]:
    """Complexité Lempel-Ziv 76 normalisée (témoin algorithmique NON dimensionnel)."""
    if len(x) < 16:
        return None
    med = float(np.median(x))
    s = "".join("1" if v >= med else "0" for v in x)
    n = len(s)
    i, k, l = 0, 1, 1
    c = 1
    k_max = 1
    while True:
        if s[i + k - 1] == s[l + k - 1]:
            k += 1
            if l + k > n:
                c += 1
                break
        else:
            if k > k_max:
                k_max = k
            i += 1
            if i == l:
                c += 1
                l += k_max
                if l + 1 > n:
                    break
                i = 0
                k = 1
                k_max = 1
            else:
                k = 1
    norm = c * math.log2(n) / n
    return _finite(norm)


def spectral_beta_detail(x: np.ndarray, r2_min: float = 0.50) -> Dict[str, Any]:
    """Analyse spectrale enrichie V2.1.0 : pente beta, R² log-log, diagnostic de régime.

    Préserve explicitement la valeur brute `(5 - beta)/2` comme information
    diagnostique non physique (`spectral_dimension_brute_info`), mais ne renseigne
    `spectral_dimension_physique` que lorsque le modèle fBm/power-law est valide
    (1.0 <= beta <= 3.0 et R² >= r2_min).
    """
    n = len(x)
    if n < 32:
        return {
            "beta": None,
            "r2_loglog": None,
            "powerlaw_applicable": False,
            "regime_spectral": "non_estimable",
            "spectral_dimension_physique": None,
            "spectral_dimension_brute_info": None,
            "n_points_fit": 0,
        }
    z = _zscore(x)
    freqs, psd = sp_signal.periodogram(z, detrend="linear", window="hann")
    f_lo = freqs[1] if len(freqs) > 1 else 0.0
    f_hi = 0.45 * float(np.max(freqs))
    mask = (freqs >= max(f_lo, 1e-12)) & (freqs <= f_hi) & (psd > 1e-15)
    if int(mask.sum()) < 8:
        return {
            "beta": None,
            "r2_loglog": None,
            "powerlaw_applicable": False,
            "regime_spectral": "non_estimable",
            "spectral_dimension_physique": None,
            "spectral_dimension_brute_info": None,
            "n_points_fit": int(mask.sum()),
        }
    lf = np.log10(freqs[mask])
    lp = np.log10(psd[mask])
    # Fit global d'abord ; si dynamique spectrale très raide (> 1e5), restreindre à la bande active
    # au-dessus du plancher de bruit haute fréquence (médiane du dernier quintile).
    n_q = max(4, len(lp) // 5)
    noise_floor = float(np.median(lp[-n_q:]))
    active = lp >= (noise_floor + 0.5)
    if float(np.max(lp) - noise_floor) > 5.0 and int(active.sum()) >= 8:
        lf_fit, lp_fit = lf[active], lp[active]
    else:
        lf_fit, lp_fit = lf, lp

    slope, intercept = np.polyfit(lf_fit, lp_fit, 1)
    pred = slope * lf_fit + intercept
    ss_res = float(np.sum((lp_fit - pred) ** 2))
    ss_tot = float(np.sum((lp_fit - float(np.mean(lp_fit))) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 1e-12 else 0.0
    beta = _finite(-slope)
    raw_ds = _finite((5.0 - beta) / 2.0) if beta is not None else None

    if beta is None:
        regime = "non_estimable"
        applicable = False
    elif abs(beta) <= 0.35 and r2 < 0.25:
        regime = "bruit_plat"
        applicable = False
    elif beta > 3.0:
        regime = "lisse_exponentiel_ou_periodique"
        applicable = False
    elif beta < 1.0:
        regime = "stationnaire_ou_bruit_colore_faible"
        applicable = False
    elif r2 < r2_min:
        regime = "non_powerlaw_r2_faible"
        applicable = False
    else:
        regime = "powerlaw_fbm"
        applicable = True

    ds_phys = raw_ds if applicable else None
    return {
        "beta": beta,
        "r2_loglog": _finite(r2),
        "powerlaw_applicable": bool(applicable),
        "regime_spectral": regime,
        "spectral_dimension_physique": ds_phys,
        "spectral_dimension_brute_info": raw_ds,
        "n_points_fit": int(len(lf_fit)),
    }


def spectral_beta(x: np.ndarray) -> Optional[float]:
    """Pente spectrale beta telle que P(f) ~ f^(-beta)."""
    return spectral_beta_detail(x)["beta"]


def hurst_rs_raw(x: np.ndarray) -> Optional[float]:
    """Exposant de Hurst par analyse R/S classique (témoin ; biaisé haut sur fBm intégré)."""
    n = len(x)
    if n < 40:
        return None
    wins = np.unique(np.geomspace(8, max(16, n // 2), 10).astype(int))
    lw, lrs = [], []
    for w in wins:
        n_seg = n // w
        if n_seg < 2:
            continue
        vals = []
        for s in range(n_seg):
            seg = x[s * w : (s + 1) * w]
            sd = float(np.std(seg, ddof=0))
            if sd <= 1e-12:
                continue
            y = np.cumsum(seg - float(np.mean(seg)))
            r = float(np.max(y) - np.min(y))
            vals.append(r / sd)
        if vals:
            m = float(np.mean(vals))
            if m > 0 and math.isfinite(m):
                lw.append(math.log(w))
                lrs.append(math.log(m))
    if len(lw) < 3:
        return None
    return _finite(np.polyfit(lw, lrs, 1)[0])


def hurst_exponent(x: np.ndarray) -> Optional[float]:
    """Exposant de Hurst corrigé V2.1.0 via DFA-1 (sans le biais R/S sur fBm intégré).

    - alpha <= 1 (bruit fractionnaire fGn) -> H = alpha
    - alpha > 1  (mouvement brownien fBm)  -> H = alpha - 1
    """
    a = dfa_alpha(x)
    if a is None:
        return hurst_rs_raw(x)
    h = a if a <= 1.0 else (a - 1.0)
    return _finite(max(0.01, min(0.99, h)))


def sample_entropy(x: np.ndarray, m: int = 2, r_factor: float = 0.2, max_len: int = 400) -> Optional[float]:
    """Entropie d'échantillon (SampleEn) vectorisée et déterministe."""
    z = _zscore(x)
    if len(z) > max_len:
        z = z[:max_len]
    n = len(z)
    if n < m + 10:
        return None
    r = r_factor * float(np.std(z, ddof=0))
    if r <= 1e-12:
        return 0.0

    def _count(dim: int) -> int:
        emb = np.column_stack([z[i : n - dim + i + 1] for i in range(dim)])
        # Distance Chebyshev via cKDTree
        tree = cKDTree(emb)
        pairs = tree.query_pairs(r, p=np.inf)
        return len(pairs)

    B = _count(m)
    A = _count(m + 1)
    if B == 0 or A == 0:
        return None
    return _finite(-math.log(A / B))


def max_lyapunov(x: np.ndarray, max_step: int = 15) -> Optional[float]:
    """Exposant maximal de Lyapunov (Rosenstein contigu corrigé v1)."""
    z = _zscore(x)
    m, tau = _choose_embed_params(z, m_target=5)
    mat, starts = takens_embedding(z, m, tau)
    n = len(mat)
    if n < 50:
        return None
    theiler = max(1, int(round(tau * m * THEILER_FACTOR_DEFAULT)))
    if n - max_step <= theiler + 10:
        return None
    # Limiter pour garder un temps rapide et stable
    limit = min(n - max_step, 350)
    sub = mat[:limit]
    tree = cKDTree(sub)
    nn_idx = np.full(limit, -1, dtype=int)
    k_q = min(limit, max(20, 2 * theiler + 5))
    _, idxs = tree.query(sub, k=k_q)
    for i in range(limit):
        for j in idxs[i]:
            if abs(int(starts[j]) - int(starts[i])) > theiler:
                nn_idx[i] = int(j)
                break
    valid = np.flatnonzero(nn_idx >= 0)
    if len(valid) < 15:
        return None
    divs = []
    steps = []
    for k in range(1, max_step + 1):
        d = np.linalg.norm(mat[valid + k] - mat[nn_idx[valid] + k], axis=1)
        pos = d[d > 1e-12]
        if len(pos) >= 10:
            divs.append(float(np.mean(np.log(pos))))
            steps.append(float(k))
    if len(steps) < 4:
        return None
    return _finite(np.polyfit(steps, divs, 1)[0])


def multifractal_spectrum(x: np.ndarray) -> Tuple[Optional[float], Optional[float]]:
    """Largeur multifractale Delta_alpha et f_max via MFDFA simplifié."""
    n = len(x)
    if n < 64:
        return None, None
    y = np.cumsum(x - float(np.mean(x)))
    qs = np.array([-3.0, -2.0, -1.0, 1.0, 2.0, 3.0])
    wins = np.unique(np.geomspace(8, max(16, n // 4), 8).astype(int))
    wins = wins[wins >= 6]
    if len(wins) < 3:
        return None, None
    hq = []
    q_ok = []
    for q in qs:
        lw, lf = [], []
        for w in wins:
            ns = n // w
            if ns < 2:
                continue
            t = np.arange(w, dtype=float)
            tc = t - t.mean()
            denom = float(np.sum(tc * tc))
            vars_s = []
            for s in range(ns):
                seg = y[s * w : (s + 1) * w]
                sc = seg - seg.mean()
                sl = float(np.sum(tc * sc)) / denom
                resid = sc - sl * tc
                v = float(np.mean(resid * resid))
                if v > 1e-12:
                    vars_s.append(v)
            if len(vars_s) < 2:
                continue
            va = np.asarray(vars_s)
            fq = float(np.mean(va ** (q / 2.0)) ** (1.0 / q))
            if fq > 0 and math.isfinite(fq):
                lw.append(math.log(w))
                lf.append(math.log(fq))
        if len(lw) >= 3:
            hq.append(float(np.polyfit(lw, lf, 1)[0]))
            q_ok.append(float(q))
    if len(hq) < 4:
        return None, None
    qa = np.asarray(q_ok)
    ha = np.asarray(hq)
    tau_q = qa * ha - 1.0
    alpha = np.gradient(tau_q, qa)
    f_alpha = qa * alpha - tau_q
    delta_alpha = float(np.max(alpha) - np.min(alpha))
    f_max = float(np.max(f_alpha))
    return _finite(max(0.0, delta_alpha)), _finite(f_max)


# REGISTRE GÉNÉRÉ PAR build_v253.py : source unique des noms = dictionnaire
# de retour de _v25_legacy_battery, réparti selon ses quatre commentaires de classe.
# Toute évolution de clé, ordre ou classe exige une régénération et un audit.
# Il s'agit de champs de batterie historiques, pas de 29 dimensions physiques.
# SpectralRegime est catégoriel; LZ76_Witness est un témoin non dimensionnel.
V25_BATTERY_CLASSES = {
    'C1': ('Higuchi', 'Katz', 'Petrosian', 'Sevcik', 'BoxCounting', 'DFA_Dim', 'PermutationEntropy'),
    'C2': ('CorrelationD2', 'InformationD1', 'TwoNN', 'VisibilityGraph', 'FisherInfo'),
    'C3': ('LevinaBickel', 'PCAIntrinsic95', 'LocalPCA', 'GraphDimension', 'MFA_Dim', 'LZ76_Witness'),
    'C4': ('SpectralBeta', 'SpectralR2', 'SpectralDimension', 'SpectralDimensionBruteInfo', 'SpectralRegime', 'Hurst', 'HurstRS_Raw', 'SampleEn', 'MaxLyapunov', 'MultifractalDeltaAlpha', 'SingularityFmax'),
}
V25_BATTERY_NAMES = tuple(name for fields in V25_BATTERY_CLASSES.values() for name in fields)


def _v25_legacy_battery(x: np.ndarray, d2_method: str = "A2") -> Dict[str, Optional[float]]:
    """Batterie complète d'estimateurs alignés sur les 4 classes de TLog.txt."""
    def _safe(fn: Callable[[], Optional[float]]) -> Optional[float]:
        try:
            return _finite(fn())
        except Exception:
            return None

    sp_det = spectral_beta_detail(x)
    da, fmax = multifractal_spectrum(x)
    return {
        # Classe 1 — Saturation
        "Higuchi": _safe(lambda: higuchi_fd(x)),
        "Katz": _safe(lambda: katz_fd(x)),
        "Petrosian": _safe(lambda: petrosian_fd(x)),
        "Sevcik": _safe(lambda: sevcik_fd(x)),
        "BoxCounting": _safe(lambda: box_counting_fd(x)),
        "DFA_Dim": _safe(lambda: dfa_dimension(x)),
        "PermutationEntropy": _safe(lambda: permutation_entropy(x)),
        # Classe 2 — Criticité
        "CorrelationD2": _safe(lambda: correlation_d2(x, method=d2_method)),
        "InformationD1": _safe(lambda: information_d1(x)),
        "TwoNN": _safe(lambda: two_nn_series(x)),
        "VisibilityGraph": _safe(lambda: visibility_graph_dimension(x)),
        "FisherInfo": _safe(lambda: fisher_information_metric(x)),
        # Classe 3 — Divergence (sous-familles homogènes exposées séparément)
        "LevinaBickel": _safe(lambda: levina_bickel_series(x)),
        "PCAIntrinsic95": _safe(lambda: pca_intrinsic_95(x)),
        "LocalPCA": _safe(lambda: local_pca_dimension(x)),
        "GraphDimension": _safe(lambda: graph_cluster_dimension(x)),
        "MFA_Dim": _safe(lambda: mfa_dimension(x)),
        "LZ76_Witness": _safe(lambda: lz76_complexity(x)),
        # Classe 4 — Référence spectrale / dynamique
        "SpectralBeta": sp_det["beta"],
        "SpectralR2": sp_det["r2_loglog"],
        "SpectralDimension": sp_det["spectral_dimension_physique"],
        "SpectralDimensionBruteInfo": sp_det["spectral_dimension_brute_info"],
        "SpectralRegime": sp_det["regime_spectral"],
        "Hurst": _safe(lambda: hurst_exponent(x)),
        "HurstRS_Raw": _safe(lambda: hurst_rs_raw(x)),
        "SampleEn": _safe(lambda: sample_entropy(x)),
        "MaxLyapunov": _safe(lambda: max_lyapunov(x)),
        "MultifractalDeltaAlpha": da,
        "SingularityFmax": fmax,
    }


def estimator_battery(x,d2_method="A2",resolution=None):
    info=prepare_series_with_continuity(x,20,resolution)
    if info["status"]!="ok":return {k:None for k in V25_BATTERY_NAMES}
    return _v25_legacy_battery(info["array"],d2_method)
def _anchor_light(x: np.ndarray) -> Dict[str, Any]:
    """Calcul rapide des ancres C2-soutien et C3 pour les boucles IAAFT / stress."""
    def _safe(fn: Callable[[], Optional[float]]) -> Optional[float]:
        try:
            return _finite(fn())
        except Exception:
            return None

    c2s = {
        "InformationD1": _safe(lambda: information_d1(x)),
        "TwoNN": _safe(lambda: two_nn_series(x)),
        "VisibilityGraph": _safe(lambda: visibility_graph_dimension(x)),
    }
    c3 = {
        "LevinaBickel": _safe(lambda: levina_bickel_series(x)),
        "PCAIntrinsic95": _safe(lambda: pca_intrinsic_95(x)),
        "LocalPCA": _safe(lambda: local_pca_dimension(x)),
        "GraphDimension": _safe(lambda: graph_cluster_dimension(x)),
    }
    return {
        "C2_soutien": {"valeurs": c2s, "hl": hodges_lehmann(list(c2s.values()))},
        "C3": {"valeurs": c3, "hl": hodges_lehmann(list(c3.values()))},
    }


def _anchor_from_battery(batt: Dict[str, Any], n_obs: Optional[int] = None) -> Dict[str, Any]:
    c1_vals = {k: batt.get(k) for k in C1_FLOOR_NAMES}
    # Katz planaire (dt=1) sature vers 1.0 sur longues séries (n > 200) : conservé comme témoin
    katz_exclu = bool(n_obs is not None and n_obs > 200)
    c1_floor_keys = [k for k in C1_FLOOR_NAMES if not (katz_exclu and k == "Katz")]
    c1_list = [batt.get(k) for k in c1_floor_keys if batt.get(k) is not None]
    plancher_F = float(max(c1_list)) if c1_list else None
    c2s_vals = {k: batt.get(k) for k in ("InformationD1", "TwoNN", "VisibilityGraph")}

    # V2.1.0 : séparation stricte de C3 en sous-ancres homogènes (plus de mélange hétérogène)
    c3_local_nl = {k: batt.get(k) for k in C3_LOCAL_NL_NAMES}
    c3_linear = {k: batt.get(k) for k in C3_LINEAR_NAMES}
    c3_graph = {k: batt.get(k) for k in C3_GRAPH_NAMES}
    c4_vals = {k: batt.get(k) for k in C4_WITNESS_NAMES}
    return {
        "C1_plancher": {
            "valeurs": c1_vals,
            "hl": hodges_lehmann(c1_list),
            "plancher_F": plancher_F,
            "katz_exclu_longue_serie": katz_exclu,
            "temoins": {k: batt.get(k) for k in C1_WITNESS_NAMES},
        },
        "C2_soutien": {
            "valeurs": c2s_vals,
            "hl": hodges_lehmann(list(c2s_vals.values())),
            "fisher_temoin": batt.get("FisherInfo"),
        },
        "C3": {
            "note": "V2.1.0 : C3 décomposée en sous-ancres homogènes sans moyenne entre familles.",
            "local_nonlineaire": {
                "valeurs": c3_local_nl,
                "d": batt.get("LevinaBickel"),
                "temoin_twonn": batt.get("TwoNN"),
            },
            "lineaire_global": {
                "valeurs": c3_linear,
                "hl": hodges_lehmann(list(c3_linear.values())),
            },
            "topologique_graphe": {
                "valeurs": c3_graph,
                "d": batt.get("GraphDimension"),
            },
            "hl": batt.get("LevinaBickel"),  # ancre primaire homogène non linéaire
            "lz76_temoin_non_dimensionnel": batt.get("LZ76_Witness"),
        },
        "C4_reference": {
            "valeurs": c4_vals,
            "spectral_r2": batt.get("SpectralR2"),
            "spectral_regime": batt.get("SpectralRegime"),
            "d_null_spectral": batt.get("SpectralDimension"),
            "d_null_spectral_brute_info": batt.get("SpectralDimensionBruteInfo"),
        },
        "exclusions_nommees": NAMED_EXCLUSIONS,
    }


# === END TLOG 03 REGISTRE_ESTIMATEURS ===

# === BEGIN TLOG 04 NULS_INCERTITUDE_C4 ===
# Contrôles natifs, sans données de campagne intégrées.
def iaaft(x: np.ndarray, rng: np.random.Generator, max_iter: int = 100) -> np.ndarray:
    """Surrogate IAAFT : marginales exactes par rang, spectre approximatif."""
    n = len(x)
    x_sorted = np.sort(x)
    amp_ref = np.abs(np.fft.rfft(x))
    y = rng.permutation(x)
    for _ in range(max_iter):
        y_fft = np.fft.rfft(y)
        phase = np.angle(y_fft)
        z = np.fft.irfft(amp_ref * np.exp(1j * phase), n=n)
        order = np.argsort(z)
        y_new = np.empty_like(x_sorted)
        y_new[order] = x_sorted
        converged = np.array_equal(y_new, y)
        y = y_new
        if converged:
            break
    return y


def v25_iaaft_audit(x,seed=0,B=19,max_iter=100):
    a=np.asarray(x,float)
    info=prepare_series_with_continuity(a,20)
    if info["status"]!="ok":return {"status":info["status"],"B":0}
    rng=np.random.default_rng(seed);ref=np.abs(np.fft.rfft(_zscore(a)))
    rows=[]
    for _ in range(B):
        z=iaaft(a,rng,max_iter=max_iter)
        sp=np.abs(np.fft.rfft(_zscore(z)))
        err=float(np.linalg.norm(sp-ref)/max(np.linalg.norm(ref),np.finfo(float).tiny))
        rows.append({"marginal_exact":bool(np.array_equal(np.sort(a),np.sort(z))),"spectral_relative_l2_error":err})
    return {"status":"exploratory","B":B,"iteration_budget":max_iter,"surrogates":rows}
def permutation_null(x: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    return rng.permutation(x)


def stationary_block_bootstrap_indices(
    n: int, rng: np.random.Generator, mean_block: float
) -> Tuple[np.ndarray, List[int]]:
    """Bootstrap par blocs stationnaires de Politis-Romano avec suivi des raccords."""
    p = 1.0 / max(2.0, float(mean_block))
    idx = np.empty(n, dtype=int)
    boundaries: List[int] = []
    pos = int(rng.integers(0, n))
    idx[0] = pos
    for i in range(1, n):
        if rng.random() < p:
            pos = int(rng.integers(0, n))
            boundaries.append(i)
        else:
            pos = (pos + 1) % n
        idx[i] = pos
    return idx, boundaries


def bootstrap_d2(
    x: np.ndarray, B: int, rng: np.random.Generator, method: str = "A2", jobs: int = 1
) -> Dict[str, Any]:
    """Bootstrap par blocs stationnaires sur le plateau D2 (exclusion des raccords).

    Déterministe quel que soit `jobs` grâce à des graines pré-tirées par réplication.
    """
    n = len(x)
    tau_base = ami_tau(x)
    mean_block = max(12.0, 4.0 * tau_base)
    seeds = rng.integers(0, 2**31 - 1, size=max(0, B)).tolist()

    def _one(sd: int) -> Optional[float]:
        r_loc = np.random.default_rng(int(sd))
        idx, bounds = stationary_block_bootstrap_indices(n, r_loc, mean_block)
        xb = x[idx]
        cb, _ = d2_curve(xb, tau=tau_base, boundaries=bounds, cap=300, method=method, m_max=10)
        wb, _ = find_plateau(cb, n_obs=n)
        return float(wb[1]) if wb is not None else None

    if jobs > 1 and B > 1:
        with ThreadPoolExecutor(max_workers=int(jobs)) as ex:
            results = list(ex.map(_one, seeds))
    else:
        results = [_one(sd) for sd in seeds]

    reps = [v for v in results if v is not None]
    freq = len(reps) / float(B) if B > 0 else 0.0
    w_lo, w_hi = wilson_ci(len(reps), int(B))
    ic95 = ic90 = None
    if len(reps) >= 15:
        arr = np.asarray(reps)
        ic95 = [float(np.quantile(arr, 0.025)), float(np.quantile(arr, 0.975))]
        ic90 = [float(np.quantile(arr, 0.05)), float(np.quantile(arr, 0.95))]
    return {
        "B": int(B),
        "freq_plateau": float(freq),
        "freq_plateau_wilson95": ([w_lo, w_hi] if w_lo is not None else None),
        "ic95": ic95,
        "ic90": ic90,
        "n_replications_plateau": len(reps),
    }


def _v25_legacy_four(x: np.ndarray, rng: np.random.Generator) -> Dict[str, Any]:
    """Suite synthétique de 4 tests de bruit/structure (héritée de v8)."""
    z = _zscore(x)
    n = len(z)
    # 1. Autocorrélation lag-1 significative (seuil 1.96/sqrt(n))
    ac1 = float(np.corrcoef(z[:-1], z[1:])[0, 1]) if n > 4 else 0.0
    t_ac1 = abs(ac1) > 1.96 / math.sqrt(max(1, n))
    # 2. SampleEn réelle < SampleEn permutée
    se_r = sample_entropy(z)
    se_p = sample_entropy(rng.permutation(z))
    t_se = bool(se_r is not None and se_p is not None and se_r < se_p - 0.05)
    # 3. Pente spectrale non plate
    beta = spectral_beta(z)
    t_spec = bool(beta is not None and abs(beta) > 0.25)
    # 4. Asymétrie/non-linéarité par renversement temporel
    d_orig = np.diff(z)
    rev_asym = float(np.mean(d_orig**3)) if len(d_orig) > 0 else 0.0
    surr_asym = []
    for _ in range(19):
        ds = np.diff(iaaft(z, rng, max_iter=30))
        surr_asym.append(float(np.mean(ds**3)))
    p_rev = (1 + sum(1 for v in surr_asym if abs(v) >= abs(rev_asym))) / (len(surr_asym) + 1)
    t_rev = bool(p_rev < 0.10)
    return {
        "autocorr_lag1": {"pass": bool(t_ac1), "ac1": _finite(ac1)},
        "sample_en_vs_perm": {"pass": t_se, "real": se_r, "perm": se_p},
        "spectral_non_flat": {"pass": t_spec, "beta": beta},
        "time_reversal_asymmetry": {"pass": t_rev, "p_value": _finite(p_rev)},
        "n_pass": int(sum([t_ac1, t_se, t_spec, t_rev])),
    }


def four_noise_tests(x,rng):
    d=_v25_legacy_four(x,rng)
    items=[("autocorr_lag1",("ac1",)),("sample_en_vs_perm",("real","perm")),
           ("spectral_non_flat",("beta",)),("time_reversal_asymmetry",("p_value",))]
    for k,fields in items:
        r=d[k];ok=all(r.get(j) is not None and math.isfinite(float(r[j])) for j in fields)
        r["status"]="computed" if ok else "unavailable"
        if not ok:r["pass"]=None
    d["n_evaluable"]=sum(d[k]["status"]=="computed" for k,_ in items)
    d["n_pass"]=sum(d[k]["pass"] is True for k,_ in items)
    return d


def c4_gate(
    x: np.ndarray, rng: np.random.Generator, n_noise_seeds: int = 5
) -> Dict[str, Any]:
    """Porte C4/d_null V2.1.0 :
      - Distingue explicitement `NON_APPLICABLE_NON_POWERLAW` (non bloquant pour D2)
        lorsque beta est hors [1.0, 3.0] ou R² log-log < 0.50 (ex. sinusoïde, Lorenz,
        bruit blanc).
      - Préserve intégralement les informations spectrales brutes comme diagnostic.
      - Pour les signaux quasi déterministes (SampleEn < 0.3), applique des tolérances
        absolues de robustesse au bruit plutôt que le ratio relatif sur beta explosif.
    """
    x = _require_clean_series(x, min_len=40)

    def _witness(arr: np.ndarray) -> Tuple[Dict[str, Optional[float]], Dict[str, Any]]:
        sp = spectral_beta_detail(arr)
        da, fmax = multifractal_spectrum(arr)
        return (
            {
                "SpectralBeta": sp["beta"],
                "Hurst": hurst_exponent(arr),
                "SampleEn": sample_entropy(arr),
                "MaxLyapunov": max_lyapunov(arr),
                "MultifractalDeltaAlpha": da,
                "SingularityFmax": fmax,
            },
            sp,
        )

    def _ok(v: Optional[float]) -> bool:
        return v is not None and math.isfinite(v)

    b0, sp0 = _witness(x)
    b1, _ = _witness(1000.0 * x + 500.0)
    beta = b0["SpectralBeta"]
    hurst = b0["Hurst"]
    se0 = b0["SampleEn"]
    powerlaw_ok = bool(sp0["powerlaw_applicable"])
    quasi_det = bool(_ok(se0) and se0 < 0.30)  # type: ignore[operator]

    # 1. Invariance d'échelle
    t1 = bool(
        _ok(b0["SpectralBeta"]) and _ok(b1["SpectralBeta"])
        and abs(b1["SpectralBeta"] - b0["SpectralBeta"]) <= 0.05  # type: ignore[operator]
        and _ok(b0["Hurst"]) and _ok(b1["Hurst"])
        and abs(b1["Hurst"] - b0["Hurst"]) <= 0.02  # type: ignore[operator]
        and _ok(b0["SampleEn"]) and _ok(b1["SampleEn"])
        and abs(b1["SampleEn"] - b0["SampleEn"]) <= 0.05  # type: ignore[operator]
    )

    # 2. Monotonie / cohérence spectrale
    se_perm = sample_entropy(rng.permutation(x))
    se_ok = bool(_ok(se0) and _ok(se_perm) and (se0 <= se_perm + 0.10))  # type: ignore[operator]
    if powerlaw_ok and _ok(beta) and _ok(hurst):
        coh_gap = abs((2.0 - hurst) - (5.0 - beta) / 2.0)  # type: ignore[operator]
        coh_ok: Optional[bool] = bool(coh_gap <= 0.75)
        beta_hors_bande = False
        t2 = bool(coh_ok and se_ok)
        t2_status = "PASS" if t2 else "FAIL"
    else:
        coh_gap = None
        coh_ok = None
        beta_hors_bande = not bool(_ok(beta) and 1.0 <= beta <= 3.0)  # type: ignore[operator]
        t2 = False
        t2_status = "NON_APPLICABLE_NON_POWERLAW"

    # 3. Interprétabilité (vérifiée sur le domaine power-law pour beta)
    t3 = bool(
        _ok(hurst) and (0.0 < hurst < 1.0)  # type: ignore[operator]
        and _ok(b0["MultifractalDeltaAlpha"]) and (0.0 <= b0["MultifractalDeltaAlpha"] <= 2.0)  # type: ignore[operator]
        and _ok(se0) and (se0 >= 0.0)  # type: ignore[operator]
        and (not powerlaw_ok or (_ok(beta) and -0.5 <= beta <= 3.5))  # type: ignore[operator]
    )

    # 4. Robustesse au bruit gaussien 5 % (adaptée si quasi déterministe)
    def _rel(a: Optional[float], b: Optional[float]) -> Optional[float]:
        if not (_ok(a) and _ok(b)):
            return None
        return abs(a - b) / max(abs(b), 0.2)  # type: ignore[operator]

    sd_x = float(np.std(x, ddof=0))
    seeds = rng.integers(0, 2**31 - 1, size=n_noise_seeds).tolist()
    seed_results = []
    for sd in seeds:
        r_loc = np.random.default_rng(int(sd))
        xn = x + r_loc.normal(0.0, 0.05 * sd_x, size=len(x))
        bn = spectral_beta(xn)
        hn = hurst_exponent(xn)
        sn = sample_entropy(xn)
        db = _rel(bn, beta)
        dh = _rel(hn, hurst)
        ds = _rel(sn, se0)
        if quasi_det:
            # Pour un signal quasi déterministe, évaluer en écart absolu (pas de ratio sur beta exponentiel)
            abs_dh = abs(hn - hurst) if (_ok(hn) and _ok(hurst)) else None  # type: ignore[operator]
            abs_ds = abs(sn - se0) if (_ok(sn) and _ok(se0)) else None  # type: ignore[operator]
            ok_s = bool(
                abs_dh is not None and abs_dh <= 0.15
                and abs_ds is not None and abs_ds <= 0.25
            )
            mode_rob = "absolu_quasi_deterministe"
        else:
            ok_s = bool(
                db is not None and db <= 0.15
                and dh is not None and dh <= 0.15
                and ds is not None and ds <= 0.15
            )
            mode_rob = "relatif_powerlaw"
        seed_results.append({
            "seed": int(sd),
            "ok": ok_s,
            "mode_evaluation": mode_rob,
            "rel_beta": _finite(db),
            "rel_hurst": _finite(dh),
            "rel_sample_en": _finite(ds),
        })
    pass_rate = sum(1 for r in seed_results if r["ok"]) / float(max(1, n_noise_seeds))
    t4 = bool(pass_rate >= 0.80)

    tests = {
        "invariance_echelle": t1,
        "monotonie_coherence": t2,
        "interpretabilite": t3,
        "robustesse_bruit": t4,
    }
    if not powerlaw_ok:
        statut = "NON_APPLICABLE_NON_POWERLAW"
    else:
        n_fail = sum(1 for v in tests.values() if not v)
        statut = "PASS" if n_fail == 0 else ("DEGRADED" if n_fail == 1 else "FAIL")

    return {
        "statut": statut,
        "bloquant_pour_d2": bool(statut == "FAIL"),
        "tests": tests,
        "spectral_detail": sp0,
        "coherence_detail": {
            "statut": t2_status,
            "beta_hors_bande": beta_hors_bande,
            "powerlaw_applicable": powerlaw_ok,
            "ecart_coherence": _finite(coh_gap),
            "sample_en_ordre_ok": se_ok,
        },
        "robustesse_bruit_detail": {
            "n_seeds": int(n_noise_seeds),
            "taux_reussite": float(pass_rate),
            "seuil_requis": 0.80,
            "quasi_deterministe": quasi_det,
            "par_graine": seed_results,
        },
        "temoins": b0,
        "d_null_spectral": sp0["spectral_dimension_physique"],
        "d_null_spectral_brute_info": sp0["spectral_dimension_brute_info"],
    }


def stress_tests(
    x: np.ndarray, rng: np.random.Generator, tau_base: int, d2_method: str = "A2"
) -> Dict[str, Any]:
    """Tests de stress descriptifs : bruit 1/5/10 %, perte 10 %, tau ×0.5 / ×2."""
    base = estimator_battery(x, d2_method=d2_method)
    keys = [
        "Higuchi", "Katz", "DFA_Dim", "TwoNN", "InformationD1",
        "LevinaBickel", "PCAIntrinsic95", "SpectralBeta", "Hurst", "SampleEn",
    ]
    out: Dict[str, Any] = {}
    sd_x = float(np.std(x, ddof=0))
    for lvl in (0.01, 0.05, 0.10):
        xn = x + rng.normal(0.0, lvl * sd_x, size=len(x))
        bn = estimator_battery(xn, d2_method=d2_method)
        out[f"bruit_{int(lvl * 100)}pct"] = {
            k: (
                _finite(abs(bn[k] - base[k]) / max(abs(base[k]), 0.2))  # type: ignore[operator]
                if bn.get(k) is not None and base.get(k) is not None
                else None
            )
            for k in keys
        }
    keep = np.sort(rng.choice(len(x), size=int(0.9 * len(x)), replace=False))
    bl = estimator_battery(x[keep], d2_method=d2_method)
    out["perte_10pct"] = {
        k: (
            _finite(abs(bl[k] - base[k]) / max(abs(base[k]), 0.2))  # type: ignore[operator]
            if bl.get(k) is not None and base.get(k) is not None
            else None
        )
        for k in keys
    }
    c0, _ = d2_curve(x, tau=tau_base, cap=350, method=d2_method, m_max=10)
    w0, _ = find_plateau(c0)
    for label, tt in (("tau_x0.5", max(1, int(round(tau_base * 0.5)))), ("tau_x2", max(1, int(round(tau_base * 2))))):
        ct, _ = d2_curve(x, tau=tt, cap=350, method=d2_method, m_max=10)
        wt, _ = find_plateau(ct)
        out[label] = {
            "d2_plateau_base": w0[1] if w0 is not None else None,
            "d2_plateau": wt[1] if wt is not None else None,
        }
    return out


# === END TLOG 04 NULS_INCERTITUDE_C4 ===

# === BEGIN TLOG 05 TRIANGULATION_VOIES ===
# Les Voies 1 et 2 conservent les règles/limites natives; aucune adoption
# de nouveaux seuils, pondérations ou règles d'interprétation physique.
def resultant(anchors: Dict[str, Dict[str, Any]], ref: float) -> Dict[str, Any]:
    """Triangulation en résultante vectorielle — AUCUNE moyenne entre ancres."""
    val = {k: v for k, v in anchors.items() if v.get("d") is not None and math.isfinite(v["d"])}
    if not val:
        return {
            "regime": "indéterminé",
            "raison": "aucune ancre de dimension valide",
            "norme": None,
            "etendue": None,
            "dominante": None,
            "vecteur": {},
        }
    vec = {
        k: {
            "d": float(v["d"]),
            "w": float(v["w"]),
            "t": float(v["d"] - ref),
            "force": float(v["w"] * abs(v["d"] - ref)),
        }
        for k, v in val.items()
    }
    norme = float(math.sqrt(sum((v["w"] * v["t"]) ** 2 for v in vec.values())))
    ds = [v["d"] for v in vec.values()]
    etendue = float(max(ds) - min(ds)) if len(ds) > 1 else 0.0
    dom = max(vec, key=lambda k: vec[k]["force"])
    validated = {k: v for k, v in vec.items() if v["w"] >= 0.95}

    def _reg(t: float) -> str:
        return "saturation" if t < -0.5 else ("divergence" if t > 0.5 else "criticité")

    if vec[dom]["w"] < 0.95:
        return {
            "regime": "indéterminé",
            "raison": "ancre dominante non validée (w < 0.95)",
            "norme": norme,
            "etendue": etendue,
            "dominante": dom,
            "vecteur": vec,
        }
    signs = {_reg(v["t"]) for v in validated.values()}
    if len(signs) > 1:
        return {
            "regime": "tension contradictoire",
            "raison": f"ancres validées en désaccord : {sorted(signs)}",
            "norme": norme,
            "etendue": etendue,
            "dominante": dom,
            "vecteur": vec,
        }
    return {
        "regime": _reg(vec[dom]["t"]),
        "raison": "ancre dominante validée, sans contradiction",
        "norme": norme,
        "etendue": etendue,
        "dominante": dom,
        "vecteur": vec,
    }


def _regime_bande(
    ic95: Optional[List[float]],
    ic90: Optional[List[float]],
    freq: Optional[float],
    ref: Optional[float],
    delta: float = 0.5,
) -> str:
    if ic95 is None or ref is None or freq is None or freq < 0.80:
        return "indéterminé"
    if ic95[1] < ref - delta:
        return "saturation"
    if ic95[0] > ref + delta:
        return "divergence"
    if ic90 is not None and ic90[0] >= ref - delta and ic90[1] <= ref + delta:
        return "criticité"
    return "indéterminé"


def _v25_legacy_voie1(x: Union[Sequence[float], np.ndarray], seed: int = 0) -> Dict[str, Any]:
    """Voie 1 : loupe de surface (d fixe, avertissement d'aveuglement explicite)."""
    info = prepare_series_with_continuity(x, min_len=20)
    if info["status"] != "ok":
        return {
            "mode": "voie1",
            "version": VERSION,
            "status": info["status"],
            "n_obs": info["n_obs"],
            "missing_indices": info["missing_indices"],
            "gap_segments": info["gap_segments"],
            "d_rapide": None,
            "T_log_ref4": None,
            "regime": info["status"],
            "validation": "aucune (Voie 1)",
            "limite_aveuglement": AVEUGLEMENT_VOIE1,
        }
    arr = info["array"]
    batt = estimator_battery(arr, d2_method="A2")
    cands = [
        batt[k] for k in ("CorrelationD2", "InformationD1", "TwoNN", "VisibilityGraph")
        if batt.get(k) is not None
    ]
    d1 = float(np.median(cands)) if cands else None
    n = len(arr)
    if d1 is None:
        regime, tlog = "non estimable", None
    else:
        tlog = tension_formula(d1, n, ref=4.0)
        regime = "saturation" if d1 < 3.5 else ("divergence" if d1 > 4.5 else "criticité")
    return {
        "mode": "voie1",
        "version": VERSION,
        "status": "ok",
        "n": n,
        "d_rapide": _finite(d1),
        "T_log_ref4": _finite(tlog),
        "regime": regime,
        "validation": "aucune (Voie 1) — aucun nul, aucune incertitude",
        "limite_aveuglement": AVEUGLEMENT_VOIE1,
        "estimateurs": {
            k: batt.get(k) for k in ("CorrelationD2", "InformationD1", "TwoNN", "VisibilityGraph")
        },
        "exclusions_nommees": NAMED_EXCLUSIONS,
    }


def voie1(x,seed=0,resolution=None):
    info=prepare_series_with_continuity(x,20,resolution)
    if info["status"]=="unresolved_resolution":
        return {"mode":"voie1","version":VERSION,"status":info["status"],"n_obs":info["n_obs"],
                "d_rapide":None,"T_log_ref4":None,"regime":"indéterminé","validation":"aucune",
                "missing_indices":info["missing_indices"],"gap_segments":info["gap_segments"],
                "limite_aveuglement":AVEUGLEMENT_VOIE1,"resolution_contract":info["resolution_contract"]}
    d=_v25_legacy_voie1(x,seed)
    d["resolution_contract"]=info["resolution_contract"]
    return d


def _p_emp_bilateral(real: Optional[float], nulls: Sequence[float]) -> Optional[float]:
    """p-valeur empirique BILATÉRALE corrigée V2.0.0 autour de la médiane nulle."""
    if real is None or not nulls:
        return None
    arr = np.asarray(nulls, dtype=float)
    med = float(np.median(arr))
    return float((1 + np.sum(np.abs(arr - med) >= abs(real - med))) / (len(arr) + 1))


def _p_emp_unilateral_sup(real: Optional[float], nulls: Sequence[float]) -> Optional[float]:
    """p-valeur unilatérale supérieure (conservée uniquement comme témoin historique)."""
    if real is None or not nulls:
        return None
    return float((1 + sum(1 for v in nulls if v >= real)) / (len(nulls) + 1))


def _v25_legacy_voie2(
    x: Union[Sequence[float], np.ndarray],
    seed: int = 0,
    B_boot: int = 80,
    B_iaaft: int = 99,
    B_perm: int = 49,
    with_stress: bool = True,
    d2_method: str = "A2",
    d_ref_hypothese: float = 4.0,
    jobs: int = 1,
) -> Dict[str, Any]:
    """Voie 2 : triangulation d'échelle complète avec séparation calibration / d_ref."""
    info = prepare_series_with_continuity(x, min_len=40)
    if info["status"] != "ok":
        return {
            "mode": "voie2",
            "version": VERSION,
            "status": info["status"],
            "n_obs": info["n_obs"],
            "missing_indices": info["missing_indices"],
            "gap_segments": info["gap_segments"],
            "verdict_ref_cal": info["status"],
            "verdict_ref_hypothese": info["status"],
            "exclusions_nommees": NAMED_EXCLUSIONS,
        }
    arr = info["array"]
    n = len(arr)
    rng = np.random.default_rng(seed)
    ess = effective_sample_size(arr)
    batt = estimator_battery(arr, d2_method=d2_method)
    anchors = _anchor_from_battery(batt, n_obs=n)

    curve, tau_base = d2_curve(arr, method=d2_method)
    win, all_win = find_plateau(curve, n_obs=n)
    d_plateau = win[1] if win is not None else None
    boot = (
        bootstrap_d2(arr, B_boot, rng, method=d2_method, jobs=jobs)
        if win is not None
        else {
            "B": B_boot,
            "freq_plateau": 0.0,
            "freq_plateau_wilson95": list(wilson_ci(0, B_boot)),
            "ic95": None,
            "ic90": None,
            "n_replications_plateau": 0,
        }
    )
    boot_freq = float(boot["freq_plateau"])

    iaaft_seeds = rng.integers(0, 2**31 - 1, size=max(0, B_iaaft)).tolist()

    def _one_iaaft(sd: int) -> Tuple[int, Optional[float], Optional[float]]:
        r_loc = np.random.default_rng(int(sd))
        xs = iaaft(arr, r_loc)
        cs, _ = d2_curve(xs, cap=300, method=d2_method, m_max=10)
        ws, _ = find_plateau(cs, n_obs=n)
        al = _anchor_light(xs)
        c3_val = al["C3"]["valeurs"].get("LevinaBickel")
        return (1 if ws is not None else 0), c3_val, al["C2_soutien"]["hl"]

    if jobs > 1 and B_iaaft > 1:
        with ThreadPoolExecutor(max_workers=int(jobs)) as ex:
            iaaft_res = list(ex.map(_one_iaaft, iaaft_seeds))
    else:
        iaaft_res = [_one_iaaft(sd) for sd in iaaft_seeds]

    iaaft_plateau = sum(r[0] for r in iaaft_res)
    iaaft_c3: List[float] = [float(r[1]) for r in iaaft_res if r[1] is not None]
    iaaft_c2s: List[float] = [float(r[2]) for r in iaaft_res if r[2] is not None]
    f_iaaft_plateau = iaaft_plateau / float(B_iaaft) if B_iaaft else 1.0
    iaaft_wilson = list(wilson_ci(iaaft_plateau, B_iaaft)) if B_iaaft else None

    perm_seeds = rng.integers(0, 2**31 - 1, size=max(0, B_perm)).tolist()

    def _one_perm(sd: int) -> int:
        r_loc = np.random.default_rng(int(sd))
        xp = permutation_null(arr, r_loc)
        cp, _ = d2_curve(xp, cap=300, method=d2_method, m_max=10)
        wp, _ = find_plateau(cp, n_obs=n)
        return 1 if wp is not None else 0

    if jobs > 1 and B_perm > 1:
        with ThreadPoolExecutor(max_workers=int(jobs)) as ex:
            perm_res = list(ex.map(_one_perm, perm_seeds))
    else:
        perm_res = [_one_perm(sd) for sd in perm_seeds]

    perm_plateau = sum(perm_res)
    f_perm_plateau = perm_plateau / float(B_perm) if B_perm else 1.0
    perm_wilson = list(wilson_ci(perm_plateau, B_perm)) if B_perm else None

    c3_hl = anchors["C3"]["hl"]
    p_c3_bilat = _p_emp_bilateral(c3_hl, iaaft_c3)
    p_c3_unilat = _p_emp_unilateral_sup(c3_hl, iaaft_c3)
    w_c2 = float(boot_freq * (1.0 - f_iaaft_plateau)) if win is not None else 0.0
    w_c3 = float(1.0 - p_c3_bilat) if p_c3_bilat is not None else 0.0

    # Séparation explicite : ref_calibree (donnée par les nuls IAAFT) vs d_ref_hypothese (4.0)
    ref_cal = float(np.quantile(iaaft_c2s, 0.95)) if iaaft_c2s else None
    gate = c4_gate(arr, rng, n_noise_seeds=5)

    dim_anchors: Dict[str, Dict[str, Any]] = {}
    if win is not None:
        dim_anchors["C2"] = {"d": d_plateau, "w": w_c2}
    if c3_hl is not None:
        dim_anchors["C3"] = {"d": c3_hl, "w": w_c3}

    refs = [2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]
    sens = {str(r): resultant(dim_anchors, r)["regime"] for r in refs}
    res_cal = resultant(dim_anchors, ref_cal) if ref_cal is not None else None
    res_hyp = resultant(dim_anchors, d_ref_hypothese)

    if win is None:
        verdict_cal = verdict_hyp = "pas de plateau"
    else:
        rc = _regime_bande(boot["ic95"], boot["ic90"], boot_freq, ref_cal) if ref_cal is not None else "indéterminé"
        rh = _regime_bande(boot["ic95"], boot["ic90"], boot_freq, d_ref_hypothese)
        verdict_cal = rc if rc != "indéterminé" else (res_cal["regime"] if res_cal else "indéterminé")
        verdict_hyp = rh if rh != "indéterminé" else res_hyp["regime"]

    if gate["statut"] == "FAIL":
        verdict_cal = "indéterminé (porte C4)"
        verdict_hyp = "indéterminé (porte C4)"

    noise_suite = four_noise_tests(arr, rng)
    F = anchors["C1_plancher"]["plancher_F"]
    veto: Dict[str, Any] = {}
    if F is not None and ref_cal is not None:
        veto["saturation_exclue_par_plancher"] = bool(F > ref_cal + 0.5)
    if F is not None and d_plateau is not None:
        veto["incoherence_plancher"] = bool(d_plateau < F - 0.5)

    out: Dict[str, Any] = {
        "mode": "voie2",
        "version": VERSION,
        "status": "ok",
        "n": n,
        "ess": ess,
        "graine": seed,
        "jobs": int(jobs),
        "d2_method": d2_method,
        "theorie_sha256_fournie": THEORY_SHA256_PROVIDED,
        "theorie_sha256_v14_ref": THEORY_SHA256_V14_REF,
        "d2": {
            "courbe": {str(k): v for k, v in curve.items()},
            "tau": tau_base,
            "d_max_eckmann_ruelle": _finite(2.0 * math.log10(float(n))),
            "borne_heuristique_non_certification":True,
            "embedding_vectors_before_cap":{str(m):max(0,n-(m-1)*tau_base) for m in curve},
            "embedding_vectors_cap":600,
            "theiler_per_m":{str(m):(m-1)*tau_base for m in curve},
            "plateau": ({"m0": win[0], "d_plateau": win[1]} if win is not None else None),
            "fenetres": all_win,
            "bootstrap": boot,
            "freq_plateau_iaaft": f_iaaft_plateau,
            "freq_plateau_iaaft_wilson95": iaaft_wilson,
            "freq_plateau_permutation": f_perm_plateau,
            "freq_plateau_permutation_wilson95": perm_wilson,
        },
        "ancres": anchors,
        "poids_evidence": {
            "C2": w_c2,
            "C3": w_c3,
            "p_c3_iaaft_bilateral": p_c3_bilat,
            "p_c3_iaaft_unilateral_sup_temoin": p_c3_unilat,
        },
        "tests_bruit": noise_suite,
        "porte_C4": gate,
        "separation_calibration_vs_hypothese": {
            "ref_calibree_iaaft_q95": _finite(ref_cal),
            "d_ref_hypothese": float(d_ref_hypothese),
            "note": "d_ref=4 est une hypothèse théorique distincte de la référence statistique calibrée par IAAFT.",
        },
        "resultante_ref_cal": res_cal,
        "resultante_ref_hypothese": res_hyp,
        "sensibilite_ref": sens,
        "verdict_ref_cal": verdict_cal,
        "verdict_ref_hypothese": verdict_hyp,
        "veto_plancher_C1": veto,
        "spectre_complet": batt,
        "exclusions_nommees": NAMED_EXCLUSIONS,
    }
    if with_stress:
        out["tests_de_stress"] = stress_tests(arr, rng, tau_base, d2_method=d2_method)
    return out


def voie2_series(x,seed=0,B_boot=80,B_iaaft=99,B_perm=49,with_stress=True,
                 d2_method="A2",d_ref_hypothese=4.0,jobs=1,resolution=None):
    info=prepare_series_with_continuity(x,40,resolution)
    if info["status"]=="unresolved_resolution":
        return {"mode":"voie2","version":VERSION,"status":info["status"],"n_obs":info["n_obs"],
                "verdict_ref_cal":"indéterminé","verdict_ref_hypothese":"indéterminé",
                "resolution_contract":info["resolution_contract"],"d2":None,
                "missing_indices":info["missing_indices"],"gap_segments":info["gap_segments"]}
    d=_v25_legacy_voie2(x,seed=seed,B_boot=B_boot,B_iaaft=B_iaaft,B_perm=B_perm,
                        with_stress=with_stress,d2_method=d2_method,d_ref_hypothese=d_ref_hypothese,jobs=jobs)
    d["resolution_contract"]=info["resolution_contract"]
    return d
def _voie2_cloud_core(
    arr: np.ndarray, seed: int, B_boot: int, B_null: int, subsample_frac: float = 0.80
) -> Dict[str, Any]:
    """Cœur d'estimation Voie 2 sur un nuage de points 2D déjà préparé.

    V2.1.2 : conserve le bootstrap avec remise ET exécute en parallèle un
    sous-échantillonnage sans remise (`subsample_frac`, défaut 0.80) qui évite
    les doublons artificiels r1 == 0 dans TwoNN / Levina-Bickel.
    """
    rng = np.random.default_rng(seed)
    n = len(arr)
    d_tnn = two_nn_points(arr)
    d_lb = levina_bickel_cloud(arr, k=10)
    d_pca = pca_intrinsic_95(arr)
    d_hat = hodges_lehmann([d_tnn, d_lb])

    # 1. Bootstrap AVEC remise (conservé intact)
    boots: List[float] = []
    for _ in range(B_boot):
        idx = rng.integers(0, n, size=n)
        Pb = arr[idx]
        vb = hodges_lehmann([two_nn_points(Pb), levina_bickel_cloud(Pb, k=10)])
        if vb is not None:
            boots.append(vb)
    ic95 = ic90 = None
    if len(boots) >= 20:
        ba = np.asarray(boots)
        ic95 = [float(np.quantile(ba, 0.025)), float(np.quantile(ba, 0.975))]
        ic90 = [float(np.quantile(ba, 0.05)), float(np.quantile(ba, 0.95))]
    d_hat_in_boot = (
        bool(ic95[0] <= d_hat <= ic95[1])
        if (ic95 is not None and d_hat is not None)
        else None
    )

    # 2. Sous-échantillonnage SANS remise (ajouté en parallèle V2.1.2)
    m_sub = max(25, min(n - 1, int(round(subsample_frac * n))))
    rng_sub = np.random.default_rng(int(seed) + 1_000_003)
    subs: List[float] = []
    for _ in range(B_boot):
        idx_s = rng_sub.choice(n, size=m_sub, replace=False)
        Ps = arr[idx_s]
        vs = hodges_lehmann([two_nn_points(Ps), levina_bickel_cloud(Ps, k=10)])
        if vs is not None:
            subs.append(vs)
    sub_ic95 = sub_ic90 = sub_med = None
    if len(subs) >= 20:
        sa = np.asarray(subs)
        sub_med = float(np.median(sa))
        sub_ic95 = [float(np.quantile(sa, 0.025)), float(np.quantile(sa, 0.975))]
        sub_ic90 = [float(np.quantile(sa, 0.05)), float(np.quantile(sa, 0.95))]
    d_hat_in_sub = (
        bool(sub_ic95[0] <= d_hat <= sub_ic95[1])
        if (sub_ic95 is not None and d_hat is not None)
        else None
    )
    sub_freq = len(subs) / float(B_boot) if B_boot else 0.0
    sub_wlo, sub_whi = wilson_ci(len(subs), int(B_boot))

    nulls: List[float] = []
    for _ in range(B_null):
        Pn = np.column_stack([rng.permutation(arr[:, j]) for j in range(arr.shape[1])])
        vn = hodges_lehmann([two_nn_points(Pn), levina_bickel_cloud(Pn, k=10)])
        if vn is not None:
            nulls.append(vn)
    ref_cal = float(np.quantile(nulls, 0.95)) if nulls else None
    p_bilat = _p_emp_bilateral(d_hat, nulls)
    freq = len(boots) / float(B_boot) if B_boot else 0.0
    w_lo, w_hi = wilson_ci(len(boots), int(B_boot))
    return {
        "dimension_ambiante": int(arr.shape[1]),
        "d_twonn_debiaise": d_tnn,
        "d_levina_bickel": d_lb,
        "d_pca95": d_pca,
        "d_hat": d_hat,
        "ic95": ic95,
        "ic90": ic90,
        "d_hat_dans_ic95_bootstrap": d_hat_in_boot,
        "freq_bootstrap": float(freq),
        "freq_bootstrap_wilson95": ([w_lo, w_hi] if w_lo is not None else None),
        "sous_echantillonnage_sans_remise": {
            "fraction": float(subsample_frac),
            "m_points": int(m_sub),
            "B": int(B_boot),
            "freq": float(sub_freq),
            "freq_wilson95": ([sub_wlo, sub_whi] if sub_wlo is not None else None),
            "d_median": sub_med,
            "ic95": sub_ic95,
            "ic90": sub_ic90,
            "d_hat_dans_ic95": d_hat_in_sub,
            "verdict_ref_cal": (
                _regime_bande(sub_ic95, sub_ic90, sub_freq, ref_cal)
                if ref_cal is not None
                else "indéterminé"
            ),
            "verdict_ref4": _regime_bande(sub_ic95, sub_ic90, sub_freq, 4.0),
        },
        "ref_calibree": ref_cal,
        "p_empirique_nuls_bilateral": p_bilat,
        "verdict_ref_cal": _regime_bande(ic95, ic90, freq, ref_cal) if ref_cal is not None else "indéterminé",
        "verdict_ref4": _regime_bande(ic95, ic90, freq, 4.0),
    }


def voie2_cloud(
    P: np.ndarray,
    seed: int = 0,
    B_boot: int = 120,
    B_null: int = 49,
    include_standardized: bool = True,
) -> Dict[str, Any]:
    """Voie 2 sur nuage de points multidimensionnel (TwoNN débiaisé, LB, PCA95).

    Conserve l'analyse brute (non standardisée) aux clés principales ET ajoute,
    lorsque `include_standardized=True` (défaut V2.1.1), une seconde analyse sur
    les colonnes non constantes standardisées (z-score) ainsi qu'une comparaison
    d'échelles pour détecter la dominance d'une variable sur les distances.
    """
    arr = np.asarray(P, dtype=float)
    if arr.ndim != 2 or len(arr) < 50:
        raise ValueError("Nuage invalide (tableau 2D, n >= 50 requis).")
    if not np.all(np.isfinite(arr)):
        raise ValueError("Valeurs non finies détectées dans le nuage.")

    # Diagnostic de doublons exacts (risque r1 == 0 pour TwoNN / Levina-Bickel)
    n_unique = int(len(np.unique(arr, axis=0)))
    n_dups = int(len(arr) - n_unique)

    raw_res = _voie2_cloud_core(arr, seed=seed, B_boot=B_boot, B_null=B_null)
    out: Dict[str, Any] = {
        "mode": "voie2-nuage",
        "version": VERSION,
        "n": int(len(arr)),
        "nb_doublons_exacts": n_dups,
        "graine": seed,
        **raw_res,
    }

    if include_standardized:
        stds = np.std(arr, axis=0, ddof=0)
        means = np.mean(arr, axis=0)
        const_cols = np.flatnonzero(stds <= 1e-12).tolist()
        active_cols = np.flatnonzero(stds > 1e-12)
        if len(active_cols) >= 2:
            arr_std = (arr[:, active_cols] - means[active_cols]) / stds[active_cols]
            std_res = _voie2_cloud_core(arr_std, seed=seed, B_boot=B_boot, B_null=B_null)
            std_res["colonnes_constantes_exclues"] = const_cols
            std_res["methode_standardisation"] = "zscore_ddof0"
            d_raw = raw_res["d_hat"]
            d_std = std_res["d_hat"]
            ecart = _finite(abs(d_std - d_raw)) if (d_raw is not None and d_std is not None) else None
            chg_cal = bool(raw_res["verdict_ref_cal"] != std_res["verdict_ref_cal"])
            chg_ref4 = bool(raw_res["verdict_ref4"] != std_res["verdict_ref4"])
            ratio_std = _finite(float(np.max(stds[active_cols]) / np.min(stds[active_cols])))
            out["analyse_standardisee"] = std_res
            out["comparaison_echelles"] = {
                "ecart_abs_d_hat": ecart,
                "ratio_ecart_types_max_min": ratio_std,
                "changement_verdict_ref_cal": chg_cal,
                "changement_verdict_ref4": chg_ref4,
                "alerte_dominance_echelle": bool((ecart is not None and ecart >= 1.0) or chg_ref4),
                "note": (
                    "Les deux analyses (brute et standardisée) sont conservées : "
                    "un fort écart signale qu'une ou plusieurs variables de grande amplitude "
                    "dominent la métrique euclidienne brute."
                ),
            }
        else:
            out["analyse_standardisee"] = {
                "status": "non_applicable_moins_de_2_colonnes_actives",
                "colonnes_constantes_exclues": const_cols,
            }
    return out


# === END TLOG 05 TRIANGULATION_VOIES ===

# === BEGIN TLOG 06 AXES_MULTI_FLUX ===
# Interfaces contrôle–cible descriptives : l'orientation ne prouve pas la causalité.
def _validate_axe_aggregation(aggregation: str, topk: int) -> int:
    if aggregation not in AXE_AGGREGATIONS:
        raise ValueError(f"aggregation invalide : {aggregation!r} (attendu {AXE_AGGREGATIONS})")
    k = int(topk)
    if k < 1:
        raise ValueError(f"topk doit être >= 1, reçu {topk!r}")
    return k


def _aggregate_abs_d(abs_d: np.ndarray, aggregation: str = "mean", topk: int = AXE_TOPK_DEFAULT) -> np.ndarray:
    """Agrège |d| sur le dernier axe. 'mean' = historique ; 'topk' = moyenne des k plus grands |d|."""
    k = _validate_axe_aggregation(aggregation, topk)
    a = np.asarray(abs_d, dtype=float)
    if a.shape[-1] == 0:
        return np.zeros(a.shape[:-1], dtype=float)
    if aggregation == "mean":
        return np.mean(a, axis=-1)
    k = min(k, a.shape[-1])
    if k == a.shape[-1]:
        return np.mean(a, axis=-1)
    part = np.partition(a, a.shape[-1] - k, axis=-1)[..., a.shape[-1] - k:]
    return np.mean(part, axis=-1)


def _control_grid_diagnostics(cs_sorted: np.ndarray) -> Dict[str, Any]:
    """Diagnostic de grille du contrôle trié : ties, espacements, densité locale.

    density_ratio approxime max/min de la densité locale pour une grille de
    valeurs uniques (densité ~ 1/espacement). Le flag ne se déclenche que
    pour une grille quasi continue (>=20 valeurs uniques) : un contrôle
    discret poolé relève du tie-safe, pas de la densité.
    """
    cs = np.asarray(cs_sorted, dtype=float)
    n = int(len(cs))
    if n == 0:
        return {"n": 0, "n_unique": 0, "tie_max_frac": 0.0, "spacing_min": None,
                "spacing_median": None, "spacing_max": None, "spacing_ratio": None,
                "density_ratio": None, "density_flag": False, "control_range": None}
    uniq, counts = np.unique(cs, return_counts=True)
    spacings = np.diff(uniq)
    spacings = spacings[spacings > 0]
    if len(spacings):
        s_min = float(np.min(spacings)); s_med = float(np.median(spacings)); s_max = float(np.max(spacings))
        ratio = float(s_max / s_min) if s_min > 0 else None
    else:
        s_min = s_med = s_max = None; ratio = None
    return {
        "n": n,
        "n_unique": int(len(uniq)),
        "tie_max_frac": float(np.max(counts) / n) if n else 0.0,
        "tie_frac_rows_in_repeated": float(np.sum(counts[counts > 1]) / n) if n else 0.0,
        "spacing_min": s_min,
        "spacing_median": s_med,
        "spacing_max": s_max,
        "spacing_ratio": ratio,
        "density_ratio": ratio,
        "density_flag": bool(len(uniq) >= 20 and ratio is not None and ratio > AXE_DENSITY_RATIO_FLAG),
        "control_range": float(uniq[-1] - uniq[0]) if len(uniq) else None,
        "control_min": float(uniq[0]) if len(uniq) else None,
        "control_max": float(uniq[-1]) if len(uniq) else None,
    }


def _inverse_density_weights(cs_sorted: np.ndarray, cap: float = AXE_WEIGHT_CAP_DEFAULT) -> Tuple[np.ndarray, Dict[str, Any]]:
    """Poids inverse-densité : chaque valeur unique représente son intervalle
    de Voronoï en contrôle, partagé entre ses occurrences. Moyenne des poids
    normalisée à 1, cap pour éviter qu'un point isolé en queue domine."""
    cs = np.asarray(cs_sorted, dtype=float)
    n = len(cs)
    if n == 0:
        return np.zeros(0), {"weight_min": None, "weight_max": None, "weight_cap_frac": 0.0}
    uniq, inverse, counts = np.unique(cs, return_inverse=True, return_counts=True)
    if len(uniq) < 2:
        return np.ones(n), {"weight_min": 1.0, "weight_max": 1.0, "weight_cap_frac": 0.0}
    edges = np.empty(len(uniq) + 1, dtype=float)
    edges[1:-1] = 0.5 * (uniq[:-1] + uniq[1:])
    edges[0] = uniq[0] - 0.5 * (uniq[1] - uniq[0])
    edges[-1] = uniq[-1] + 0.5 * (uniq[-1] - uniq[-2])
    widths = np.diff(edges)
    w = (widths / counts)[inverse]
    w = w / np.mean(w)
    cap_frac = 0.0
    if cap is not None and np.isfinite(cap) and cap > 0:
        cap_frac = float(np.mean(w > cap))
        w = np.minimum(w, float(cap))
        w = w / np.mean(w)
    return w, {"weight_min": float(np.min(w)), "weight_max": float(np.max(w)),
               "weight_median": float(np.median(w)), "weight_cap": float(cap) if cap else None,
               "weight_cap_frac": cap_frac}


def _uniformize_flux(fs_sorted: np.ndarray, cs_sorted: np.ndarray,
                     n_grid: Optional[int] = None) -> Tuple[np.ndarray, np.ndarray]:
    """Uniformisation explicite : moyenne par valeur unique puis interpolation
    linéaire de chaque flux sur une grille régulière du contrôle."""
    uniq, inverse, counts = np.unique(cs_sorted, return_inverse=True, return_counts=True)
    if len(uniq) < 2:
        return fs_sorted.copy(), cs_sorted.copy()
    agg = np.zeros((len(uniq), fs_sorted.shape[1]), dtype=float)
    np.add.at(agg, inverse, fs_sorted)
    agg = agg / counts[:, None]
    ng = int(n_grid) if n_grid else int(len(uniq))
    ng = max(10, ng)
    grid = np.linspace(float(uniq[0]), float(uniq[-1]), ng)
    out = np.column_stack([np.interp(grid, uniq, agg[:, j]) for j in range(agg.shape[1])]) if agg.shape[1] else np.zeros((ng, 0))
    return out, grid


def _admissible_splits(cs_sorted: np.ndarray, lo: int, hi: int, tie_safe: bool = True) -> np.ndarray:
    """Seuils admissibles. Tie-safe : jamais entre deux lignes de même valeur
    de contrôle (un seuil au milieu d'un tie sépare des lignes identiques en
    contrôle selon l'ordre arbitraire du tri)."""
    n = len(cs_sorted)
    lo = max(1, int(lo)); hi = min(n - 1, int(hi))
    if hi < lo:
        return np.zeros(0, dtype=int)
    splits = np.arange(lo, hi + 1, dtype=int)
    if tie_safe:
        left = cs_sorted[splits - 1]; right = cs_sorted[splits]
        tol = 1e-12 * np.maximum(1.0, np.abs(right))
        splits = splits[right > left + tol]
    return splits


def _profile_metrics(profile_control: Sequence[float], profile_scores: Sequence[float],
                     best_pos: int) -> Dict[str, Any]:
    """Largeurs plateau contiguës autour du pic + chute à ±0.05 en contrôle."""
    pc = np.asarray(profile_control, dtype=float)
    ps = np.asarray(profile_scores, dtype=float)
    if len(pc) == 0 or len(ps) == 0 or not (0 <= best_pos < len(ps)):
        return {"width90": None, "width95": None, "width99": None,
                "drop_pm_0p05": None, "drop_pm_0p05_rel": None, "plateau_flag": False}
    peak = float(ps[best_pos]); t0 = float(pc[best_pos])
    out: Dict[str, Any] = {"peak_score": peak, "profile_n": int(len(ps))}
    for frac in (0.90, 0.95, 0.99):
        thr = frac * peak
        a = best_pos
        while a > 0 and ps[a - 1] >= thr:
            a -= 1
        b = best_pos
        while b < len(ps) - 1 and ps[b + 1] >= thr:
            b += 1
        key = f"width{int(frac * 100)}"
        out[key] = float(pc[b] - pc[a])
        out[key + "_lo"] = float(pc[a]); out[key + "_hi"] = float(pc[b])
        above = pc[ps >= thr]
        out[key + "_global"] = float(np.max(above) - np.min(above)) if len(above) else None
    # chute à ±0.05 (unités du contrôle), interpolation du profil évalué
    order = np.argsort(pc, kind="mergesort")
    lo_v = float(np.interp(t0 - 0.05, pc[order], ps[order]))
    hi_v = float(np.interp(t0 + 0.05, pc[order], ps[order]))
    drop = float(peak - 0.5 * (lo_v + hi_v))
    out["drop_pm_0p05"] = drop
    out["drop_pm_0p05_rel"] = float(drop / peak) if peak > 0 else None
    out["drop_truncated"] = bool(t0 - 0.05 < np.min(pc) or t0 + 0.05 > np.max(pc))
    rng = float(np.max(pc) - np.min(pc)) if len(pc) else 0.0
    out["width95_rel_range"] = float(out["width95"] / rng) if rng > 0 else None
    out["width90_rel_range"] = float(out["width90"] / rng) if rng > 0 else None
    plateau = bool(
        (out["width95"] is not None and out["width95"] >= 0.10 and (out["drop_pm_0p05_rel"] or 1.0) <= 0.05)
        or ((out["width95_rel_range"] or 0.0) >= 0.05 and (out["drop_pm_0p05_rel"] or 1.0) <= 0.05)
    )
    out["plateau_flag"] = plateau
    out["plateau_level"] = "large" if plateau and (out["width95_rel_range"] or 0.0) >= 0.05 else ("modere" if plateau else "aucun")
    return out


def _weighted_mean_var(X: np.ndarray, w: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Moyenne et variance pondérées (correction fiabilité). Poids uniformes
    => moyenne et variance d'échantillon ddof=1 usuelles."""
    sw = float(np.sum(w))
    if sw <= 0 or len(X) == 0:
        return np.zeros(X.shape[1]), np.zeros(X.shape[1])
    m = (w[:, None] * X).sum(axis=0) / sw
    denom = sw - float(np.sum(w * w)) / sw
    if denom <= 0:
        return m, np.zeros(X.shape[1])
    v = (w[:, None] * (X - m[None, :]) ** 2).sum(axis=0) / denom
    return m, np.maximum(v, 0.0)


def _cohen_d_signed_at_split(flux_sorted: np.ndarray, split_idx: int,
                             weights: Optional[np.ndarray] = None) -> np.ndarray:
    """Cohen d SIGNÉ par flux au seuil split_idx : (moyenne post - moyenne pré) / s_p.

    Le signe est l'information d'inversion : d > 0 = le flux augmente après le
    seuil, d < 0 = il diminue. L'agrégation historique n'utilisait que |d|.
    weights : poids par ligne triée (inverse-densité V2.3), None = uniforme.
    """
    fs = np.asarray(flux_sorted, dtype=float)
    pre = fs[:split_idx]
    post = fs[split_idx:]
    if len(pre) < 4 or len(post) < 4 or fs.ndim != 2 or fs.shape[1] == 0:
        return np.zeros(fs.shape[1] if fs.ndim == 2 else 0, dtype=float)
    if weights is None:
        m1 = np.mean(pre, axis=0)
        m2 = np.mean(post, axis=0)
        v1 = np.var(pre, axis=0, ddof=1)
        v2 = np.var(post, axis=0, ddof=1)
    else:
        w = np.asarray(weights, dtype=float)
        m1, v1 = _weighted_mean_var(pre, w[:split_idx])
        m2, v2 = _weighted_mean_var(post, w[split_idx:])
    sp = np.sqrt(0.5 * (v1 + v2))
    return np.divide(m2 - m1, sp, out=np.zeros_like(m2 - m1, dtype=float), where=sp > 1e-12)


def _cohen_d_maxsep_at_split(
    flux_sorted: np.ndarray,
    split_idx: int,
    aggregation: str = "mean",
    topk: int = AXE_TOPK_DEFAULT,
    weights: Optional[np.ndarray] = None,
) -> float:
    """Séparation Cohen-d agrégée au seuil split_idx (défaut historique : moyenne de |d|)."""
    d = _cohen_d_signed_at_split(flux_sorted, split_idx, weights=weights)
    if d.size == 0:
        return 0.0
    return float(_aggregate_abs_d(np.abs(d), aggregation=aggregation, topk=topk))


def _signed_d_block(fs: np.ndarray, splits: np.ndarray, csum: np.ndarray, csum2: np.ndarray,
                    weights: Optional[np.ndarray] = None,
                    csum_w: Optional[np.ndarray] = None,
                    csum_w2: Optional[np.ndarray] = None) -> np.ndarray:
    """d signé pour un bloc de seuils, par sommes cumulées. fs trié par contrôle.

    Sans poids : csum/csum2 sommes de x et x^2 avec ligne zéro initiale.
    Avec poids (inverse-densité) : csum = sommes w*x, csum2 = sommes w*x^2,
    csum_w = sommes w, csum_w2 = sommes w^2. Poids uniformes => identique
    au calcul historique (vérifié en self-test).
    """
    n = fs.shape[0]
    s = np.asarray(splits, dtype=int)
    sum1 = csum[s]
    sum2 = csum[n][None, :] - sum1
    sq1 = csum2[s]
    sq2 = csum2[n][None, :] - sq1
    if weights is None:
        n1 = s.astype(float)[:, None]
        n2 = (n - s).astype(float)[:, None]
        m1 = sum1 / n1
        m2 = sum2 / n2
        v1 = np.maximum(sq1 - sum1 * m1, 0.0) / np.maximum(n1 - 1.0, 1.0)
        v2 = np.maximum(sq2 - sum2 * m2, 0.0) / np.maximum(n2 - 1.0, 1.0)
    else:
        sw1 = csum_w[s][:, None]
        sw2 = csum_w[n] - sw1
        sw21 = csum_w2[s][:, None]
        sw22 = csum_w2[n] - sw21
        m1 = sum1 / np.maximum(sw1, 1e-300)
        m2 = sum2 / np.maximum(sw2, 1e-300)
        den1 = np.maximum(sw1 - sw21 / np.maximum(sw1, 1e-300), 1e-300)
        den2 = np.maximum(sw2 - sw22 / np.maximum(sw2, 1e-300), 1e-300)
        v1 = np.maximum(sq1 - sum1 * m1, 0.0) / den1
        v2 = np.maximum(sq2 - sum2 * m2, 0.0) / den2
    sp = np.sqrt(0.5 * (v1 + v2))
    return np.divide(m2 - m1, sp, out=np.zeros_like(m2 - m1, dtype=float), where=sp > 1e-12)


def _signed_d_intervals(fs: np.ndarray, a1: np.ndarray, b1: np.ndarray,
                        a2: np.ndarray, b2: np.ndarray,
                        weights: Optional[np.ndarray] = None,
                        sp_floor_frac: float = 0.0) -> np.ndarray:
    """d signé entre intervalles [a1,b1) et [a2,b2) pour chaque candidat.
    Base du scan local adjacent V2.3. sp_floor_frac borne le dénominateur
    par une fraction de l'écart-type global du flux : sans plancher, un flux
    quasi constant dans les fenêtres locales donne des d astronomiques."""
    n, p = fs.shape
    w = np.ones(n) if weights is None else np.asarray(weights, dtype=float)
    cw = np.concatenate([[0.0], np.cumsum(w)])
    cw2 = np.concatenate([[0.0], np.cumsum(w * w)])
    cx = np.vstack([np.zeros((1, p)), np.cumsum(w[:, None] * fs, axis=0)])
    cx2 = np.vstack([np.zeros((1, p)), np.cumsum(w[:, None] * fs * fs, axis=0)])

    def stats(a: np.ndarray, b: np.ndarray):
        sw = (cw[b] - cw[a])[:, None]
        sw2 = (cw2[b] - cw2[a])[:, None]
        sx = cx[b] - cx[a]
        sx2 = cx2[b] - cx2[a]
        m = sx / np.maximum(sw, 1e-300)
        den = np.maximum(sw - sw2 / np.maximum(sw, 1e-300), 1e-300)
        v = np.maximum(sx2 - sx * m, 0.0) / den
        return m, v

    m1, v1 = stats(np.asarray(a1, dtype=int), np.asarray(b1, dtype=int))
    m2, v2 = stats(np.asarray(a2, dtype=int), np.asarray(b2, dtype=int))
    sp = np.sqrt(0.5 * (v1 + v2))
    if sp_floor_frac and sp_floor_frac > 0:
        _, v_glob = _weighted_mean_var(fs, w)
        sp = np.maximum(sp, float(sp_floor_frac) * np.sqrt(np.maximum(v_glob, 0.0))[None, :])
    return np.divide(m2 - m1, sp, out=np.zeros_like(m2 - m1, dtype=float), where=sp > 1e-12)


def _d_detail_top(fs: np.ndarray, split_idx: int, d_signed: np.ndarray, detail_top: int,
                  weights: Optional[np.ndarray] = None) -> List[Dict[str, Any]]:
    """Détail des flux dominants au seuil : d signé, moyennes pré/post, inversion de signe."""
    if d_signed.size == 0 or detail_top <= 0:
        return []
    pre = fs[:split_idx]
    post = fs[split_idx:]
    if weights is None:
        m1 = np.mean(pre, axis=0) if len(pre) else np.zeros(fs.shape[1])
        m2 = np.mean(post, axis=0) if len(post) else np.zeros(fs.shape[1])
    else:
        w = np.asarray(weights, dtype=float)
        m1 = _weighted_mean_var(pre, w[:split_idx])[0] if len(pre) else np.zeros(fs.shape[1])
        m2 = _weighted_mean_var(post, w[split_idx:])[0] if len(post) else np.zeros(fs.shape[1])
    k = min(int(detail_top), d_signed.size)
    idx = np.argsort(-np.abs(d_signed))[:k]
    out: List[Dict[str, Any]] = []
    for j in idx:
        out.append({
            "flux_index": int(j),
            "d_signed": float(d_signed[j]),
            "d_abs": float(abs(d_signed[j])),
            "pre_mean": float(m1[j]),
            "post_mean": float(m2[j]),
            "delta_mean": float(m2[j] - m1[j]),
            "direction": int(np.sign(d_signed[j])),
            "mean_sign_flip": bool(m1[j] * m2[j] < 0.0),
        })
    return out


def _v25_legacy_scan(
    flux_matrix: np.ndarray,
    control_vals: np.ndarray,
    scan_mode: str = "uniform",
    n_iter: int = 80,
    harmonic_prob: float = HARMONIC_PROB_DEFAULT,
    seed: int = 0,
    aggregation: str = "mean",
    topk: int = AXE_TOPK_DEFAULT,
    exhaustive: bool = False,
    detail_top: int = AXE_DETAIL_TOP_DEFAULT,
    min_group_frac: float = AXE_MIN_GROUP_FRAC_DEFAULT,
    return_profile: bool = False,
    tie_safe: bool = True,
    density_correction: str = AXE_DENSITY_CORRECTION_DEFAULT,
    weight_cap: float = AXE_WEIGHT_CAP_DEFAULT,
) -> Dict[str, Any]:
    """Balayage de seuils sur axe externe, en mémoire.

    scan_mode:
      - 'uniform'  : (défaut historique) échantillonnage MC uniforme des seuils.
      - 'harmonic' : (ablation explicite) guidé par fractions harmoniques.
    aggregation:
      - 'mean' : (défaut historique) moyenne de |d| sur tous les flux.
      - 'topk' : moyenne des `topk` plus grands |d| (structures sparse).
    exhaustive=True : TOUS les seuils admissibles sont évalués exactement par
      sommes cumulées (scan_mode doit alors être 'uniform' ; l'harmonique
      reste une ablation MC). Le résultat ne dépend plus de la graine.
    V2.3.0 :
      - tie_safe=True (défaut) : aucun seuil au milieu d'une valeur de
        contrôle répétée.
      - density_correction : 'inverse_density' (défaut, pondération par
        intervalle de contrôle représenté), 'uniformize' (interpolation sur
        grille régulière), 'flag' (diagnostic seul, calcul historique),
        'none' (historique sans diagnostic d'action). Le diagnostic de
        densité est toujours rapporté.
      - edge_flag si t0_pct colle à min_group_frac ou 1-min_group_frac ;
        candidate_edge_flag si t0 est le premier/dernier seuil admissible.
      - profile_metrics : width90/95/99 contiguës, drop à ±0.05, plateau.
    La sortie contient toujours le détail signé des flux dominants à t0
    (d_signed_top) et les deux scores mean/topk à t0, quelle que soit
    l'agrégation qui a sélectionné t0.
    """
    if scan_mode not in ("uniform", "harmonic"):
        raise ValueError(f"scan_mode invalide : {scan_mode!r}")
    if density_correction not in AXE_DENSITY_CORRECTIONS:
        raise ValueError(f"density_correction invalide : {density_correction!r} (attendu {AXE_DENSITY_CORRECTIONS})")
    k_eff_req = _validate_axe_aggregation(aggregation, topk)
    if exhaustive and scan_mode == "harmonic":
        raise ValueError("exhaustive=True est incompatible avec scan_mode='harmonic' (ablation MC).")
    if not (0.0 < float(min_group_frac) < 0.5):
        raise ValueError(f"min_group_frac doit être dans (0, 0.5), reçu {min_group_frac!r}")
    fm = np.asarray(flux_matrix, dtype=float)
    if fm.ndim != 2:
        raise ValueError("flux_matrix doit être 2D (lignes x flux).")
    cv = np.asarray(control_vals, dtype=float)
    if len(cv) != fm.shape[0]:
        raise ValueError("control_vals doit avoir une valeur par ligne de flux_matrix.")
    order = np.argsort(cv, kind="mergesort")
    fs = fm[order]
    cs = cv[order]
    n_original = int(fs.shape[0])
    grid_diag = _control_grid_diagnostics(cs)
    density_applied = density_correction
    if density_correction == "uniformize":
        if grid_diag["n_unique"] < 20:
            # Interpoler entre quelques valeurs discrètes inventerait des
            # lignes : repli explicite sur la pondération.
            density_applied = "inverse_density_fallback_discrete"
        else:
            fs, cs = _uniformize_flux(fs, cs)
    n, p = fs.shape
    weights: Optional[np.ndarray] = None
    weight_info: Dict[str, Any] = {"weight_min": 1.0, "weight_max": 1.0, "weight_cap_frac": 0.0}
    if density_applied.startswith("inverse_density"):
        weights, weight_info = _inverse_density_weights(cs, cap=weight_cap)
    min_grp = max(6, int(float(min_group_frac) * n))
    lo, hi = min_grp, n - min_grp
    admissible = _admissible_splits(cs, lo, hi, tie_safe=tie_safe)
    base: Dict[str, Any] = {
        "scan_mode": scan_mode,
        "aggregation": aggregation,
        "topk": int(min(k_eff_req, p)) if p else int(k_eff_req),
        "exhaustive": bool(exhaustive),
        "n": int(n),
        "n_original": n_original,
        "n_flux": int(p),
        "min_group": int(min_grp),
        "min_group_frac": float(min_group_frac),
        "tie_safe": bool(tie_safe),
        "density_correction": density_correction,
        "density_correction_applied": density_applied,
        "grid_diagnostics": grid_diag,
        "weight_info": weight_info,
    }
    if len(admissible) == 0 or p == 0:
        reason = "aucun_flux" if p == 0 else "aucun_seuil_admissible"
        return {**base, "evaluable": False, "non_evaluable_reason": reason,
                "max_separation": None, "t0_pct": None, "t0_mass_pct": None,
                "t0_control": None, "boundary_control": None,
                "pre_control_max": None, "post_control_min": None,
                "split_idx": None, "n_candidates": 0, "n_admissible": int(len(admissible)),
                "width90": None, "width95": None, "width99": None, "drop_pm_0p05": None,
                "plateau_flag": False, "score_mean_abs_at_t0": None,
                "score_topk_at_t0": None,
                "sign_summary": {"n_flux": int(p), "n_positive": 0, "n_negative": 0,
                                 "n_zero": int(p), "frac_positive": 0.0,
                                 "mean_signed_d": 0.0, "median_signed_d": 0.0},
                "edge_flag": False, "edge_side": None, "candidate_edge_flag": False,
                "profile_metrics": _profile_metrics([], [], 0), "d_signed_top": []}

    if exhaustive:
        splits = admissible
        if weights is None:
            csum = np.vstack([np.zeros((1, p)), np.cumsum(fs, axis=0)])
            csum2 = np.vstack([np.zeros((1, p)), np.cumsum(fs * fs, axis=0)])
            csum_w = csum_w2 = None
        else:
            csum = np.vstack([np.zeros((1, p)), np.cumsum(weights[:, None] * fs, axis=0)])
            csum2 = np.vstack([np.zeros((1, p)), np.cumsum(weights[:, None] * fs * fs, axis=0)])
            csum_w = np.concatenate([[0.0], np.cumsum(weights)])
            csum_w2 = np.concatenate([[0.0], np.cumsum(weights * weights)])
        scores = np.empty(len(splits), dtype=float)
        for a in range(0, len(splits), 512):
            blk = splits[a:a + 512]
            d_blk = _signed_d_block(fs, blk, csum, csum2, weights=weights,
                                    csum_w=csum_w, csum_w2=csum_w2)
            scores[a:a + len(blk)] = _aggregate_abs_d(np.abs(d_blk), aggregation=aggregation, topk=topk)
    else:
        rng = np.random.default_rng(seed)
        harmonic_fracs = np.array([1.0 / 5, 1.0 / 4, 1.0 / 3, 1.0 / 2, 2.0 / 3, 3.0 / 4, 4.0 / 5])
        cand_set = set()
        if len(admissible) <= n_iter:
            cand_set.update(int(v) for v in admissible)
        elif scan_mode == "uniform":
            cand_set.update(int(v) for v in rng.choice(admissible, size=n_iter, replace=False))
        else:
            for _ in range(n_iter):
                if rng.random() < harmonic_prob:
                    base_frac = float(rng.choice(harmonic_fracs))
                    jitter = float(rng.normal(0.0, 0.025))
                    target = int(np.clip(round((base_frac + jitter) * n), lo, hi))
                else:
                    target = int(rng.integers(lo, hi + 1))
                # snap au seuil admissible le plus proche (tie-safe)
                pos = int(np.searchsorted(admissible, target))
                cands = [admissible[q] for q in (pos - 1, pos) if 0 <= q < len(admissible)]
                cand_set.add(int(min(cands, key=lambda v: abs(int(v) - target))))
        splits = np.array(sorted(cand_set), dtype=int)
        scores = np.array([
            _cohen_d_maxsep_at_split(fs, int(idx), aggregation=aggregation, topk=topk, weights=weights)
            for idx in splits
        ], dtype=float)

    best_pos = int(np.argmax(scores))
    best_idx = int(splits[best_pos])
    best_score = float(scores[best_pos])
    profile_control = np.array([0.5 * (cs[int(s) - 1] + cs[int(s)]) for s in splits], dtype=float)
    pm = _profile_metrics(profile_control, scores, best_pos)
    pm["profile_exhaustive"] = bool(exhaustive)
    t0_pct = float(100.0 * best_idx / n)
    edge_lo = float(100.0 * min_group_frac)
    edge_flag = bool(t0_pct <= edge_lo + 1e-9 or t0_pct >= 100.0 - edge_lo - 1e-9)
    edge_side = "bas" if t0_pct <= edge_lo + 1e-9 else ("haut" if t0_pct >= 100.0 - edge_lo - 1e-9 else None)
    candidate_edge = bool(best_idx == int(admissible[0]) or best_idx == int(admissible[-1]))
    if weights is None:
        t0_mass_pct = t0_pct
    else:
        t0_mass_pct = float(100.0 * np.sum(weights[:best_idx]) / np.sum(weights))

    d_best = _cohen_d_signed_at_split(fs, best_idx, weights=weights)
    abs_best = np.abs(d_best)
    out: Dict[str, Any] = {
        **base,
        "evaluable": True, "non_evaluable_reason": None,
        "max_separation": float(best_score),
        "t0_pct": t0_pct,
        "t0_mass_pct": t0_mass_pct,
        "t0_control": float(cs[best_idx]),
        "boundary_control": float(0.5 * (cs[best_idx - 1] + cs[best_idx])),
        "pre_control_max": float(cs[best_idx - 1]),
        "post_control_min": float(cs[best_idx]),
        "split_idx": int(best_idx),
        "n_candidates": int(len(splits)),
        "n_admissible": int(len(admissible)),
        "edge_flag": edge_flag,
        "edge_side": edge_side,
        "candidate_edge_flag": candidate_edge,
        "profile_metrics": pm,
        "width90": pm.get("width90"),
        "width95": pm.get("width95"),
        "width99": pm.get("width99"),
        "drop_pm_0p05": pm.get("drop_pm_0p05"),
        "plateau_flag": pm.get("plateau_flag"),
        "score_mean_abs_at_t0": float(np.mean(abs_best)) if p else 0.0,
        "score_topk_at_t0": float(_aggregate_abs_d(abs_best, aggregation="topk", topk=topk)) if p else 0.0,
        "d_signed_top": _d_detail_top(fs, best_idx, d_best, detail_top, weights=weights),
        "sign_summary": {
            "n_flux": int(p),
            "n_positive": int(np.sum(d_best > 0)),
            "n_negative": int(np.sum(d_best < 0)),
            "n_zero": int(np.sum(d_best == 0)),
            "frac_positive": float(np.mean(d_best > 0)) if p else 0.0,
            "mean_signed_d": float(np.mean(d_best)) if p else 0.0,
            "median_signed_d": float(np.median(d_best)) if p else 0.0,
        },
    }
    if return_profile:
        out["profile_splits"] = [int(v) for v in splits]
        out["profile_scores"] = [float(v) for v in scores]
        out["profile_control"] = [float(v) for v in profile_control]
        out["profile_post_control"] = [float(cs[int(v)]) for v in splits]
    return out


def _v25_legacy_local(
    flux_matrix: np.ndarray,
    control_vals: np.ndarray,
    window_fracs: Sequence[float] = AXE_LOCAL_WINDOW_FRACS_DEFAULT,
    aggregation: str = "topk",
    topk: int = AXE_TOPK_DEFAULT,
    tie_safe: bool = True,
    density_correction: str = AXE_DENSITY_CORRECTION_DEFAULT,
    weight_cap: float = AXE_WEIGHT_CAP_DEFAULT,
    return_profile: bool = False,
    sp_floor_frac: float = 0.05,
    peaks_top: int = 5,
) -> Dict[str, Any]:
    """Scan local adjacent V2.3 : pour chaque frontière candidate, d de Cohen
    entre la fenêtre immédiatement avant et immédiatement après, à plusieurs
    échelles. Détecte les ruptures sparse/locales qu'un scan global pré/post
    dilue. Le score croît mécaniquement quand la fenêtre rétrécit : comparer
    à échelle égale, ou calibrer le max multi-échelle par nulls de même
    procédure (axe_externe le fait)."""
    if density_correction not in AXE_DENSITY_CORRECTIONS:
        raise ValueError(f"density_correction invalide : {density_correction!r}")
    _validate_axe_aggregation(aggregation, topk)
    fm = np.asarray(flux_matrix, dtype=float)
    cv = np.asarray(control_vals, dtype=float)
    order = np.argsort(cv, kind="mergesort")
    fs = fm[order]; cs = cv[order]
    grid_diag = _control_grid_diagnostics(cs)
    density_applied = density_correction
    if density_correction == "uniformize":
        if grid_diag["n_unique"] < 20:
            density_applied = "inverse_density_fallback_discrete"
        else:
            fs, cs = _uniformize_flux(fs, cs)
    n, p = fs.shape
    weights = None
    if density_applied.startswith("inverse_density"):
        weights, _ = _inverse_density_weights(cs, cap=weight_cap)
    scales: List[Dict[str, Any]] = []
    profiles: Dict[str, Any] = {}
    for wf in window_fracs:
        h = max(6, int(round(float(wf) * n)))
        if 2 * h >= n or p == 0:
            continue
        splits = _admissible_splits(cs, h, n - h, tie_safe=tie_safe)
        if len(splits) == 0:
            continue
        scores = np.empty(len(splits), dtype=float)
        ks_by = sorted({min(k, p) for k in (1, 3, 5, 10) if p})
        scores_by_topk = {k: np.empty(len(splits), dtype=float) for k in ks_by}
        for a in range(0, len(splits), 512):
            blk = splits[a:a + 512]
            d_blk = _signed_d_intervals(fs, blk - h, blk, blk, blk + h, weights=weights,
                                        sp_floor_frac=sp_floor_frac)
            abs_blk = np.abs(d_blk)
            scores[a:a + len(blk)] = _aggregate_abs_d(abs_blk, aggregation=aggregation, topk=topk)
            if ks_by:
                srt = -np.sort(-abs_blk, axis=1)
                cmean = np.cumsum(srt, axis=1) / np.arange(1, p + 1)[None, :]
                for k in ks_by:
                    scores_by_topk[k][a:a + len(blk)] = cmean[:, k - 1]
        best_pos = int(np.argmax(scores)); best_idx = int(splits[best_pos])
        boundary = float(0.5 * (cs[best_idx - 1] + cs[best_idx]))
        d_best = _signed_d_intervals(fs, np.array([best_idx - h]), np.array([best_idx]),
                                     np.array([best_idx]), np.array([best_idx + h]), weights=weights,
                                     sp_floor_frac=sp_floor_frac)[0]
        by_topk = {}
        for k, sc_k in scores_by_topk.items():
            q = int(np.argmax(sc_k)); s_k = int(splits[q])
            by_topk[str(k)] = {"score": float(sc_k[q]), "split_idx": s_k,
                               "boundary_control": float(0.5 * (cs[s_k - 1] + cs[s_k]))}
        peaks = []
        if peaks_top and peaks_top > 0:
            min_dist = max(5, h // 2)
            for q in np.argsort(-scores):
                s_q = int(splits[int(q)])
                if all(abs(s_q - pk["split_idx"]) >= min_dist for pk in peaks):
                    peaks.append({"score": float(scores[int(q)]), "split_idx": s_q,
                                  "boundary_control": float(0.5 * (cs[s_q - 1] + cs[s_q])),
                                  "t0_pct": float(100.0 * s_q / n)})
                if len(peaks) >= int(peaks_top):
                    break
        top_idx = np.argsort(-np.abs(d_best))[:min(10, p)]
        entry = {
            "window_frac": float(wf), "window_n": int(h),
            "score": float(scores[best_pos]),
            "t0_control": float(cs[best_idx]), "boundary_control": boundary,
            "split_idx": best_idx, "t0_pct": float(100.0 * best_idx / n),
            "candidate_edge_flag": bool(best_idx == int(splits[0]) or best_idx == int(splits[-1])),
            "n_candidates": int(len(splits)),
            "top_flux_indices": [int(j) for j in top_idx],
            "top_d_signed": [float(d_best[j]) for j in top_idx],
            "by_topk": by_topk,
            "peaks": peaks,
        }
        scales.append(entry)
        if return_profile:
            profiles[str(wf)] = {
                "boundary_control": [float(0.5 * (cs[int(s) - 1] + cs[int(s)])) for s in splits],
                "scores": [float(v) for v in scores],
            }
    best = max(scales, key=lambda e: e["score"]) if scales else None
    out: Dict[str, Any] = {
        "mode": "local_adjacent_multiscale",
        "aggregation": aggregation, "topk": int(topk), "tie_safe": bool(tie_safe),
        "density_correction": density_correction,
        "density_correction_applied": density_applied,
        "grid_diagnostics": grid_diag,
        "sp_floor_frac": float(sp_floor_frac),
        "n": int(n), "n_flux": int(p),
        "scales": scales,
        "best_overall": best,
        "evaluable": bool(best),
        "non_evaluable_reason": None if best else "aucune_echelle_admissible",
        "max_separation": float(best["score"]) if best else None,
        "t0_control": best["t0_control"] if best else None,
        "boundary_control": best["boundary_control"] if best else None,
    }
    if return_profile:
        out["profiles"] = profiles
    return out


def _smooth_matrix(X: np.ndarray, window: int = 31) -> np.ndarray:
    """Lissage Savitzky-Golay colonne par colonne (fenêtre impaire adaptée)."""
    X = np.asarray(X, dtype=float)
    n = X.shape[0]
    if n < 7 or X.shape[1] == 0:
        return X.copy()
    w = int(window)
    if w % 2 == 0:
        w += 1
    w = min(w, n if n % 2 == 1 else n - 1)
    if w < 5:
        return X.copy()
    poly = min(3, w - 2)
    return np.column_stack([sp_signal.savgol_filter(X[:, j], w, poly, mode="interp")
                            for j in range(X.shape[1])])


def flux_hygiene(
    flux_matrix: np.ndarray,
    control_vals: np.ndarray,
    flux_names: Optional[Sequence[str]] = None,
    jump_z: float = 20.0,
    jump_iqr: float = 0.5,
    spike_z: float = 20.0,
    spike_iqr: float = 1.0,
) -> Dict[str, Any]:
    """Hygiène flux V2.3 : sauts discontinus et spikes isolés en contrôle.

    Agrège par médiane sur valeurs uniques du contrôle, puis pour chaque flux :
    plus grand saut entre points voisins (z robuste sur les diffs et ratio à
    l'IQR du flux), plus grand spike isolé (écart à la moyenne des voisins).
    Attrape les corruptions type gap N=14 et spikes fidelity sans flagger une
    transition franche mais continue, dont les diffs voisins restent du même
    ordre que les diffs typiques du flux.
    """
    fm = np.asarray(flux_matrix, dtype=float)
    cv = np.asarray(control_vals, dtype=float)
    if fm.ndim != 2:
        raise ValueError("flux_matrix doit être 2D.")
    n, p = fm.shape
    names = list(flux_names) if flux_names is not None else [f"flux_{j}" for j in range(p)]
    order = np.argsort(cv, kind="mergesort")
    fs = fm[order]; cs = cv[order]
    uniq, inverse, counts = np.unique(cs, return_inverse=True, return_counts=True)
    # médiane par valeur unique (robuste aux doublons)
    agg = np.zeros((len(uniq), p), dtype=float)
    starts = np.concatenate([[0], np.cumsum(counts)])
    for i in range(len(uniq)):
        agg[i] = np.median(fs[starts[i]:starts[i + 1]], axis=0)
    flagged: List[Dict[str, Any]] = []
    for j in range(p):
        y = agg[:, j]
        finite = np.isfinite(y)
        entry: Dict[str, Any] = {"flux": names[j] if j < len(names) else f"flux_{j}",
                                 "flux_index": int(j), "reasons": []}
        if not np.all(finite):
            entry["reasons"].append("non_fini")
            entry["n_nonfinite_unique"] = int(np.sum(~finite))
        yf = y[finite]; xf = uniq[finite]
        if len(yf) < 5:
            if entry["reasons"]:
                flagged.append(entry)
            continue
        iqr = float(np.quantile(yf, 0.75) - np.quantile(yf, 0.25))
        scale = iqr if iqr > 0 else float(np.std(yf))
        if scale <= 1e-300:
            entry["reasons"].append("constant")
            flagged.append(entry)
            continue
        diffs = np.diff(yf)
        med_d = float(np.median(diffs))
        mad_d = float(np.median(np.abs(diffs - med_d)))
        diff_scale = 1.4826 * mad_d
        if diff_scale <= 1e-300:
            diff_scale = float(np.quantile(np.abs(diffs - med_d), 0.75))
        diff_scale = max(diff_scale, 1e-12 * scale, 1e-300)
        k = int(np.argmax(np.abs(diffs))) if len(diffs) else 0
        jump_abs = float(abs(diffs[k])) if len(diffs) else 0.0
        jump_zscore = float(min(abs(diffs[k] - med_d) / diff_scale, 1e6)) if len(diffs) else 0.0
        entry.update({
            "jump_abs": jump_abs,
            "jump_z_robust": jump_zscore,
            "jump_iqr_ratio": float(jump_abs / scale),
            "jump_at_control": float(xf[k + 1]) if len(diffs) else None,
            "jump_from": float(yf[k]) if len(diffs) else None,
            "jump_to": float(yf[k + 1]) if len(diffs) else None,
        })
        if jump_zscore > jump_z and jump_abs / scale > jump_iqr:
            entry["reasons"].append("saut_discontinu")
        if len(yf) >= 5:
            dev = yf[1:-1] - 0.5 * (yf[:-2] + yf[2:])
            med_dev = float(np.median(dev))
            mad_dev = float(np.median(np.abs(dev - med_dev)))
            dev_scale = 1.4826 * mad_dev
            if dev_scale <= 1e-300:
                dev_scale = float(np.quantile(np.abs(dev - med_dev), 0.75))
            dev_scale = max(dev_scale, 1e-12 * scale, 1e-300)
            q = int(np.argmax(np.abs(dev)))
            spike_abs = float(abs(dev[q]))
            spike_zscore = float(min(abs(dev[q] - med_dev) / dev_scale, 1e6))
            entry.update({
                "spike_abs": spike_abs,
                "spike_z_robust": spike_zscore,
                "spike_iqr_ratio": float(spike_abs / scale),
                "spike_at_control": float(xf[q + 1]),
                "spike_value": float(yf[q + 1]),
            })
            if spike_zscore > spike_z and spike_abs / scale > spike_iqr:
                entry["reasons"].append("spike_isole")
        # hints nommés : fidelity/gap doivent en plus rester bornés/cohérents
        lname = str(entry["flux"]).lower()
        if ("fidelity" in lname or "chif" in lname) and scale > 0:
            ratio = float(np.max(np.abs(yf)) / (np.median(np.abs(yf)) + 1e-300))
            entry["max_over_median_abs"] = ratio
            if ratio > 100.0 and "spike_isole" not in entry["reasons"] and "saut_discontinu" not in entry["reasons"]:
                entry["reasons"].append("fidelity_ratio_extreme")
        if entry["reasons"]:
            entry["severity"] = float(max(entry.get("jump_z_robust", 0.0),
                                          entry.get("spike_z_robust", 0.0)))
            flagged.append(entry)
    flagged.sort(key=lambda e: -e.get("severity", 0.0))
    dup_frac = float(1.0 - len(uniq) / n) if n else 0.0
    return {
        "n_flux": int(p), "n_rows": int(n), "n_unique_control": int(len(uniq)),
        "duplicate_control_frac": dup_frac,
        "pooled_warning": bool(dup_frac > 0.05),
        "pooled_note": ("Contrôle dupliqué (slices poolées) : l'agrégation par médiane "
                        "peut créer des sauts artificiels ; hygiène à lire par slice."
                        if dup_frac > 0.05 else None),
        "n_flagged": int(len(flagged)),
        "flagged": flagged,
        "thresholds": {"jump_z": jump_z, "jump_iqr": jump_iqr,
                       "spike_z": spike_z, "spike_iqr": spike_iqr},
    }


def _verdict_8993(real: Optional[float], nulls: Sequence[float], floor: float = 0.07) -> Tuple[str, Optional[Dict[str, Any]]]:
    if real is None:
        return "NON_EVALUABLE", None
    if not nulls:
        return "indéterminé", None
    arr = np.asarray(nulls, dtype=float)
    pct_under = float(np.mean((real - arr) > floor))
    p95 = float(np.quantile(arr, 0.95))
    med = float(np.median(arr))
    rank = int(1 + np.sum(arr < real))
    if real > p95 and pct_under >= 0.95:
        v = "SOLIDE"
    elif real > med and pct_under >= 0.50:
        v = "FRAGILE"
    else:
        v = "NON"
    return v, {
        "p95": p95,
        "mediane": med,
        "pct_sous_plancher": pct_under,
        "rang": rank,
        "n_nuls": int(len(arr)),
    }


def _load_table(path: Union[str, pathlib.Path]) -> Tuple[List[str], np.ndarray]:
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    if len(rows) < 2:
        raise ValueError("CSV trop court.")
    header = rows[0]
    mat = np.asarray([[float(v) for v in r] for r in rows[1:] if r], dtype=float)
    if not np.all(np.isfinite(mat)):
        raise ValueError("Valeurs non finies dans le tableau axe externe.")
    return header, mat


def _permute_rows_null(
    n: int, rng: np.random.Generator, null_mode: str, block_len: Optional[int] = None
) -> np.ndarray:
    """Génère un indice de permutation respectant le mode nul choisi."""
    if null_mode == "permute":
        return rng.permutation(n)
    if null_mode == "circular_shift":
        shift = int(rng.integers(1, max(2, n)))
        return np.roll(np.arange(n, dtype=int), shift)
    if null_mode == "block_permute":
        bl = int(block_len) if block_len is not None else max(4, int(round(math.sqrt(n))))
        blocks = [np.arange(i, min(n, i + bl), dtype=int) for i in range(0, n, bl)]
        order = rng.permutation(len(blocks))
        return np.concatenate([blocks[k] for k in order])
    raise ValueError(f"null_mode inconnu : {null_mode!r}")


def v25_unique_fluxes(matrix):
    """Copies numériques exactes uniquement ; les données d'origine ne sont pas écrasées."""
    a=np.asarray(matrix,float)
    if a.ndim!=2 or not np.isfinite(a).all():raise ValueError("Matrice finie 2D requise")
    keep=[];groups=[]
    for j in range(a.shape[1]):
        found=next((k for k,i in enumerate(keep) if np.array_equal(a[:,i],a[:,j])),None)
        if found is None:keep.append(j);groups.append([j])
        else:groups[found].append(j)
    return a[:,keep],keep,groups


def scan_threshold_maxsep(flux_matrix,control_vals,*args,**kwargs):
    f,k,g=v25_unique_fluxes(flux_matrix)
    c=np.asarray(control_vals,float)
    if not np.isfinite(c).all(): raise ValueError("Contrôle non fini")
    out=_v25_legacy_scan(f,c,*args,**kwargs)
    out.update(duplicate_groups=g,retained_original_flux_indices=k)
    for d in out.get("d_signed_top",[]):d["flux_index"]=k[int(d["flux_index"])]
    return out


def scan_threshold_local(flux_matrix,control_vals,*args,**kwargs):
    f,k,g=v25_unique_fluxes(flux_matrix)
    c=np.asarray(control_vals,float)
    if not np.isfinite(c).all():raise ValueError("Contrôle non fini")
    out=_v25_legacy_local(f,c,*args,**kwargs)
    out.update(duplicate_groups=g,retained_original_flux_indices=k)
    # best_overall is the same dict object as one of scales; map it only once.
    for d in out.get("scales",[]):d["top_flux_indices"]=[k[int(i)] for i in d["top_flux_indices"]]
    return out


def v25_group_control(ctrl,flux):
    """Nul lisse : moyenne de niveau, somme dans un ordre canonique.
    L'incertitude intra-niveau est hors modèle ; pas de réplication inventée.
    """
    c=np.asarray(ctrl,float);f=np.asarray(flux,float)
    if not np.isfinite(c).all() or not np.isfinite(f).all():raise ValueError("Valeurs non finies")
    ux,inv,counts=np.unique(c,return_inverse=True,return_counts=True)
    g=np.array([np.mean(np.sort(f[inv==i],axis=0),axis=0) for i in range(len(ux))])
    return ux,g,{"n_rows":len(c),"n_levels":len(ux),"counts":counts.tolist(),
                  "status":"grouped_level_mean" if len(c)!=len(ux) else "unique_levels",
                  "within_level_variance_not_modelled":True}


@lru_cache(maxsize=8)
def _v25_smoothing_weights(control_tuple,bandwidth_frac):
    c=np.asarray(control_tuple,float);z=(c-c.min())/np.ptp(c)
    dx=z[None,:]-z[:,None]
    w=np.exp(-0.5*(dx/bandwidth_frac)**2)
    s0=w.sum(1);s1=(w*dx).sum(1);s2=(w*dx*dx).sum(1)
    den=s0*s2-s1*s1
    W=np.divide(w*(s2[:,None]-dx*s1[:,None]),den[:,None],
                out=w/s0[:,None],where=den[:,None]>np.finfo(float).eps*s0[:,None]*np.maximum(s2[:,None],np.finfo(float).tiny))
    W.setflags(write=False);return W


def v25_physical_smooth(flux,control,bandwidth_frac=0.18):
    """Régression locale linéaire gaussienne sur coordonnées physiques.
    Pour grands tableaux, calcule ligne à ligne afin de borner la mémoire.
    Le cache ne contient que les coordonnées et poids, jamais les flux.
    """
    f=np.asarray(flux,float);c=np.asarray(control,float)
    if not 0<bandwidth_frac<=1:raise ValueError("bandwidth_frac invalide")
    if len(c)<4 or np.ptp(c)<=0:return f.copy()
    if len(c)<=512:return _v25_smoothing_weights(tuple(c),float(bandwidth_frac))@f
    z=(c-c.min())/np.ptp(c);out=np.empty_like(f)
    for i,v in enumerate(z):
        dx=z-v;w=np.exp(-0.5*(dx/bandwidth_frac)**2)
        s0=w.sum();s1=w@dx;s2=w@(dx*dx);den=s0*s2-s1*s1
        ww=w*(s2-dx*s1)/den if den>np.finfo(float).eps*s0*max(s2,np.finfo(float).tiny) else w/s0
        out[i]=ww@f
    return out


def smooth_surrogate_matrix(flux_matrix,control_vals,rng,method="block",smooth_window=31,
                            block_len=None,residualize=False,bandwidth_frac=0.18,block_frac=0.15):
    """Nul exploratoire à largeur physique fixe. Ties agrégés avant cet appel.
    Bloc : résidu interpolé et rééchantillonné en intervalles de largeur fixe.
    Phase : grille uniforme interpolée, Fourier, retour vers contrôle original.
    Ne garantit ni marginales ni covariance exactes. smooth_window/block_len historiques
    ne sont plus utilisés : préférer bandwidth_frac et block_frac.
    """
    if method not in ("block","phase","circular_shift"):raise ValueError("mode nul inconnu")
    if not 0<block_frac<=1:raise ValueError("block_frac invalide")
    f=np.asarray(flux_matrix,float);c=np.asarray(control_vals,float)
    order=np.argsort(c);fs=f[order];cs=c[order];n=len(cs)
    if n<4 or np.ptp(cs)==0:return f.copy()
    if np.any(np.diff(cs)<=0):raise ValueError("Nul lisse: niveaux distincts requis")
    z=(cs-cs[0])/np.ptp(cs);trend=v25_physical_smooth(fs,cs,bandwidth_frac);resid=fs-trend
    if method=="phase":
        grid=np.linspace(0,1,n)
        R=np.column_stack([np.interp(grid,z,resid[:,j]) for j in range(resid.shape[1])])
        F=np.fft.rfft(R,axis=0)
        phase=np.exp(1j*rng.uniform(0,2*np.pi,F.shape));phase[0]=1
        if n%2==0:phase[-1]=np.where(rng.random(F.shape[1])<0.5,-1,1)
        rr=np.fft.irfft(F*phase,n=n,axis=0)
        rs=np.column_stack([np.interp(z,grid,rr[:,j]) for j in range(rr.shape[1])])
    else:
        if method=="circular_shift":src=(z+rng.uniform())%1
        else:
            blocks=np.minimum(np.floor(z/block_frac).astype(int),int(np.ceil(1/block_frac))-1)
            starts=rng.uniform(0,1,size=int(blocks.max())+1)
            src=(starts[blocks]+z-blocks*block_frac)%1
        # periodic interpolation with a well-defined endpoints convention,
        # average endpoint residuals before wrapping rather than duplicate x=0.
        rz=z[:-1];rv=resid[:-1].copy();rv[0]=(resid[0]+resid[-1])/2
        rs=np.column_stack([np.interp(src,rz,rv[:,j],period=1.0) for j in range(rv.shape[1])])
    s=trend+rs
    if residualize:s=s-v25_physical_smooth(s,cs,bandwidth_frac)
    out=np.empty_like(s);out[order]=s
    return out


def axe_externe(
    csv_or_table: Union[str, pathlib.Path, Tuple[List[str], np.ndarray]],
    control: str,
    seed: int = 0,
    n_nulls: int = 200,
    scan_mode: str = "uniform",
    null_mode: str = "smooth_surrogate",
    compare_harmonic: bool = False,
    rotations: bool = False,
    n_iter: int = 80,
    aggregation: str = "mean",
    topk: int = AXE_TOPK_DEFAULT,
    exhaustive: bool = False,
    detail_top: int = AXE_DETAIL_TOP_DEFAULT,
    min_group_frac: float = AXE_MIN_GROUP_FRAC_DEFAULT,
    tie_safe: bool = True,
    density_correction: str = AXE_DENSITY_CORRECTION_DEFAULT,
    local_scan: bool = True,
    hygiene: bool = True,
    surrogate_residualize: bool = False,
    bandwidth_frac: float = 0.18,
    block_frac: float = 0.15,
    jobs: int = 1,
) -> Dict[str, Any]:
    """Détection de rupture sur axe externe 100 % EN MÉMOIRE (zéro fichier disque).

    V2.2.0 : aggregation='topk', exhaustive=True, détail signé des flux
    dominants à t0.
    V2.3.0 : tie_safe, garde densité de grille (inverse_density par défaut),
    edge_flag, métriques plateau, scan local adjacent multi-échelle calibré
    par les mêmes nulls, hygiène flux du contrôle principal, nulls surrogate
    lisses.

    null_mode:
      - 'permute'        : permutation i.i.d. des lignes entières (null894 strict)
      - 'circular_shift' : décalage circulaire préservant l'autocorrélation
      - 'block_permute'  : permutation par blocs préservant la structure locale
      - 'smooth_surrogate'       : tendance lisse conservée, résidu en blocs
                                   circulaires conjoints (sans rupture alignée)
      - 'smooth_surrogate_phase' : idem, résidu en randomisation de phase
    surrogate_residualize=True : les surrogates sont re-résidualisés avant
    scan (procédure phase 3 pour un score résiduel observé ; dans ce cas la
    matrice fournie doit être la matrice brute, et le score réel rapporté
    reste celui de la matrice fournie).
    Avec `rotations=True`, applique la correction FDR Benjamini-Hochberg.
    """
    if isinstance(jobs, bool) or not isinstance(jobs, int) or jobs < 1:
        raise ValueError("jobs entier positif requis")
    null_modes = ("permute", "circular_shift", "block_permute",
                  "smooth_surrogate", "smooth_surrogate_phase")
    if null_mode not in null_modes:
        raise ValueError(f"null_mode invalide : {null_mode!r} (attendu {null_modes})")
    if density_correction not in AXE_DENSITY_CORRECTIONS:
        raise ValueError(f"density_correction invalide : {density_correction!r}")
    if surrogate_residualize and not null_mode.startswith("smooth_surrogate"):
        raise ValueError("Résidualisation uniquement pour nul lisse, même filtre réel/nul")
    t0 = time.perf_counter()
    if isinstance(csv_or_table, tuple):
        header, mat = csv_or_table
        src_label = "<in-memory>"
    else:
        header, mat = _load_table(csv_or_table)
        src_label = str(csv_or_table)
    mat = np.asarray(mat, dtype=float)
    if header.count(control) != 1 or len(set(header)) != len(header) or mat.ndim!=2 or mat.shape[1]!=len(header):
        raise ValueError("En-tête unique, contrôle et matrice alignés requis")
    if not np.isfinite(mat).all(): raise ValueError("Valeurs non finies: refus sans compaction")

    controls = [control] + ([c for c in header if c != control] if rotations else [])
    results: Dict[str, Any] = {}
    hygiene_principal: Optional[Dict[str, Any]] = None
    for ctrl in controls:
        c_idx = header.index(ctrl)
        f_idx = [i for i in range(len(header)) if i != c_idx]
        ctrl_vec = mat[:, c_idx]
        flux_mat = mat[:, f_idx]
        flux_names = [header[i] for i in f_idx]
        if hygiene and ctrl == control:
            hygiene_principal = flux_hygiene(flux_mat, ctrl_vec, flux_names)
        flux_mat, keep, dups=v25_unique_fluxes(flux_mat)
        duplicate_names=[[flux_names[i] for i in g] for g in dups]
        flux_names=[flux_names[i] for i in keep]
        grouping=None
        if null_mode.startswith("smooth_surrogate"):
            # Pooling replicates cannot invent an admissible split if the raw
            # measurement support failed the original minimum group rule.
            n_raw=len(ctrl_vec); lo_raw=max(6,int(min_group_frac*n_raw))
            raw_splits=_admissible_splits(np.sort(ctrl_vec),lo_raw,n_raw-lo_raw,tie_safe=tie_safe)
            if len(raw_splits)==0:
                grouping={"status":"raw_control_no_admissible_split","n_rows":n_raw,
                          "n_levels":int(len(np.unique(ctrl_vec))),"grouping_not_applied":True}
            else:
                ctrl_vec,flux_mat,grouping=v25_group_control(ctrl_vec,flux_mat)
        observed_mat=flux_mat-v25_physical_smooth(flux_mat,ctrl_vec,bandwidth_frac) if surrogate_residualize else flux_mat

        def _null_matrix(rng_n: np.random.Generator) -> np.ndarray:
            if null_mode.startswith("smooth_surrogate"):
                method = "phase" if null_mode.endswith("_phase") else "block"
                return smooth_surrogate_matrix(
                    flux_mat, ctrl_vec, rng_n, method=method,
                    residualize=bool(surrogate_residualize),
                    bandwidth_frac=bandwidth_frac,block_frac=block_frac)
            perm = _permute_rows_null(len(flux_mat), rng_n, null_mode=null_mode)
            return flux_mat[perm]

        def _eval_mode(mode_name: str) -> Dict[str, Any]:
            exh = bool(exhaustive and mode_name == "uniform")
            scan_kw = dict(aggregation=aggregation, topk=topk, exhaustive=exh,
                           detail_top=detail_top, min_group_frac=min_group_frac,
                           tie_safe=tie_safe, density_correction=density_correction)
            real_res = scan_threshold_maxsep(observed_mat, ctrl_vec, scan_mode=mode_name,
                                             n_iter=n_iter, seed=seed, **scan_kw)
            real = real_res["max_separation"]
            local_real = None
            if local_scan:
                local_real = scan_threshold_local(
                    observed_mat, ctrl_vec, aggregation=aggregation, topk=topk,
                    tie_safe=tie_safe, density_correction=density_correction)
                for entry in local_real.get("scales", []):
                    entry["top_fluxes"] = [flux_names[j] for j in entry.get("top_flux_indices", [])]
                if local_real.get("best_overall"):
                    bo = local_real["best_overall"]
                    bo["top_fluxes"] = [flux_names[j] for j in bo.get("top_flux_indices", [])]
            null_scores: List[float] = []
            null_local_scores: List[float] = []
            if real is not None:
                def _one_null(s):
                    rng_n = np.random.default_rng(s)
                    null_mat = _null_matrix(rng_n)
                    nr = scan_threshold_maxsep(null_mat, ctrl_vec, scan_mode=mode_name,
                                               n_iter=n_iter, seed=s,
                                               **{**scan_kw, "detail_top": 0})
                    local_value = None
                    if local_scan:
                        nl = scan_threshold_local(
                            null_mat, ctrl_vec, aggregation=aggregation, topk=topk,
                            tie_safe=tie_safe, density_correction=density_correction)
                        local_value = nl["max_separation"]
                    return nr["max_separation"], local_value
                seeds = range(seed, seed + n_nulls)
                if jobs == 1:
                    pairs = list(map(_one_null, seeds))
                else:
                    with ThreadPoolExecutor(max_workers=jobs) as pool:
                        pairs = list(pool.map(_one_null, seeds))
                null_scores.extend(float(x) for x, _ in pairs if x is not None)
                null_local_scores.extend(float(y) for _, y in pairs if y is not None)
            verdict, stats = _verdict_8993(real, null_scores)
            w = (float(np.mean([1.0 if nv < real else 0.0 for nv in null_scores]))
                 if real is not None and null_scores else None)
            p_emp = (float((1 + sum(1 for nv in null_scores if nv >= real)) / (len(null_scores) + 1))
                     if real is not None and null_scores else None)
            top_fluxes = []
            for det in real_res.get("d_signed_top", []):
                j = int(det["flux_index"])
                top_fluxes.append({"flux": flux_names[j] if 0 <= j < len(flux_names) else str(j),
                                   **{kk: det[kk] for kk in ("d_signed", "d_abs", "pre_mean", "post_mean",
                                                             "delta_mean", "direction", "mean_sign_flip")}})
            out: Dict[str, Any] = {
                "scan_mode": mode_name,
                "null_mode": null_mode,
                "aggregation": aggregation,
                "topk": real_res.get("topk"),
                "exhaustive": bool(real_res.get("exhaustive", False)),
                "tie_safe": bool(tie_safe),
                "density_correction": density_correction,
                "density_correction_applied": real_res.get("density_correction_applied"),
                "grid_diagnostics": real_res.get("grid_diagnostics"),
                "evaluable": bool(real_res.get("evaluable", real is not None)),
                "non_evaluable_reason": real_res.get("non_evaluable_reason"),
                "maxsep_reel": real,
                "t0_pct": real_res["t0_pct"],
                "t0_mass_pct": real_res.get("t0_mass_pct"),
                "t0_control": real_res["t0_control"],
                "boundary_control": real_res.get("boundary_control"),
                "pre_control_max": real_res.get("pre_control_max"),
                "post_control_min": real_res.get("post_control_min"),
                "split_idx": real_res.get("split_idx"),
                "n_candidates": real_res.get("n_candidates"),
                "n_admissible": real_res.get("n_admissible"),
                "edge_flag": real_res.get("edge_flag"),
                "edge_side": real_res.get("edge_side"),
                "candidate_edge_flag": real_res.get("candidate_edge_flag"),
                "profile_metrics": real_res.get("profile_metrics"),
                "width90": real_res.get("width90"),
                "width95": real_res.get("width95"),
                "drop_pm_0p05": real_res.get("drop_pm_0p05"),
                "plateau_flag": real_res.get("plateau_flag"),
                "score_mean_abs_at_t0": real_res.get("score_mean_abs_at_t0"),
                "score_topk_at_t0": real_res.get("score_topk_at_t0"),
                "top_fluxes": top_fluxes,
                "sign_summary": real_res.get("sign_summary"),
                "verdict": verdict,
                "stats": stats,
                "p_empirique_sup": p_emp,
                "poids_evidence": w,
                "controle_jamais_analyse": True,
                "copies_exactes_par_groupe":duplicate_names,
                "grouping":grouping,
                "nul_exploratoire": True,
                "residualize_real_and_null":bool(surrogate_residualize),
                "bandwidth_frac_physical":bandwidth_frac if null_mode.startswith("smooth_surrogate") else None,
                "block_frac_physical":block_frac if null_mode.startswith("smooth_surrogate") else None,
            }
            if local_scan and local_real is not None:
                lverdict, lstats = _verdict_8993(local_real["max_separation"], null_local_scores)
                out["local_scan"] = {
                    **local_real,
                    "verdict": lverdict,
                    "stats": lstats,
                    "p_empirique_sup": (float(
                        (1 + sum(1 for nv in null_local_scores if nv >= local_real["max_separation"]))
                        / (len(null_local_scores) + 1))
                        if local_real["max_separation"] is not None and null_local_scores else None),
                }
            return out

        res_main = _eval_mode(scan_mode)
        if compare_harmonic:
            alt = "harmonic" if scan_mode == "uniform" else "uniform"
            res_main["ablation_comparative"] = _eval_mode(alt)
        results[ctrl] = res_main

    if len(controls) > 1:
        eval_controls = [c for c in controls if results[c]["p_empirique_sup"] is not None]
        qvals = benjamini_hochberg([results[c]["p_empirique_sup"] for c in eval_controls])
        for c in controls:
            results[c]["q_bh"] = None
        for c, qv in zip(eval_controls, qvals):
            results[c]["q_bh"] = float(qv)

    return {
        "mode": "axe-externe-memoire",
        "version": VERSION,
        "source": src_label,
        "controle_principal": control,
        "scan_mode_defaut": scan_mode,
        "aggregation": aggregation,
        "topk": int(topk),
        "exhaustive": bool(exhaustive),
        "min_group_frac": float(min_group_frac),
        "tie_safe": bool(tie_safe),
        "density_correction": density_correction,
        "local_scan": bool(local_scan),
        "null_mode": null_mode,
        "rotations": bool(rotations),
        "n_nuls_par_controle": int(n_nulls),
        "hygiene_principal": hygiene_principal,
        "ecritures_disque_temporaires": 0,
        "duree_s": round(time.perf_counter() - t0, 4),
        "resultats": results,
    }


def v25_group_balanced_scan(flux_matrix,control_vals,groups):
    """Score descriptif : moyenne |Cohen d| au sein de chaque groupe physique,
    puis poids égaux entre groupes d'observables. Aucun p postulé.
    Copie exacte attribuée au même groupe uniquement; conflit explicite.
    """
    f,k,dups=v25_unique_fluxes(flux_matrix); c=np.asarray(control_vals,float)
    if len(groups)!=np.asarray(flux_matrix).shape[1]:raise ValueError("un nom par flux requis")
    if any(len({groups[i] for i in g})>1 for g in dups):raise ValueError("copie exacte assignée à plusieurs groupes")
    g=[groups[i] for i in k]; unique=list(dict.fromkeys(g))
    per=[_v25_legacy_scan(f[:,[i]],c,exhaustive=True,return_profile=True,detail_top=0) for i in range(f.shape[1])]
    if not per or not per[0].get("evaluable"):return {"status":"non_evaluable"}
    p0=per[0]["profile_splits"]
    if any(r.get("profile_splits")!=p0 for r in per):raise RuntimeError("grilles non alignées")
    m=np.array([r["profile_scores"] for r in per])
    gs=np.array([np.mean(m[np.array(g)==v],axis=0) for v in unique])
    score=gs.mean(0);i=int(np.argmax(score))
    return {"status":"descriptive_not_calibrated","groups":unique,"copies":dups,
            "t0_boundary":per[0]["profile_control"][i],"t0_control":per[0]["profile_post_control"][i],
            "maxsep":float(score[i]),"scores_by_group":{str(v):float(gs[j,i]) for j,v in enumerate(unique)}}


def v25_isolated_axis_resolution(names,table,control,resolutions,**kwargs):
    """Masques d'éligibilité explicites pour les résolutions connues, sans modifier
    la matrice brute. Le contrôle est conservé uniquement si résolvable.
    """
    a=np.asarray(table,float);outmask={};keep=[]
    for i,lab in enumerate(names):
        info=prepare_series_with_continuity(a[:,i],min_len=20,resolution=resolutions.get(lab))
        outmask[lab]={"status":info["status"],"contract":info["resolution_contract"]}
        if info["status"]=="ok":keep.append(i)
    if names.index(control) not in keep or len(keep)<2:
        return {"status":"non_evaluable_resolution","resolutions":outmask,
                "n_flux_eligible":sum(i!=names.index(control) for i in keep),"resultats":{}}
    r=axe_externe(([names[i] for i in keep],a[:,keep]),control,**kwargs)
    r["resolutions"]=outmask;r["status"]="ok"
    return r
# === END TLOG 06 AXES_MULTI_FLUX ===

# === BEGIN TLOG 07A EXTENSIONS_EXPERIMENTALES ===
def s17_joint_table(shape,train_counts,test_counts,alpha=0.5):
    import numpy as np
    import itertools
    import math
    if len(shape)!=4 or any(type(k) is not int or k<2 or k>8 for k in shape):
        raise ValueError("shape doit comporter quatre cardinalités entières de 2 à 8")
    cells=math.prod(shape)
    if cells>4096:raise ValueError("support supérieur à 4096 cellules")
    if not isinstance(alpha,(int,float)) or isinstance(alpha,bool) or not math.isfinite(alpha) or alpha<=0:
        raise ValueError("alpha strictement positif fini requis")
    def parse(values):
        a=np.asarray(values)
        if a.size!=cells or a.dtype.kind not in "iuf" or not np.isfinite(a).all() or np.any(a<0) or np.any(a!=np.floor(a)):
            raise ValueError("comptages entiers non négatifs dans le support déclaré")
        a=a.astype(float).reshape(-1)
        if not 0<a.sum()<=2**53 or np.any(a>2**53):raise ValueError("taille totale positive représentable requise")
        return a
    t=parse(train_counts);v=parse(test_counts);N=float(t.sum());M=float(v.sum())
    p=(t+alpha)/(N+alpha*cells)
    states=np.array(list(itertools.product(*(range(k) for k in shape))),dtype=int)
    res=[]
    for order in (1,2,3,4):
        if order==4:q=p.copy();it=0;err=0.
        else:
            constraints=[]
            for subset in itertools.combinations(range(4),order):
                dims=tuple(shape[i] for i in subset);idx=np.ravel_multi_index(states[:,subset].T,dims)
                ncat=math.prod(dims);m=np.bincount(idx,weights=p,minlength=ncat);constraints.append((idx,ncat,m))
            q=np.full(cells,1/cells)
            for it in range(1,4001):
                for idx,ncat,m in constraints:
                    current=np.bincount(idx,weights=q,minlength=ncat);q*= (m/current)[idx]
                err=max(float(np.max(abs(np.bincount(idx,weights=q,minlength=ncat)-m))) for idx,ncat,m in constraints)
                if err<=1e-10:break
            else:raise RuntimeError("IPF non convergente; aucune comparaison déclarée")
        if np.any(q<=0) or abs(float(q.sum())-1)>1e-9:raise RuntimeError("Loi non normalisée ou cellule non positive")
        H=float(-np.sum(q*np.log2(q)));L=float(-np.sum(v*np.log2(q))/M)
        res.append({"order":order,"entropy_train_bits":H,"test_logloss_bits":L,"marginal_error":float(err),"iterations":it,"q":q.tolist()})
    gains=[{"order":k+1,"connected_train_bits":res[k-1]["entropy_train_bits"]-res[k]["entropy_train_bits"],
            "held_gain_bits":res[k-1]["test_logloss_bits"]-res[k]["test_logloss_bits"]} for k in (1,2,3)]
    return {"scope":"experimental S17; matched joint categorical counts; no physical, regime, or causal verdict",
            "shape":list(shape),"n_train":int(N),"n_test":int(M),"alpha_per_cell":float(alpha),"fits":res,"gains":gains}


def s18_exact4(counts,alpha=.02):
    import numpy as np
    import math
    from scipy.special import gammaln,logsumexp
    c=np.asarray(counts)
    if c.size!=16 or c.dtype.kind not in "iuf" or not np.isfinite(c).all() or np.any(c<0) or np.any(c!=np.floor(c)):
        raise ValueError("16 comptages entiers non négatifs dans ordre binaire 0000...1111 requis")
    if not isinstance(alpha,(int,float)) or isinstance(alpha,bool) or not math.isfinite(alpha) or not 0<alpha<1:
        raise ValueError("alpha entre 0 et 1 requis")
    if c.sum()>1000000:raise ValueError("limite énumération: 1 000 000 enregistrements")
    c=c.astype(np.int64).reshape(16);n=int(c.sum())
    parity=np.array([1 if int(j).bit_count()%2==0 else -1 for j in range(16)],dtype=np.int64)
    if n==0:return {"status":"unavailable","n":0,"p":None,"reject":None,"alpha":alpha,"fiber_size":0}
    lo=-int(c[parity>0].min());hi=int(c[parity<0].min())
    t=np.arange(lo,hi+1,dtype=np.int64);a=c[None,:]+t[:,None]*parity[None,:]
    lw=-np.sum(gammaln(a+1),axis=1);w=np.exp(lw-logsumexp(lw));i=-lo;p=min(1.,float(w[lw<=lw[i]+1e-10].sum()))
    return {"status":"ok","n":n,"p":p,"reject":bool(p<=alpha),"alpha":float(alpha),"fiber_size":len(t),"t_min":lo,"t_max":hi,"observed_parity":float(c@parity/n),"conditional_mean_parity":float((c@parity+16*(t@w))/n),
        "scope":"conditioned on all three-way margins; assumes iid paired complete binary observations and fixed binning; observed statistical interaction only, not latent mechanism or physical causation"}


def s19_contract(records, metadata):
    import numpy as np
    m=metadata
    a=np.asarray(records,dtype=float)
    if a.ndim!=2 or a.shape[1]!=4: raise ValueError("four columns required")
    n=len(a)
    reasons=[]
    complete=np.all(np.isfinite(a),axis=1)
    binary=bool(np.all(np.isin(a[np.isfinite(a)],[0.,1.])))
    ids=m.get("unit_ids")
    aligned=m.get("alignment")=="verified"
    if ids is not None and len(ids)!=n: raise ValueError("unit_ids length")
    if ids is not None and any(not isinstance(x,(str,int)) for x in ids): raise ValueError("unit ids scalar")
    independent=m.get("independent_units")=="documented"
    sampling=m.get("sampling")=="identically_distributed"
    bins=m.get("binning")=="frozen"
    semantics=m.get("semantics")=="documented"
    # An independent cluster is sampled by first record before any inspection/missingness.
    ix=np.arange(n)
    repeated=ids is not None and len(set(ids))!=n
    if repeated and m.get("replicate_rule")=="first_predeclared" and independent:
        seen=set(); ix=np.asarray([i for i,k in enumerate(ids) if not (k in seen or seen.add(k))],dtype=int)
    elif repeated: reasons.append("REPEATED_UNITS_NO_FROZEN_RULE")
    keep=ix[complete[ix]]
    if not aligned: reasons.append("ALIGNMENT_UNVERIFIED")
    if not semantics: reasons.append("SEMANTICS_UNVERIFIED")
    if not independent or ids is None: reasons.append("INDEPENDENCE_UNVERIFIED")
    if not sampling: reasons.append("COMMON_LAW_UNVERIFIED")
    if not bins: reasons.append("BINS_NOT_FROZEN")
    if not binary: reasons.append("NON_BINARY")
    if len(keep)<64: reasons.append("INSUFFICIENT_COMPLETE_UNITS")
    # Observation of complete cases is not the full pre-selection law.
    missing=bool(np.any(~complete[ix]))
    inclusion=m.get("inclusion","unknown")
    if missing and inclusion not in ("mcar_documented","iid_selection_documented"):
        reasons.append("SELECTION_LAW_UNVERIFIED")
    obs_status="QUALIFIED_DECLARED" if not reasons else "UNQUALIFIED"
    full_law=obs_status=="QUALIFIED_DECLARED" and (not missing or inclusion=="mcar_documented")
    origin="UNIDENTIFIABLE_FROM_OBSERVED_LAW"
    if m.get("reference")=="independent_documented" and m.get("identification")=="design_justified" and full_law:
        origin="REFERENCE_COMPARISON_ELIGIBLE_NOT_CAUSAL_PROOF"
    counts=None
    if obs_status=="QUALIFIED_DECLARED":
        codes=(a[keep].astype(int)@np.array([8,4,2,1])).astype(int)
        counts=np.bincount(codes,minlength=16).tolist()
    return {"n_rows":n,"n_units_declared":len(set(ids)) if ids is not None else None,
            "n_selected_before_missingness":len(ix),"n_complete_selected":len(keep),
            "descriptive":"QUALIFIED" if aligned and semantics and len(keep)>0 else "UNQUALIFIED",
            "exact_observed_law":obs_status,"target":"COMPLETE_CASE_LAW" if missing else "OBSERVED_LAW",
            "full_preselection_law_eligible":bool(full_law),"physical_origin":origin,
            "reasons":reasons,"selected_rows":keep.tolist(),"counts":counts}


# Numeric/temporal support qualification, separate from statistical exact4 gate.


def s19_axis_contract(streams, *, axis_kind, alignment_tolerance=0., gap_limit=None):
    import numpy as np
    if axis_kind not in ("time","external_control","spatial","joint_shot"):raise ValueError("unknown axis semantics")
    if not isinstance(streams,list) or len(streams)<2:raise ValueError("at least two streams")
    if not np.isfinite(alignment_tolerance) or alignment_tolerance<0:raise ValueError("tolerance")
    if gap_limit is not None and (not np.isfinite(gap_limit) or gap_limit<=0):raise ValueError("gap_limit")
    details=[];arrays=[];reasons=[]
    for s in streams:
        x=np.asarray(s["values"],dtype=float);t=np.asarray(s["axis"],dtype=float)
        if x.ndim!=1 or t.shape!=x.shape or not np.isfinite(t).all():raise ValueError("invalid axis/values")
        n=len(x);valid=np.isfinite(x);dt=np.diff(t)
        if n<2: ordering="insufficient"
        elif np.all(dt>0): ordering="increasing"
        elif np.all(dt<0): ordering="decreasing"
        else:ordering="nonmonotone_or_tied"
        maxgap=float(np.max(np.abs(dt))) if n>=2 else None
        units=s.get("units");clock=s.get("clock_provenance")
        if not units:reasons.append("UNIT_UNDOCUMENTED")
        if axis_kind=="time" and ordering!="increasing":reasons.append("TEMPORAL_ORDER_INVALID")
        if axis_kind=="time" and not clock:reasons.append("CLOCK_UNDOCUMENTED")
        if axis_kind=="time" and gap_limit is not None and maxgap is not None and maxgap>gap_limit:reasons.append("GAP_EXCEEDS_LIMIT")
        if n<64:reasons.append("SHORT_SUPPORT")
        if not valid.all():reasons.append("MISSING_NOT_COMPACTED")
        details.append({"n":n,"n_finite":int(valid.sum()),"support":float(np.max(t)-np.min(t)) if n else None,
                        "order":ordering,"max_gap":maxgap,"median_spacing":float(np.median(dt)) if n>=2 else None,
                        "units":units,"clock_provenance":clock,"group_provenance":s.get("group_provenance"),
                        "finite_positions":np.flatnonzero(valid).tolist()})
        arrays.append((t,valid))
    ref=arrays[0][0];joint=np.ones(len(ref),dtype=bool);skew=[]
    for t,valid in arrays:
        if t.shape!=ref.shape:
            reasons.append("SUPPORT_LENGTH_MISMATCH");skew.append(None);joint=None;continue
        delta=float(np.max(np.abs(t-ref))) if len(t) else 0.
        skew.append(delta)
        if delta>alignment_tolerance:reasons.append("AXIS_MISMATCH")
        if joint is not None:joint&=valid
    return {"axis_kind":axis_kind,"streams":details,"max_skew":skew,"n_joint_finite":int(joint.sum()) if joint is not None else None,
            "numerical_support":"QUALIFIED" if not reasons else "UNQUALIFIED",
            "reasons":sorted(set(reasons)),"sorting_policy":"never reorder original samples; external-control sort copy only, retain original index",
            "statistical_independence":"NOT_ESTABLISHED_BY_SUPPORT_CHECK",
            "orientation":"PREDICTOR_TARGET_DESCRIPTIVE_NOT_CAUSAL"}


def s8_discrete(argv):
    """S8 experimental descriptive profile for unordered joint binary observations.
No inference of T_log/dimension or entanglement from discrete outcomes.
"""
    import numpy as np,json,sys,argparse,itertools,hashlib
    from pathlib import Path
    PROTOCOL={'input':'rows of jointly acquired binary observations, explicit encoding 01 or pm1; optional nonnegative integer frequency weights, missing values NaN. Never infer order or fabricate chronology.',
    'output':'exact empirical entropy (plug-in biased finite sample), effective collision support, pair MI and joint intersections, connected centered moments up to order five on same complete subset, Hamming distance distribution on complete rows only. Missingness can induce dependence. No inferential p-values, no calibrated class detector.',
    'limits':'Hamming histogram exact for <=2048 occupied complete row states, otherwise not available. Max order five for p<=12; p>12 caps at pair. Minimum 24 observed draws per subset by default; data with fewer remain unavailable. Continuous d/Tlog not applicable; do not map to C1-C4.'}
    def entropy(p):return float(-np.sum(p[p>0]*np.log(p[p>0])))
    def binary_profile(rows,encoding,weights=None,min_joint=24):
     x=np.asarray(rows,dtype=float)
     if x.ndim!=2 or not 1<=x.shape[1]<=128 or len(x)==0:raise ValueError('nonempty 2-D matrix, 1–128 columns')
     if encoding not in ('01','pm1'):raise ValueError('explicit encoding 01 or pm1 required')
     if np.isinf(x).any():raise ValueError('infinity not allowed')
     legal=[0,1] if encoding=='01' else [-1,1]
     if not np.isin(x[np.isfinite(x)],legal).all():raise ValueError('nonbinary observation')
     if not isinstance(min_joint,int) or min_joint<1:raise ValueError('min_joint positive integer')
     if weights is None:w=np.ones(len(x),dtype=np.int64)
     else:
      w=np.asarray(weights)
      if w.shape!=(len(x),) or not np.all(np.isfinite(w)) or np.any(w<0) or not np.all(w==np.floor(w)) or w.sum()>2**52:raise ValueError('integer nonnegative weights')
      w=w.astype(np.int64)
     if w.sum()<=0:raise ValueError('zero total weight')
     x=x*2-1 if encoding=='01' else x.copy()
     # Degeneracy expressed in labels: constant observations are valid, missing are not zeros.
     p=x.shape[1];out={'contract':PROTOCOL,'encoding':encoding,'n_variables':p,'n_total':int(w.sum()),'missing_per_channel':[int(w[~np.isfinite(x[:,j])].sum()) for j in range(p)], 'dimension_physical':None,'T_log_physical':None,'continuous_status':'NOT_APPLICABLE_CONTINUOUS_CLOUD_DIMENSION','complete':{},'univariate':[],'relations':[]}
     def subset(v):
      mask=np.isfinite(x[:,v]).all(1)&(w>0)
      return x[np.ix_(mask,v)],w[mask]
     z,q=subset(tuple(range(p)));n=int(q.sum());out['complete']['n']=n
     if n>=min_joint:
      states,ix=np.unique(z,axis=0,return_inverse=True);ct=np.bincount(ix,weights=q);pr=ct/n
      out['complete'].update({'status':'OK_DESCRIPTIVE','unique_states':len(states),'duplicate_draws':n-len(states),'entropy_nats':entropy(pr),'collision_support':float(1/(pr@pr))})
      if len(states)<=2048:
       hist=np.zeros(p+1)
       # block computation bounds memory even at p128
       for j in range(0,len(states),64):
        d=np.sum(states[j:j+64,None,:]!=states[None,:,:],axis=2)
        ww=pr[j:j+64,None]*pr[None,:];hist+=np.bincount(d.ravel(),weights=ww.ravel(),minlength=p+1)
       out['complete']['hamming_distribution']=hist.tolist()
       out['complete']['hamming_mean']=float(hist@np.arange(p+1))
      else:out['complete']['hamming_distribution']=None;out['complete']['hamming_status']='UNAVAILABLE_SUPPORT_LIMIT'
     else:out['complete']['status']='INSUFFICIENT_JOINT'
     for j in range(p):
      z,q=subset((j,));n=int(q.sum());out['univariate'].append({'column':j,'n':n,'prob_plus':float(q[z[:,0]>0].sum()/n) if n>=min_joint else None})
     for k in range(2,min(p,5 if p<=12 else 2)+1):
      for u in itertools.combinations(range(p),k):
       z,q=subset(u);n=int(q.sum());r={'subset':list(u),'n_joint':n,'status':'INSUFFICIENT_JOINT' if n<min_joint else 'OK_DESCRIPTIVE','centered_moment':None,'connected_cumulant':None,'mutual_information_nats':None}
       if n>=min_joint:
        pr=q/n;z=z-pr@z;val=float(pr@np.prod(z,axis=1));kappa=val
        if k>=4:
         for a in itertools.combinations(range(k),2):
          b=tuple(j for j in range(k) if j not in a)
          if k==4 and a>b:continue
          kappa-=float((pr@np.prod(z[:,a],axis=1))*(pr@np.prod(z[:,b],axis=1)))
        r.update(centered_moment=val,connected_cumulant=kappa)
        if k==2:
         a,b=subset(u)[0].T;ct=np.bincount((2*(a>0)+(b>0)).astype(int),weights=q,minlength=4).reshape(2,2);f=ct/n
         r['mutual_information_nats']=max(0.,entropy(f.sum(0))+entropy(f.sum(1))-entropy(f.ravel()))
       out['relations'].append(r)
     return out
    def tests():
     # parity distribution, exact lower marginals, repeated states retained
     x=np.array(list(itertools.product([0.,1.],repeat=3)));a=binary_profile(x,'01',np.full(8,10),1);par=x[(x.sum(1)%2)==0];b=binary_profile(par,'01',np.full(4,20),1)
     c=binary_profile(np.repeat(par,20,axis=0),'01',min_joint=1)
     ck={'zero_order_independent_pair_MI':all(z['mutual_information_nats']==0 for z in a['relations'] if len(z['subset'])==2),
     'zero_pair_MI_on_parity':all(z['mutual_information_nats']==0 for z in b['relations'] if len(z['subset'])==2),
     'triple_detected':abs(abs(b['relations'][-1]['connected_cumulant'])-1)<1e-12 and abs(a['relations'][-1]['connected_cumulant'])<1e-12,
     'counts_preserved':b['complete']['duplicate_draws']==76 and a['complete']['duplicate_draws']==72,
     'weighted_equal_expansion':abs(b['complete']['entropy_nats']-c['complete']['entropy_nats'])<1e-12 and np.allclose(b['complete']['hamming_distribution'],c['complete']['hamming_distribution']),
     'row_permutation_invariance':np.allclose(binary_profile(par[::-1],'01',np.full(4,20),1)['complete']['hamming_distribution'],b['complete']['hamming_distribution']),
     'hamming_geometry_difference':not np.allclose(a['complete']['hamming_distribution'],b['complete']['hamming_distribution']),
     'hamming_mean_equal':abs(a['complete']['hamming_mean']-b['complete']['hamming_mean'])<1e-12,
     'continuous_guard':b['dimension_physical'] is None and b['T_log_physical'] is None}
     m=x.copy();m[:4,0]=np.nan;m[4:,1]=np.nan;d=binary_profile(m,'01',np.full(8,10),1)
     ck['missing_no_disjoint_pairs']=d['relations'][0]['n_joint']==0 and d['relations'][0]['connected_cumulant'] is None and d['complete']['status']=='INSUFFICIENT_JOINT'
     e=binary_profile(np.zeros((24,3)),'01');ck['constant_retained']=e['complete']['unique_states']==1 and e['complete']['entropy_nats']==0 and all(a['prob_plus']==0 for a in e['univariate'])
     try:binary_profile([[0,2]],'01');ck['illegal_alphabet_rejected']=False
     except ValueError:ck['illegal_alphabet_rejected']=True
     ck={k:bool(v) for k,v in ck.items()};assert all(ck.values()),ck
     return {'checks':ck,'n_passed':sum(ck.values()),'parity':b,'uniform':a,'missing':d,'constant':e}
    def cli(argv=None):
     ap=argparse.ArgumentParser(description='S8 profil discret expérimental');ap.add_argument('csv',nargs='?');ap.add_argument('--encoding',choices=['01','pm1']);ap.add_argument('--min-joint',type=int,default=24);ap.add_argument('--output');ap.add_argument('--test',action='store_true');ap.add_argument('--header',action='store_true');a=ap.parse_args(argv)
     if a.test:r=tests()
     else:
      if not a.csv or not a.encoding:ap.error('csv et --encoding requis')
      r=binary_profile(np.genfromtxt(a.csv,delimiter=',',ndmin=2,skip_header=int(a.header)),a.encoding,min_joint=a.min_joint)
     s=json.dumps(r,sort_keys=True,ensure_ascii=False,allow_nan=False,indent=2)
     if a.output:Path(a.output).write_text(s+'\n')
     else:print(s)
     return 0
    return cli(argv)


def s10_ablation(argv):
    from types import SimpleNamespace
    M=SimpleNamespace(scan_threshold_maxsep=scan_threshold_maxsep,clean_json=clean_json,v25_unique_fluxes=v25_unique_fluxes,_inverse_density_weights=_inverse_density_weights,_cohen_d_signed_at_split=_cohen_d_signed_at_split)
    """S10 all directed native control/target ablations, explicitly descriptive.
Rows are paired cross-sectional observations; never independent time compression.
"""
    import os
    import numpy as np,json,pathlib,hashlib,itertools,sys,argparse,importlib.util,csv,math
    def sha(b):return hashlib.sha256(b).hexdigest()
    def dump(path,x):pathlib.Path(path).write_text(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False))
    def simple_result(x,j,targets,density='inverse_density',aggregation='mean'):
     # x finite matrix and original column indexes. For pair guard copies of control.
     n=len(x);c=x[:,j];q=x[:,targets];meta={'n':n,'control':j,'targets':list(targets),'density':density,'aggregation':aggregation}
     if not targets or n<12:return meta|{'status':'INSUFFICIENT_JOINT','score':None,'boundary':None}
     if len(np.unique(c))<2:return meta|{'status':'CONSTANT_CONTROL','score':None,'boundary':None}
     if len(targets)==1 and np.array_equal(c,q[:,0]):return meta|{'status':'DUPLICATE_CONTROL_TARGET','score':None,'boundary':None}
     native=M.scan_threshold_maxsep(q,c,exhaustive=True,detail_top=len(targets),aggregation=aggregation,topk=3,density_correction=density,return_profile=False)
     if not native['evaluable']:return meta|{'status':'NO_ADMISSIBLE_SPLIT','score':None,'boundary':None}
     signed=[{'target':targets[int(d['flux_index'])],'d':float(d['d_signed']) if 'd_signed'in d else float(d['d']),'extra':M.clean_json(d)} for d in native['d_signed_top']]
     # independently detect zero within-group variance even if native score suppresses deterministic separation
     split=native['boundary_control'];a=c<split;b=~a;degen=[]
     for t in targets:
      v=x[:,t]
      if np.var(v[a])==0 and np.var(v[b])==0 and v[a].mean()!=v[b].mean():degen.append(t)
     return meta|{'status':'OK_DESCRIPTIVE','score':float(native['max_separation']),'boundary':float(split),'signed':signed,'admissible':native['n_admissible'],'duplicate_groups':native['duplicate_groups'],'retained':native['retained_original_flux_indices'],'degenerate_different_means':degen,'constant_targets':[t for t in targets if np.ptp(x[:,t])==0],'duplicate_control_targets':[t for t in targets if np.array_equal(c,x[:,t])]}
    def transfer(x,j,targets,boundary,density,aggregation):
     meta={'n':len(x),'boundary':boundary}
     if boundary is None or not targets or len(x)<12:return meta|{'status':'UNAVAILABLE_BOUNDARY','score':None}
     c=x[:,j];o=np.argsort(c,kind='mergesort');cs=c[o];k=int(np.searchsorted(cs,boundary,side='left'));minimum=max(6,int(.08*len(cs)))
     if k<minimum or len(cs)-k<minimum:return meta|{'status':'UNAVAILABLE_GROUP_SIZE','score':None,'pre':k,'post':len(cs)-k}
     f=x[o][:,targets];f,keep,dups=M.v25_unique_fluxes(f)
     w=M._inverse_density_weights(cs)[0] if density=='inverse_density' else None
     d=M._cohen_d_signed_at_split(f,k,weights=w)
     v=np.abs(d);score=float(v.mean() if aggregation=='mean' else np.sort(v)[-min(3,len(v)):].mean())
     deg=[targets[keep[i]] for i in range(f.shape[1]) if np.var(f[:k,i])==0 and np.var(f[k:,i])==0 and f[:k,i].mean()!=f[k:,i].mean()]
     return meta|{'status':'OK_DESCRIPTIVE','score':score,'pre':k,'post':len(cs)-k,'degenerate_different_means':deg,'signed':[{'target':targets[keep[i]],'d':float(v)} for i,v in enumerate(d)]}
    def pairwise(dev,held,names):
     p=len(names);pairs=[]
     for j in range(p):
      for t in range(p):
       if j==t:continue
       masks=[np.isfinite(a[:,[j,t]]).all(1) for a in (dev,held)]
       a,b=dev[masks[0]],held[masks[1]]
       # full table other columns may contain NaN but functions read only selected columns.
       variants=[]
       for den in ('inverse_density','none'):
        aa=simple_result(a,j,[t],den);bb=simple_result(b,j,[t],den)
        variants.append({'density':den,'dev':aa,'held_rescan':bb,'held_fixed':transfer(b,j,[t],aa['boundary'],den,'mean')})
       pairs.append({'control':j,'target':t,'pair_n_dev':len(a),'pair_n_held':len(b),'variants':variants})
     return pairs
    def groups(dev,held,names):
     p=len(names);ma=np.isfinite(dev).all(1);mb=np.isfinite(held).all(1);a,b=dev[ma],held[mb];rows=[]
     for j in range(p):
      others=[k for k in range(p) if k!=j]
      sets=[tuple(others)]+[tuple(k for k in others if k!=t) for t in others]+[(t,) for t in others]
      if p<=8:sets+=[x for k in range(1,len(others)+1) for x in itertools.combinations(others,k)]
      sets=list(dict.fromkeys(s for s in sets if s))
      for subset in sets:
       aggs=[('inverse_density','mean')]
       if tuple(others)==subset:aggs += [('none','mean'),('inverse_density','topk'),('none','topk')]
       for den,agg in aggs:
        aa=simple_result(a,j,list(subset),den,agg);bb=simple_result(b,j,list(subset),den,agg)
        rows.append({'control':j,'targets':list(subset),'density':den,'aggregation':agg,'dev':aa,'held_rescan':bb,'held_fixed':transfer(b,j,list(subset),aa['boundary'],den,agg)})
     # Global per-control score (not independent observations) and full edge/target/control removals.
     def aggregation(mode):
      full={r['control']:r[mode]['score'] for r in rows if len(r['targets'])==p-1 and r['density']=='inverse_density' and r['aggregation']=='mean'}
      edge={(r['control'],next(k for k in range(p) if k!=r['control'] and k not in r['targets'])):r[mode]['score'] for r in rows if len(r['targets'])==p-2 and p>2 and r['density']=='inverse_density' and r['aggregation']=='mean'}
      def av(v):
       a=[x for x in v if x is not None];return {'mean':float(np.mean(a)) if a else None,'n_controls':len(a)}
      base=av(full.values());out={'full':base,'leave_control':[],'leave_target':[],'leave_edge':[]}
      for i in range(p):
       out['leave_control'].append({'control':i,**av(x for j,x in full.items() if j!=i)})
       out['leave_target'].append({'target':i,**av(edge.get((j,i)) if j!=i else x for j,x in full.items())})
       for t in range(p):
        if t!=i:out['leave_edge'].append({'control':i,'target':t,**av(edge.get((j,t)) if j==i else x for j,x in full.items())})
      return out
     return {'listwise_n_dev':len(a),'listwise_n_held':len(b),'all_subsets_exhaustive':p<=8,'rows':rows,'global_ablations':{m:aggregation(m) for m in ('dev','held_rescan','held_fixed')}}
    def graph_ablations(pairs,p):
     # Every removal computed on same available pair scores, not re-scanning a multivariate panel.
     out={}
     for stage in ('dev','held_rescan','held_fixed'):
      q=np.full((p,p),np.nan)
      for z in pairs:
       v=z['variants'][0][stage]['score']
       if v is not None:q[z['control'],z['target']]=v
      mask=np.isfinite(q);z=np.where(mask,q,0.);total=z.sum();n=int(mask.sum())
      def a(s,k):return [float(s/k) if k else None,int(k)]
      out[stage]={'full':a(total,n),'leave_control':[a(total-z[j,:].sum(),n-int(mask[j,:].sum())) for j in range(p)],'leave_target':[a(total-z[:,j].sum(),n-int(mask[:,j].sum())) for j in range(p)],'leave_edge':[[i,j,*a(total-z[i,j],n-int(mask[i,j]))] for i in range(p) for j in range(p) if i!=j]}
     return out
    def ablation(dev,held,names,group=True):
     if len(set(names))!=len(names) or len(names)<2:raise ValueError('unique named columns required')
     dev=np.asarray(dev,float);held=np.asarray(held,float);assert dev.ndim==held.ndim==2 and dev.shape[1]==held.shape[1]==len(names)
     if np.isinf(dev).any() or np.isinf(held).any():raise ValueError('infinite data not allowed')
     pairs=pairwise(dev,held,names);return {'names':names,'n_dev':len(dev),'n_held':len(held),'pairs':pairs,'pair_graph_ablations':graph_ablations(pairs,len(names)),'groups':groups(dev,held,names) if group else None}
    def read_csv(path):
     with open(path,newline='') as f:
      lr=csv.reader(f);names=next(lr);rows=[[float(v) if v.strip() else np.nan for v in r] for r in lr]
     return names,np.array(rows)
    def cli(argv=None,model=None):
     nonlocal M
     if model is not None:M=model
     ap=argparse.ArgumentParser(description='Ablations S10 descriptives, toutes orientations')
     ap.add_argument('dev');ap.add_argument('held');ap.add_argument('--output',required=True);ap.add_argument('--pair-only',action='store_true')
     a=ap.parse_args(argv);n,x=read_csv(a.dev);m,y=read_csv(a.held);assert n==m
     dump(a.output,ablation(x,y,n,not a.pair_only));return 0
    return cli(argv,M)


def s11_guard(argv):
    from types import SimpleNamespace
    """Experimental bounded effect and explicit zero-variance guard for external-axis scans.
Does not alter frozen native implementation or reinterpret a zero as no dependence.
"""
    import numpy as np
    from scipy.stats import rankdata
    def profile(control,target,min_frac=.08,resolution=None):
     c=np.asarray(control,float);y=np.asarray(target,float)
     if c.ndim!=1 or y.shape!=c.shape:raise ValueError('aligned vectors required')
     if np.isinf(c).any() or np.isinf(y).any():raise ValueError('infinite observation')
     mask=np.isfinite(c)&np.isfinite(y);ix=np.flatnonzero(mask);c=c[mask];y=y[mask]
     n=len(y);base={'n_original':len(mask),'n_joint':n,'joint_indices':ix.tolist(),'status':None,'best':{},'n_splits':0}
     if n<12:return base|{'status':'INSUFFICIENT_JOINT'}
     if np.ptp(c)==0:return base|{'status':'CONSTANT_CONTROL'}
     spread=float(np.ptp(y));scale=max(float(np.max(abs(y))),1e-300)
     # Numerical guard and declared instrument resolution explicitly separate.
     if spread==0:return base|{'status':'CONSTANT_TARGET'}
     if spread<=32*np.finfo(float).eps*scale:return base|{'status':'NUMERICAL_UNRESOLVED'}
     if resolution is not None:
      if not np.isfinite(resolution) or resolution<=0:raise ValueError('resolution positive')
      if spread<resolution:return base|{'status':'INSTRUMENT_UNRESOLVED'}
     o=np.argsort(c,kind='mergesort');c=c[o];y=y[o];k=np.arange(1,n);ng=max(6,int(min_frac*n));k=k[(k>=ng)&(n-k>=ng)&(c[:-1]!=c[1:])]
     if not len(k):return base|{'status':'NO_ADMISSIBLE_SPLIT'}
     # Compute stable normalized moments, retain original-unit pooled sd for historical d denominator.
     center=float(y.mean());ys=(y-center)/spread
     cs=np.r_[0,np.cumsum(ys)];cq=np.r_[0,np.cumsum(ys*ys)]
     a=cs[k];b=cs[-1]-a;n0=k.astype(float);n1=n-n0
     m0=a/n0;m1=b/n1;delta=m1-m0
     v0=np.maximum(cq[k]-a*m0,0)/(n0-1);v1=np.maximum(cq[-1]-cq[k]-b*m1,0)/(n1-1)
     # For exact constant groups, cumulative rounding is not variance. Detect equality via min/max of prefixes/suffixes.
     flat0=np.minimum.accumulate(y)[k-1]==np.maximum.accumulate(y)[k-1]
     flat1=np.minimum.accumulate(y[::-1])[::-1][k]==np.maximum.accumulate(y[::-1])[::-1][k]
     v0[flat0]=0;v1[flat1]=0
     sp=np.sqrt(.5*(v0+v1));sd=float(np.std(ys,ddof=1))
     # Historical native d zero if pooled SD original unit <=1e-12. Stable arithmetic avoids cancellation on degenerate groups.
     hist=np.divide(delta,sp,out=np.zeros_like(delta),where=sp*spread>1e-12)
     bounded=delta/sd
     ranks=rankdata(y,method='average');rs=np.r_[0.,np.cumsum(ranks)]
     # U for post compared to pre, tie count half, Cliff's delta = 2U/n0n1 -1
     U=rs[-1]-rs[k]-n1*(n1+1)/2
     cliff=np.clip(2*U/(n0*n1)-1,-1,1)
     flat=flat0&flat1&(abs(delta)>0)
     near=(sp/sd<=1e-8)&(abs(delta)>0)
     bound=(c[k-1]+c[k])/2
     for name,vals in [('historical_d',hist),('bounded_mean',bounded),('cliff',cliff)]:
      j=int(np.argmax(abs(vals)));base['best'][name]={'score':float(abs(vals[j])),'signed':float(vals[j]),'boundary':float(bound[j]),'split':int(k[j]),'mean_difference_original_units':float(delta[j]*spread),'pooled_sd_original_units':float(sp[j]*spread),'flat_different':bool(flat[j]),'near_degenerate':bool(near[j])}
     return base|{'status':'OK_DESCRIPTIVE','n_splits':len(k),'any_flat_different':bool(flat.any()),'n_flat_different':int(flat.sum()),'any_near_degenerate':bool(near.any()),'n_near_degenerate':int(near.sum()),
     'definition':'bounded_mean=(post-pre)/SD(all observed), Cliff uses pair ranks with ties, historical_d retains original-unit denominator floor; differences of means with zero group SD flagged. Scan cross-sectional sorted control, not evidence of change in time or causation.'}

    """Exact guard controls; accessible descriptive CLI for new aligned numeric CSV."""
    import os
    import numpy as np,json,pathlib,sys,argparse,csv,hashlib,importlib.util
    def dump(p,o):pathlib.Path(p).write_text(json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False))
    def exact(m):
     # Equal sized two groups, exact inverse, both within-group variance zero.
     x=np.repeat([0.,1.],32);y=1-x;out=[]
     for amp in (.001,1.,1000.):
      for offset in (0.,.37,1e6):
       v=offset+amp*y
       q=profile(x,v);r=m.scan_threshold_maxsep(v[:,None],x,exhaustive=True,density_correction='none',detail_top=1)
       out.append({'gain':amp,'offset':offset,'guard_status':q['status'],'guard':q['best'],'native_maxsep':r['max_separation'],'native_signed':r['d_signed_top'][0]['d_signed'],'native_score_vs_abs_signed':abs(r['max_separation']-abs(r['d_signed_top'][0]['d_signed']))})
     ck={}
     ck['bounded_invariant_representable']=all(abs(r['guard']['bounded_mean']['score']-out[0]['guard']['bounded_mean']['score'])<1e-6 for r in out)
     ck['cliff_exact']=all(r['guard']['cliff']['signed']==-1. for r in out)
     ck['zero_variance_guard']=all(r['guard']['bounded_mean']['flat_different'] for r in out)
     ck['constant_preserved']=profile(x,np.zeros_like(x))['status']=='CONSTANT_TARGET'
     ck['constant_control']=profile(np.zeros_like(x),y)['status']=='CONSTANT_CONTROL'
     c=x.copy();v=y.copy();c[::5]=np.nan;v[1::5]=np.nan
     z=profile(c,v);ck['paired_missing_intersection']=z['n_joint']==int(np.isfinite(c*v).sum()) and z['best']['cliff']['score']==1.
     ck['unresolved_instrument']=profile(x,y*.01,resolution=.1)['status']=='INSTRUMENT_UNRESOLVED'
     ck['unresolved_float']=profile(x,1e12+y*1e-4)['status'] in ('NUMERICAL_UNRESOLVED','CONSTANT_TARGET')
     # Nondegenerate scale/offset invariance of bounded and rank scores.
     rng=np.random.default_rng(251231199);v=y+rng.normal(0,.2,len(y));a=profile(x,v);b=profile(x,v*17+13);ck['nondegenerate_affine']=abs(a['best']['bounded_mean']['score']-b['best']['bounded_mean']['score'])<1e-12 and a['best']['cliff']['score']==b['best']['cliff']['score']
     ck={k:bool(v) for k,v in ck.items()};assert all(ck.values());return {'tests':ck,'n_passed':sum(ck.values()),'exact_controls':out}
    def scan_csv(path,resolution=None):
     with open(path,newline='') as f:
      r=csv.reader(f);names=next(r);x=np.asarray([[float(v) if v.strip() else np.nan for v in z] for z in r],float)
     if x.ndim!=2 or len(set(names))!=len(names) or len(names)!=x.shape[1] or len(names)<2:raise ValueError('unique named numeric columns')
     rows=[]
     for i,n in enumerate(names):
      for j,t in enumerate(names):
       if i==j:continue
       p=profile(x[:,i],x[:,j],resolution=resolution);rows.append({'control':n,'target':t,**p})
     return {'scope':'descriptive, all oriented pairs; no time/causal inference; declared global target resolution if supplied','names':names,'n_oriented':len(rows),'records':rows}
    def cli(argv=None,model=None):
     ap=argparse.ArgumentParser(description='S11 guarded external axis comparison');ap.add_argument('csv',nargs='?');ap.add_argument('--output',required=True);ap.add_argument('--resolution',type=float);ap.add_argument('--test',action='store_true');p=ap.parse_args(argv)
     if p.test:
      if model is None:raise ValueError("moteur statique requis")
      o=exact(model)
     else:
      if not p.csv:ap.error('csv requis')
      o=scan_csv(p.csv,p.resolution)
     dump(p.output,o);return 0
    return cli(argv,SimpleNamespace(scan_threshold_maxsep=scan_threshold_maxsep))
# === END TLOG 07A EXTENSIONS_EXPERIMENTALES ===

# === BEGIN TLOG 07B COMPATIBILITE_V6_2_GELEE ===

# Isolated historical runtime: source is visible, parsed normally, not re-imported.
# The mutable namespace directly proxies lexical cells, including the historic configuration
# fields updated by main(), flags, telemetry, and worker budgets.
class _LegacyNamespace:
    def __init__(self, cells):
        object.__setattr__(self, "_cells", cells)
    def __getattr__(self, name):
        cell=self._cells.get(name)
        if cell is None:raise AttributeError(name)
        try:return cell.cell_contents
        except ValueError:raise AttributeError(name) from None
    def __setattr__(self, name, value):
        cell=self._cells.get(name)
        if cell is None:raise AttributeError("Unknown legacy symbol: "+name)
        cell.cell_contents=value
    def __dir__(self):
        return sorted(set(object.__dir__(self))|set(self._cells))

_legacy_namespace=None
_legacy_lock=_tlog_threading.RLock()

def _legacy_worker_initializer():
    return v25_pipeline_module()._pool_worker_init()

def _legacy_worker_entry(*args, **kwargs):
    return v25_pipeline_module()._monte_carlo_worker(*args, **kwargs)

def _build_legacy_namespace():
    # These reads replace only original globals() lookups; do not include native symbols.
    _legacy_cells={}
    def _legacy_globals():
        result={}
        for name,cell in _legacy_cells.items():
            try:result[name]=cell.cell_contents
            except ValueError:pass
        return result
    # -*- coding: utf-8 -*-
    """
UNIVERSAL_LOG v6.0.0 — Multi-horizons L1/L3/L5/L6 + semantic_split L7 (T0 hors grilles prédictives)
v6.0.0 (15 nov. 2026) — BASCULE COHEN-D PARTOUT, CLIFF RETIRÉ.
Raison (preuve mesurée sur HP35, 14 nov. 2026) : les cascades de seuils
sont identiques entre Cohen-d et Cliff's delta sur 4 comparaisons sur 4 —
fast original (0 / 16 / 90 / 376), fast nul permuté (0 / 204 / 273 / 735),
fast sans les 5 premières ns (0 / 225 / 462 / 786), full Cliff contre
fast Cohen (0 / 16 / 90 / 376) — alors que Cohen-d est ~11x plus rapide
(~4 min par run fast contre ~45 min en Cliff). Cliff's delta est donc
retiré partout : modes robust/full/predict passés en cohen_d, fonction
de Cliff supprimée, comparaisons entre classes passées en Cohen-d.
Fichier d'origine v5.9.0f intact (SHA-256 4f80f6a7...808260).
=============================================================================================================
Basé sur Tlog v3.5.4-H1 (jamais modifié) + 2 pipelines de prédiction intégrés.

Fonctionnalités principales (v4.2.0) :
--------------------------------------
1. Core v3.5.4-H1 intact (Q1-Q6, Theiler B, Monte Carlo Harmonique Guidé P=0.45, phi/pi/e/sqrt2/sqrt3)
2. Prétraitement des flux d'entrée : à réaliser en amont via le fichier CSV (colonnes E_* personnalisées selon le domaine)
3. Multi-seuils : L6_multi détecte 2 avant / 2 après le seuil central (escalier du diable)
   - Retourne 5 zones : [seuil_bord_bas, avant1, central, après1, bord_haut]
   - Q2 tension = test bruit/dérivée, pas bruit
4. Prédiction Level (single target) : L1/L2 direction+magnitude sur 1 cible (Close, Order_r, etc.)
5. Prédiction Multi-Niveaux (L1-L7) : multi-targets, vote pondéré par domaine (finance/physics/biology/climate/social/generic)
   - L1 Direction, L2 Magnitude, L3 Régime, L4 Risque, L5 Complexité, L6_next_threshold (multi), L7 Cohérence
6. CLI réel : --mode full|analyze|predict|fast|robust|stable
   v5.6 — (a) Defaults alignés sur la doc : CONTROL_MODE='single', HARMONIC_VALIDATION_ENABLED=False.
   (b) ews_series : pas de 0.0 silencieux, mesure indisponible signalée. (c) VERSION = VERSION_MASTER, une seule source.
   (d) L1 / consensus multi-horizons 1..12 par défaut, pas un seul horizon 15 abstrait (--horizons '1-12', --horizon 7 pour un seul).
7. v4.2.1 — Validation harmonique INTÉGRÉE (optionnelle, TOUS modes) :
   en tête HARMONIC_VALIDATION_ENABLED (défaut False), ou CLI
   --harmonic-validation / --no-harmonic-validation. Quand elle est active,
   le pipeline appelle harmonic_progress.py (axe MC, cascade, bootstrap,
   permutation, walk-forward) sur le couple (contrôle, cible) de chaque run
   et stocke le résumé dans master_results.json sous 'harmonic_validation'.
   En cas d'échec de la validation, le run principal continue : la validation
   est rapportée avec status='error', elle ne fait jamais planter le run.
8. v4.2.1 — Choix du contrôle EN TÊTE + CLI : CONTROL_COLUMN (single),
   CONTROL_COLUMNS (multi), CONTROL_MODE = 'single' | 'multi' | 'all'.
   'single' = le mode de base (un seul contrôle). 'multi' = la liste donnée.
   'all' = chaque colonne numérique du CSV, à tour de rôle, comme contrôle
   (les autres colonnes numériques deviennent les flux, comme avant).
   En mode multi/all, chaque contrôle écrit dans son propre sous-dossier
   et un résumé global controls_summary.json/.txt est écrit à la racine.
9. v4.2.1 — Repli contrôle SIGNALÉ, jamais silencieux : si la colonne
   demandée est absente, le code replie sur la première colonne numérique
   (ou la première colonne du CSV s'il n'y en a aucune) pour ne pas planter,
   mais il affiche un bloc [CONTROLE-FALLBACK] et l'enregistre dans les
   métadonnées ('control_selection') du JSON et du rapport texte.
v4.4.7 — Optimisations conservatrices à sémantique exacte :
    - chemins scalaires spécialisés pour _safe_divide et _safe_log ;
    - réutilisation de la référence de bruit blanc déterministe Step 1 ;
    - factorisation des conversions NumPy et des références Step 2 ;
    - réduction des recalculs statistiques redondants dans apply_complexity.
    Les chemins vectoriels, formules, paramètres, graines et ordre des tirages
    Monte-Carlo restent inchangés.

Reporté, inchangé dans v4.2.1 (demande utilisateur) : Q5, FSS Ising
synthétique, T_log absent, poids de domaine / seuils de saillance hérités.
11. v4.2.8 — Optimisation du scan Cohen d sans concaténation des groupes :
    calcul des statistiques suffisantes en flux, en conservant les fenêtres
    chevauchantes, leur multiplicité et l’ordre des observations.
12. v4.2.8 — Diagnostics de stabilité Monte-Carlo ajoutés en lecture seule
    après génération des trajectoires ; aucun tirage, graine, ordre RNG,
    axe sélectionné ni intervalle existant n’est modifié.
11. v4.2.9 — Les 29 estimateurs sont évalués sur les mêmes scénarios MC
    que le scan (diagnostic indépendant, jamais injecté dans le score du seuil).
12. v4.2.9 — Réutilisation des scans/optimisations lorsque fluxes et raw_fluxes
    sont strictement identiques ; aucun tirage MC supplémentaire n'est créé.
13. v4.2.9 — R3 : les estimateurs reçoivent le Z-score unique de apply_complexity ;
    les normalisations internes redondantes sont court-circuitées uniquement
    dans ce chemin. Les fonctions standalone gardent leur comportement par défaut.
14. v4.3.1 — Clarification : --harmonic-validation ajoute des diagnostics
     indépendants après le pipeline ; elle ne remplace ni ne désactive la cascade.
15. v4.3.5 — Contrôle constant : génération MC maintenue sur l'ordre
     chronologique stable ; scans, optimisation, stabilité, cascade et
     diagnostics restent actifs. Les résultats sont balisés comme exploratoires
     et non empiriques, sans utiliser la cible pour construire l'axe MC.
16. v5 — Références de bruit blanc sans clés ndarray non hachables ;
     scores de bruit agrégés uniquement lorsqu'ils sont complets et finis ;
     les diagnostics partiels sont explicitement signalés au lieu de contaminer
     la moyenne globale avec NaN.
17. v5.2 — Lecture holographique à deux couches (TLog.txt) :
     (A) couche géométrique : médiane par classe uniquement sur les estimateurs
     dont la sortie est une dimension, pour D et T_log=(d-4)*log(n) ;
     (B) couche relative : z-score croisé des médianes des 29 (toutes classes
     conservées, y compris KolmogorovLZ et PermutationEntropy) + Cohen-d
     entre classes. Le z-score n'entre jamais dans T_log. Aucune constante de
     repli pour inventer un régime. Q1-Q6, MC et score de seuil inchangés.
18. v5.3 — Régime toujours relatif au contrôle (observateur) :
     etiquette "regime|control=COL". Null = cadre de mesure / résidu
     d'instrumentation (spectre, conventions), pas un d interchangeable
     pour T_log. Les 3 ancres (sat/crit/div) cartographient micro↔macro ;
     T_log reste un indicateur de coupe, pas l'hologramme entier.
10. v4.2.2 — harmonic_progress.py INTÉGRÉ dans ce fichier (ses 6 fonctions,
   verbatim, sans son main()) : plus besoin de harmonic_progress.py à côté,
   plus de PYTHONPATH. HARMONIC_PROGRESS_AVAILABLE est toujours True.
   Aucune autre logique ne change par rapport à v4.2.1.
19. v5.4 — CIBLE FIXE PAR DEFAUT EN MULTI / ALL, JAMAIS SILENCIEUSE :
    - Politique 'fixed' (defaut) : une seule cible pour tous les controles.
      Si l'utilisateur passe --target, elle est reutilisee partout. Si aucun
      --target n'est passe, une cible globale unique est resolue UNE fois
      (premiere colonne numerique hors liste des controles, sinon premiere
      colonne numerique) et reutilisee partout. Le choix est affiche,
      enregistre dans les metadonnees (target_requested / target_used /
      target_policy / target_resolution) et dans controls_summary.json.
    - Politique 'per_control' (legacy v5.3, sur demande explicite via
      --target-mode per_control) : chaque controle reprend la premiere colonne
      != controle. Ce comportement reste disponible, mais il est desormais
      affiche explicitement comme non comparable entre controles.
    - Cas diagonal (cible fixee == controle) : JAMAIS silencieux. Le run
      bascule sur la premiere colonne != controle, mais avec un bloc
      [CIBLE-FIXE-DIAGONALE] affiche, target_fallback_used=True et
      target_fallback_reason enregistres, et target_requested ET target_used
      conserves cote a cote. Les deux valeurs sont presentes, la correction
      par defaut ne masque rien.
20. v5.4 — AVERTISSEMENT CONTROLE NON MONOTONE, GENERIQUE :
    Aucun nom de flux / domaine / colonne specifique n'est code en dur.
    Le diagnostic est calcule a partir des donnees fournies : monotonie
    (_monotone_axis_flag) + Spearman entre l'ordre des lignes et les valeurs
    du controle. Si le controle est non monotone ou constant, un bloc
    [AVERTISSEMENT-CONTROLE-NON-MONOTONE] est affiche, enregistre dans
    metadata.control_monotonicity et dans la cascade, et repris dans le
    rapport .txt. Un seuil en % reste un repere de progression, pas une
    valeur unique du controle quand l'axe se replie.
21. v5.4 — CONVERSION T EN VALEUR BRUTE DU CONTROLE :
    Chaque seuil de la cascade (T-2, T-1, T0, T+1, T+2) est desormais
    accompagne de sa valeur brute / reelle du controle, a cote du % :
    cascade.thresholds_in_control_units. Methode generique et documentee :
    interpolation sur l'axe de progression MC + mediane des 5 observations
    les plus proches du seuil, avec min / max / spread. Si le controle est
    non monotone, la conversion est marquee ambiguous=True et un avertissement
    explicite est affiche : la meme progression peut correspondre a plusieurs
    valeurs brutes. Les valeurs brutes ne remplacent jamais le % ; elles
    s'ajoutent a cote.
22. v5.4 — EXEMPLE ISING REEL, SANS CENTRER LE PIPELINE SUR ISING :
    Ajout d'une fonction d'EXEMPLE UNIQUEMENT, generate_example_ising_csv()
    (Metropolis reel, utilisable via --generate-example-ising), qui ne modifie
    ni le coeur ni le comportement par defaut. Le pipeline reste universel :
    il accepte n'importe quel CSV / domaine / question. La fonction
    finite_size_scaling_ising existante reste une demonstration SYNTHETIQUE
    (logistique generee puis detectee) et est desormais etiquetee comme telle
    dans sa docstring. Aucun decoupage de fichier : tout reste dans ce seul
    fichier, comme demande.
23. v5.7 — AUTOUR DU NOYAU, PAS DEDANS (notes d'exploitation) :
    Q1-Q6, tirages MC, graines, ordre RNG, formules des 29 estimateurs et
    score de seuil restent ceux de v5.6 tant que --numba-heavy n'est pas
    demandé. Ajouts :
    (a) Budget workers : défaut max(1, cpu-1) borné par la RAM disponible
        (WORKER_RAM_FRACTION). Windows reste à 1 sans --max-workers explicite.
        Un --max-workers au-dessus du plafond est respecté mais signalé.
        Chaque worker épingle BLAS/Numba à 1 thread (initializer du pool)
        pour éviter la sur-réservation OpenMP. Chunk size adaptatif, ordre
        des itérations inchangé (map ordonné, graine = seed + iteration).
    (b) Noyaux Numba Katz / DFA / distances Grassberger-Procaccia : DÉSACTIVÉS
        par défaut. --numba-heavy les active seulement si un contrôle d'écart
        sur séries fixes passe ; sinon le chemin NumPy est conservé et le
        refus est journalisé. Pas de remplacement silencieux.
    (c) Walk-forward glissant (fenêtre roulante, T0 réestimé sur le passé
        de la fenêtre seulement). Diagnostic adaptive_walk_forward, à côté
        de walk_forward_validation qui n'est pas remplacé.
    (d) Consensus L7 : poids de domaine inchangés si le régime holographique
        est indéterminé. Sinon multiplicateurs saturation / criticité /
        divergence, enregistrés dans L7['regime_weighted_consensus'].
        --no-regime-weights revient au vote v5.6.
    (e) Générateurs d'exemple hors cœur : Lorenz (RK4), Kuramoto, carte
        logistique stochastique, en plus d'Ising. --generate-example all.
        Contrôle CSD descriptif sur la transition connue, sans lancer le
        pipeline et sans prétendre le valider.
    (f) Télémétrie JSON Lines (telemetry.jsonl) : budget workers, MC, régime,
        L7, walk-forward. Pas les séries brutes.
    (g) Dashboard HTML optionnel (Plotly si présent, sinon tableau des 5
        seuils). N'altère aucun score. --no-dashboard pour le couper.
"""

    # =============================================================================
    # CONFIGURATION UTILISATEUR (Modifier ces paramètres selon vos besoins)
    # =============================================================================

    # =============================================================================
    # MODE D'ANALYSE
    # =============================================================================
    # 'fast'   : Analyse rapide, paramètres fixes, pas de bootstrap
    #            - w_size: 80, test: cohen_d, n_est: 1, boot: False
    # 'robust' : Analyse robuste, paramètres fixes, bootstrap activé
    #            - w_size: 150, test: cohen_d, n_est: 5, boot: True
    # 'stable' : Analyse stable, paramètres modifiables ci-dessous, bootstrap activé
    #            - Utilise les paramètres personnalisés définis ci-dessous
    ANALYSIS_MODE = 'fast'  # Options: 'fast', 'robust', 'stable'

    # =============================================================================
    # PARAMÈTRES PERSONNALISABLES (Mode 'stable' uniquement)
    # =============================================================================
    # Ces paramètres sont utilisés uniquement en mode 'stable'.
    # En modes 'fast' et 'robust', ils sont ignorés au profit des valeurs prédéfinies.

    # Test statistique
    STATISTICAL_TEST = 'cohen_d'  # v6.0.0 : test statistique unique, Cliff retire (voir en-tete).

    # Paramètres de fenêtrage
    WINDOW_SIZE = 80              # Taille de la fenêtre glissante
    MIN_GROUP_SIZE = 4            # Taille minimale des groupes pour tests statistiques
    MIN_SERIES_LENGTH = 80       # Longueur minimale des séries pour analyse

    # Paramètres de bootstrap
    N_ESTIMATORS = 4              # Nombre d'estimateurs pour bootstrap (mode stable)
    ENABLE_BOOTSTRAP = True      # Activer/désactiver le bootstrap

    # Paramètres de triangulation
    FULL_TRIANGULATION = False   # À activer seulement avec réplications réelles ou en analyse de sensibilité

    # Reproductibilité : une même graine donne les mêmes tirages Monte Carlo.
    # Elle peut être remplacée dans ``opt_cfg`` lors d'un appel programmatique.
    RANDOM_SEED = 42
    # v4.2.9 : diagnostics des 29 estimateurs sur les scénarios du MC de seuil.
    # La limite réduit le coût sans modifier les tirages ni le score du scan.
    MC_COMPLEXITY_ENABLED = True
    MC_COMPLEXITY_MAX_SCENARIOS = 0  # 0/None = tous les scénarios MC valides
    # v4.2.3 — TABLEAU UNIQUE DES PARAMETRES (R8). Source unique : run_pipeline
    # et le maitre lisent ce tableau. Un depassement CLI doit etre journalise
    # comme override dans les metadonnees, jamais applique en douce.
    # n_bootstrap_resamples = nombre de reechantillonnages bootstrap, PAS le
    # nombre d'estimateurs (les 29 estimateurs sont toujours calcules).
    N_BOOTSTRAP_RESAMPLES = N_ESTIMATORS
    import os
    import sys
    # Doit exister avant _default_worker_cap() (appelé à l'import, avant le bloc v5.7).
    WORKER_RESERVE_CORES = 1


    def _default_worker_cap():
        """Défaut prudent : un cœur laissé au système. Windows = 1 (spawn)."""
        cpu = os.cpu_count() or 1
        if os.name == 'nt':
            return 1
        return max(1, int(cpu) - int(WORKER_RESERVE_CORES))


    _default_max_workers = _default_worker_cap()
    PARAMETERS = {
        'modes': {
            'fast': {'n_bootstrap': 1, 'w_size': 80, 'test': 'cohen_d', 'min_grp': 2, 'min_len': 40, 'boot': False, 'window_scan': None, 'auto_optimize_threshold': True, 'optimization_iterations': 12, 'max_workers': _default_max_workers, 'estimator_profile': 'all'},
            'robust': {'n_bootstrap': 5, 'w_size': 150, 'test': 'cohen_d', 'min_grp': 3, 'min_len': 100, 'boot': True, 'window_scan': None, 'auto_optimize_threshold': True, 'max_workers': _default_max_workers, 'estimator_profile': 'all'},
            'stable': {'n_bootstrap': N_BOOTSTRAP_RESAMPLES, 'w_size': WINDOW_SIZE, 'test': STATISTICAL_TEST, 'min_grp': MIN_GROUP_SIZE, 'min_len': MIN_SERIES_LENGTH, 'boot': ENABLE_BOOTSTRAP, 'window_scan': [50, 80, 100, 120, 150, 180, 220], 'auto_optimize_threshold': True, 'max_workers': _default_max_workers, 'estimator_profile': 'all'},
            'full': {'n_bootstrap': 20, 'w_size': 220, 'test': 'cohen_d', 'min_grp': 5, 'min_len': 150, 'boot': True, 'window_scan': [50, 80, 100, 120, 150, 180, 220, 280, 350, 450], 'auto_optimize_threshold': True, 'max_workers': _default_max_workers, 'estimator_profile': 'all'},
            'analyze': {'n_bootstrap': 8, 'w_size': 120, 'test': 'cohen_d', 'min_grp': 4, 'min_len': 80, 'boot': True, 'window_scan': [80, 120, 160, 200], 'auto_optimize_threshold': True, 'max_workers': _default_max_workers, 'estimator_profile': 'all'},
            'predict': {'n_bootstrap': 3, 'w_size': 100, 'test': 'cohen_d', 'min_grp': 3, 'min_len': 80, 'boot': True, 'window_scan': None, 'auto_optimize_threshold': True, 'max_workers': _default_max_workers, 'estimator_profile': 'all'},
        },
        # Réglages transversaux du Monte-Carlo initial : indépendants du mode.
        # Les deux interrupteurs peuvent être surchargés par opt_cfg à l'appel.
        'mc_initial': {
            'threshold_optimization_enabled': True,
            'estimator_diagnostics_enabled': True,
            'estimator_diagnostics_max_scenarios': 12,
        },
        'mc_axis': {'n_paths': 200, 'harmonic_prob': 0.45, 'salience_metric': 'max_f1_velocity', 'y_ref': 'mean_of_fluxes'},
        'q1_low_range': (30.0, 45.0),
        'q1_high_range': (60.0, 75.0),
        'q2_margin_range': (5.0, 12.0),
        'q1_q2_seed_offset': 999,
    }

    # =============================================================================
    # MONTE CARLO HARMONIQUE GUIDÉ (v1)
    # =============================================================================
    # Probabilité qu'un tirage utilise une règle dérivée d'une constante
    # mathématique (φ, π, e, √2, √3). Le complément reste uniforme classique.
    HARMONIC_PROB = 0.45

    # v3.5.3 — Theiler Niveau B (décisions gelées 28 oct. 2026).
    # HARMONIC_PROB est une probabilité, jamais une valeur de Theiler.
    THEILER_FACTOR_DEFAULT = (5 ** 0.5 - 1) / 2  # 1/phi   # ≈ 0,618, plage sûre [0,5, 1,0]
    THEILER_FACTOR_MIN = 0.5
    THEILER_FACTOR_MAX = 1.0
    THEILER_MODE_DEFAULT = 'floored'     # 'floored' | 'unfloored'
    THEILER_SOURCE_DEFAULT = 'fixed'     # 'fixed' | 'mc'
    THEILER_DRAW_SEED = 4242
    # v4.2.3 R6 : PAS de seuil de secours. Un seuil invalide reste NaN.
    # FALLBACK_THRESHOLD_PCT est supprime ; toute reference doit etre NaN.
    LOUPE_MIN_CANDIDATES = 12
    LOUPE_MAX_LO = 21
    LOUPE_MIN_LO = 8
    LOUPE_RATIO = 8
    LOUPE_MAX_CANDIDATES = 801
    KNN_K_DEFAULT = 12
    MAX_LAG_TAU = 12
    KMEANS_ITERS = 12
    ANTROPY_MAX_LEN = 1000
    # v4.2.3 R5 : TEST_MAX_SAMPLE supprime, calcul complet.

    # Constantes mathématiques utilisées pour guider les tirages
    PHI   = (1 + 5 ** 0.5) / 2   # règle d'or ≈ 1.6180339887
    PI    = 3.141592653589793
    E     = 2.718281828459045
    SQRT2 = 1.4142135623730951
    SQRT3 = 1.7320508075688772

    # =============================================================================
    # COLONNE DE CONTRÔLE (CSV)
    # =============================================================================
    # Nom de la colonne à utiliser comme AXE de progression/contrôle
    # Si None, la première colonne numérique sera utilisée automatiquement
    DEFAULT_CONTROL_COLUMN = 'Time'  # Exemple: 'Progression', 'Time', 'Step', etc.

    # =============================================================================
    # v4.2.1 — RÉGLAGES À DÉCIDER EN TÊTE, AVANT DE LANCER (le CLI peut les écraser)
    # =============================================================================
    # Validation harmonique : False = comportement v4.2.0 (pas de validation).
    # True = validation active, QUEL QUE SOIT le mode (fast, robust, stable,
    # full, analyze, predict, ...).
    # RECOMMANDATION v4.3.0 : sur des séries longues (plus de 500 points),
    # activer --harmonic-validation (stabilité du raisonnement MC) plutôt que
    # la cascade de seuil, qui peut devenir fragile.
    # v5.6 : défaut aligné sur la doc en tête (défaut False). Ancien défaut True
    # (coûteux, 200 paths + 500 bootstrap + 1000 permutations par run) exige
    # désormais --harmonic-validation explicite.
    HARMONIC_VALIDATION_ENABLED = False
    HARMONIC_VALIDATION_N_PATHS = 200
    HARMONIC_VALIDATION_N_BOOTSTRAP = 500
    HARMONIC_VALIDATION_N_PERMUTATIONS = 1000
    HARMONIC_VALIDATION_N_SPLITS = 5

    # Mode de contrôle : 'single' (défaut, mode de base), 'multi' ou 'all'.
    # v5.6 : défaut aligné sur la doc en tête. Ancien défaut "all" (tous les
    # contrôles à tour de rôle) exige désormais --control-mode all explicite.
    CONTROL_MODE = "single"
    # Mode single : nom de la colonne voulue, ou None (= DEFAULT_CONTROL_COLUMN,
    # puis repli signalé sur la première colonne numérique si elle est absente).
    CONTROL_COLUMN = None
    # Mode multi : liste de noms, ex. ["Energy_Diff", "Order_r"]. Les noms
    # absents sont signalés et ignorés ; si aucun n'est valide, repli signalé.
    CONTROL_COLUMNS = None

    # =============================================================================
    # v5.6 — HORIZONS L1 / CONSENSUS : plusieurs horizons, pas un seul 15 abstrait
    # =============================================================================
    # HORIZONS_DEFAULT = 1..12. L1 calcule direction / variation / confiance pour
    # chaque horizon, puis consensus pondéré. Un seul horizon (--horizon 7 ou
    # --horizons "7") reste possible, mais ce n'est plus le défaut.
    # Coût : ~12x le L1 seul (MC + walk-forward par horizon). Sur un run fast
    # finance ~45 s, compter +15-30 s. Pour un test rapide, --horizons "1,3,6,12".
    HORIZONS_DEFAULT = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
    HORIZON_SINGLE_LEGACY = 15

    # =============================================================================
    # v5.4 — POLITIQUE DE CIBLE EN MODE MULTI / ALL
    # =============================================================================
    # 'fixed' (DEFAUT, correction v5.4) : une seule cible pour tous les controles.
    #   --target donne la cible globale. Sans --target, une cible globale unique
    #   est resolue une fois (voir _resolve_fixed_target) et reutilisee partout.
    # 'per_control' (legacy v5.3) : chaque controle reprend la premiere colonne
    #   != controle. Disponible via --target-mode per_control, mais affiche
    #   explicitement comme NON COMPARABLE entre controles.
    # Le CLI (--target-mode) ecrase ce reglage en tete quand il est fourni.
    # Le cas diagonal (cible == controle) n'est jamais silencieux : voir 19.
    TARGET_MODE = "fixed"
    TARGET_POLICY = "fixed"  # alias, meme sens que TARGET_MODE

    # =============================================================================
    # v5.7 — BUDGET WORKERS, NUMBA LOURD, DIAGNOSTICS AJOUTÉS
    # Le noyau (Q1-Q6, MC, formules) ne lit pas ces interrupteurs, sauf
    # --numba-heavy qui ne remplace un estimateur qu'après contrôle d'écart.
    # WORKER_RESERVE_CORES est défini plus haut (avant PARAMETERS).
    # =============================================================================
    WORKER_RAM_FRACTION = 0.45
    WORKER_BLAS_THREADS = 1
    # False = chemin NumPy historique, bit-à-bit celui de v5.6.
    NUMBA_HEAVY_ESTIMATORS_ENABLED = False
    ADAPTIVE_WALK_FORWARD_ENABLED = True
    REGIME_WEIGHTED_CONSENSUS_ENABLED = True
    TELEMETRY_JSONL_ENABLED = True
    DASHBOARD_ENABLED = True

    # =============================================================================
    # CHEMINS PAR DÉFAUT
    # =============================================================================
    DEFAULT_INPUT_CSV = 'ising_classique.csv'      # Auto-détection du premier CSV dans le dossier
    DEFAULT_OUTPUT_DIR = './results_universal_v5_8'

    # =============================================================================
    # IMPORTS
    # =============================================================================
    import os
    os.environ.setdefault("OMP_NUM_THREADS", str(os.cpu_count()))
    os.environ.setdefault("MKL_NUM_THREADS", str(os.cpu_count()))
    os.environ.setdefault("OPENBLAS_NUM_THREADS", str(os.cpu_count()))
    os.environ.setdefault("NUMEXPR_NUM_THREADS", str(os.cpu_count()))

    import sys
    import json
    import hashlib

    if hasattr(sys.stdout, 'reconfigure'):
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass

    import warnings
    import argparse
    import glob
    from datetime import datetime
    from pathlib import Path

    import numpy as np
    import pandas as pd
    try:
        from scipy import stats
    except ImportError as exc:
        print(
            "Dépendance manquante : scipy. Installez les dépendances du pipeline "
            "(par exemple : python -m pip install scipy numpy pandas matplotlib seaborn).",
            file=sys.stderr,
        )
        raise SystemExit(2) from exc
    import logging
    import matplotlib
    matplotlib.use('Agg')  # Backend non-interactif pour les graphiques
    logging.getLogger('matplotlib.font_manager').setLevel(logging.ERROR)
    import matplotlib.pyplot as plt
    import seaborn as sns

    # ---- Numba (optimisation SampleEn) ----
    # Attendu dans le .venv : `pip install numba`. Si présent, les fonctions njit
    # sont compilées à l'import ; sinon, un fallback vectorisé est utilisé (sans
    # erreur). Cette version les active (v4.3.0).
    try:
        from numba import jit, prange
        NUMBA_AVAILABLE = True
    except (ImportError, OSError):
        NUMBA_AVAILABLE = False
        # Fallback: prange vide si numba non disponible
        def prange(x):
            return range(x)

    # Import multiprocessing pour parallélisation
    import multiprocessing as mp
    from functools import partial, lru_cache

    # Dernier budget workers calculé (lecture seule pour le rapport / la télémétrie).
    _LAST_WORKER_BUDGET = None
    TELEMETRY_EVENTS = []
    _NUMBA_HEAVY_STATE = {
        'checked': False, 'enabled': False, 'reason': 'not_requested', 'max_abs_diff': None,
    }


    def _available_memory_bytes():
        """RAM disponible, ou None si elle n'est pas lisible. Ne jamais inventer."""
        try:
            with open('/proc/meminfo', 'r', encoding='utf-8') as fh:
                for line in fh:
                    if line.startswith('MemAvailable:'):
                        return int(line.split()[1]) * 1024
        except Exception:
            pass
        return None


    def _payload_nbytes(fluxes, control_series):
        total = 0
        try:
            total += int(np.asarray(control_series).nbytes)
        except Exception:
            pass
        if isinstance(fluxes, dict):
            for values in fluxes.values():
                try:
                    total += int(np.asarray(values).nbytes)
                except Exception:
                    continue
        return int(total)


    def resolve_worker_budget(requested=None, n_tasks=1, payload_bytes=0, explicit=False):
        """Plafond de processus pour le Monte Carlo.

    Défaut : max(1, cpu-1), encore réduit si la RAM disponible ne couvre pas
    une copie sérialisée par worker. Windows sans demande explicite : 1.
    Une demande explicite au-dessus du plafond est respectée et signalée.
    """
        cpu = int(os.cpu_count() or 1)
        n_tasks = max(1, int(n_tasks))
        logical_cap = max(1, cpu - int(WORKER_RESERVE_CORES))
        platform_default = 1 if (sys.platform == 'win32' and not explicit) else logical_cap
        mem = _available_memory_bytes()
        per_worker = max(int(payload_bytes) * 6, 80 * 1024 * 1024)
        if mem:
            memory_cap = max(1, int((float(mem) * float(WORKER_RAM_FRACTION)) // per_worker))
        else:
            memory_cap = platform_default
        safe_cap = max(1, min(platform_default, memory_cap, n_tasks, cpu))
        warning = None
        if explicit and requested is not None:
            asked = max(1, int(requested))
            chosen = max(1, min(asked, cpu, n_tasks))
            if asked > safe_cap:
                warning = (
                    f"max_workers={asked} depasse le plafond prudent {safe_cap} "
                    f"(cpu-1={logical_cap}, memoire={memory_cap}, taches={n_tasks}). "
                    "La valeur demandee est respectee. Risque RAM et context-switch. "
                    "BLAS est epingle a 1 thread par worker."
                )
        else:
            ceiling = platform_default if requested is None else max(1, int(requested))
            chosen = max(1, min(ceiling, safe_cap, n_tasks, cpu))
            asked = None if requested is None else int(requested)
        return {
            'chosen': int(chosen),
            'safe_cap': int(safe_cap),
            'logical_cap': int(logical_cap),
            'memory_cap': int(memory_cap),
            'cpu_count': int(cpu),
            'available_memory_bytes': None if mem is None else int(mem),
            'payload_bytes': int(payload_bytes),
            'per_worker_estimate_bytes': int(per_worker),
            'requested': asked,
            'explicit': bool(explicit),
            'oversubscribed_vs_safe_cap': bool(warning),
            'warning': warning,
            'blas_threads_per_worker': int(WORKER_BLAS_THREADS),
            'note': (
                'Workers bornes par cpu-1 et par la RAM. '
                'Chaque worker epingle BLAS/Numba a 1 thread. '
                'Les tirages restent seed+iteration, map ordonne.'
            ),
        }


    def _adaptive_chunksize(n_tasks, n_workers):
        """Lots : assez grands pour le pickle, au moins ~4 vagues par worker."""
        n_tasks = int(n_tasks)
        n_workers = int(n_workers)
        if n_workers <= 1 or n_tasks <= 1:
            return 1
        return max(1, int(np.ceil(n_tasks / float(n_workers * 4))))


    def _pool_worker_init():
        """Bridage BLAS/Numba dans le worker. N'affecte pas les tirages."""
        threads = str(int(WORKER_BLAS_THREADS))
        for key in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS',
                    'NUMEXPR_NUM_THREADS', 'NUMBA_NUM_THREADS'):
            os.environ[key] = threads
        try:
            import numba
            numba.set_num_threads(int(threads))
        except Exception:
            pass
        try:
            from threadpoolctl import threadpool_limits
            threadpool_limits(limits=int(threads))
        except Exception:
            pass


    def _telemetry_emit(event, **fields):
        if not TELEMETRY_JSONL_ENABLED:
            return
        rec = {
            'ts': datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'),
            'version': _legacy_globals().get('VERSION_MASTER', 'v5.7'),
            'event': str(event),
        }
        rec.update(fields)
        TELEMETRY_EVENTS.append(rec)


    def flush_telemetry_jsonl(path):
        if not TELEMETRY_JSONL_ENABLED:
            return None
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'a', encoding='utf-8') as fh:
            for rec in TELEMETRY_EVENTS:
                fh.write(json.dumps(rec, ensure_ascii=False, default=str) + '\n')
        return str(path)


    def _katz_fd_numpy(s):
        s = np.asarray(s, dtype=float).flatten()
        n = len(s)
        if n < 3:
            return np.nan
        diffs = np.diff(s)
        l_sum = np.sum(np.sqrt(1.0 + diffs ** 2))
        d_max = np.max(np.sqrt(np.arange(n) ** 2 + (s - s[0]) ** 2))
        if l_sum < 1e-12 or d_max < 1e-12:
            return 1.0
        den = np.log10(d_max) - np.log10(l_sum) + np.log10(n - 1)
        return _safe_divide(np.log10(n - 1), den)


    def _dfa_exponent_numpy(s):
        """Copie stricte de dfa_exponent (chemin historique). Sert au contrôle d'écart."""
        s = np.asarray(s).flatten()
        n = len(s)
        y = np.cumsum(s - np.mean(s))
        scales = np.unique(np.logspace(np.log10(5), np.log10(n // 4), num=10).astype(int))
        fluctuations, scales_used = [], []
        for sc in scales:
            segments = n // sc
            if segments < 1:
                continue
            y_trunc = y[:segments * sc]
            seg_matrix = y_trunc.reshape(segments, sc)
            x = np.arange(sc)
            x_mean = (sc - 1) / 2.0
            x_var = np.var(x)
            if x_var < 1e-12:
                continue
            y_m = np.mean(seg_matrix, axis=1, keepdims=True)
            cov = np.mean((seg_matrix - y_m) * (x - x_mean), axis=1)
            slope = _safe_divide(cov, x_var)
            intercept = y_m.squeeze() - slope * x_mean
            trend = slope[:, None] * x + intercept[:, None]
            rms = np.mean((seg_matrix - trend) ** 2, axis=1)
            fluctuations.append(np.sqrt(np.mean(rms)))
            scales_used.append(sc)
        _fl = np.asarray(fluctuations, dtype=float)
        _sc = np.asarray(scales_used, dtype=float)
        _ok = np.isfinite(_fl) & (_fl > 0) & np.isfinite(_sc) & (_sc > 0)
        if int(_ok.sum()) >= 3:
            slope, *_ = stats.linregress(_safe_log(_sc[_ok]), _safe_log(_fl[_ok]))
            return float(2.0 - slope) if np.isfinite(slope) else np.nan
        return np.nan


    if NUMBA_AVAILABLE:
        @jit(nopython=True, cache=True)
        def _katz_fd_numba(s):
            n = s.shape[0]
            if n < 3:
                return np.nan
            l_sum = 0.0
            for i in range(n - 1):
                d = s[i + 1] - s[i]
                l_sum += np.sqrt(1.0 + d * d)
            d_max = 0.0
            s0 = s[0]
            for i in range(n):
                dx = float(i)
                dy = s[i] - s0
                dist = np.sqrt(dx * dx + dy * dy)
                if dist > d_max:
                    d_max = dist
            if l_sum < 1e-12 or d_max < 1e-12:
                return 1.0
            den = np.log10(d_max) - np.log10(l_sum) + np.log10(float(n - 1))
            if (not np.isfinite(den)) or den == 0.0:
                return np.nan
            return np.log10(float(n - 1)) / den

        @jit(nopython=True, cache=True)
        def _dfa_exponent_numba(s):
            n = s.shape[0]
            if n < 16:
                return np.nan
            mean = 0.0
            for i in range(n):
                mean += s[i]
            mean /= float(n)
            y = np.empty(n, dtype=np.float64)
            acc = 0.0
            for i in range(n):
                acc += s[i] - mean
                y[i] = acc
            # 10 échelles log, identiques à np.unique(np.logspace(...).astype(int))
            # reconstruite ici de façon équivalente après le contrôle d'écart.
            n_scales = 10
            raw = np.empty(n_scales, dtype=np.int64)
            lo = np.log10(5.0)
            hi = np.log10(max(6.0, n / 4.0))
            for i in range(n_scales):
                t = lo + (hi - lo) * (i / float(n_scales - 1))
                raw[i] = int(10.0 ** t)
            # unique trié
            order = np.argsort(raw)
            scales = np.empty(n_scales, dtype=np.int64)
            ns = 0
            prev = -1
            for i in range(n_scales):
                v = int(raw[order[i]])
                if v != prev and v >= 5:
                    scales[ns] = v
                    ns += 1
                    prev = v
            n_fl = 0
            fl = np.empty(n_scales, dtype=np.float64)
            sc_used = np.empty(n_scales, dtype=np.float64)
            for si in range(ns):
                sc = int(scales[si])
                if sc < 5 or sc > n // 2:
                    continue
                segments = n // sc
                if segments < 1:
                    continue
                x_mean = (sc - 1) / 2.0
                x_var = 0.0
                for t in range(sc):
                    dx = float(t) - x_mean
                    x_var += dx * dx
                x_var /= float(sc)
                if x_var < 1e-12:
                    continue
                sse = 0.0
                for seg in range(segments):
                    y_m = 0.0
                    base = seg * sc
                    for t in range(sc):
                        y_m += y[base + t]
                    y_m /= float(sc)
                    cov = 0.0
                    for t in range(sc):
                        cov += (y[base + t] - y_m) * (float(t) - x_mean)
                    cov /= float(sc)
                    slope = cov / x_var
                    intercept = y_m - slope * x_mean
                    seg_sse = 0.0
                    for t in range(sc):
                        trend = slope * float(t) + intercept
                        diff = y[base + t] - trend
                        seg_sse += diff * diff
                    sse += seg_sse / float(sc)
                fl[n_fl] = np.sqrt(sse / float(segments))
                sc_used[n_fl] = float(sc)
                n_fl += 1
            if n_fl < 3:
                return np.nan
            # régression log-log, même formule que linregress sur les points gardés
            xs = np.empty(n_fl, dtype=np.float64)
            ys = np.empty(n_fl, dtype=np.float64)
            m = 0
            for i in range(n_fl):
                if fl[i] > 0.0 and sc_used[i] > 0.0 and np.isfinite(fl[i]) and np.isfinite(sc_used[i]):
                    xs[m] = np.log(sc_used[i])
                    ys[m] = np.log(fl[i])
                    m += 1
            if m < 3:
                return np.nan
            mx = 0.0
            my = 0.0
            for i in range(m):
                mx += xs[i]
                my += ys[i]
            mx /= float(m)
            my /= float(m)
            num = 0.0
            den = 0.0
            for i in range(m):
                dx = xs[i] - mx
                num += dx * (ys[i] - my)
                den += dx * dx
            if den <= 0.0 or not np.isfinite(num) or not np.isfinite(den):
                return np.nan
            slope = num / den
            if not np.isfinite(slope):
                return np.nan
            return 2.0 - slope

        @jit(nopython=True, cache=True)
        def _upper_distances_numba(mat, times, theiler):
            n = mat.shape[0]
            dim = mat.shape[1]
            m = n * (n - 1) // 2
            out = np.empty(m, dtype=np.float64)
            p = 0
            use_th = theiler > 0
            for i in range(n):
                for j in range(i + 1, n):
                    if use_th and abs(times[i] - times[j]) <= theiler:
                        out[p] = np.inf
                    else:
                        acc = 0.0
                        for k in range(dim):
                            df = mat[i, k] - mat[j, k]
                            acc += df * df
                        out[p] = np.sqrt(acc) if acc > 0.0 else 0.0
                    p += 1
            return out
    else:
        def _katz_fd_numba(s):
            return _katz_fd_numpy(s)

        def _dfa_exponent_numba(s):
            return _dfa_exponent_numpy(s)

        def _upper_distances_numba(mat, times, theiler):
            dist = _pair_distances(mat, times, theiler)
            iu = np.triu_indices(len(mat), k=1)
            return dist[iu]


    def numba_heavy_status():
        return dict(_NUMBA_HEAVY_STATE)


    def _run_numba_heavy_gate():
        """Active Numba seulement si l'écart au chemin NumPy reste sous le seuil."""
        nonlocal _NUMBA_HEAVY_STATE
        if not NUMBA_AVAILABLE:
            _NUMBA_HEAVY_STATE = {
                'checked': True, 'enabled': False, 'reason': 'numba_absent', 'max_abs_diff': None,
            }
            return
        rng = np.random.default_rng(0)
        max_diff = 0.0
        try:
            for n in (64, 128, 256):
                series = rng.normal(size=n)
                series = np.cumsum(series)  # proche d'une trajectoire intégrée
                a = float(_katz_fd_numpy(series))
                b = float(_katz_fd_numba(np.ascontiguousarray(series, dtype=np.float64)))
                if np.isfinite(a) and np.isfinite(b):
                    max_diff = max(max_diff, abs(a - b))
                elif np.isfinite(a) or np.isfinite(b):
                    max_diff = max(max_diff, 1.0)
                c = float(_dfa_exponent_numpy(series))
                d = float(_dfa_exponent_numba(np.ascontiguousarray(series, dtype=np.float64)))
                if np.isfinite(c) and np.isfinite(d):
                    max_diff = max(max_diff, abs(c - d))
                elif np.isfinite(c) or np.isfinite(d):
                    max_diff = max(max_diff, 1.0)
            mat = rng.normal(size=(36, 4))
            times = np.arange(36, dtype=float)
            ref = _pair_distances(mat, times, 2)
            iu = np.triu_indices(36, k=1)
            ref_d = ref[iu]
            nb = _upper_distances_numba(
                np.ascontiguousarray(mat, dtype=np.float64),
                np.ascontiguousarray(times, dtype=np.float64),
                2,
            )
            if ref_d.shape != nb.shape:
                max_diff = max(max_diff, 1.0)
            else:
                both = np.isfinite(ref_d) & np.isfinite(nb)
                if both.any():
                    max_diff = max(max_diff, float(np.max(np.abs(ref_d[both] - nb[both]))))
                if np.any(np.isfinite(ref_d) != np.isfinite(nb)):
                    max_diff = max(max_diff, 1.0)
        except Exception as exc:
            _NUMBA_HEAVY_STATE = {
                'checked': True, 'enabled': False,
                'reason': f'gate_error:{type(exc).__name__}:{exc}',
                'max_abs_diff': None,
            }
            print(f"[NUMBA-HEAVY] refus : controle d'ecart en erreur ({exc}). Chemin NumPy conserve.")
            return
        # 1e-6 : au-dessus du bruit ulp, en dessous d'un changement de pente utile.
        ok = np.isfinite(max_diff) and max_diff <= 1e-6
        _NUMBA_HEAVY_STATE = {
            'checked': True,
            'enabled': bool(ok),
            'reason': 'gate_passed' if ok else 'gate_failed_diff_above_1e-6',
            'max_abs_diff': float(max_diff) if np.isfinite(max_diff) else None,
            'tolerance': 1e-6,
            'estimators': ['Katz', 'DFA', 'GrassbergerProcaccia_distances'],
        }
        if ok:
            print(f"[NUMBA-HEAVY] actif (ecart max={max_diff:.3e} <= 1e-6) sur Katz, DFA, distances GP.")
        else:
            print(f"[NUMBA-HEAVY] REFUSE (ecart max={max_diff:.3e}). Chemin NumPy v5.6 conserve.")
        _telemetry_emit('numba_heavy_gate', **{k: v for k, v in _NUMBA_HEAVY_STATE.items()})


    def _use_numba_heavy():
        if not NUMBA_HEAVY_ESTIMATORS_ENABLED:
            if not _NUMBA_HEAVY_STATE.get('checked'):
                _NUMBA_HEAVY_STATE.update(checked=True, enabled=False, reason='disabled', max_abs_diff=None)
            return False
        if not _NUMBA_HEAVY_STATE.get('checked'):
            _run_numba_heavy_gate()
        return bool(_NUMBA_HEAVY_STATE.get('enabled'))


    def _upper_triangle_distances(mat, times, theiler):
        """Distances du triangle supérieur, même ordre que np.triu_indices(..., k=1)."""
        if _use_numba_heavy():
            try:
                return _upper_distances_numba(
                    np.ascontiguousarray(mat, dtype=np.float64),
                    np.ascontiguousarray(np.asarray(times, dtype=np.float64).reshape(-1), dtype=np.float64),
                    int(theiler or 0),
                )
            except Exception as exc:
                _telemetry_emit('numba_heavy_fallback', estimator='upper_distances', error=str(exc))
        dist = _pair_distances(mat, times, theiler)
        iu = np.triu_indices(len(mat), k=1)
        return dist[iu]


    # =============================================================================
    # v4.2.2 — VALIDATION HARMONIQUE INTEGREE (ex-harmonic_progress.py, lignes 46-587)
    # Copie verbatim des 6 fonctions, sans son main() ni ses constantes en double.
    # HARMONIC_CONSTANTS est defini ici car l'axe MC l'utilise ; PHI/PI/E/SQRT2/SQRT3
    # et HARMONIC_PROB existent deja dans ce fichier, avec les memes valeurs.
    # Plus aucun import externe de harmonic_progress.py : ce fichier est autonome.
    # =============================================================================
    from scipy.ndimage import gaussian_filter1d  # deja utilise par l'axe MC ci-dessous

    # =============================================================================
    # GARDE NUMERIQUE GLOBALE (v4.2.6)
    # Les observations brutes, y compris les zéros et séries constantes, ne sont
    # jamais modifiées. Les opérations mathématiques non définies renvoient NaN.
    # =============================================================================
    def _safe_divide(numerator, denominator, *, zero_value=np.nan):
        """Division sûre : NaN si dénominateur nul/non fini; conserve les zéros valides."""
        a = np.asarray(numerator, dtype=float)
        b = np.asarray(denominator, dtype=float)
        # Chemin scalaire fréquent dans les estimateurs : évite de construire
        # des tableaux temporaires et un contexte errstate pour chaque division.
        if a.ndim == 0 and b.ndim == 0:
            av, bv = float(a), float(b)
            if not np.isfinite(bv) or bv == 0.0:
                return float(zero_value)
            with np.errstate(divide='ignore', invalid='ignore', over='ignore'):
                return float(np.divide(av, bv))
        with np.errstate(divide='ignore', invalid='ignore', over='ignore'):
            out = np.divide(a, b, out=np.full(np.broadcast_shapes(a.shape, b.shape), zero_value, dtype=float),
                            where=np.isfinite(b) & (b != 0))
        if np.ndim(out) == 0:
            return float(out)
        return out


    def _safe_log(value, *, base='e'):
        """Logarithme réel défini uniquement pour x>0; sinon NaN."""
        x = np.asarray(value, dtype=float)
        if x.ndim == 0:
            xv = float(x)
            if not np.isfinite(xv) or xv <= 0.0:
                return np.nan
            with np.errstate(divide='ignore', invalid='ignore', over='ignore'):
                y = float(np.log(xv))
            if base == 10:
                y = y / np.log(10.0)
            elif base == 2:
                y = y / np.log(2.0)
            return float(y)
        with np.errstate(divide='ignore', invalid='ignore', over='ignore'):
            y = np.where(np.isfinite(x) & (x > 0), np.log(x), np.nan)
            if base == 10:
                y = y / np.log(10.0)
            elif base == 2:
                y = y / np.log(2.0)
        return float(y) if np.ndim(y) == 0 else y


    def _safe_standardize(values, ddof=1):
        """Z-score aligné; une série constante valide produit des zéros."""
        x = np.asarray(values, dtype=float)
        finite = np.isfinite(x)
        out = np.full(x.shape, np.nan, dtype=float)
        n_valid = int(finite.sum())
        if n_valid == 0:
            return out
        mu = float(np.mean(x[finite]))
        sd = float(np.std(x[finite], ddof=ddof)) if n_valid > ddof else np.nan
        if np.isfinite(sd) and sd == 0.0:
            out[finite] = 0.0
            return out
        if not np.isfinite(sd):
            return out
        out[finite] = (x[finite] - mu) / sd
        return out


    def _monotone_axis_flag(values):
        """Décrit la monotonie des valeurs finies, dans leur ordre d'origine.

    Une série constante est monotone (direction='constant'). Avec moins de
    deux observations finies, la monotonie n'est pas déterminable.
    """
        arr = np.asarray(values, dtype=float).reshape(-1)
        finite = arr[np.isfinite(arr)]
        n_valid = int(len(finite))
        n_total = int(len(arr))
        if n_valid < 2:
            return {
                'monotone': None, 'direction': 'undetermined',
                'constant': None, 'n_valid': n_valid, 'n_total': n_total,
            }

        diff = np.diff(finite)
        nondecreasing = bool(np.all(diff >= 0.0))
        nonincreasing = bool(np.all(diff <= 0.0))
        constant = bool(np.all(diff == 0.0))
        if constant:
            direction = 'constant'
        elif nondecreasing:
            direction = 'nondecreasing'
        elif nonincreasing:
            direction = 'nonincreasing'
        else:
            direction = 'non_monotone'
        return {
            'monotone': bool(nondecreasing or nonincreasing),
            'direction': direction, 'constant': constant,
            'n_valid': n_valid, 'n_total': n_total,
        }


    def _build_dual_zscore_comparison(fluxes_raw, control_series, ddof=1):
        """Construit deux standardisations indépendantes sans modifier les brutes.

    zscore_intra : chaque flux est centré/réduit par ses propres statistiques.
    zscore_control : chaque flux est exprimé dans l'échelle statistique du contrôle.
    Le second n'a de sens physique que si flux et contrôle partagent les mêmes unités.
    """
        control = np.asarray(control_series, dtype=float).reshape(-1)
        c_valid = control[np.isfinite(control)]
        c_mean = float(np.mean(c_valid)) if len(c_valid) else np.nan
        c_std = float(np.std(c_valid, ddof=ddof)) if len(c_valid) > ddof else np.nan
        control_stats = {
            'mean': c_mean if np.isfinite(c_mean) else None,
            'std': c_std if np.isfinite(c_std) else None,
            'ddof': int(ddof),
            'n_valid': int(len(c_valid)),
        }
        results = {}
        for name, raw in fluxes_raw.items():
            x = np.asarray(raw, dtype=float).reshape(-1)
            intra = _safe_standardize(x, ddof=ddof)
            if len(x) != len(control) or not np.isfinite(c_mean) or not np.isfinite(c_std) or c_std == 0.0:
                relative = np.full(x.shape, np.nan, dtype=float)
                relative_status = 'undefined_control_std_or_alignment'
            else:
                relative = _safe_divide(x - c_mean, c_std)
                relative_status = 'ok'
            finite_x = x[np.isfinite(x)]
            x_std = float(np.std(finite_x, ddof=ddof)) if len(finite_x) > ddof else np.nan
            results[name] = {
                'raw': [float(v) if np.isfinite(v) else None for v in x],
                'zscore_intra': [float(v) if np.isfinite(v) else None for v in intra],
                'zscore_control': [float(v) if np.isfinite(v) else None for v in relative],
                'intra_stats': {
                    'mean': float(np.mean(finite_x)) if len(finite_x) else None,
                    'std': x_std if np.isfinite(x_std) else None,
                    'n_valid': int(len(finite_x)),
                    'status': 'constant_convention_zero' if np.isfinite(x_std) and x_std == 0.0 else ('ok' if np.isfinite(x_std) else 'undefined'),
                },
                'control_reference_status': relative_status,
            }
        return {
            'method': 'parallel_zscores_v1',
            'ddof': int(ddof),
            'control_reference': control_stats,
            'unit_compatibility_required': True,
            'unit_compatibility_note': 'zscore_control est interprétable seulement si chaque flux et la colonne de contrôle ont des unités compatibles.',
            'fluxes': results,
        }


    def _flux_dicts_exactly_equal(left, right):
        """True uniquement si clés, formes et valeurs brutes sont identiques."""
        if not isinstance(left, dict) or not isinstance(right, dict):
            return False
        if set(left) != set(right):
            return False
        for key in left:
            a = np.asarray(left[key], dtype=float)
            b = np.asarray(right[key], dtype=float)
            if a.shape != b.shape or not np.array_equal(a, b, equal_nan=True):
                return False
        return True


    def _finite_or_nan(value):
        """Empêche l'export des Inf; NaN demeure la valeur d'indétermination."""
        try:
            v = float(value)
        except (TypeError, ValueError):
            return np.nan
        return v if np.isfinite(v) else np.nan
    from typing import Dict, Any, List, Optional  # requis par les signatures ci-dessous, avant l'import typing du maitre
    HARMONIC_CONSTANTS: Dict[str, float] = {
        'phi': PHI,
        'pi': PI,
        'e': E,
        'sqrt2': SQRT2,
        'sqrt3': SQRT3,
    }


    def _harmonic_path_stability_diagnostics(all_paths, ci_low=None, ci_high=None):
        """Diagnostics descriptifs calculés après les tirages, sans modifier les axes.

    Les métriques sont volontairement séparées de la sélection de trajectoire :
    elles ne pondèrent, ne filtrent et ne remplacent jamais l'axe principal.
    """
        paths = np.asarray(all_paths, dtype=float)
        if paths.ndim != 2 or paths.shape[0] == 0 or paths.shape[1] == 0:
            return {'status': 'insufficient_paths'}

        n_paths, n_pos = paths.shape
        finite = np.isfinite(paths)
        counts = finite.sum(axis=0)
        safe = np.where(finite, paths, np.nan)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', RuntimeWarning)
            point_std = np.nanstd(safe, axis=0, ddof=0)
            point_mean = np.nanmean(safe, axis=0)

        result = {
            'status': 'ok',
            'n_paths': int(n_paths),
            'n_positions': int(n_pos),
            'mean_transversal_std': float(np.nanmean(point_std)) if np.isfinite(point_std).any() else np.nan,
            'max_transversal_std': float(np.nanmax(point_std)) if np.isfinite(point_std).any() else np.nan,
            'mean_path': point_mean,
        }

        if ci_low is not None and ci_high is not None:
            width = np.asarray(ci_high, dtype=float) - np.asarray(ci_low, dtype=float)
            width = width[np.isfinite(width)]
            result['mean_ci_width_5_95'] = float(np.mean(width)) if width.size else np.nan
            result['max_ci_width_5_95'] = float(np.max(width)) if width.size else np.nan

        if n_paths >= 2:
            # Corrélations entre trajectoires, sans inclure la diagonale.
            corr = np.corrcoef(paths)
            tri = corr[np.triu_indices(n_paths, k=1)]
            tri = tri[np.isfinite(tri)]
            result['median_pairwise_path_correlation'] = float(np.median(tri)) if tri.size else np.nan

            # Split-half : compare les moyennes des deux moitiés indépendamment.
            mid = n_paths // 2
            if mid >= 1 and n_paths - mid >= 1:
                first = np.nanmean(paths[:mid], axis=0)
                second = np.nanmean(paths[mid:], axis=0)
                valid_pair = np.isfinite(first) & np.isfinite(second)
                if valid_pair.sum() >= 2:
                    a, b = first[valid_pair], second[valid_pair]
                    if np.std(a) > 0 and np.std(b) > 0:
                        result['split_half_mean_axis_correlation'] = float(np.corrcoef(a, b)[0, 1])
                    else:
                        result['split_half_mean_axis_correlation'] = np.nan
                    result['split_half_mean_axis_rmse'] = float(np.sqrt(np.mean((a - b) ** 2)))
                else:
                    result['split_half_mean_axis_correlation'] = np.nan
                    result['split_half_mean_axis_rmse'] = np.nan
        else:
            result['median_pairwise_path_correlation'] = np.nan
            result['split_half_mean_axis_correlation'] = np.nan
            result['split_half_mean_axis_rmse'] = np.nan

        # Éviter d'alourdir les JSON d'export avec le vecteur interne.
        result.pop('mean_path', None)
        return result


    def compute_harmonic_mc_progress_axis(
        control_series: np.ndarray,
        y_series: np.ndarray,
        n_paths: int = 200,
        harmonic_prob: float = 0.45,
        seed: int = 42,
        salience_metric: str = 'max_f1_velocity',
    ) -> Dict[str, Any]:
        """Génère un axe de progression non arbitraire par Monte Carlo Harmonique."""
        rng = np.random.default_rng(seed)
        c = np.asarray(control_series, dtype=float)
        y = np.asarray(y_series, dtype=float)
        valid = ~(np.isnan(c) | np.isnan(y))

        n_total = len(c)
        if np.sum(valid) < 10:
            base = np.linspace(0.0, 1.0, n_total)
            return {
                'progress_axis': base.copy(),
                'progress_pct': base.copy() * 100.0,
                'ci_low': base.copy(),
                'ci_high': base.copy(),
                'salience_score': 0.0,
                'selected_path_id': 0,
                'all_paths': np.tile(base, (n_paths, 1)),
                'stability_diagnostics': _harmonic_path_stability_diagnostics(
                    np.tile(base, (n_paths, 1)), base, base),
                'status': 'insufficient_data',
            }

        cv = c[valid]
        yv = y[valid]
        n_valid = len(cv)

        ranks = stats.rankdata(cv, method='average')
        base_p = (ranks - 1.0) / max(1, (n_valid - 1))

        try:
            time_corr = float(np.corrcoef(np.arange(n_valid), cv)[0, 1])
        except Exception:
            time_corr = 0.0
        if time_corr < -0.20:
            base_p = 1.0 - base_p

        all_paths = np.zeros((n_paths, n_valid))
        n_segments = max(3, int(n_valid / 20))
        segment_bounds = np.linspace(0, n_valid - 1, n_segments + 1).astype(int)

        for i in range(n_paths):
            path = base_p.copy()

            for seg in range(n_segments):
                start = int(segment_bounds[seg])
                end = int(min(segment_bounds[seg + 1], n_valid - 1))
                if end <= start:
                    continue

                segment_len = end - start + 1
                seg_idx = np.arange(segment_len, dtype=float)

                if rng.random() < harmonic_prob:
                    const_name = rng.choice(list(HARMONIC_CONSTANTS.keys()))
                    const_val = float(HARMONIC_CONSTANTS[const_name])
                    warp = seg_idx / max(1.0, (segment_len - 1.0))
                    warp = np.power(warp, const_val / 2.0)
                    if warp[-1] > 0:
                        warp = warp / warp[-1]
                    else:
                        warp = np.linspace(0.0, 1.0, segment_len)
                else:
                    warp = seg_idx / max(1.0, (segment_len - 1.0))
                    noise = rng.normal(0.0, 0.05, segment_len)
                    warp = np.clip(warp + noise, 0.0, 1.0)
                    w_min, w_max = float(warp.min()), float(warp.max())
                    if w_max > w_min:
                        warp = (warp - w_min) / (w_max - w_min)
                    else:
                        warp = np.linspace(0.0, 1.0, segment_len)

                global_idx = np.arange(start, end + 1, dtype=float)
                anchor_idx = np.linspace(start, end, segment_len)
                path[start:end + 1] = np.interp(global_idx, anchor_idx, warp)

            path = np.maximum.accumulate(path)
            p_min, p_max = float(path[0]), float(path[-1])
            if p_max > p_min:
                path = (path - p_min) / (p_max - p_min)
            else:
                path = np.linspace(0.0, 1.0, n_valid)

            all_paths[i, :] = path

        salience_scores = np.zeros(n_paths)
        for i in range(n_paths):
            p = all_paths[i, :]
            sort_idx = np.argsort(p)
            p_sorted = p[sort_idx]
            y_sorted = yv[sort_idx]
            if len(p_sorted) < 10:
                salience_scores[i] = 0.0
                continue
            diffs = np.diff(p_sorted)
            if np.any(diffs <= 0):
                p_coord = np.linspace(float(p_sorted[0]), float(p_sorted[-1]), len(p_sorted))
            else:
                p_coord = p_sorted
            y_smooth_p = gaussian_filter1d(y_sorted, sigma=3.0)
            f1 = np.gradient(y_smooth_p, p_coord)
            if salience_metric == 'max_f1_velocity':
                salience_scores[i] = float(np.max(np.abs(f1)))
            elif salience_metric == 'max_curvature':
                f2 = np.gradient(f1, p_coord)
                salience_scores[i] = float(np.max(np.abs(f2)))
            elif salience_metric == 'min_entropy':
                hist, _ = np.histogram(y_sorted, bins=min(10, max(2, len(y_sorted) // 5)))
                probs = hist.astype(float) / max(1.0, float(hist.sum()))
                probs = probs[probs > 0]
                salience_scores[i] = -float(np.sum(probs * _safe_log(probs)))
            else:
                salience_scores[i] = float(np.max(np.abs(f1)))

        if salience_metric == 'min_entropy':
            selected_id = int(np.argmin(salience_scores))
        else:
            selected_id = int(np.argmax(salience_scores))

        selected_path = all_paths[selected_id, :].copy()
        ci_low = np.percentile(all_paths, 5.0, axis=0)
        ci_high = np.percentile(all_paths, 95.0, axis=0)

        full_axis = np.full(n_total, np.nan)
        full_pct = np.full(n_total, np.nan)
        full_ci_low = np.full(n_total, np.nan)
        full_ci_high = np.full(n_total, np.nan)

        full_axis[valid] = selected_path
        full_pct[valid] = selected_path * 100.0
        full_ci_low[valid] = ci_low
        full_ci_high[valid] = ci_high

        s_axis = pd.Series(full_axis).interpolate(limit_direction='both').bfill().ffill().values
        s_pct = pd.Series(full_pct).interpolate(limit_direction='both').bfill().ffill().values
        s_ci_low = pd.Series(full_ci_low).interpolate(limit_direction='both').bfill().ffill().values
        s_ci_high = pd.Series(full_ci_high).interpolate(limit_direction='both').bfill().ffill().values

        return {
            'progress_axis': s_axis,
            'progress_pct': s_pct,
            'ci_low': s_ci_low,
            'ci_high': s_ci_high,
            'salience_score': float(salience_scores[selected_id]),
            'selected_path_id': selected_id,
            'all_paths': all_paths,
            'stability_diagnostics': _harmonic_path_stability_diagnostics(
                all_paths, ci_low, ci_high),
            'status': 'ok',
        }


    def compute_5_threshold_cascade_harmonic(
        p_axis: np.ndarray,
        y_series: np.ndarray,
        smooth_sigma: float = 3.0,
        min_dist_rel: float = 0.05,
        f2_threshold_rel: float = 0.15,
        f1_stability_rel: float = 0.05,
        n_quantile_zones: int = 5,
    ) -> Dict[str, Any]:
        """Calcule la cascade des 5 seuils critiques sur l'axe stochastique harmonique relatif."""
        p = np.asarray(p_axis, dtype=float)
        y = np.asarray(y_series, dtype=float)
        valid = ~(np.isnan(p) | np.isnan(y))

        if np.sum(valid) < 10:
            p_min, p_max = float(np.nanmin(p)), float(np.nanmax(p))
            if not np.isfinite(p_min) or not np.isfinite(p_max):
                p_min, p_max = 0.0, 1.0
            span = p_max - p_min
            # v4.2.3 R6 : zones NaN, pas de zones inventees sur la portee.
            zones = [np.nan, np.nan, np.nan, np.nan, np.nan]
            return {
                'status': 'insufficient_data',
                'T_-2_F2_pre_onset': zones[0],
                'T_-1_F1_pre_inflection': zones[1],
                'T_0_Monte_Carlo_Central': zones[2],
                'T_+1_F1_post_deceleration': zones[3],
                'T_+2_F2_post_attractor': zones[4],
                'zones': zones,
                'max_F1_velocity': 0.0,
                'max_F2_curvature': 0.0,
                'separation_score': 0.0,
                'p_unit': '[0,1]' if p_max <= 1.5 else '[0,100]',
            }

        p_clean = p[valid]
        y_clean = y[valid]
        sort_idx = np.argsort(p_clean)
        p_sorted = p_clean[sort_idx]
        y_sorted = y_clean[sort_idx]

        y_smooth = gaussian_filter1d(y_sorted, sigma=smooth_sigma)

        diffs = np.diff(p_sorted)
        if np.any(diffs <= 0):
            p_coord = np.linspace(float(p_sorted[0]), float(p_sorted[-1]), len(p_sorted))
        else:
            p_coord = p_sorted

        f1 = np.gradient(y_smooth, p_coord)
        f2 = np.gradient(f1, p_coord)

        idx_t0 = int(np.argmax(np.abs(f1)))
        t0 = float(p_sorted[idx_t0])

        p_span = float(p_sorted[-1] - p_sorted[0]) if (p_sorted[-1] - p_sorted[0]) > 0 else 1.0
        min_dist = max(min_dist_rel * p_span, 1e-6)

        pre_indices = np.where(p_sorted < t0 - min_dist)[0]
        if len(pre_indices) > 5:
            max_f2_pre = float(np.max(np.abs(f2[pre_indices])))
            f2_thresh = f2_threshold_rel * max_f2_pre
            cand_t_minus_2 = pre_indices[np.where(np.abs(f2[pre_indices]) >= f2_thresh)[0]]
            idx_t_minus_2 = int(cand_t_minus_2[0]) if len(cand_t_minus_2) > 0 else int(pre_indices[0])
            idx_t_minus_1 = int(pre_indices[np.argmax(np.abs(f2[pre_indices]))])
            # L'ordre des cinq seuils est une contrainte structurelle.
            idx_t_minus_2, idx_t_minus_1 = sorted((idx_t_minus_2, idx_t_minus_1))
            t_minus_2 = float(p_sorted[idx_t_minus_2])
            t_minus_1 = float(p_sorted[idx_t_minus_1])
        else:
            t_minus_2 = float(max(p_sorted[0], t0 - 2 * min_dist))
            t_minus_1 = float(max(p_sorted[0], t0 - min_dist))

        post_indices = np.where(p_sorted > t0 + min_dist)[0]
        if len(post_indices) > 5:
            idx_t_plus_1 = int(post_indices[np.argmax(np.abs(f2[post_indices]))])
            t_plus_1 = float(p_sorted[idx_t_plus_1])
            f1_thresh = f1_stability_rel * float(np.abs(f1[idx_t0]))
            stable_post = post_indices[np.where(np.abs(f1[post_indices]) <= f1_thresh)[0]]
            idx_t_plus_2 = int(stable_post[0]) if len(stable_post) > 0 else int(p_sorted.size - 1)
            idx_t_plus_2 = max(idx_t_plus_1, idx_t_plus_2)
            t_plus_2 = float(p_sorted[idx_t_plus_2])
        else:
            t_plus_1 = float(min(p_sorted[-1], t0 + min_dist))
            t_plus_2 = float(min(p_sorted[-1], t0 + 2 * min_dist))

        zones = [t_minus_2, t_minus_1, t0, t_plus_1, t_plus_2]
        p_unit = '[0,1]' if float(np.nanmax(p)) <= 1.5 else '[0,100]'

        # Score de séparation Cohen's d des régimes avant/après T0
        pre_y = y_sorted[p_sorted < t0]
        post_y = y_sorted[p_sorted >= t0]
        if len(pre_y) >= 2 and len(post_y) >= 2:
            v1, v2 = float(np.var(pre_y, ddof=1)), float(np.var(post_y, ddof=1))
            pooled = np.sqrt((v1 + v2) / 2.0)
            cohen_score = _safe_divide(abs(np.mean(post_y) - np.mean(pre_y)), pooled)
        else:
            cohen_score = np.nan

        return {
            'status': 'ok',
            'T_-2_F2_pre_onset': t_minus_2,
            'T_-1_F1_pre_inflection': t_minus_1,
            'T_0_Monte_Carlo_Central': t0,
            'T_+1_F1_post_deceleration': t_plus_1,
            'T_+2_F2_post_attractor': t_plus_2,
            'zones': zones,
            'max_F1_velocity': float(np.max(np.abs(f1))),
            'max_F2_curvature': float(np.max(np.abs(f2))),
            'separation_score': cohen_score,
            'p_unit': p_unit,
        }



    def bootstrap_threshold_ci(
        p_axis: np.ndarray,
        y_series: np.ndarray,
        n_bootstrap: int = 500,
        alpha: float = 0.05,
        seed: int = 42,
        min_dist_rel: float = 0.05,
        block_length: Optional[int] = None,
    ) -> Dict[str, Any]:
        """IC par moving-block bootstrap : conserve la dépendance temporelle locale."""
        if not 0.0 < alpha < 1.0:
            raise ValueError("alpha doit être compris strictement entre 0 et 1.")
        if n_bootstrap < 1:
            raise ValueError("n_bootstrap doit être >= 1.")

        p = np.asarray(p_axis, dtype=float).ravel()
        y = np.asarray(y_series, dtype=float).ravel()
        if p.size != y.size:
            raise ValueError("p_axis et y_series doivent avoir la même longueur.")
        valid = np.isfinite(p) & np.isfinite(y)
        p, y = p[valid], y[valid]
        n = len(p)
        if n < 30:
            return {"status": "insufficient_data", "n": n}

        # Longueur par défaut : règle cube-root, bornée pour éviter des blocs extrêmes.
        L = int(block_length or max(2, round(n ** (1.0 / 3.0))))
        L = min(max(2, L), max(2, n // 3))
        rng = np.random.default_rng(seed)
        names = ("T_-2", "T_-1", "T_0", "T_+1", "T_+2")
        samples = {k: [] for k in names}

        for _ in range(int(n_bootstrap)):
            starts = rng.integers(0, n, size=int(np.ceil(n / L)))
            idx = np.concatenate([(s + np.arange(L)) % n for s in starts])[:n]
            try:
                result = compute_5_threshold_cascade_harmonic(
                    p[idx], y[idx], min_dist_rel=min_dist_rel
                )
                if result.get("status") == "ok":
                    for key, value in zip(names, result["zones"]):
                        if np.isfinite(value):
                            samples[key].append(float(value))
            except (ValueError, FloatingPointError, IndexError):
                continue

        estimates = {}
        min_valid = max(10, int(np.ceil(n_bootstrap * 0.10)))
        for key, values in samples.items():
            a = np.asarray(values, dtype=float)
            if len(a) < min_valid:
                estimates[key] = {
                    "estimate": None, "ci_low": None, "ci_high": None,
                    "p5": None, "p95": None, "std": None, "n_valid": int(len(a))
                }
            else:
                estimates[key] = {
                    "estimate": float(np.median(a)),
                    "ci_low": float(np.quantile(a, alpha / 2)),
                    "ci_high": float(np.quantile(a, 1 - alpha / 2)),
                    "p5": float(np.quantile(a, 0.05)),
                    "p95": float(np.quantile(a, 0.95)),
                    "std": float(np.std(a, ddof=1)) if len(a) > 1 else 0.0,
                    "n_valid": int(len(a))
                }
        return {
            "status": "ok",
            "method": "moving_block_bootstrap",
            "block_length": int(L),
            "alpha": float(alpha),
            "n_bootstrap": int(n_bootstrap),
            "thresholds": estimates
        }



    def permutation_test_threshold_significance(
        p_axis: np.ndarray,
        y_series: np.ndarray,
        n_permutations: int = 1000,
        seed: int = 42,
        min_dist_rel: float = 0.05,
        block_length: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Test par permutation de blocs circulaires, préservant l'autocorrélation locale."""
        if n_permutations < 1:
            raise ValueError("n_permutations doit être >= 1.")
        p = np.asarray(p_axis, dtype=float).ravel()
        y = np.asarray(y_series, dtype=float).ravel()
        if p.size != y.size:
            raise ValueError("p_axis et y_series doivent avoir la même longueur.")
        valid = np.isfinite(p) & np.isfinite(y)
        p, y = p[valid], y[valid]
        n = len(p)
        if n < 30:
            return {
                "status": "insufficient_data", "n": n,
                "p_value": None, "significant": None
            }

        L = int(block_length or max(2, round(n ** (1.0 / 3.0))))
        L = min(max(2, L), max(2, n // 3))
        observed = compute_5_threshold_cascade_harmonic(
            p, y, min_dist_rel=min_dist_rel
        )
        if observed.get("status") != "ok":
            return {"status": "insufficient_data", "reason": "observed_cascade_invalid"}
        observed_score = float(observed.get("separation_score", 0.0))
        rng = np.random.default_rng(seed)
        null_scores = []
        n_attempts = 0
        max_attempts = int(n_permutations) * 3

        # Déplacer des blocs entiers en ordre aléatoire : la structure intra-bloc
        # est conservée, contrairement à une permutation point par point.
        while len(null_scores) < int(n_permutations) and n_attempts < max_attempts:
            n_attempts += 1
            starts = np.arange(0, n, L)
            blocks = [y[s:min(s + L, n)] for s in starts]
            order = rng.permutation(len(blocks))
            y_null = np.concatenate([blocks[i] for i in order])[:n]
            try:
                result = compute_5_threshold_cascade_harmonic(
                    p, y_null, min_dist_rel=min_dist_rel
                )
                if result.get("status") == "ok":
                    null_scores.append(float(result.get("separation_score", 0.0)))
            except (ValueError, FloatingPointError, IndexError):
                continue

        if not null_scores:
            return {"status": "failed", "reason": "no_valid_null_permutations"}
        null = np.asarray(null_scores, dtype=float)
        # Correction +1 : p-value Monte-Carlo non nulle.
        p_value = float((1 + np.sum(null >= observed_score)) / (1 + len(null)))
        return {
            "status": "ok",
            "method": "block_permutation",
            "block_length": int(L),
            "p_value": p_value,
            "significant": bool(p_value < 0.05),
            "observed_score": observed_score,
            "null_mean": float(np.mean(null)),
            "null_std": float(np.std(null, ddof=1)) if len(null) > 1 else 0.0,
            "null_p95": float(np.quantile(null, 0.95)),
            "n_permutations": int(len(null))
        }



    def walk_forward_threshold_validation(
        p_axis: np.ndarray,
        y_series: np.ndarray,
        n_splits: int = 5,
        horizon: int = 15,
        min_dist_rel: float = 0.05,
        seed: int = 42,
    ) -> Dict[str, Any]:
        """
    Diagnostic walk-forward strictement causal.

    Un seuil vrai ne peut pas être calculé à partir de la série complète puis
    réutilisé comme vérité terrain dans les folds. Sans labels d'événements
    indépendants, précision/rappel/F1 ne sont pas estimables. Cette fonction
    rapporte donc les estimations faites sur le seul passé et les observations
    ultérieures, sans fabriquer de métriques de classification.
    """
        p = np.asarray(p_axis, dtype=float).ravel()
        y = np.asarray(y_series, dtype=float).ravel()
        if p.size != y.size:
            raise ValueError("p_axis et y_series doivent avoir la même longueur.")
        if n_splits < 1 or horizon < 1:
            raise ValueError("n_splits et horizon doivent être >= 1.")
        valid = np.isfinite(p) & np.isfinite(y)
        p, y = p[valid], y[valid]
        n = len(p)
        if n < 50:
            return {
                "status": "insufficient_data", "n": n,
                "mean_precision": None, "mean_recall": None, "mean_f1": None,
                "reason": "at_least_50_valid_observations_required"
            }

        folds = []
        for split in range(int(n_splits)):
            cut = int(n * (split + 1) / (n_splits + 1))
            if cut < 20:
                continue
            train_p, train_y = p[:cut], y[:cut]
            test_end = min(n, cut + int(horizon))
            test_p, test_y = p[cut:test_end], y[cut:test_end]
            if len(test_y) < 3:
                continue

            train_result = compute_5_threshold_cascade_harmonic(
                train_p, train_y, min_dist_rel=min_dist_rel
            )
            if train_result.get("status") != "ok":
                continue
            t0_train = float(train_result["T_0_Monte_Carlo_Central"])
            # Mesure descriptive du segment futur uniquement; elle n'est pas
            # transformée en label vrai ni utilisée pour réestimer le seuil passé.
            future_delta = float(np.nanmean(test_y) - np.nanmean(train_y[-min(len(train_y), len(test_y)):]))
            folds.append({
                "split": int(split),
                "train_size": int(len(train_y)),
                "test_size": int(len(test_y)),
                "t0_estimated_from_past": t0_train,
                "train_axis_min": float(np.nanmin(train_p)),
                "train_axis_max": float(np.nanmax(train_p)),
                "test_axis_min": float(np.nanmin(test_p)),
                "test_axis_max": float(np.nanmax(test_p)),
                "future_mean_shift_descriptive": future_delta
            })

        return {
            "status": "diagnostic_only" if folds else "insufficient_data",
            "evaluation": "causal_threshold_estimation_without_ground_truth",
            "classification_metrics_available": False,
            "reason": "Independent event labels are required to calculate precision, recall and F1.",
            "n_splits": int(len(folds)),
            "horizon": int(horizon),
            "fold_results": folds,
            "mean_precision": None,
            "mean_recall": None,
            "mean_f1": None,
            "mean_t0_error_pct": None,
            "std_t0_error_pct": None
        }


    def export_validation_report(
        p_axis: np.ndarray,
        y_series: np.ndarray,
        output_path: str = 'validation_report.json',
        n_bootstrap: int = 500,
        n_permutations: int = 1000,
        n_splits: int = 5,
        seed: int = 42,
    ) -> Dict[str, Any]:
        """Génère et exporte le rapport de validation statistique au format JSON."""
        import json
        from pathlib import Path

        report: Dict[str, Any] = {
            'method': 'harmonic_mc_progress_validation',
            'seed': seed,
            'n_bootstrap': n_bootstrap,
            'n_permutations': n_permutations,
            'n_splits': n_splits,
        }

        report['bootstrap_ci'] = bootstrap_threshold_ci(
            p_axis, y_series, n_bootstrap=n_bootstrap, seed=seed
        )

        report['permutation_test'] = permutation_test_threshold_significance(
            p_axis, y_series, n_permutations=n_permutations, seed=seed
        )

        report['walk_forward'] = walk_forward_threshold_validation(
            p_axis, y_series, n_splits=n_splits, seed=seed
        )

        try:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False, default=float)
            report['export_status'] = 'success'
        except Exception as exc:
            report['export_error'] = str(exc)
            report['export_status'] = 'failed'

        return report

    HARMONIC_PROGRESS_AVAILABLE = True  # integre, plus d'import externe

    # Configuration matplotlib pour des graphiques de qualité
    plt.rcParams['figure.figsize'] = (12, 8)
    plt.rcParams['font.size'] = 10
    plt.rcParams['axes.labelsize'] = 12
    plt.rcParams['axes.titlesize'] = 14
    plt.rcParams['xtick.labelsize'] = 10
    plt.rcParams['ytick.labelsize'] = 10
    plt.rcParams['legend.fontsize'] = 10
    plt.rcParams['figure.dpi'] = 100

    # Conserver les avertissements visibles : ils signalent souvent une estimation
    # instable, une série trop courte ou une donnée insuffisante.
    warnings.filterwarnings('default')

    # =============================================================================
    # ESTIMATEURS DE COMPLEXITÉ — Versions standalone exportables
    # =============================================================================
    antropy = None
    nolds = None

    def get_katz_fd(s):
        s = np.asarray(s).flatten()
        if _use_numba_heavy():
            try:
                return float(_katz_fd_numba(np.ascontiguousarray(s, dtype=np.float64)))
            except Exception as exc:
                _telemetry_emit('numba_heavy_fallback', estimator='Katz', error=str(exc))
        n = len(s)
        if n < 3:
            return np.nan
        diffs = np.diff(s)
        l_sum = np.sum(np.sqrt(1.0 + diffs**2))
        d_max = np.max(np.sqrt(np.arange(n)**2 + (s - s[0])**2))
        if l_sum < 1e-12 or d_max < 1e-12:
            return 1.0
        den = np.log10(d_max) - np.log10(l_sum) + np.log10(n - 1)
        return _safe_divide(np.log10(n - 1), den)

    def higuchi_fd(s, k_max=10):
        """Dimension fractale de Higuchi (version standalone)."""
        s = np.asarray(s).flatten()
        n = len(s)
        k_max = min(k_max, n // 4)
        lk, k_vals = [], []
        for k in range(1, k_max + 1):
            lengths = []
            for m in range(k):
                n_elements = (n - 1 - m) // k
                if n_elements < 2:
                    continue
                idxA = m + np.arange(1, n_elements + 1) * k
                idxB = m + np.arange(n_elements) * k
                sum_diffs = np.sum(np.abs(s[idxA] - s[idxB]))
                norm_factor = (n - 1) / (n_elements * k)
                lengths.append(sum_diffs * norm_factor / k)
            if lengths:
                lk.append(np.mean(lengths))
                k_vals.append(k)
        _lk = np.asarray(lk, dtype=float)
        _kv = np.asarray(k_vals, dtype=float)
        _ok = np.isfinite(_lk) & (_lk > 0) & np.isfinite(_kv) & (_kv > 0)
        if int(_ok.sum()) >= 3:
            slope, *_ = stats.linregress(_safe_log(1.0 / _kv[_ok]), _safe_log(_lk[_ok]))
            return float(slope) if np.isfinite(slope) and abs(slope) < 5.0 else np.nan
        return np.nan

    def dfa_exponent(s):
        """DFA: Detrended Fluctuation Analysis (version standalone)."""
        if _use_numba_heavy():
            try:
                arr = np.ascontiguousarray(np.asarray(s, dtype=float).flatten(), dtype=np.float64)
                return float(_dfa_exponent_numba(arr))
            except Exception as exc:
                _telemetry_emit('numba_heavy_fallback', estimator='DFA', error=str(exc))
        s = np.asarray(s).flatten()
        n = len(s)
        y = np.cumsum(s - np.mean(s))
        scales = np.unique(np.logspace(np.log10(5), np.log10(n // 4), num=10).astype(int))
        fluctuations, scales_used = [], []
        for sc in scales:
            segments = n // sc
            if segments < 1:
                continue
            y_trunc = y[:segments * sc]
            seg_matrix = y_trunc.reshape(segments, sc)
            x = np.arange(sc)
            x_mean = (sc - 1) / 2.0
            x_var = np.var(x)
            if x_var < 1e-12:
                continue
            y_m = np.mean(seg_matrix, axis=1, keepdims=True)
            cov = np.mean((seg_matrix - y_m) * (x - x_mean), axis=1)
            slope = _safe_divide(cov, x_var)
            intercept = y_m.squeeze() - slope * x_mean
            trend = slope[:, None] * x + intercept[:, None]
            rms = np.mean((seg_matrix - trend) ** 2, axis=1)
            fluctuations.append(np.sqrt(np.mean(rms)))
            scales_used.append(sc)
        _fl = np.asarray(fluctuations, dtype=float)
        _sc = np.asarray(scales_used, dtype=float)
        _ok = np.isfinite(_fl) & (_fl > 0) & np.isfinite(_sc) & (_sc > 0)
        if int(_ok.sum()) >= 3:
            slope, *_ = stats.linregress(_safe_log(_sc[_ok]), _safe_log(_fl[_ok]))
            return float(2.0 - slope) if np.isfinite(slope) else np.nan
        return np.nan

    def hurst_rs(s):
        """Exposant de Hurst par méthode R/S (version standalone)."""
        s = np.asarray(s).flatten()
        n = len(s)
        max_l = n // 2
        if max_l < 8:
            return np.nan
        lengths = np.unique(np.logspace(np.log10(8), np.log10(max_l), num=10).astype(int))
        vals, lengths_used = [], []
        for l in lengths:
            chunks = n // l
            if chunks < 1:
                continue
            seg = s[:chunks * l].reshape(chunks, l)
            means = np.mean(seg, axis=1, keepdims=True)
            stds = np.std(seg, axis=1, ddof=1)
            valid = stds > 1e-10
            if not np.any(valid):
                continue
            seg_v = seg[valid]
            means_v = means[valid]
            stds_v = stds[valid]
            y = np.cumsum(seg_v - means_v, axis=1)
            y0 = np.hstack([np.zeros((len(y), 1)), y])
            r = np.max(y0, axis=1) - np.min(y0, axis=1)
            rs = _safe_divide(r, stds_v)
            if len(rs) > 0:
                vals.append(np.mean(rs))
                lengths_used.append(l)
        _vals = np.asarray(vals, dtype=float)
        _lens = np.asarray(lengths_used, dtype=float)
        _ok = np.isfinite(_vals) & (_vals > 0) & np.isfinite(_lens) & (_lens > 0)
        if int(_ok.sum()) >= 3:
            slope, *_ = stats.linregress(_safe_log(_lens[_ok]), _safe_log(_vals[_ok]))
            return float(slope) if np.isfinite(slope) else np.nan
        return np.nan

    def _count_matches_numba(x, n, r, m_len):
        """Version Numba-optimisée pour compter les correspondances de templates."""
        count = 0
        # Les templates valides sont x[0:m_len] ... x[n-m_len:n].
        # Le dernier indice de départ (n-m_len) doit donc être inclus.
        for i in range(n - m_len):
            for j in range(i + 1, n - m_len + 1):
                match = True
                for k in range(m_len):
                    if abs(x[i + k] - x[j + k]) >= r:
                        match = False
                        break
                if match:
                    count += 1
        return count

    # Compiler la fonction Numba si disponible
    if NUMBA_AVAILABLE:
        _count_matches_numba = jit(nopython=True)(_count_matches_numba)

    def sample_entropy_individual(s, m=2):
        """Sample Entropy (version standalone avec optimisation Numba si disponible)."""
        x = np.asarray(s).flatten()[:min(400, len(s))]
        n = len(x)
        r = 0.2 * np.std(x)
        if r < 1e-12 or n < m + 2:
            return np.nan
    
        try:
            if NUMBA_AVAILABLE:
                # Version optimisée Numba
                cm = _count_matches_numba(x, n, r, m)
                cm1 = _count_matches_numba(x, n, r, m + 1)
            else:
                # Version fallback vectorisée
                def count_matches(m_len):
                    count = 0
                    templates = np.array([x[i:i+m_len] for i in range(n - m_len + 1)])
                    for i in range(len(templates)):
                        diffs = np.max(np.abs(templates[i+1:] - templates[i]), axis=1)
                        count += np.sum(diffs < r)
                    return count
                cm = count_matches(m)
                cm1 = count_matches(m + 1)
        
            if cm > 0 and cm1 > 0:
                ratio = _safe_divide(cm1, cm)
                return _safe_log(ratio) * -1.0
        except Exception:
            pass
        return np.nan

    ESTIMATOR_NAMES = ['Higuchi', 'DFA', 'Katz', 'Hurst', 'SampleEn', 'Petrosian', 'Sevcik', 'BoxCounting', 'PermutationEntropy', 'CorrelationD2', 'GrassbergerProcaccia', 'InformationD1', 'VisibilityGraph', 'TwoNN', 'DANCo', 'Fisher', 'LevinaBickel', 'PCAIntrinsic', 'LocalPCA', 'GraphDimension', 'PersistentHomology', 'MFA', 'KolmogorovLZ', 'SpectralBeta', 'SpectralDimension', 'Hurst2mH', 'Lyapunov', 'MultifractalDeltaAlpha', 'SingularityFmax']
    EXTRA_ESTIMATOR_NAMES = [n for n in ESTIMATOR_NAMES if n not in ('Higuchi', 'DFA', 'Katz', 'Hurst', 'SampleEn')]
    # v4.2.3 R11 — TAXONOMIE EN TETE, STRUCTURANTE. Elle pilote le regroupement
    # des le debut (paysage, tension), pas seulement en fin de chaine.
    # Partition verifiee a l'import : 29 noms, chacun une seule fois.
    ESTIMATOR_CLASSES = {
        "saturation": ["Higuchi", "DFA", "Katz", "Petrosian", "Sevcik", "BoxCounting", "Hurst2mH", "PermutationEntropy"],
        "criticality": ["CorrelationD2", "GrassbergerProcaccia", "InformationD1", "VisibilityGraph", "TwoNN", "DANCo", "Fisher"],
        "divergence": ["LevinaBickel", "PCAIntrinsic", "LocalPCA", "GraphDimension", "PersistentHomology", "MFA", "KolmogorovLZ"],
        "null_reference": ["SpectralBeta", "SpectralDimension", "Hurst", "SampleEn", "Lyapunov", "MultifractalDeltaAlpha", "SingularityFmax"],
    }
    def _check_estimator_partition():
        _all = [n for _cls in ESTIMATOR_CLASSES.values() for n in _cls]
        if sorted(_all) != sorted(ESTIMATOR_NAMES) or len(_all) != len(set(_all)):
            raise ValueError(f"Partition des classes invalide : {_all} vs {ESTIMATOR_NAMES}")
    _check_estimator_partition()
    def estimator_class(name):
        for _cls, _names in ESTIMATOR_CLASSES.items():
            if name in _names:
                return _cls
        return "unknown"

    # v5.2 — Qui entre dans D / T_log = (d-4)*log(n).
    # ESTIMATOR_CLASSES reste la taxonomie complete des 29 (TLog.txt).
    # DIMENSION_FOR_TLOG ne retire personne de la classe : il ne selectionne
    # que les sorties interpretables comme dimension pour la couche geometrique.
    # Les autres restent dans la couche relative (z croise + Cohen-d).
    DIMENSION_FOR_TLOG = {
        "saturation": ["Higuchi", "Katz", "Petrosian", "Sevcik", "BoxCounting", "Hurst2mH", "DFA"],
        "criticality": ["CorrelationD2", "GrassbergerProcaccia", "InformationD1", "VisibilityGraph", "TwoNN", "DANCo", "Fisher"],
        "divergence": ["LevinaBickel", "PCAIntrinsic", "LocalPCA", "GraphDimension", "PersistentHomology", "MFA"],
        "null_reference": ["SpectralDimension"],
    }
    # Sorties non-dimensionnelles (ou non branchables sur d=4) : toujours lues.
    NON_DIMENSION_REASON = {
        "PermutationEntropy": "entropie normalisee (0,1], ancre de saturation dans la taxonomie, pas un d pour T_log",
        "KolmogorovLZ": "nombre de productions LZ76, non borne ; ancre de divergence relative, pas une dimension de Hausdorff",
        "SpectralBeta": "pente spectrale, signature null, pas un d",
        "Hurst": "exposant R/S ; la dimension de graphe 2-H est Hurst2mH / DFA",
        "SampleEn": "entropie echantillonnale, signature null",
        "Lyapunov": "exposant de Lyapunov, signature de stabilite, pas un d",
        "MultifractalDeltaAlpha": "largeur de spectre multifractal, signature null",
        "SingularityFmax": "maximum de f(alpha), signature null",
    }

    def _check_dimension_for_tlog_partition():
        for cls, names in DIMENSION_FOR_TLOG.items():
            if cls not in ESTIMATOR_CLASSES:
                raise ValueError(f"classe T_log inconnue: {cls}")
            for n in names:
                if n not in ESTIMATOR_CLASSES[cls]:
                    raise ValueError(f"{n} hors classe {cls} pour T_log")
        for n, _reason in NON_DIMENSION_REASON.items():
            if estimator_class(n) == "unknown":
                raise ValueError(f"non-dimension hors partition: {n}")
        covered = {n for names in DIMENSION_FOR_TLOG.values() for n in names}
        non = set(NON_DIMENSION_REASON)
        if covered & non:
            raise ValueError(f"chevauchement dimension/non-dimension: {covered & non}")
        if sorted(covered | non) != sorted(ESTIMATOR_NAMES):
            raise ValueError("partition T_log incomplete par rapport aux 29")

    _check_dimension_for_tlog_partition()

    CORE_METRICS = ["Higuchi", "DFA", "Katz", "Hurst", "SampleEn"]
    EXTRA_METRICS = [m for m in ESTIMATOR_NAMES if m not in CORE_METRICS]
    ALL_METRICS = list(ESTIMATOR_NAMES)



    def apply_complexity(series, flux_name='', mode_cfg=None):
        """Calcule les 29 estimateurs de complexité sur une série unique.

    Applique le Z-score R3 une seule fois par cohorte (ddof=0), puis
    transmet explicitement l'indicateur prestandardized aux estimateurs
    qui possèdent aussi une API standalone normalisée par défaut.
    Préfère `antropy`/`nolds` si disponibles, sinon les implémentations natives.
    """
        s = np.asarray(series).flatten()
        min_len = mode_cfg.get('min_len', 50) if mode_cfg else 50
        _tf = mode_cfg.get('theiler_factor', THEILER_FACTOR_DEFAULT) if mode_cfg else THEILER_FACTOR_DEFAULT
        _tm = mode_cfg.get('theiler_mode', THEILER_MODE_DEFAULT) if mode_cfg else THEILER_MODE_DEFAULT
    
        if len(s) < min_len:
            return {k: np.nan for k in ESTIMATOR_NAMES}
    
        # v4.2.3 R1 : AUCUNE imputation. Un NaN se propage : la fenetre
        # garde sa ligne dans le paysage, son estimateur vaut NaN.
        if np.any(np.isnan(s)):
            return {k: np.nan for k in ESTIMATOR_NAMES}
    
        # v4.2.3 R2 : AUCUNE differenciation par nom de flux. La liste
        # historique en dur est supprimee. Pas de differenciation automatique.
            
        # Un flux constant est une dynamique valide : c'est un axe monotone,
        # pas une absence de données. On laisse chaque estimateur déterminer
        # individuellement si sa statistique est définie sur cette série.

        # v4.2.3 R3 : Z-SCORE UNIQUE, ddof=0, ICI SEULEMENT dans le chemin
        # d'analyse. Pourquoi : comparer des pommes et des oranges, estimateurs
        # de dimensions differentes, flux sans meme sens physique. Ce qu'il
        # efface : amplitude et variance absolues. Les brutes sont conservees
        # a part dans run_pipeline (fluxes_raw) pour reversibilite. AUCUNE
        # seconde normalisation ne doit etre appliquee par-dessus.
        _series_std = np.std(s)
        if _series_std > 1e-10:
            _series_mean = np.mean(s)
            s = (s - _series_mean) / _series_std
        
        est = {}
    
        # Higuchi Fractal Dimension — adaptatif v4.4.3
        n_s = len(s)
        k_adaptive = max(4, min(12, n_s // 6))
        if antropy is not None:
            try:
                if n_s < 40:
                    val = float(higuchi_fd(s, k_max=k_adaptive))
                else:
                    val = float(antropy.higuchi_fd(s))
                est['Higuchi'] = val if not np.isnan(val) else np.nan
            except Exception:
                _fallback_val = higuchi_fd(s, k_max=k_adaptive)
                est['Higuchi'] = _fallback_val if not np.isnan(_fallback_val) else np.nan
        else:
            val = higuchi_fd(s, k_max=k_adaptive)
            est['Higuchi'] = val if not np.isnan(val) else np.nan

        # Detrended Fluctuation Analysis (DFA)
        if nolds is not None:
            try:
                val = float(2.0 - nolds.dfa(s))
                est['DFA'] = val if not np.isnan(val) else np.nan
            except Exception:
                _fallback_val = dfa_exponent(s)
                est['DFA'] = _fallback_val if not np.isnan(_fallback_val) else np.nan
        else:
            val = dfa_exponent(s)
            est['DFA'] = val if not np.isnan(val) else np.nan

        # Katz Fractal Dimension
        val = get_katz_fd(s)
        est['Katz'] = val if not np.isnan(val) else np.nan

        # Hurst Exponent (R/S)
        if nolds is not None:
            try:
                val = float(nolds.hurst_rs(s))
                est['Hurst'] = val if not np.isnan(val) else np.nan
            except Exception:
                _fallback_val = hurst_rs(s)
                est['Hurst'] = _fallback_val if not np.isnan(_fallback_val) else np.nan
        else:
            val = hurst_rs(s)
            est['Hurst'] = val if not np.isnan(val) else np.nan

        # Sample Entropy (SampleEn)
        if antropy is not None:
            try:
                val = float(antropy.sample_entropy(s[:min(ANTROPY_MAX_LEN, len(s))]))
                est['SampleEn'] = val if np.isfinite(val) else np.nan
            except Exception:
                val = sample_entropy_individual(s)
                est['SampleEn'] = val if np.isfinite(val) else np.nan
        else:
            val = sample_entropy_individual(s)
            est['SampleEn'] = val if np.isfinite(val) else np.nan
            
        _profile = str(mode_cfg.get('estimator_profile', 'all')).lower() if mode_cfg else 'all'
        if _profile not in ('all', 'core'):
            _profile = 'all'
        if _profile == 'all':
            for _k, _v in _compute_extra_estimators(s, _tf, _tm, prestandardized=True).items():
                est[_k] = _v
        else:
            # Le mode rapide conserve le schéma complet des 29 estimateurs,
            # mais ne calcule que les cinq métriques centrales. Les autres sont
            # NaN et explicitement signalées comme non calculées par le profil.
            for _k in EXTRA_ESTIMATOR_NAMES:
                est[_k] = np.nan
        return {k: est.get(k, np.nan) for k in ESTIMATOR_NAMES}


    def _to_float_or_nan(value):
        """Convertit une valeur d'estimateur en flottant fini, sinon NaN."""
        if value is None:
            return np.nan
        try:
            value = float(value)
        except (TypeError, ValueError):
            return np.nan
        return value if np.isfinite(value) else np.nan


    def _compute_extra_estimators(z, theiler_factor=None, theiler_mode=None, prestandardized=False):
        """Les 24 estimateurs au-delà des 5 historiques, par fonctions
    standalone existantes, sur la série déjà traitée (même série que
    les 5). Échec -> NaN, jamais d'exception. (v3.5-H1 : pas de
    couche spectre, pas de formule T_log — les estimateurs sont
    les colonnes, les Q et les F1/F2.)"""
        out = {}
        out['Petrosian'] = _to_float_or_nan(_safe_call(petrosian_fd, z))
        out['Sevcik'] = _to_float_or_nan(_safe_call(sevcik_fd, z))
        out['BoxCounting'] = _to_float_or_nan(_safe_call(box_count_fd, z))
        out['PermutationEntropy'] = _to_float_or_nan(_safe_call(permutation_entropy, z))
        _beta = _to_float_or_nan(_safe_call(spectral_beta, z))
        out['SpectralBeta'] = _beta
        out['SpectralDimension'] = (5.0 - _beta) / 2.0 if np.isfinite(_beta) else np.nan
        out['CorrelationD2'] = _to_float_or_nan(_safe_call(correlation_dimension_d2, z, False, theiler_factor, theiler_mode, prestandardized=prestandardized))
        out['GrassbergerProcaccia'] = _to_float_or_nan(_safe_call(grassberger_procaccia, z, theiler_factor, theiler_mode, prestandardized=prestandardized))
        out['InformationD1'] = _to_float_or_nan(_safe_call(information_dimension_d1, z, prestandardized=prestandardized))
        out['VisibilityGraph'] = _to_float_or_nan(_safe_call(visibility_graph_dimension, z, prestandardized=prestandardized))
        out['TwoNN'] = _to_float_or_nan(_safe_call(two_nn_dimension, z, theiler_factor, theiler_mode, prestandardized=prestandardized))
        out['DANCo'] = _to_float_or_nan(_safe_call(danco_dimension, z, 6, theiler_factor, theiler_mode, prestandardized=prestandardized))
        out['Fisher'] = _to_float_or_nan(_safe_call(fisher_dimension, z, prestandardized=prestandardized))
        out['LevinaBickel'] = _to_float_or_nan(_safe_call(levina_bickel, z, 8, theiler_factor, theiler_mode, prestandardized=prestandardized))
        _part = _safe_call(pca_participation, z, prestandardized=prestandardized)
        if isinstance(_part, tuple) and len(_part) >= 1:
            out['PCAIntrinsic'] = _to_float_or_nan(_part[0])
        else:
            out['PCAIntrinsic'] = _to_float_or_nan(_part)
        out['LocalPCA'] = _to_float_or_nan(_safe_call(local_pca_dimension, z, prestandardized=prestandardized))
        out['GraphDimension'] = _to_float_or_nan(_safe_call(graph_cluster_dimension, z, prestandardized=prestandardized))
        out['PersistentHomology'] = _to_float_or_nan(_safe_call(persistent_homology_dimension, z, prestandardized=prestandardized))
        out['MFA'] = _to_float_or_nan(_safe_call(mfa_dimension, z, prestandardized=prestandardized))
        out['KolmogorovLZ'] = _to_float_or_nan(_safe_call(kolmogorov_lz_dimension, z, prestandardized=prestandardized))
        _h = _to_float_or_nan(_safe_call(hurst_rs, z))
        out['Hurst2mH'] = 2.0 - _h if np.isfinite(_h) else np.nan
        out['Lyapunov'] = _to_float_or_nan(_safe_call(lyapunov_rosenstein, z, theiler_factor, theiler_mode, prestandardized=prestandardized))
        try:
            _delta_alpha, _alphas, _fs, _fmax = mfdfa_spectrum(z, prestandardized=prestandardized)
        except Exception as _exc:
            _log_failure('mfdfa_spectrum', _exc)
            _delta_alpha, _fmax = np.nan, np.nan
        out['MultifractalDeltaAlpha'] = _to_float_or_nan(_delta_alpha)
        out['SingularityFmax'] = _to_float_or_nan(_fmax)
        assert set(out) == set(EXTRA_ESTIMATOR_NAMES), set(out) ^ set(EXTRA_ESTIMATOR_NAMES)
        return out


    def loupe_candidate_bounds(n_windows):
        """Bornes du nombre de seuils candidats.

    Les bornes de loupe limitent le nombre de candidats au nombre
    de fenetres : plusieurs candidats produiraient la meme coupure.
    """
        hi = int(max(LOUPE_MIN_CANDIDATES, min(int(max(n_windows, 1)), LOUPE_MAX_CANDIDATES)))
        lo = int(min(LOUPE_MAX_LO, max(LOUPE_MIN_LO, hi // LOUPE_RATIO)))
        if lo >= hi:
            lo = max(5, hi - 1)
        return lo, hi


    def _zscore_series(s):
        """Z-score aligné; les constantes valides sont représentées par des zéros."""
        x = np.asarray(s, dtype=float).flatten()
        if int(np.isfinite(x).sum()) < 8:
            return np.where(np.isfinite(x), x, np.nan)
        return _safe_standardize(x, ddof=1)


    def petrosian_fd(s):
        s = np.asarray(s, dtype=float).flatten()
        n = len(s)
        if n < 4:
            return np.nan
        diff = np.diff(s)
        signs = np.sign(diff)
        signs[signs == 0] = 0
        nz = signs[signs != 0]
        nd = int(np.sum(nz[1:] * nz[:-1] < 0)) if len(nz) > 1 else 0
        if nd == 0:
            return 1.0
        return float(np.log10(n) / (np.log10(n) + np.log10(n / (n + 0.4 * nd))))


    def sevcik_fd(s):
        s = np.asarray(s, dtype=float).flatten()
        n = len(s)
        if n < 4:
            return np.nan
        span = np.ptp(s)
        if span < 1e-12:
            return 1.0
        y = (s - np.min(s)) / span
        dx = 1.0 / (n - 1)
        dy = np.diff(y)
        length = float(np.sum(np.hypot(dx, dy)))
        if length <= 1.0:
            return 1.0
        return float(1.0 + np.log(length) / np.log(2.0 * (n - 1)))


    def box_count_fd(s):
        s = np.asarray(s, dtype=float).flatten()
        n = len(s)
        if n < 16:
            return np.nan
        span = np.ptp(s)
        if span < 1e-12:
            return 1.0
        y = (s - np.min(s)) / span
        xs, ys = [], []
        for g in (4, 6, 8, 12, 16, 24):
            if g >= n:
                continue
            ix = np.minimum(g - 1, np.floor(np.linspace(0, 1, n) * g).astype(int))
            iy = np.minimum(g - 1, np.floor(y * g).astype(int))
            occupied = len(set(zip(ix.tolist(), iy.tolist())))
            xs.append(np.log(g))
            ys.append(np.log(max(occupied, 1)))
        if len(xs) < 3:
            return np.nan
        slope, *_ = stats.linregress(xs, ys)
        return float(slope)


    def permutation_entropy(s, m=3, delay=1):
        s = np.asarray(s, dtype=float).flatten()
        n = len(s) - (m - 1) * delay
        if n < 12:
            return np.nan
        patterns = {}
        for i in range(n):
            window = s[i:i + m * delay:delay]
            order = tuple(np.argsort(window, kind='stable'))
            patterns[order] = patterns.get(order, 0) + 1
        h = 0.0
        for count in patterns.values():
            p = count / n
            h -= p * np.log(p)
        fact = 1
        for i in range(2, m + 1):
            fact *= i
        return float(h / np.log(fact))


    def spectral_beta(s):
        s = np.asarray(s, dtype=float).flatten()
        n = len(s)
        if n < 32:
            return np.nan
        spec = np.abs(np.fft.rfft(s - np.mean(s))) ** 2
        freqs = np.fft.rfftfreq(n, d=1.0)
        mask = freqs > 0
        if np.sum(mask) < 4:
            return np.nan
        mask &= np.isfinite(spec) & (spec > 0)
        if int(mask.sum()) < 4:
            return np.nan
        x = _safe_log(freqs[mask], base=10)
        y = _safe_log(spec[mask], base=10)
        try:
            slope, intercept, r_value, _, _ = stats.linregress(x, y)
            if not np.isfinite(slope) or (r_value**2 < 0.12):
                try:
                    from scipy.stats import theilslopes
                    slope, intercept, _, _ = theilslopes(y, x, alpha=0.9)
                except:
                    pass
            if not np.isfinite(slope):
                return np.nan
            return float(-slope)
        except Exception:
            return np.nan


    def _embedding_tau(s):
        s = np.asarray(s, dtype=float)
        n = len(s)
        sd = np.std(s, ddof=1)
        if not np.isfinite(sd) or sd == 0.0:
            return 1
        centered = _safe_divide(s - np.mean(s), sd)
        max_lag = min(MAX_LAG_TAU, n // 8)
        prev = 1.0
        for lag in range(1, max_lag + 1):
            corr = float(np.mean(centered[:-lag] * centered[lag:]))
            if prev > 0 and corr <= 1.0 / np.e:
                return lag
            if corr < 0:
                return max(1, lag)
            prev = corr
        return 1


    def _delay_embed(s, m, tau, cap=110):
        n_vec = len(s) - (m - 1) * tau
        if n_vec < 12:
            return np.empty((0, m)), np.empty(0, dtype=int)
        stride = max(1, int(np.ceil(n_vec / cap)))
        idx = np.arange(0, n_vec, stride)
        mat = np.column_stack([s[idx + k * tau] for k in range(m)])
        return mat, idx


    def _cloud_theiler(times, tau, m=1, theiler_factor=None, theiler_mode=None):
        """Theiler au moins égal au pas du nuage et au recouvrement du plongement.

    Sans cela, deux points voisins dans le temps restent les plus proches
    voisins géométriques et le rapport d2/d1 tombe vers 1.
    """
        tau = max(int(tau) if np.isfinite(tau) else 1, 1)
        overlap = max(tau, (max(int(m), 1) - 1) * tau)
        if times is None or len(times) < 3:
            return overlap
        step = int(np.median(np.diff(np.asarray(times, dtype=float))))
        base = max(overlap, max(step, 1))
        factor = THEILER_FACTOR_DEFAULT if theiler_factor is None else float(theiler_factor)
        mode = THEILER_MODE_DEFAULT if theiler_mode is None else str(theiler_mode)
        if not (THEILER_FACTOR_MIN <= factor <= THEILER_FACTOR_MAX):
            raise ValueError(f'theiler_factor {factor} hors plage sûre [{THEILER_FACTOR_MIN}, {THEILER_FACTOR_MAX}]')
        if mode == 'floored':
            return max(overlap, factor * base)
        if mode == 'unfloored':
            return factor * base
        raise ValueError(f"theiler_mode inconnu : {mode!r} (attendu 'floored' ou 'unfloored')")


    def _knn_distances(mat, times, k, theiler):
        diff = mat[:, None, :] - mat[None, :, :]
        dist = np.sqrt(np.maximum(0.0, np.sum(diff * diff, axis=2)))
        np.fill_diagonal(dist, np.inf)
        if theiler > 0:
            too_close = np.abs(times[:, None] - times[None, :]) <= theiler
            dist[too_close] = np.inf
        dist.sort(axis=1)
        return dist[:, :k]


    def two_nn_dimension(s, theiler_factor=None, theiler_mode=None, prestandardized=False):
        z = np.asarray(s, dtype=float).flatten() if prestandardized else _zscore_series(s)
        if len(z) < 30:
            return np.nan
        tau = _embedding_tau(z)
        m = int(min(8, max(3, len(z) // 30)))
        mat, times = _delay_embed(z, m, tau, 110)
        if len(mat) < 20:
            return np.nan
        dists = _knn_distances(mat, times, 2, _cloud_theiler(times, tau, theiler_factor=theiler_factor, theiler_mode=theiler_mode))
        d1 = dists[:, 0]
        d2 = dists[:, 1]
        ok = np.isfinite(d1) & np.isfinite(d2) & (d1 > 1e-12) & (d2 > d1)
        if int(np.sum(ok)) < 12:
            return np.nan
        den = float(np.sum(_safe_log(_safe_divide(d2[ok], d1[ok]))))
        d = _safe_divide(np.sum(ok) - 1, den)
        median_ratio = float(np.median(d2[ok] / d1[ok]))
        # d2≈d1 : les deux voisins sont équidistants (courbe régulière), pas un
        # nuage isotrope. Au-dessus du plongement, l'estimateur n'est plus identifiable.
        if not np.isfinite(d) or d <= 0 or median_ratio < 1.02 or d > m:
            return np.nan
        return d


    def levina_bickel(s, k=8, theiler_factor=None, theiler_mode=None, prestandardized=False):
        z = np.asarray(s, dtype=float).flatten() if prestandardized else _zscore_series(s)
        if len(z) < 40:
            return np.nan
        tau = _embedding_tau(z)
        m = int(min(10, max(4, len(z) // 24)))
        mat, times = _delay_embed(z, m, tau, 100)
        if len(mat) < k + 8:
            return np.nan
        dists = _knn_distances(mat, times, k, _cloud_theiler(times, tau, theiler_factor=theiler_factor, theiler_mode=theiler_mode))
        locals_ = []
        for row in dists:
            if not np.isfinite(row[-1]) or row[0] <= 1e-12:
                continue
            acc = 0.0
            used = 0
            for j in range(k - 1):
                if row[j] > 1e-12 and np.isfinite(row[j]):
                    acc += _safe_log(_safe_divide(row[-1], row[j]))
                    used += 1
            if used > 0 and acc > 0:
                locals_.append(_safe_divide(used, acc))
        if len(locals_) < 12:
            return np.nan
        d = float(np.mean(locals_))
        if not np.isfinite(d) or d <= 0 or d > 2.0 * m:
            return np.nan
        return d


    def pca_participation(s, emb=8, prestandardized=False):
        z = np.asarray(s, dtype=float).flatten() if prestandardized else _zscore_series(s)
        tau = max(1, min(_embedding_tau(z), 3))
        mat, _ = _delay_embed(z, emb, tau, 160)
        if len(mat) < emb + 2:
            return np.nan, np.nan
        cov = np.cov(mat, rowvar=False)
        eig = np.linalg.eigvalsh(cov)
        pos = np.sort(eig[eig > 1e-10])[::-1]
        if len(pos) == 0:
            return np.nan, np.nan
        total = float(np.sum(pos))
        participation = float(total ** 2 / np.sum(pos ** 2))
        cum = _safe_divide(np.cumsum(pos), total)
        n95 = int(np.searchsorted(cum, 0.95) + 1)
        return participation, n95


    def lyapunov_rosenstein(s, theiler_factor=None, theiler_mode=None, prestandardized=False):
        z = np.asarray(s, dtype=float).flatten() if prestandardized else _zscore_series(s)
        tau = _embedding_tau(z)
        mat, times = _delay_embed(z, 3, tau, 90)
        n = len(mat)
        if n < 24:
            return np.nan
        dist = np.sqrt(np.maximum(0.0, np.sum((mat[:, None, :] - mat[None, :, :]) ** 2, axis=2)))
        np.fill_diagonal(dist, np.inf)
        theiler = _cloud_theiler(times, tau, theiler_factor=theiler_factor, theiler_mode=theiler_mode)
        dist[np.abs(times[:, None] - times[None, :]) <= theiler] = np.inf
        nn = np.argmin(dist, axis=1)
        horizon = min(8, n // 6)
        if horizon < 3:
            return np.nan
        curves = []
        for i, j in enumerate(nn):
            if not np.isfinite(dist[i, j]):
                continue
            if i + horizon < n and j + horizon < n:
                curves.append(np.linalg.norm(mat[i:i + horizon] - mat[j:j + horizon], axis=1))
        if len(curves) < 8:
            return np.nan
        stack = np.vstack(curves)
        # log(distance) est indéfini à distance nulle : ne pas ajouter d'epsilon.
        if np.any(~np.isfinite(stack)) or np.any(stack <= 0):
            return np.nan
        ys = np.mean(_safe_log(stack), axis=0)
        if not np.all(np.isfinite(ys)):
            return np.nan
        slope, _, r_value, _, _ = stats.linregress(np.arange(horizon), ys)
        if r_value ** 2 < 0.3 or not np.isfinite(slope):
            return np.nan
        return float(slope)


    def _safe_call(fn, *args, **kwargs):
        """Appelle un estimateur sans laisser une exception vider le spectre."""
        try:
            value = fn(*args, **kwargs)
        except Exception:
            return np.nan
        if isinstance(value, tuple):
            return value
        try:
            value = float(value)
        except (TypeError, ValueError):
            return np.nan
        return value if np.isfinite(value) else np.nan


    def _embed_cloud(series, m=None, cap=100, m_min=3, m_max=8, prestandardized=False):
        z = np.asarray(series, dtype=float).flatten() if prestandardized else _zscore_series(series)
        if len(z) < 20:
            return z, np.empty((0, 1)), np.empty(0, dtype=int), 1
        tau = _embedding_tau(z)
        if m is None:
            m = int(min(m_max, max(m_min, len(z) // 30)))
        mat, times = _delay_embed(z, int(m), tau, cap)
        return z, mat, times, tau


    def _pair_distances(mat, times=None, theiler=0):
        diff = mat[:, None, :] - mat[None, :, :]
        dist = np.sqrt(np.maximum(0.0, np.sum(diff * diff, axis=2)))
        np.fill_diagonal(dist, np.inf)
        if theiler and times is not None:
            dist[np.abs(times[:, None] - times[None, :]) <= theiler] = np.inf
        return dist


    def _scaling_slope(log_x, log_y, min_r2=0.3, positive=True):
        if len(log_x) < 3:
            return np.nan
        slope, _, r_value, _, _ = stats.linregress(log_x, log_y)
        if not np.isfinite(slope) or r_value ** 2 < min_r2:
            return np.nan
        if positive and slope <= 0:
            return np.nan
        return float(slope)


    def correlation_dimension_d2(s, theiler_on=False, theiler_factor=None, theiler_mode=None, prestandardized=False):
        """Dimension de corrélation D2. Avec fenêtre de Theiler : Grassberger-Procaccia."""
        z, mat, times, tau = _embed_cloud(s, cap=90, m_max=6, prestandardized=prestandardized)
        n = len(mat)
        if n < 25:
            return np.nan
        theiler = _cloud_theiler(times, tau, theiler_factor=theiler_factor, theiler_mode=theiler_mode) if theiler_on else 0
        # v5.7 : Numba ne remplace ce vecteur que si le contrôle d'écart a passé.
        # Sinon, même matrice + triu que v5.6.
        d = _upper_triangle_distances(mat, times, theiler)
        d = d[np.isfinite(d) & (d > 1e-12)]
        if len(d) < 30:
            return np.nan
        qs = np.unique(np.quantile(d, [0.08, 0.14, 0.20, 0.28, 0.36, 0.46]))
        log_r, log_c = [], []
        for r in qs:
            c = float(np.mean(d < r))
            if c > 1e-6 and r > 0:
                log_r.append(np.log(r))
                log_c.append(np.log(c))
        slope = _scaling_slope(log_r, log_c, min_r2=0.35)
        if not np.isfinite(slope):
            return np.nan
        return float(min(max(slope, 0.0), mat.shape[1]))


    def grassberger_procaccia(s, theiler_factor=None, theiler_mode=None, prestandardized=False):
        """D2 avec correction de Theiler : les voisins temporels ne comptent pas."""
        return correlation_dimension_d2(s, theiler_on=True, theiler_factor=theiler_factor, theiler_mode=theiler_mode, prestandardized=prestandardized)


    def information_dimension_d1(s, prestandardized=False):
        """Dimension d'information D1 : pente de l'entropie de Shannon contre log(1/ε)."""
        _z, mat, _times, _tau = _embed_cloud(s, cap=120, m_max=3, m_min=2, prestandardized=prestandardized)
        if len(mat) < 25:
            return np.nan
        # v5.5.1 - test cas limites : si mat contient NaN (serie avec NaN), retourner NaN proprement
        # au lieu de declencher RuntimeWarning sur floor(NaN).astype(int) ligne 1977.
        try:
            import numpy as _np
            if not _np.isfinite(mat).all():
                return float("nan")
        except Exception:
            return float("nan")
        span = np.ptp(mat, axis=0)
        span[span < 1e-12] = 1.0
        normed = _safe_divide(mat - np.min(mat, axis=0), span)
        xs, ys = [], []
        for g in (3, 4, 5, 6, 8):
            idx = np.minimum(g - 1, np.floor(np.clip(normed, 0.0, 1.0) * g).astype(int))
            keys = {}
            for row in idx:
                key = tuple(row.tolist())
                keys[key] = keys.get(key, 0) + 1
            probs = np.asarray(list(keys.values()), dtype=float)
            probs /= probs.sum()
            info = float(-np.sum(probs * np.log(probs)))
            xs.append(np.log(g))
            ys.append(info)
        slope = _scaling_slope(xs, ys, min_r2=0.25)
        if not np.isfinite(slope):
            return np.nan
        return float(min(slope, mat.shape[1]))


    def visibility_graph_dimension(s, prestandardized=False):
        """Dimension via le graphe de visibilité naturelle (Lacasa : α = 3 - 2H, d = 2 - H)."""
        z = np.asarray(s, dtype=float).flatten() if prestandardized else _zscore_series(s)
        n = len(z)
        if n < 40:
            return np.nan
        if n > 180:
            z = z[np.linspace(0, n - 1, 180).astype(int)]
            n = len(z)
        degree = np.zeros(n, dtype=int)
        for i in range(n - 1):
            max_slope = -np.inf
            yi = z[i]
            for j in range(i + 1, n):
                slope = (z[j] - yi) / (j - i)
                if slope > max_slope:
                    max_slope = slope
                    degree[i] += 1
                    degree[j] += 1
        max_k = int(degree.max()) if n else 0
        if max_k < 4:
            return np.nan
        ks = np.arange(1, max_k + 1)
        ccdf = np.array([np.mean(degree >= k) for k in ks], dtype=float)
        mask = (ks >= 2) & (ccdf > 0)
        if int(np.sum(mask)) < 4:
            return np.nan
        slope = _scaling_slope(np.log(ks[mask]), np.log(ccdf[mask]), min_r2=0.45, positive=False)
        if not np.isfinite(slope):
            return np.nan
        gamma = 1.0 - slope
        if not np.isfinite(gamma) or gamma <= 1.05 or gamma > 8:
            return np.nan
        # P(k) ~ k^{-γ} et, pour un fBm, γ = 3 - 2H donc d = 2 - H = (1 + γ) / 2
        d = (1.0 + gamma) / 2.0
        if d <= 0.5 or d > 6:
            return np.nan
        return float(d)


    def danco_dimension(s, k=6, theiler_factor=None, theiler_mode=None, prestandardized=False):
        """DANCo allégé : MLE de Levina-Bickel corrigé par l'angle des voisins.

    d_angle = 1 / moyenne(cos² θ). Si l'angle voit une dimension plus basse
    que le MLE, la moyenne harmonique corrige le biais de courbure. Le
    résultat est plafonné par la dimension du plongement. Ce n'est pas la
    table de divergence KL de Ceruti et al.
    """
        _z, mat, times, tau = _embed_cloud(s, cap=90, m_min=4, m_max=8, prestandardized=prestandardized)
        n = len(mat)
        m_emb = mat.shape[1] if n else 0
        if n < k + 12 or m_emb < 2:
            return np.nan
        th = _cloud_theiler(times, tau, m_emb, theiler_factor=theiler_factor, theiler_mode=theiler_mode)
        dist = _pair_distances(mat, times, th)
        kk = min(k, n - 1)
        nn_idx = np.argpartition(dist, kth=kk - 1, axis=1)[:, :kk]
        row = np.arange(n)[:, None]
        nd = dist[row, nn_idx]
        order = np.argsort(nd, axis=1)
        nn_idx = nn_idx[row, order]
        nd = nd[row, order]
        locals_ = []
        cos2 = []
        for i in range(n):
            di = nd[i]
            if np.isfinite(di[-1]) and di[0] > 1e-12:
                acc = 0.0
                used = 0
                for j in range(kk - 1):
                    if di[j] > 1e-12 and np.isfinite(di[j]):
                        acc += _safe_log(_safe_divide(di[-1], di[j]))
                        used += 1
                if used > 0 and acc > 0:
                    locals_.append(_safe_divide(used, acc))
            if np.isfinite(nd[i, 0]) and np.isfinite(nd[i, 1]):
                v1 = mat[nn_idx[i, 0]] - mat[i]
                v2 = mat[nn_idx[i, 1]] - mat[i]
                n1 = np.linalg.norm(v1)
                n2 = np.linalg.norm(v2)
                if n1 > 1e-12 and n2 > 1e-12:
                    c = _safe_divide(np.dot(v1, v2), n1 * n2)
                    cos2.append(c * c)
        if len(locals_) < 12 or len(cos2) < 12:
            return np.nan
        d_mle = float(np.mean(locals_))
        mean_cos2 = float(np.mean(cos2))
        if not np.isfinite(d_mle) or d_mle <= 0:
            return np.nan
        if mean_cos2 < 1e-8:
            d = d_mle
        else:
            d_angle = 1.0 / mean_cos2
            d = 2.0 / (1.0 / d_mle + 1.0 / d_angle) if d_angle < d_mle else d_mle
        if not np.isfinite(d) or d <= 0:
            return np.nan
        return float(min(d, float(m_emb)))


    def fisher_dimension(s, prestandardized=False):
        """Participation de la métrique de Fisher Σ^{-1}.

    Les valeurs propres de Σ inférieures à 1 % de la plus grande sont
    écartées : ce plancher retire les directions de bruit numérique avant
    inversion. Le résultat est une dimension, pas l'information de Frieden.
    """
        _z, mat, _times, _tau = _embed_cloud(s, cap=140, m_min=4, m_max=8, prestandardized=prestandardized)
        m = mat.shape[1] if len(mat) else 0
        if len(mat) < m + 5 or m < 2:
            return np.nan
        cov = np.cov(mat, rowvar=False) + np.eye(m) * 1e-6
        eig = np.linalg.eigvalsh(cov)
        eig = eig[eig > 1e-10]
        if len(eig) < 2:
            return np.nan
        kept = eig[eig >= 0.01 * np.max(eig)]
        if len(kept) < 1:
            return np.nan
        inv = 1.0 / kept
        return float((np.sum(inv) ** 2) / np.sum(inv ** 2))


    def local_pca_dimension(s, k=KNN_K_DEFAULT, prestandardized=False):
        """PCA locale : moyenne du nombre de composantes à 95 % dans chaque voisinage."""
        _z, mat, times, tau = _embed_cloud(s, cap=90, m_min=4, m_max=10, prestandardized=prestandardized)
        n = len(mat)
        m = mat.shape[1] if n else 0
        if n < k + 8 or m < 2:
            return np.nan
        dist = _pair_distances(mat, times, max(int(tau), 1))
        kk = min(k, n - 2)
        nn = np.argpartition(dist, kth=kk - 1, axis=1)[:, :kk]
        dims = []
        for i in range(n):
            if not np.isfinite(dist[i, nn[i]]).all():
                continue
            neigh = mat[nn[i]]
            neigh = neigh - neigh.mean(axis=0)
            cov = np.cov(neigh, rowvar=False)
            eig = np.sort(np.linalg.eigvalsh(cov))[::-1]
            pos = eig[eig > 1e-10]
            if len(pos) == 0:
                continue
            cum = np.cumsum(pos) / np.sum(pos)
            dims.append(int(np.searchsorted(cum, 0.95) + 1))
        if len(dims) < 12:
            return np.nan
        return float(np.mean(dims))


    def graph_cluster_dimension(s, prestandardized=False):
        """Dimension de graphe par croissance de clusters (sauts sur un k-NN)."""
        _z, mat, times, tau = _embed_cloud(s, cap=70, m_max=6, prestandardized=prestandardized)
        n = len(mat)
        if n < 25:
            return np.nan
        dist = _pair_distances(mat, times, 0)
        k = min(8, max(4, n // 6), n - 1)
        nn = np.argpartition(dist, kth=k - 1, axis=1)[:, :k]
        adj = [set() for _ in range(n)]
        for i in range(n):
            for j in nn[i]:
                j = int(j)
                if np.isfinite(dist[i, j]):
                    adj[i].add(j)
                    adj[j].add(i)
        rng = np.random.default_rng(0)
        seeds = rng.choice(n, size=min(6, n), replace=False)
        slopes = []
        for seed in seeds:
            hop = -np.ones(n, dtype=int)
            hop[int(seed)] = 0
            queue = [int(seed)]
            qi = 0
            while qi < len(queue):
                u = queue[qi]
                qi += 1
                for v in adj[u]:
                    if hop[v] < 0:
                        hop[v] = hop[u] + 1
                        queue.append(v)
            max_h = int(hop.max())
            if max_h < 3:
                continue
            radii, counts = [], []
            for r in range(1, max_h + 1):
                c = int(np.sum((hop >= 0) & (hop <= r)))
                if c >= 3:
                    radii.append(r)
                    counts.append(c)
            if len(radii) < 3:
                continue
            # Le dernier rayon sature sur la composante : on le laisse de côté s'il y a assez de points.
            if len(radii) > 4:
                radii, counts = radii[:-1], counts[:-1]
            slope = _scaling_slope(np.log(radii), np.log(counts), min_r2=0.5)
            if np.isfinite(slope):
                slopes.append(slope)
        if len(slopes) < 2:
            return np.nan
        return float(np.median(slopes))


    def persistent_homology_dimension(s, prestandardized=False):
        """Dimension par la mise à l'échelle des composantes H0 (union-find).

    N(ε) ~ ε^{-d} sur les échelles où les composantes connexes meurent.
    Implémentation autonome : pas de Ripser ni de Gudhi.
    """
        _z, mat, _times, _tau = _embed_cloud(s, m=3, cap=64, m_min=3, m_max=3, prestandardized=prestandardized)
        n = len(mat)
        if n < 20:
            return np.nan
        dist = _pair_distances(mat, None, 0)
        iu = np.triu_indices(n, k=1)
        dvec = dist[iu]
        finite = dvec[np.isfinite(dvec) & (dvec > 0)]
        if len(finite) < 20:
            return np.nan
        nn = np.min(dist, axis=1)
        nn = nn[np.isfinite(nn) & (nn > 0)]
        if len(nn) < 8:
            return np.nan
        r_min = float(np.quantile(nn, 0.25))
        r_max = float(np.quantile(finite, 0.12))
        if not np.isfinite(r_min) or r_min <= 0:
            return np.nan
        if r_max <= r_min * 1.05:
            r_max = float(np.quantile(finite, 0.25))
        if r_max <= r_min:
            return np.nan
        radii = np.unique(np.geomspace(r_min, r_max, 7))
        order = np.argsort(dvec)
        parent = np.arange(n)
        rank = np.zeros(n, dtype=int)

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra == rb:
                return False
            if rank[ra] < rank[rb]:
                parent[ra] = rb
            elif rank[ra] > rank[rb]:
                parent[rb] = ra
            else:
                parent[rb] = ra
                rank[ra] += 1
            return True

        comp = n
        ei = 0
        edges_i = iu[0][order]
        edges_j = iu[1][order]
        edges_d = dvec[order]
        n_edges = len(edges_d)
        xs, ys = [], []
        for r in radii:
            while ei < n_edges and edges_d[ei] <= r:
                if np.isfinite(edges_d[ei]) and union(int(edges_i[ei]), int(edges_j[ei])):
                    comp -= 1
                ei += 1
            if r > 1e-12 and comp >= 2:
                xs.append(np.log(1.0 / r))
                ys.append(np.log(comp))
        slope = _scaling_slope(xs, ys, min_r2=0.2)
        if not np.isfinite(slope):
            return np.nan
        return float(min(slope, 12.0))


    def mfa_dimension(s, n_comp=3, prestandardized=False):
        """Mélange d'analyseurs de facteurs, version PCA par composante.

    k-means puis PCA à 95 % dans chaque groupe. La lecture de divergence est
    le maximum local (le sous-espace le plus riche), pas la moyenne des groupes.
    """
        _z, mat, _times, _tau = _embed_cloud(s, cap=90, m_min=3, m_max=8, prestandardized=prestandardized)
        n = len(mat)
        m = mat.shape[1] if n else 0
        if n < n_comp * 8 or m < 2:
            return np.nan
        rng = np.random.default_rng(0)
        centroids = mat[rng.choice(n, size=n_comp, replace=False)].copy()
        labels = np.zeros(n, dtype=int)
        for _ in range(KMEANS_ITERS):
            d2 = np.sum((mat[:, None, :] - centroids[None, :, :]) ** 2, axis=2)
            labels = np.argmin(d2, axis=1)
            for c in range(n_comp):
                members = mat[labels == c]
                if len(members) > 0:
                    centroids[c] = members.mean(axis=0)
        local_dims = []
        for c in range(n_comp):
            members = mat[labels == c]
            if len(members) < m + 2:
                continue
            cov = np.cov(members, rowvar=False)
            eig = np.sort(np.linalg.eigvalsh(cov))[::-1]
            pos = eig[eig > 1e-10]
            if len(pos) == 0:
                continue
            cum = np.cumsum(pos) / np.sum(pos)
            local_dims.append(int(np.searchsorted(cum, 0.95) + 1))
        if not local_dims:
            return np.nan
        return float(np.max(local_dims))


    def kolmogorov_lz_dimension(s, prestandardized=False):
        """Proxy de dimension algorithmique : nombre de productions LZ76.

    Incalculable au sens strict de Kolmogorov. LZ76 sur un alphabet à 4
    symboles est le substitut classique. Il n'est pas borné et ce n'est pas
    une dimension de Hausdorff : il ne doit pas être moyenné avec les autres.
    """
        z = np.asarray(s, dtype=float).flatten() if prestandardized else _zscore_series(s)
        n = len(z)
        if n < 32:
            return np.nan
        if n > 500:
            z = z[:500]
            n = 500
        qs = np.quantile(z, [0.25, 0.5, 0.75])
        seq = np.digitize(z, qs).tolist()
        c = 1
        i = 0
        k = 1
        l = 1
        kmax = 1
        while True:
            if seq[i + k - 1] == seq[l + k - 1]:
                k += 1
                if l + k > n:
                    c += 1
                    break
            else:
                if k > kmax:
                    kmax = k
                i += 1
                if i == l:
                    c += 1
                    l = l + kmax
                    if l + 1 > n:
                        break
                    i = 0
                    k = 1
                    kmax = 1
                else:
                    k = 1
        return float(c)


    def mfdfa_spectrum(s, prestandardized=False):
        """MF-DFA court. Retourne Δα, la liste α, la liste f(α) et max f(α)."""
        z = np.asarray(s, dtype=float).flatten() if prestandardized else _zscore_series(s)
        n = len(z)
        empty = (np.nan, [], [], np.nan)
        if n < 64:
            return empty
        y = np.cumsum(z - np.mean(z))
        scales = np.unique(np.logspace(np.log10(8), np.log10(max(9, n // 4)), num=8).astype(int))
        scales = scales[(scales >= 8) & (scales <= n // 4)]
        if len(scales) < 4:
            return empty
        hq, qs_used = [], []
        for q in (-3, -1, 0, 1, 2, 3):
            log_s, log_f = [], []
            for sc in scales:
                segments = n // int(sc)
                if segments < 2:
                    continue
                y_trunc = y[:segments * int(sc)].reshape(segments, int(sc))
                x = np.arange(int(sc))
                x_mean = (int(sc) - 1) / 2.0
                x_var = np.var(x)
                if x_var < 1e-12:
                    continue
                y_m = np.mean(y_trunc, axis=1, keepdims=True)
                cov = np.mean((y_trunc - y_m) * (x - x_mean), axis=1)
                slope = _safe_divide(cov, x_var)
                intercept = y_m.squeeze() - slope * x_mean
                trend = slope[:, None] * x + intercept[:, None]
                var = np.mean((y_trunc - trend) ** 2, axis=1)
                var = var[np.isfinite(var) & (var > 0)]
                if len(var) == 0:
                    continue
                if abs(q) < 1e-9:
                    fq = float(np.exp(0.5 * np.mean(_safe_log(var))))
                else:
                    fq = float(np.mean(var ** (q / 2.0)) ** (1.0 / q))
                if fq > 0 and np.isfinite(fq):
                    log_s.append(np.log(sc))
                    log_f.append(np.log(fq))
            h = _scaling_slope(log_s, log_f, min_r2=0.3, positive=False)
            if np.isfinite(h):
                hq.append(h)
                qs_used.append(q)
        if len(hq) < 4:
            return empty
        qs = np.asarray(qs_used, dtype=float)
        hq = np.asarray(hq, dtype=float)
        order = np.argsort(qs)
        qs, hq = qs[order], hq[order]
        tau = qs * hq - 1.0
        alpha = np.gradient(tau, qs)
        falpha = qs * alpha - tau
        ok = np.isfinite(alpha) & np.isfinite(falpha)
        alpha, falpha = alpha[ok], falpha[ok]
        if len(alpha) < 3:
            return empty
        delta = float(np.max(alpha) - np.min(alpha))
        fmax = float(np.max(falpha))
        if not np.isfinite(delta) or delta < 0:
            delta = np.nan
        if not np.isfinite(fmax) or fmax < -0.5 or fmax > 3.5:
            fmax = np.nan
        return delta, [float(a) for a in alpha], [float(v) for v in falpha], fmax


    def cohen_d(g1, g2):
        g1, g2 = np.asarray(g1, dtype=float), np.asarray(g2, dtype=float)
        g1 = g1[np.isfinite(g1)]
        g2 = g2[np.isfinite(g2)]
        if len(g1) < 2 or len(g2) < 2:
            return np.nan
        m1, m2 = float(np.mean(g1)), float(np.mean(g2))
        v1, v2 = np.var(g1, ddof=1), np.var(g2, ddof=1)
        pooled_std = np.sqrt((v1 + v2) / 2.0)
        if not np.isfinite(pooled_std):
            return np.nan
        if pooled_std == 0.0:
            # Deux groupes constants identiques: aucun effet standardisé.
            # Deux constantes différentes: d est indéfini (dénominateur nul).
            return 0.0 if m1 == m2 else np.nan
        return _safe_divide(m1 - m2, pooled_std)

    def separation_score(g1, g2, stat_test='cohen_d', min_grp=3):
        g1 = np.asarray(g1, dtype=float)
        g2 = np.asarray(g2, dtype=float)
        g1 = g1[~np.isnan(g1)]
        g2 = g2[~np.isnan(g2)]
    
        # v4.2.3 R5 : calcul complet, pas de plafond a 1 000, pas de tirage.
        
        d = cohen_d(g1, g2)  # v6.0.0 : cohen_d partout, Cliff retire (stat_test conserve pour compatibilite).
        return abs(d) if not np.isnan(d) else np.nan

    # =============================================================================
    # SCAN DU SEUIL CRITIQUE
    # =============================================================================
    def _scan_critical_threshold_legacy(fluxes, control_series, mode_cfg, n_candidates=None, resolution=None, w_size=None, min_grp=None):
        """
    Scan du seuil critique avec paramètres personnalisables.
    
    Paramètres:
    - n_candidates: Nombre de seuils candidats (v4.2.3 : defaut = milieu des bornes de loupe, jamais 1001 fixe)
    - resolution: Résolution en pourcentage (défaut: 1)
    - w_size: Taille de la fenêtre (défaut: 80 depuis mode_cfg)
    - min_grp: Groupe minimum (défaut: 3 depuis mode_cfg)
    """
        n_pts = len(control_series)
        if w_size is None:
            w_size = mode_cfg.get('w_size', 80)
        w_size = max(2, min(w_size, n_pts // 2))
        if min_grp is None:
            min_grp = mode_cfg.get('min_grp', 3)
        stat_test = mode_cfg.get('test', 'cohen_d')
    
        n_windows = n_pts - w_size + 1
        if n_windows < 1:
            return np.nan, []
    
        # Utiliser les paramètres personnalisés ou les valeurs par défaut
        # Priorité : resolution > n_candidates
        if resolution is not None and resolution > 0:
            # Générer les candidats avec un pas fixe basé sur la résolution
            candidats = np.arange(0, 100 + resolution, resolution)
            candidats = np.clip(candidats, 0, 100)  # S'assurer qu'on reste dans [0, 100]
        elif n_candidates is not None:
            # Utiliser n_candidates avec linspace
            candidats = np.linspace(0, 100, int(max(5, n_candidates)))
        else:
            # Plus de grille magique à 1001. Si le Monte Carlo a déjà retenu une
            # loupe, on la réutilise (stabilité). Sinon, milieu de la plage
            # autorisée par le nombre de fenêtres.
            tuned = mode_cfg.get('loupe_candidates')
            if tuned:
                n_use = int(tuned)
            else:
                lo, hi = loupe_candidate_bounds(n_windows)
                n_use = int(round((lo + hi) / 2.0))
            candidats = np.linspace(0, 100, int(max(5, n_use)))
        sort_idx = np.argsort(control_series)
        prog_s = control_series[sort_idx]
        flux_s = {k: v[sort_idx] for k, v in fluxes.items()}
    
        prog_cumsum = np.cumsum(np.concatenate(([0.0], prog_s)))
        win_progress = (prog_cumsum[w_size:] - prog_cumsum[:n_windows]) / w_size
    
        win_order = np.argsort(win_progress)
        win_progress_sorted = win_progress[win_order]
    
        scores = np.full(len(candidats), np.nan)  # abs Cohen d (separation score)
        for ci, s in enumerate(candidats):
            split = np.searchsorted(win_progress_sorted, s, side='left')
            n_low = split
            n_high = n_windows - split
        
            if n_low < min_grp or n_high < min_grp:
                continue
            
            low_win_ids = win_order[:split]
            high_win_ids = win_order[split:]
        
            sep = []
            for k, flux_arr in flux_s.items():
                v_low = np.concatenate([flux_arr[i:i+w_size] for i in low_win_ids])
                v_high = np.concatenate([flux_arr[i:i+w_size] for i in high_win_ids])
                d = separation_score(v_low, v_high, stat_test, min_grp)
                if not np.isnan(d):
                    sep.append(d)
            scores[ci] = np.nanmean(sep) if sep else np.nan  # MEAN SEPARATION SCORE (abs Cohen's d)
        
        if np.all(np.isnan(scores)):
            return np.nan, []
        
        opt_threshold = candidats[np.nanargmax(scores)]
    
        scan_curve = []
        for cand, score in zip(candidats, scores):
            scan_curve.append({
                'candidate': float(cand),
                'score': float(score) if not np.isnan(score) else None
            })
        
        return float(opt_threshold), scan_curve


    # =============================================================================
    # SCAN RAPIDE v3.4-H3 — MÊME RÉSULTAT, SANS LES GROUPES CONCATÉNÉS
    # =============================================================================
    # v4.2.8 : les sommes, sommes de carrés et effectifs des fenêtres sont
    # précalculés une seule fois par flux. Des sommes préfixes dans l'ordre
    # win_order donnent les statistiques de chaque groupe en O(1) par candidat,
    # sans concaténer les observations. Les recouvrements des fenêtres restent
    # comptés avec leur multiplicité exacte. Un repli NumPy est conservé pour les
    # séries constantes ou à offset extrême afin de préserver la référence.
    # Le wrapper journalise tout repli vers le scan legacy.
    SCAN_FAST_FALLBACK_LOG = []
    FAILURE_LOG = []  # journal structuré des échecs (v3.5.3), exporté par run


    def _log_failure(stage, exc):
        """Journalise un échec sans changer la valeur de repli.
    Réservé aux étapes structurelles (diagnostic, références,
    replis) — jamais aux gardes par fenêtre (_safe_call), pour
    ne pas inonder la sortie."""
        try:
            FAILURE_LOG.append({'stage': str(stage), 'exc_type': type(exc).__name__,
                                'exc_msg': str(exc)})
        except Exception:
            pass
        try:
            logging.warning('Échec [%s] %s: %s', stage, type(exc).__name__, exc)
        except Exception:
            pass



    def _scan_critical_threshold_fast(fluxes, control_series, mode_cfg,
                                      n_candidates=None, resolution=None,
                                      w_size=None, min_grp=None):
        n_pts = len(control_series)
        if w_size is None:
            w_size = mode_cfg.get('w_size', 80)
        w_size = max(2, min(w_size, n_pts // 2))
        if min_grp is None:
            min_grp = mode_cfg.get('min_grp', 3)
        n_windows = n_pts - w_size + 1
        if n_windows < 1:
            return np.nan, []
        if resolution is not None and resolution > 0:
            candidats = np.clip(np.arange(0, 100 + resolution, resolution), 0, 100)
        elif n_candidates is not None:
            candidats = np.linspace(0, 100, int(max(5, n_candidates)))
        else:
            tuned = mode_cfg.get('loupe_candidates')
            if tuned:
                n_use = int(tuned)
            else:
                lo, hi = loupe_candidate_bounds(n_windows)
                n_use = int(round((lo + hi) / 2.0))
            candidats = np.linspace(0, 100, int(max(5, n_use)))
        # Tri, progression par fenetre et ordre : IDENTIQUES au scan legacy
        # (meme np.argsort par defaut, donc meme ordre, y compris entre ex aequo).
        sort_idx = np.argsort(control_series)
        prog_s = control_series[sort_idx]
        flux_s = {k: np.asarray(v, dtype=float)[sort_idx] for k, v in fluxes.items()}
        prog_cumsum = np.cumsum(np.concatenate(([0.0], prog_s)))
        win_progress = (prog_cumsum[w_size:] - prog_cumsum[:n_windows]) / w_size
        win_order = np.argsort(win_progress)
        win_progress_sorted = win_progress[win_order]
        # Precalculs par flux, une fois par scan (pas par candidat).
        infos = {}
        for k, arr in flux_s.items():
            valid = ~np.isnan(arr)
            valid_vals = arr[valid]
            # CORRECTION v3.4 (26 oct., revelee par le scan brut) : le debut
            # valide d'une fenetre est le PREMIER valide >= debut de fenetre,
            # pas valid_pos[debut] (qui vaut -1 si la fenetre COMMENCE par un
            # NaN, decalant alors tout l'echantillon de cette fenetre).
            cs = np.concatenate(([0], np.cumsum(valid.astype(np.int64))))
            win_valid = cs[w_size:] - cs[:n_windows]
            valid_indices = np.flatnonzero(valid)
            if len(valid_indices) == 0:
                win_start = np.full(n_windows, -1, dtype=np.int64)
            else:
                pos_in_valid = np.searchsorted(valid_indices, np.arange(n_windows))
                first_pos = valid_indices[np.clip(pos_in_valid, 0, len(valid_indices) - 1)]
                within = (pos_in_valid < len(valid_indices)) & (first_pos < np.arange(n_windows) + w_size)
                win_start = np.where((win_valid > 0) & within, pos_in_valid, -1)
            cum_win_order = np.concatenate(
                ([0], np.cumsum(win_valid[win_order].astype(np.int64))))
            finite = np.isfinite(arr)
            finite_vals = arr[finite]
            if finite_vals.size:
                anchor = float(np.median(finite_vals))
                scale = float(np.std(finite_vals))
                offset = abs(float(np.mean(finite_vals)))
            else:
                anchor, scale, offset = 0.0, 0.0, 0.0
            centered = np.where(finite, arr - anchor, 0.0)
            finite_cs = np.concatenate(([0], np.cumsum(finite.astype(np.int64))))
            sum_cs = np.concatenate(([0.0], np.cumsum(centered, dtype=np.float64)))
            sq_cs = np.concatenate(([0.0], np.cumsum(centered * centered, dtype=np.float64)))
            win_finite = finite_cs[w_size:] - finite_cs[:n_windows]
            win_sum = sum_cs[w_size:] - sum_cs[:n_windows]
            win_sq = sq_cs[w_size:] - sq_cs[:n_windows]
            cum_finite_order = np.concatenate(([0], np.cumsum(win_finite[win_order], dtype=np.int64)))
            cum_sum_order = np.concatenate(([0.0], np.cumsum(win_sum[win_order], dtype=np.float64)))
            cum_sq_order = np.concatenate(([0.0], np.cumsum(win_sq[win_order], dtype=np.float64)))
            infos[k] = {'arr': arr, 'valid_vals': valid_vals,
                        'win_start': win_start, 'cum_win_order': cum_win_order,
                        'no_nan': bool(valid.all()), 'anchor': anchor,
                        'finite_count_order': cum_finite_order,
                        'sum_order': cum_sum_order, 'sq_order': cum_sq_order,
                        'legacy_numeric': bool((not np.isfinite(scale)) or (not np.isfinite(offset)) or scale == 0.0 or (scale > 0.0 and offset > 1e8 * scale))}
        scores = np.full(len(candidats), np.nan)
        for ci, s in enumerate(candidats):
            split = int(np.searchsorted(win_progress_sorted, s, side='left'))
            n_low = split
            n_high = n_windows - split
            if n_low < min_grp or n_high < min_grp:
                continue
            low_ids = win_order[:split]
            high_ids = win_order[split:]
            sep = []
            for k, info in infos.items():
                L_low = int(info['cum_win_order'][split])
                L_high = int(info['cum_win_order'][-1] - info['cum_win_order'][split])
                # v4.2.8 : moments calculés en flux, sans matérialiser g1/g2.
                # Les groupes conservent exactement les mêmes fenêtres, l'ordre
                # et les multiplicités que la concaténation legacy.
                if info['legacy_numeric']:
                    # Dans les régimes quasi-constants à très grand offset, on
                    # conserve exactement le chemin NumPy historique : il évite
                    # qu'une amélioration de stabilité numérique ne déplace le
                    # score par rapport à la référence gelée.
                    rng = np.random.default_rng(0)
                    g1 = _fast_group_sample(info, low_ids, split, 0, L_low, w_size, rng)
                    g2 = _fast_group_sample(info, high_ids, split, 1, L_high, w_size, rng)
                    d = cohen_d(g1, g2)
                else:
                    # Les préfixes de moments des fenêtres permettent de calculer
                    # les deux groupes en O(1) par candidat, sans concaténation.
                    nc = info['finite_count_order']
                    sc = info['sum_order']
                    qc = info['sq_order']
                    n1 = int(nc[split])
                    n2 = int(nc[-1] - nc[split])
                    if n1 < 2 or n2 < 2:
                        d = np.nan
                    else:
                        s1, s2 = float(sc[split]), float(sc[-1] - sc[split])
                        q1, q2 = float(qc[split]), float(qc[-1] - qc[split])
                        m1 = info['anchor'] + s1 / n1
                        m2 = info['anchor'] + s2 / n2
                        v1 = max(0.0, q1 - (s1 * s1 / n1)) / (n1 - 1)
                        v2 = max(0.0, q2 - (s2 * s2 / n2)) / (n2 - 1)
                        pooled_std = np.sqrt((v1 + v2) / 2.0)
                        if not np.isfinite(pooled_std):
                            d = np.nan
                        elif pooled_std == 0.0:
                            d = 0.0 if m1 == m2 else np.nan
                        else:
                            d = _safe_divide(m1 - m2, pooled_std)
                if not np.isnan(d):
                    sep.append(abs(d))
            scores[ci] = np.nanmean(sep) if sep else np.nan
        if np.all(np.isnan(scores)):
            return np.nan, []
        opt_threshold = float(candidats[np.nanargmax(scores)])
        scan_curve = [{'candidate': float(c),
                       'score': float(sc) if not np.isnan(sc) else None}
                      for c, sc in zip(candidats, scores)]
        return opt_threshold, scan_curve


    def _fast_group_sample(info, group_ids, split, which, L, w_size, rng):
        """Matérialise le groupe complet (fonction de référence/tests uniquement).
    which=0 : fenêtres win_order[:split] ; which=1 : fenêtres après split."""
        if L == 0:
            return np.empty(0, dtype=float)
        cum = info['cum_win_order']
        if which == 0:
            prefix = cum[:split + 1]
        else:
            prefix = cum[split:] - cum[split]
        # v4.2.3 R5 : groupe complet, pas de tirage a 1 000.
        idx = np.arange(L, dtype=np.int64)
        if info['no_nan']:
            win = idx // w_size
            off = idx % w_size
            return info['arr'][group_ids[win] + off]
        win = np.clip(np.searchsorted(prefix, idx, side='right') - 1,
                      0, len(group_ids) - 1)
        off = idx - prefix[win]
        starts = info['win_start'][group_ids[win]]
        return info['valid_vals'][starts + off]


    def scan_critical_threshold(fluxes, control_series, mode_cfg, n_candidates=None,
                                resolution=None, w_size=None, min_grp=None):
        """Scan du seuil critique (v3.4) : version rapide par defaut, repli
    JOURNALISE sur le scan legacy en cas d'exception. Pour un test autre
    que cohen_d, le scan legacy est utilise directement (le scan rapide
    ne reproduit que le chemin cohen_d, seul chemin du protocole gelé)."""
        if mode_cfg.get('test', 'cohen_d') != 'cohen_d':
            return _scan_critical_threshold_legacy(
                fluxes, control_series, mode_cfg, n_candidates, resolution,
                w_size, min_grp)
        try:
            return _scan_critical_threshold_fast(
                fluxes, control_series, mode_cfg, n_candidates, resolution,
                w_size, min_grp)
        except Exception as exc:  # repli explicite, jamais silencieux
            msg = (f"SCAN FAST echoue ({type(exc).__name__}: {exc}) ; "
                   f"repli sur scan legacy (w_size={w_size}, "
                   f"n_candidates={n_candidates})")
            SCAN_FAST_FALLBACK_LOG.append(msg)
            print(f"⚠ {msg}")
            print(f"⚠ {msg}", file=sys.stderr)
            logging.warning(msg)
            return _scan_critical_threshold_legacy(
                fluxes, control_series, mode_cfg, n_candidates, resolution,
                w_size, min_grp)


    def evaluate_scan_quality(scan_curve, threshold, w_size, n_pts):
        """
    Évalue la qualité du scan sans biais de résolution ou de bruit bimodal.

    scan_curve contient des SCORES DE SÉPARATION = abs(Cohen's d)
    entre groupes pré-seuil et post-seuil.
    Ce ne sont PAS les valeurs absolues des estimateurs de complexité
    (Higuchi, DFA, Hurst, etc.).
    """
        if not scan_curve or np.isnan(threshold):
            return {'max_separation': 0.0, 's_norm': 0.0, 'stability': 0.0, 'robustness': 0.0, 'sharpness': 0.0}
        
        scores = [s['score'] for s in scan_curve if s['score'] is not None]
        candidates = [s['candidate'] for s in scan_curve if s['score'] is not None]
    
        if len(scores) < 3:
            return {'max_separation': 0.0, 's_norm': 0.0, 'stability': 0.0, 'robustness': 0.0, 'sharpness': 0.0}
        
        max_idx = int(np.argmax(scores))
        max_separation = scores[max_idx]
    
        # 1. Normalisation Bornée de S_max
        s_norm = float(np.tanh(max_separation / 2.0))
    
        # 2. Stabilité Locale autour du pic
        window_size = max(3, len(scores) // 20)
        start_idx = max(0, max_idx - window_size)
        end_idx = min(len(scores), max_idx + window_size)
        local_scores = scores[start_idx:end_idx]
    
        stability = 1.0 / (1.0 + np.std(local_scores)) if len(local_scores) > 1 else 0.0
        
        # 3. FWHM Contiguë autour du sommet (Robuste au bruit distant)
        half_max = max_separation / 2.0
    
        # Extension vers la gauche
        left_idx = max_idx
        while left_idx > 0 and scores[left_idx] >= half_max:
            left_idx -= 1
        
        # Extension vers la droite
        right_idx = max_idx
        while right_idx < len(scores) - 1 and scores[right_idx] >= half_max:
            right_idx += 1
        
        # FWHM mesurée en % de la plage totale d'analyse
        fwhm_range = candidates[right_idx] - candidates[left_idx]
    
        # Pénalité Gaussienne (préfère une largeur entre 5% et 20%)
        ideal_fwhm = 10.0  # 10% de la plage
        robustness = float(np.exp(-((fwhm_range - ideal_fwhm)**2) / (2 * 5.0**2)))
        
        # 4. Acuité (Vraie Dérivée dS/dx)
        dx = np.diff(candidates)
        ds = np.diff(scores)
    
        # Éviter la division par zéro si deux candidats sont identiques
        valid_dx = dx > 1e-6
        if np.any(valid_dx):
            derivatives = np.abs(ds[valid_dx] / dx[valid_dx])
            # Recherche du gradient max autour du seuil
            local_derivs = derivatives[max(0, max_idx - window_size):min(len(derivatives), max_idx + window_size)]
            sharpness_val = float(np.max(local_derivs)) if len(local_derivs) > 0 else 0.0
        else:
            sharpness_val = 0.0
        
        # Normalisation douce avec tanh (évite le découpage brutal min(x/0.2, 1.0))
        sharpness_norm = float(np.tanh(sharpness_val / 0.5))
    
        return {
            'max_separation': float(max_separation),
            's_norm': s_norm,
            'stability': float(stability),
            'robustness': float(robustness),
            'sharpness': sharpness_norm
        }

    def _sample_harmonic_guided(rng, n_pts, max_w_size, harmonic_prob):
        """Tirage guidé (φ, π, e, √2, √3) ou uniforme selon harmonic_prob.

    Retourne (w_size, min_grp, n_candidates, rule_used).
    """
        use_harmonic = rng.random() < float(harmonic_prob)
        rule_used = 'uniform'

        if use_harmonic:
            rule = rng.choice(['phi', 'pi', 'e', 'sqrt2', 'sqrt3'])
            rule_used = rule
            if rule == 'phi':
                k = int(rng.integers(1, 4))
                w_size = int(np.clip(n_pts / (PHI ** k), 10, max_w_size))
                n_windows = n_pts - w_size + 1
                lo, hi = loupe_candidate_bounds(n_windows)
                n_candidates = int(np.clip(round(lo * PHI), lo, hi))
            elif rule == 'pi':
                factor = float(rng.choice([0.5, 1.0, 1.5, 2.0, 2.5, 3.0]))
                w_size = int(np.clip(n_pts / (PI * factor), 10, max_w_size))
                n_windows = n_pts - w_size + 1
                lo, hi = loupe_candidate_bounds(n_windows)
                n_candidates = int(np.clip(round(n_windows / PI), lo, hi))
            elif rule == 'e':
                factor = float(rng.uniform(0.8, 2.2))
                w_size = int(np.clip(n_pts / (E * factor), 10, max_w_size))
                n_windows = n_pts - w_size + 1
                lo, hi = loupe_candidate_bounds(n_windows)
                n_candidates = int(np.clip(round(lo * E), lo, hi))
            elif rule == 'sqrt2':
                k = int(rng.integers(1, 5))
                w_size = int(np.clip(n_pts / (SQRT2 ** k), 10, max_w_size))
                n_windows = n_pts - w_size + 1
                lo, hi = loupe_candidate_bounds(n_windows)
                n_candidates = int(np.clip(round((lo + hi) / SQRT2), lo, hi))
            else:  # sqrt3
                k = int(rng.integers(1, 4))
                w_size = int(np.clip(n_pts / (SQRT3 ** k), 10, max_w_size))
                n_windows = n_pts - w_size + 1
                lo, hi = loupe_candidate_bounds(n_windows)
                n_candidates = int(np.clip(round(lo * SQRT3), lo, hi))
        else:
            w_size = int(rng.integers(10, min(200, max_w_size) + 1))
            n_windows = n_pts - w_size + 1
            lo, hi = loupe_candidate_bounds(n_windows)
            n_candidates = int(rng.integers(lo, hi + 1))

        min_grp = int(rng.integers(2, 11))

        # Sécurité longueur
        n_windows = n_pts - w_size + 1
        if n_windows < 2 * min_grp:
            w_size = max(10, n_pts - 2 * min_grp + 1)
            n_windows = n_pts - w_size + 1
            if w_size > max_w_size or n_windows < 2 * min_grp:
                return None
            lo, hi = loupe_candidate_bounds(max(n_windows, 2))
            n_candidates = int(np.clip(n_candidates, lo, hi))

        return w_size, min_grp, n_candidates, rule_used


    def _monte_carlo_worker(iteration, fluxes, control_series, mode_cfg, n_pts, max_w_size, weights):
        """Évalue une configuration Monte Carlo reproductible (mode GUIDÉ v1).

    Chaque itération reçoit une graine dérivée de la graine globale.
    Avec probabilité HARMONIC_PROB, les paramètres sont dérivés de φ, π, e, √2, √3.
    Sinon, tirage uniforme classique (comportement v3.3).
    """
        weight_separation, weight_stability, weight_robustness, weight_sharpness = weights
        rng = np.random.default_rng(int(mode_cfg.get('random_seed', RANDOM_SEED)) + iteration)

        harmonic_prob = float(mode_cfg.get('harmonic_prob', HARMONIC_PROB))
        sampled = _sample_harmonic_guided(rng, n_pts, max_w_size, harmonic_prob)
        if sampled is None:
            return None
        w_size, min_grp, n_candidates, rule_used = sampled

        resolution = 100.0 / max(n_candidates - 1, 1)

        # Exécuter le scan avec ces paramètres
        threshold, scan_curve = scan_critical_threshold(
            fluxes, control_series, mode_cfg, n_candidates, None, w_size, min_grp
        )

        # Calculer les métriques de qualité
        quality_metrics = evaluate_scan_quality(scan_curve, threshold, w_size, n_pts)

        # Score composite
        composite_score = (
            weight_separation * quality_metrics['s_norm'] +
            weight_stability * quality_metrics['stability'] +
            weight_robustness * quality_metrics['robustness'] +
            weight_sharpness * quality_metrics['sharpness']
        )

        # Pénalité pour les fenêtres trop petites
        if w_size < n_pts // 10:
            composite_score *= 0.8

        return {
            'iteration': iteration,
            'rule': rule_used,
            'n_candidates': n_candidates,
            'resolution': resolution,
            'w_size': w_size,
            'min_grp': min_grp,
            'threshold': threshold,
            'score': composite_score,
            'metrics': quality_metrics,
            'scan_curve': scan_curve
        }

    def _theiler_b_score(flux_values, w_size, theiler_factor, theiler_mode):
        """Score B (analyse seule) : fraction de valeurs finies des 6
    estimateurs sensibles au Theiler, sur 3 fenêtres fixes du premier
    flux. Ne choisit rien : le seuil reste déterminé par le score A."""
        try:
            arr = np.asarray(flux_values, dtype=float)
            n = len(arr)
            if n < 10 or w_size < 10 or n < w_size:
                return None
            n_win = n - w_size + 1
            starts = sorted({0, n_win // 2, n_win - 1})
            calls = [
                lambda w: _safe_call(correlation_dimension_d2, w, True, theiler_factor, theiler_mode),
                lambda w: _safe_call(grassberger_procaccia, w, theiler_factor, theiler_mode),
                lambda w: _safe_call(two_nn_dimension, w, theiler_factor, theiler_mode),
                lambda w: _safe_call(danco_dimension, w, 6, theiler_factor, theiler_mode),
                lambda w: _safe_call(levina_bickel, w, 8, theiler_factor, theiler_mode),
                lambda w: _safe_call(lyapunov_rosenstein, w, theiler_factor, theiler_mode),
            ]
            ok = 0
            tot = 0
            for st in starts:
                win = arr[st:st + w_size]
                for fn in calls:
                    tot += 1
                    try:
                        vv = float(fn(win))
                    except (TypeError, ValueError):
                        vv = np.nan
                    if np.isfinite(vv):
                        ok += 1
            return float(ok / tot) if tot else None
        except Exception:
            return None


    def _mc_unique_cohort_samples(fluxes, control_series, threshold, w_size):
        """Extrait les observations uniques couvertes par les fenêtres du scénario MC.

    Le split des fenêtres est strictement celui du scan (progression moyenne,
    ordre argsort et searchsorted). Les recouvrements ne sont pas dupliqués
    pour les estimateurs, afin de ne pas leur donner un poids artificiel.
    Les séries restent brutes jusqu'à apply_complexity, qui applique R3 une fois.
    """
        control = np.asarray(control_series, dtype=float).reshape(-1)
        n = len(control)
        if n < 4 or not np.isfinite(threshold):
            return None
        w_size = int(max(2, min(int(w_size), n // 2)))
        n_windows = n - w_size + 1
        if n_windows < 2:
            return None
        sort_idx = np.argsort(control)
        control_sorted = control[sort_idx]
        cs = np.concatenate(([0.0], np.cumsum(control_sorted, dtype=np.float64)))
        win_progress = (cs[w_size:] - cs[:n_windows]) / float(w_size)
        win_order = np.argsort(win_progress)
        split = int(np.searchsorted(win_progress[win_order], float(threshold), side='left'))
        groups = (win_order[:split], win_order[split:])
        output = {'below': {}, 'above': {}, 'split_windows': split,
                  'n_windows': int(n_windows)}
        for group_name, window_ids in zip(('below', 'above'), groups):
            coverage = np.zeros(n, dtype=bool)
            for start in window_ids:
                start = int(start)
                coverage[start:start + w_size] = True
            output[group_name]['_coverage'] = coverage
            output[group_name]['n_windows'] = int(len(window_ids))
            output[group_name]['n_observations'] = int(coverage.sum())
        below_cov = output['below'].pop('_coverage')
        above_cov = output['above'].pop('_coverage')
        overlap = below_cov & above_cov
        union = below_cov | above_cov
        output['overlap'] = {
            'n_observations': int(overlap.sum()),
            'fraction_of_union': float(overlap.sum() / union.sum()) if union.any() else 0.0,
            'jaccard': float(overlap.sum() / union.sum()) if union.any() else 0.0,
            'below_above_independent': bool(not overlap.any()),
        }
        output['below']['_coverage'] = below_cov
        output['above']['_coverage'] = above_cov
        for name, values in fluxes.items():
            arr = np.asarray(values, dtype=float).reshape(-1)
            if len(arr) != n:
                continue
            sorted_arr = arr[sort_idx]
            for group_name in ('below', 'above'):
                output[group_name][name] = sorted_arr[output[group_name]['_coverage']].copy()
        for group_name in ('below', 'above'):
            output[group_name].pop('_coverage', None)
        return output


    def _evaluate_mc_complexity_scenarios(fluxes, control_series, mode_cfg, results):
        """Évalue les 29 estimateurs sur un sous-ensemble déterministe des scénarios MC.

    Les valeurs ne participent jamais au score de scan ni au choix du seuil.
    Les scénarios sont sélectionnés régulièrement parmi les itérations valides ;
    aucun nouveau tirage aléatoire n'est effectué.
    """
        if not results:
            return {'status': 'no_valid_mc_scenarios', 'n_scenarios_evaluated': 0,
                    'n_mc_success': 0, 'by_flux': {}, 'scenarios': []}
        max_scenarios = mode_cfg.get('mc_complexity_max_scenarios', MC_COMPLEXITY_MAX_SCENARIOS)
        if max_scenarios is None or int(max_scenarios) <= 0 or int(max_scenarios) >= len(results):
            selected = list(results)
        else:
            indices = np.unique(np.rint(np.linspace(0, len(results) - 1,
                                                    int(max_scenarios))).astype(int))
            selected = [results[int(i)] for i in indices]

        collected = {
            flux: {side: {metric: [] for metric in ESTIMATOR_NAMES}
                   for side in ('below', 'above')}
            for flux in fluxes
        }
        scenario_records = []
        for res in selected:
            cohort = _mc_unique_cohort_samples(
                fluxes, control_series, res.get('threshold', np.nan), res.get('w_size', 0)
            )
            if cohort is None:
                res['mc_complexity'] = {'status': 'invalid_cohort_split'}
                continue
            scenario_cfg = mode_cfg.copy()
            # Le profil du scan ne doit jamais réduire le contrôle MC : 29/29 estimateurs.
            scenario_cfg['estimator_profile'] = 'all'
            scenario_cfg['theiler_factor'] = float(res.get(
                'theiler_factor', mode_cfg.get('theiler_factor', THEILER_FACTOR_DEFAULT)
            ))
            scenario_cfg['theiler_mode'] = str(res.get(
                'theiler_mode', mode_cfg.get('theiler_mode', THEILER_MODE_DEFAULT)
            ))
            scenario_payload = {
                'iteration': int(res.get('iteration', -1)),
                'threshold': float(res['threshold']) if np.isfinite(res.get('threshold', np.nan)) else None,
                'w_size': int(res.get('w_size', 0)),
                'min_grp': int(res.get('min_grp', 0)),
                'theiler_factor': scenario_cfg['theiler_factor'],
                'theiler_mode': scenario_cfg['theiler_mode'],
                'cohort_overlap': dict(cohort.get('overlap', {})),
                'cohorts': {},
            }
            for flux in fluxes:
                scenario_payload['cohorts'][flux] = {}
                for side in ('below', 'above'):
                    group = np.asarray(cohort[side].get(flux, []), dtype=float)
                    try:
                        estimates = apply_complexity(group, flux_name=flux, mode_cfg=scenario_cfg)
                    except Exception as exc:
                        _log_failure('mc_complexity', exc)
                        estimates = {metric: np.nan for metric in ESTIMATOR_NAMES}
                    clean = {}
                    for metric in ESTIMATOR_NAMES:
                        value = _to_float_or_nan(estimates.get(metric, np.nan))
                        clean[metric] = float(value) if np.isfinite(value) else None
                        if np.isfinite(value):
                            collected[flux][side][metric].append(float(value))
                    scenario_payload['cohorts'][flux][side] = {
                        'n_windows': int(cohort[side]['n_windows']),
                        'n_observations_unique': int(len(group)),
                        'estimators': clean,
                    }
            res['mc_complexity'] = scenario_payload
            scenario_records.append(scenario_payload)

        summary = {}
        for flux, sides in collected.items():
            summary[flux] = {}
            for side, metrics in sides.items():
                summary[flux][side] = {}
                for metric, values in metrics.items():
                    arr = np.asarray(values, dtype=float)
                    if len(arr):
                        summary[flux][side][metric] = {
                            'n_valid': int(len(arr)),
                            'mean': float(np.mean(arr)),
                            'std': float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0,
                            'q05': float(np.quantile(arr, 0.05)),
                            'median': float(np.median(arr)),
                            'q95': float(np.quantile(arr, 0.95)),
                        }
                    else:
                        summary[flux][side][metric] = {
                            'n_valid': 0, 'mean': None, 'std': None,
                            'q05': None, 'median': None, 'q95': None,
                        }
        return {
            'status': 'ok' if scenario_records else 'no_evaluable_cohorts',
            'n_mc_success': int(len(results)),
            'n_scenarios_evaluated': int(len(scenario_records)),
            'scenario_selection': 'evenly_spaced_valid_iterations_no_additional_rng',
            'cohort_sampling': 'unique_observations_covered_by_scan_windows',
            'normalization': 'one_ddof0_zscore_per_cohort_in_apply_complexity_R3',
            'score_role': 'diagnostic_only_not_used_to_select_threshold',
            'by_flux': summary,
            'scenarios': scenario_records,
        }


    def optimize_threshold_scan_parameters_monte_carlo(fluxes, control_series, mode_cfg, n_iterations=100):
        """
    Optimisation Monte Carlo des paramètres de scan de seuil (parallélisée).
    
    Génère ``n_iterations`` combinaisons reproductibles de
    ``(n_candidates, w_size, min_grp)``, évalue chaque combinaison en parallèle
    et retourne la meilleure configuration avec sa courbe de scan.
    v3.4 : retourne AUSSI un 4e élément, le diagnostic d'optimisation
    (nombre d'itérations échouées et leurs numéros). Une itération échoue
    quand _sample_harmonic_guided() retourne None, c'est-à-dire quand
    aucune fenêtre valide ne respecte w_size <= max_w_size et
    n_windows >= 2 * min_grp après correction de sécurité — ce n'est
    pas une erreur de calcul, c'est un tirage invalide, mais il doit
    être compté et journalisé, pas filtré en silence (v3.3 : continue
    sans compter). Si TOUTES les itérations échouent, best_config est
    None et c'est l'appelant (run_pipeline) qui déclenche le repli
    JOURNALISÉ vers le seuil par défaut.
    """
    
        n_pts = len(control_series)
        max_w_size = n_pts // 2
    
        # Poids paramétrables du score composite
        weight_separation = mode_cfg.get('weight_separation', 0.3)
        weight_stability = mode_cfg.get('weight_stability', 0.3)
        weight_robustness = mode_cfg.get('weight_robustness', 0.2)
        weight_sharpness = mode_cfg.get('weight_sharpness', 0.2)
        weights = (weight_separation, weight_stability, weight_robustness, weight_sharpness)
    
        requested_workers = mode_cfg.get('max_workers') if isinstance(mode_cfg, dict) else None
        try:
            requested_workers = int(requested_workers) if requested_workers is not None else None
        except (TypeError, ValueError):
            requested_workers = None
        if requested_workers is not None and requested_workers <= 0:
            requested_workers = 1

        # v5.7 : cpu-1 et plafond RAM. Une demande explicite (CLI) n'est pas
        # écrasée ; elle est signalée si elle dépasse le plafond prudent.
        # Windows sans demande explicite reste à 1 (spawn + rechargement du module).
        explicit_workers = bool(mode_cfg.get('max_workers_explicit')) if isinstance(mode_cfg, dict) else False
        nonlocal _LAST_WORKER_BUDGET
        _LAST_WORKER_BUDGET = resolve_worker_budget(
            requested=requested_workers,
            n_tasks=n_iterations,
            payload_bytes=_payload_nbytes(fluxes, control_series),
            explicit=explicit_workers,
        )
        n_workers = int(_LAST_WORKER_BUDGET['chosen'])
        chunksize = _adaptive_chunksize(n_iterations, n_workers)
        use_parallel = n_workers > 1 and n_iterations >= 20

        print(f"Optimisation Monte Carlo HARMONIQUE GUIDÉ v1 ({n_iterations} itérations, P_harmonique={mode_cfg.get('harmonic_prob', HARMONIC_PROB)})...")
        if _LAST_WORKER_BUDGET.get('warning'):
            print(f"⚠ [WORKERS] {_LAST_WORKER_BUDGET['warning']}")
            logging.warning(_LAST_WORKER_BUDGET['warning'])
        if use_parallel:
            print(f"  Parallélisation: {n_workers} workers, chunksize={chunksize}, "
                  f"plafond_prudent={_LAST_WORKER_BUDGET['safe_cap']}, BLAS/worker=1")
        else:
            print(f"  Sequentiel: workers={n_workers} (parallelisme si workers>1 et iterations>=20)")
        _telemetry_emit('worker_budget', **{k: v for k, v in _LAST_WORKER_BUDGET.items() if k != 'note'},
                        n_iterations=int(n_iterations), chunksize=int(chunksize), use_parallel=bool(use_parallel))
    
        best_config = None
        best_score = -np.inf
        best_scan_curve = None
        results = []
        failed_iterations = []

        # v3.5.3 — Niveau B : tirage des facteurs Theiler (analyse).
        # Le scan n'utilise aucun estimateur : le facteur n'influe pas
        # sur le score A ni sur le seuil. Score B enregistré, jamais mélangé.
        _theiler_source = str(mode_cfg.get('theiler_source', THEILER_SOURCE_DEFAULT)) if mode_cfg else THEILER_SOURCE_DEFAULT
        _theiler_mode = str(mode_cfg.get('theiler_mode', THEILER_MODE_DEFAULT)) if mode_cfg else THEILER_MODE_DEFAULT
        _theiler_factors = []
        if _theiler_source == 'mc':
            _trng = np.random.default_rng(THEILER_DRAW_SEED)
            for _ in range(n_iterations):
                if _trng.random() < float(mode_cfg.get('harmonic_prob', HARMONIC_PROB)):
                    _theiler_factors.append(THEILER_FACTOR_DEFAULT)
                else:
                    _theiler_factors.append(float(_trng.uniform(THEILER_FACTOR_MIN, THEILER_FACTOR_MAX)))
        else:
            _tf_fixed = float(mode_cfg.get('theiler_factor', THEILER_FACTOR_DEFAULT)) if mode_cfg else THEILER_FACTOR_DEFAULT
            _theiler_factors = [_tf_fixed] * n_iterations
        _first_flux = next(iter(fluxes.values())) if fluxes else None

        if use_parallel:
            # v5.7 : initializer épingle BLAS/Numba à 1 thread dans chaque worker.
            # map (pas imap_unordered) conserve l'ordre des itérations : en cas
            # d'égalité de score, le premier tirage reste gagnant, comme en séquentiel.
            try:
                _ctx = mp.get_context('spawn' if sys.platform == 'win32' else 'fork')
            except ValueError:
                _ctx = mp
            with _ctx.Pool(processes=n_workers, initializer=_legacy_worker_initializer) as pool:
                worker_args = partial(_legacy_worker_entry,
                                    fluxes=fluxes,
                                    control_series=control_series,
                                    mode_cfg=mode_cfg,
                                    n_pts=n_pts,
                                    max_w_size=max_w_size,
                                    weights=weights)

                worker_results = pool.map(worker_args, range(n_iterations), chunksize=chunksize)

            # Filtrer les résultats None et traiter — en COMPTANT les échecs
            for _it, res in enumerate(worker_results):
                if res is None:
                    failed_iterations.append(_it)
                    continue
                results.append(res)
                res['theiler_factor'] = _theiler_factors[_it]
                res['theiler_mode'] = _theiler_mode
                res['b_score'] = _theiler_b_score(_first_flux, int(res['w_size']), res['theiler_factor'], _theiler_mode) if _theiler_source == 'mc' else None
            
                if res['score'] > best_score:
                    best_score = res['score']
                    best_config = {
                        'theiler_factor': res.get('theiler_factor'),
                        'theiler_mode': res.get('theiler_mode'),
                        'b_score': res.get('b_score'),
                        'rule': res.get('rule', 'unknown'),
                        'n_candidates': res['n_candidates'],
                        'resolution': res['resolution'],
                        'w_size': res['w_size'],
                        'min_grp': res['min_grp'],
                        'threshold': res['threshold'],
                        'score': res['score'],
                        'metrics': res['metrics']
                    }
                    best_scan_curve = res['scan_curve']
        else:
            # Version séquentielle (fallback)
            for iteration in range(n_iterations):
                res = _monte_carlo_worker(iteration, fluxes, control_series, mode_cfg, n_pts, max_w_size, weights)
                if res is None:
                    failed_iterations.append(iteration)
                    continue
                results.append(res)
                res['theiler_factor'] = _theiler_factors[iteration]
                res['theiler_mode'] = _theiler_mode
                res['b_score'] = _theiler_b_score(_first_flux, int(res['w_size']), res['theiler_factor'], _theiler_mode) if _theiler_source == 'mc' else None
            
                if res['score'] > best_score:
                    best_score = res['score']
                    best_config = {
                        'theiler_factor': res.get('theiler_factor'),
                        'theiler_mode': res.get('theiler_mode'),
                        'b_score': res.get('b_score'),
                        'rule': res.get('rule', 'unknown'),
                        'n_candidates': res['n_candidates'],
                        'resolution': res['resolution'],
                        'w_size': res['w_size'],
                        'min_grp': res['min_grp'],
                        'threshold': res['threshold'],
                        'score': res['score'],
                        'metrics': res['metrics']
                    }
                    best_scan_curve = res['scan_curve']
    
        if mode_cfg.get('mc_complexity_enabled', MC_COMPLEXITY_ENABLED):
            try:
                mc_complexity = _evaluate_mc_complexity_scenarios(
                    fluxes, control_series, mode_cfg, results
                )
            except Exception as _mc_est_exc:
                _log_failure('mc_complexity_summary', _mc_est_exc)
                mc_complexity = {
                    'status': 'error', 'error': f'{type(_mc_est_exc).__name__}: {_mc_est_exc}',
                    'n_scenarios_evaluated': 0, 'n_mc_success': int(len(results)),
                    'by_flux': {}, 'scenarios': [],
                }
        else:
            mc_complexity = {'status': 'disabled', 'n_scenarios_evaluated': 0,
                             'n_mc_success': int(len(results)), 'by_flux': {}, 'scenarios': []}

        _b_scored = [(r['b_score'], r['theiler_factor']) for r in results if r.get('b_score') is not None]
        _best_b = max(_b_scored) if _b_scored else (None, None)
        diagnostics = {
            'n_iterations': int(n_iterations),
            'n_success': int(len(results)),
            'n_failed': int(len(failed_iterations)),
            'failed_iterations': list(failed_iterations),
            'theiler_source': _theiler_source,
            'theiler_mode': _theiler_mode,
            'theiler_factors': list(_theiler_factors),
            'best_b_score': _best_b[0],
            'best_b_theiler_factor': _best_b[1],
            'mc_complexity': mc_complexity,
            'worker_budget': dict(_LAST_WORKER_BUDGET) if _LAST_WORKER_BUDGET else None,
            'chunksize': int(chunksize),
            'n_workers': int(n_workers),
        }
        if failed_iterations:
            _msg = (f"Monte Carlo : {len(failed_iterations)}/{n_iterations} "
                    f"iteration(s) echouee(s) (tirages invalides) : "
                    f"{failed_iterations}")
            print(f"⚠ {_msg}")
            print(f"⚠ {_msg}", file=sys.stderr)
            logging.warning(_msg)
        print(f"✓ Optimisation terminée - Meilleur score: {best_score:.3f}")
        if best_config:
            print(f"  règle: {best_config.get('rule', '?')}")
            print(f"  n_candidates: {best_config['n_candidates']}, resolution: {best_config['resolution']:.3f}%")
            print(f"  w_size: {best_config['w_size']}, min_grp: {best_config['min_grp']}")
        else:
            _msg = ("Monte Carlo : AUCUNE configuration valide sur "
                    f"{n_iterations} iterations ; l'appelant doit appliquer "
                    "le repli JOURNALISE vers le seuil par defaut.")
            print(f"⚠ {_msg}")
            print(f"⚠ {_msg}", file=sys.stderr)
            logging.warning(_msg)

        return best_config, best_scan_curve, results, diagnostics

    # =============================================================================
    # STABILITÉ DU SEUIL
    # =============================================================================
    def compute_threshold_stability(fluxes, control_series, window_scan, mode_cfg):
        thresholds = []
        for w in window_scan:
            cfg = mode_cfg.copy()
            cfg['w_size'] = w
            th, _ = scan_critical_threshold(fluxes, control_series, cfg)
            if not np.isnan(th):
                thresholds.append(th)
            
        if not thresholds:
            return {'list': [], 'mean': None, 'median': None, 'std': None, 'iqr': None, 'min': None, 'max': None, 'rating': 'UNKNOWN'}
        
        thresholds = np.array(thresholds)
        q75, q25 = np.percentile(thresholds, [75, 25])
        iqr = q75 - q25
        std_val = np.std(thresholds, ddof=1) if len(thresholds) > 1 else 0.0
    
        rating = "VERY STABLE"
        if std_val < 3.0 and iqr < 4.0:
            rating = "VERY STABLE"
        elif std_val < 6.0 and iqr < 8.0:
            rating = "MODERATELY STABLE"
        else:
            rating = "UNSTABLE"
        
        return {
            'list': thresholds.tolist(),
            'mean': float(np.mean(thresholds)),
            'median': float(np.median(thresholds)),
            'std': float(std_val),
            'iqr': float(iqr),
            'min': float(np.min(thresholds)),
            'max': float(np.max(thresholds)),
            'rating': rating
        }

    # =============================================================================
    # DIAGNOSTIC DE BRUIT (4 ÉTAPES) - Version Multi-Flux
    # =============================================================================
    class _WhiteNoiseRefCache:
        """Cache explicite des références bruit blanc, par longueur."""
        def __init__(self):
            self._store = {}
        def get(self, length):
            return self._store.get(length)
        def set(self, length, ref):
            self._store[length] = ref
        def clear(self):
            self._store.clear()


    _WN_REF_CACHE = _WhiteNoiseRefCache()
    _WN_REF_SEED = 1234
    _WN_REF_REPS = 8


    def _white_noise_reference(length, reps=_WN_REF_REPS):
        """Références bruit blanc empiriques par estimateur, pour une longueur.

    R réplications gaussiennes à graine fixe, mêmes paramètres
    d'appel qu'à l'étape 3 du diagnostic de bruit. Mise en cache par
    longueur. Aucune constante supposée : la référence est mesurée.
    """
        length = int(max(30, length))
        _cached = _WN_REF_CACHE.get(length)
        if _cached is not None:
            return _cached
        vals = {m: [] for m in ESTIMATOR_NAMES}
        for r in range(int(reps)):
            rng = np.random.default_rng(_WN_REF_SEED + 7919 * length + r)
            wn = rng.standard_normal(length)
            try:
                est = apply_complexity(wn, mode_cfg={'min_len': 10})
            except Exception as _exc:
                _log_failure('white_noise_reference', _exc)
                est = {}
            for m in ESTIMATOR_NAMES:
                try:
                    v = float(est.get(m, np.nan))
                except (TypeError, ValueError):
                    v = np.nan
                vals[m].append(v if np.isfinite(v) else np.nan)
        ref = {}
        for m in ESTIMATOR_NAMES:
            arr = np.asarray(vals[m], dtype=float)
            ok = ~np.isnan(arr)
            ref[m] = (float(np.mean(arr[ok])) if ok.any() else None,
                      float(np.std(arr[ok])) if ok.any() else None,
                      float(np.mean(~ok)))
        _WN_REF_CACHE.set(length, ref)
        return ref


    def compute_single_flux_noise_diagnostic(flux_name, flux_series, progress_arr, other_fluxes, opt_threshold):
        """Calcule le diagnostic de bruit pour un seul flux."""
        # v4.2.3 R6 : seuil invalide = diagnostic impossible, pas de valeur d'urgence.
        if opt_threshold is None or not np.isfinite(float(opt_threshold)):
            return {'flux_name': flux_name, 'status': 'impossible', 'reason': 'threshold_nan',
                    'variance_proxy_score': np.nan, 'computed': False}
        try:
            noise_series = np.asarray(flux_series, dtype=float)
            n = len(noise_series)
            if n < 20:
                return None

            valid_mask = ~np.isnan(noise_series) & ~np.isnan(progress_arr)
            if np.sum(valid_mask) < 20:
                return None

            noise_clean = noise_series[valid_mask]
            prog_clean = progress_arr[valid_mask]
            m = len(noise_clean)

            _thresh_fallback = False
            opt_thresh_val = float(opt_threshold)
            post_mask = prog_clean >= opt_thresh_val
            pre_mask = prog_clean < opt_thresh_val
        
            # Step 1: True White Noise Replication
            try:
                _wn_rng = np.random.default_rng(42)
                true_white_noise = _wn_rng.standard_normal(m)
            
                if np.sum(post_mask) > 3 and np.sum(pre_mask) > 3:
                    cand_pre_mean, cand_post_mean = np.mean(noise_clean[pre_mask]), np.mean(noise_clean[post_mask])
                    cand_pre_std, cand_post_std = np.std(noise_clean[pre_mask]), np.std(noise_clean[post_mask])
                    pooled_s = np.sqrt((cand_pre_std**2 + cand_post_std**2) / 2.0)
                    cand_q5_score = _safe_divide(abs(cand_post_mean - cand_pre_mean), pooled_s) * (1.0 + _safe_divide(cand_post_std, cand_pre_std))
                
                    white_pre_mean, white_post_mean = np.mean(true_white_noise[pre_mask]), np.mean(true_white_noise[post_mask])
                    white_pre_std, white_post_std = np.std(true_white_noise[pre_mask]), np.std(true_white_noise[post_mask])
                    pooled_w = np.sqrt((white_pre_std**2 + white_post_std**2) / 2.0)
                    white_q5_score = _safe_divide(abs(white_post_mean - white_pre_mean), pooled_w) * (1.0 + _safe_divide(white_post_std, white_pre_std))
                else:
                    cand_q5_score = 0.0
                    white_q5_score = 0.0

                ratio_val = _safe_divide(cand_q5_score, white_q5_score)
            except Exception as _exc:
                _log_failure('noise_step1_white_noise', _exc)
                cand_q5_score, white_q5_score, ratio_val = 0.0, 0.0, 0.0

            # Step 2: Correlation with Local Volatility
            try:
                window = max(5, m // 20)
                # Aligner les autres flux sur le même masque de validité que le
                # flux étudié afin d'éviter des vecteurs de tailles différentes.
                aligned_other_fluxes = []
                for other_flux in other_fluxes:
                    other_arr = np.asarray(other_flux, dtype=float)
                    if len(other_arr) != n:
                        continue
                    other_clean = other_arr[valid_mask]
                    if np.all(np.isnan(other_clean)):
                        continue
                    if np.any(~np.isfinite(other_clean)):
                        # Pas d'imputation : cette série ne peut pas contribuer à la moyenne alignée.
                        continue
                    aligned_other_fluxes.append(other_clean)

                if aligned_other_fluxes:
                    avg_system = np.mean(aligned_other_fluxes, axis=0)
                    system_vol = pd.Series(avg_system).rolling(window=window, min_periods=2).std().to_numpy()
                else:
                    system_vol = pd.Series(noise_clean).rolling(window=window, min_periods=2).std().to_numpy()
                
                noise_var = pd.Series(noise_clean).rolling(window=window, min_periods=2).var().to_numpy()
            
                def _finite_spearman(segment_mask):
                    x = system_vol[segment_mask]
                    y = noise_var[segment_mask]
                    finite = np.isfinite(x) & np.isfinite(y)
                    if int(finite.sum()) < 6:
                        return np.nan
                    x_finite, y_finite = x[finite], y[finite]
                    if (
                        np.ptp(x_finite) <= np.finfo(float).eps
                        or np.ptp(y_finite) <= np.finfo(float).eps
                    ):
                        return np.nan
                    rho, _ = stats.spearmanr(x_finite, y_finite)
                    return float(rho) if np.isfinite(rho) else np.nan

                corr_before = _finite_spearman(pre_mask)
                corr_after = _finite_spearman(post_mask)

                delta_corr = (
                    corr_after - corr_before
                    if np.isfinite(corr_before) and np.isfinite(corr_after) else np.nan
                )
            except Exception as _exc:
                _log_failure('noise_step2_volatility', _exc)
                corr_before, corr_after, delta_corr = 0.0, 0.0, 0.0

            # Step 3: Hurst Exponent Drifting
            hurst_computed = True
            try:
                n_bins = 5
                prog_min, prog_max = np.min(prog_clean), np.max(prog_clean)
                if prog_max <= prog_min:
                    prog_min, prog_max = 0.0, 100.0
                bins = np.linspace(prog_min, prog_max, n_bins + 1)
                hurst_bins = []
                insufficient_data_bins = 0
                bin_ests = []
                bin_lengths = []
            
                for i in range(n_bins):
                    b_min, b_max = bins[i], bins[i+1]
                    bin_mask = (prog_clean >= b_min) & (prog_clean <= b_max)
                    bin_noise = noise_clean[bin_mask]
                    if len(bin_noise) >= 15:
                        mode_cfg = {'min_len': 10}
                        # R3 est appliqué une seule fois dans apply_complexity.
                        # Ne pas standardiser cette cohorte en amont.
                        res_est = apply_complexity(bin_noise, mode_cfg=mode_cfg)
                        bin_ests.append(dict(res_est))
                        bin_lengths.append(int(len(bin_noise)))
                        h_val = res_est.get('Hurst', np.nan)
                        if np.isnan(h_val) or h_val is None:
                            hurst_computed = False
                            h_val = np.nan
                    else:
                        insufficient_data_bins += 1
                        hurst_computed = False
                        h_val = np.nan
                        bin_ests.append(None)
                        bin_lengths.append(int(len(bin_noise)))
                    hurst_bins.append(h_val)

                if insufficient_data_bins > 2:
                    hurst_computed = False
                
                if hurst_computed and hurst_bins:
                    valid_hurst = [h for h in hurst_bins if not np.isnan(h)]
                    if valid_hurst:
                        max_h = max(valid_hurst)
                        avg_h = np.mean(valid_hurst)
                    else:
                        hurst_computed = False
                        max_h = np.nan
                        avg_h = np.nan
                else:
                    max_h = np.nan
                    avg_h = np.nan
            except Exception as _exc:
                _log_failure('noise_step3_hurst', _exc)
                hurst_computed = False
                hurst_bins = [np.nan] * 5
                max_h = np.nan
                avg_h = np.nan


            # Dérive par estimateur (v3.5.2, ADDITIF) : les 29 valeurs déjà
            # calculées ci-dessus sont comparées à des références bruit blanc
            # empiriques (même longueur, graine fixe). Le score historique
            # (Hurst seul) et ses composantes sont inchangés.
            estimator_drift = {}
            try:
                _refs = {}

                def _get_ref(_L):
                    _key = max(30, int(round(_L / 10.0)) * 10)
                    if _key not in _refs:
                        _refs[_key] = _white_noise_reference(_key, _WN_REF_REPS)
                    return _refs[_key], _key

                for _metric in ESTIMATOR_NAMES:
                    _devs = []
                    _signed = []
                    _n_nan = 0
                    _ref_shown = None
                    _ref_key = None
                    for _L, _est in zip(bin_lengths, bin_ests):
                        if _est is None:
                            _n_nan += 1
                            continue
                        _v = _est.get(_metric, np.nan)
                        if _v is None:
                            _n_nan += 1
                            continue
                        try:
                            _v = float(_v)
                        except (TypeError, ValueError):
                            _n_nan += 1
                            continue
                        if not np.isfinite(_v):
                            _n_nan += 1
                            continue
                        _ref, _ref_key = _get_ref(_L)
                        _mean, _std, _nan_rate = _ref[_metric]
                        if _ref_shown is None:
                            _ref_shown = (_mean, _std, _nan_rate)
                        if _mean is None or _std is None or not np.isfinite(_mean) or not np.isfinite(_std):
                            _n_nan += 1
                            continue
                        _devs.append(abs(_v - _mean) / max(_std, 1e-3))
                        _signed.append(_v - _mean)
                    if _devs:
                        estimator_drift[_metric] = {
                            'drift_max': float(max(_devs)),
                            'drift_mean': float(np.mean(_devs)),
                            'signed_deviation_max_abs': float(max(_signed, key=abs)) if _signed else None,
                            'n_nan_bins': int(_n_nan),
                            'ref_length': int(_ref_key) if _ref_key is not None else None,
                            'ref_mean': float(_ref_shown[0]) if _ref_shown[0] is not None and np.isfinite(_ref_shown[0]) else None,
                            'ref_std': float(_ref_shown[1]) if _ref_shown[1] is not None and np.isfinite(_ref_shown[1]) else None,
                            'ref_nan_rate': float(_ref_shown[2]) if _ref_shown[2] is not None else None,
                            'ref_degenerate': bool(_ref_shown[1] is not None and _ref_shown[1] < 1e-3),
                        }
                    else:
                        estimator_drift[_metric] = {
                            'drift_max': None, 'drift_mean': None,
                            'signed_deviation_max_abs': None,
                            'n_nan_bins': int(_n_nan), 'ref_length': None,
                            'ref_mean': None, 'ref_std': None, 'ref_nan_rate': None,
                            'ref_degenerate': None,
                        }
            except Exception as _exc:
                _log_failure('estimator_drift', _exc)
                estimator_drift = {}

            # Step 4: Spectral FFT Density Analysis
            spectral_computed = True
            try:
                # Le seuil est défini sur l'axe de progression. Le flux doit donc
                # être trié par progression avant de séparer les deux segments FFT.
                order = np.argsort(prog_clean)
                prog_sorted = prog_clean[order]
                noise_sorted = noise_clean[order]
                seuil_idx = int(np.searchsorted(prog_sorted, opt_thresh_val, side='left'))
                seuil_idx = max(10, min(m - 10, seuil_idx))
                seg_len = min(200, seuil_idx, m - seuil_idx)
            
                if seg_len >= 10:
                    seg_before = noise_sorted[seuil_idx - seg_len : seuil_idx]
                    seg_after = noise_sorted[seuil_idx : seuil_idx + seg_len]
                
                    fft_bef = np.abs(np.fft.rfft(seg_before))**2
                    fft_aft = np.abs(np.fft.rfft(seg_after))**2
                    freqs = np.fft.rfftfreq(len(seg_before), d=1.0)
                
                    pos_m = freqs > 0
                    freqs_pos = freqs[pos_m]
                    fft_bef_pos = fft_bef[pos_m]
                    fft_aft_pos = fft_aft[pos_m]
                
                    if len(freqs_pos) > 3:
                        _mb = np.isfinite(fft_bef_pos) & (fft_bef_pos > 0)
                        _ma = np.isfinite(fft_aft_pos) & (fft_aft_pos > 0)
                        if int(_mb.sum()) < 3 or int(_ma.sum()) < 3:
                            raise ValueError("Spectre nul/insuffisant : pente logarithmique non définie")
                        slope_bef, _, _, _, _ = stats.linregress(_safe_log(freqs_pos[_mb], base=10), _safe_log(fft_bef_pos[_mb], base=10))
                        slope_aft, _, _, _, _ = stats.linregress(_safe_log(freqs_pos[_ma], base=10), _safe_log(fft_aft_pos[_ma], base=10))
                    else:
                        spectral_computed = False
                        slope_bef = np.nan
                        slope_aft = np.nan
                else:
                    spectral_computed = False
                    slope_bef = np.nan
                    slope_aft = np.nan
            except Exception as _exc:
                _log_failure('noise_step4_spectral', _exc)
                spectral_computed = False
                slope_bef = np.nan
                slope_aft = np.nan

            # Preserve the historical score weights. Undefined Q5/correlation
            # components contribute no evidence, while Hurst and spectral
            # estimates remain required for a usable score.
            component_weights = {
                'q5': 0.30,
                'correlation': 0.25,
                'memory': 0.25,
                'spectral': 0.20,
            }
            component_values = {}

            if np.isfinite(cand_q5_score) and np.isfinite(white_q5_score) and white_q5_score > 0:
                component_values['q5'] = float(np.clip(cand_q5_score / (3 * white_q5_score), 0.0, 1.0))

            if np.isfinite(delta_corr):
                component_values['correlation'] = float(np.clip(max(delta_corr, 0.0) / 0.4, 0.0, 1.0))

            if hurst_computed and np.isfinite(max_h):
                component_values['memory'] = float(np.clip((max_h - 0.5) / 0.2, 0.0, 1.0))

            if spectral_computed and np.isfinite(slope_aft):
                component_values['spectral'] = (
                    float(np.clip(abs(slope_aft) / 0.5, 0.0, 1.0)) if slope_aft < -0.15 else 0.0
                )

            score_coverage = float(sum(component_weights[name] for name in component_values))
            computed_status = (
                hurst_computed and np.isfinite(max_h)
                and spectral_computed and np.isfinite(slope_aft)
            )
            variance_proxy_score = (
                float(sum(component_weights[name] * value for name, value in component_values.items()))
                if computed_status else np.nan
            )

            return {
                'flux_name': flux_name,
                'variance_proxy_score': float(np.round(variance_proxy_score, 3)) if computed_status else np.nan,
                'score_coverage': score_coverage,
                'component_availability': {
                    name: name in component_values for name in component_weights
                },
                'cand_q5_score': float(np.round(cand_q5_score, 2)),
                'white_q5_score': float(np.round(white_q5_score, 2)),
                'delta_corr': float(np.round(delta_corr, 3)),
                'max_hurst': float(np.round(max_h, 3)) if hurst_computed else np.nan,
                'avg_hurst': float(np.round(avg_h, 3)) if hurst_computed else np.nan,
                'slope_after': float(np.round(slope_aft, 3)) if spectral_computed else np.nan,
                'computed': computed_status,
                'hurst_computed': hurst_computed,
                'spectral_computed': spectral_computed,
                'estimator_drift': estimator_drift,
                'drift_reference_seed': _WN_REF_SEED,
                'drift_reference_reps': _WN_REF_REPS,
                'threshold_fallback': bool(_thresh_fallback),
                'status': (
                    'computed' if computed_status and len(component_values) == len(component_weights)
                    else 'computed_with_missing_components' if computed_status
                    else 'partial_diagnostic'
                )
            }
        except Exception as _exc:
            _log_failure('noise_diagnostic_flux', _exc)
            return None

    # =============================================================================
    # v4.4.1 — CSD multi-indicateurs avec calibration synthétique explicite
    # =============================================================================
    _CSD_CALIBRATION_CACHE = {}
    _CSD_CALIBRATION_REPS = 100
    _CSD_CALIBRATION_SEED = 20261101
    _CSD_N_WINDOWS = 5
    _CSD_MIN_INDICATORS_FOR_DECLARATION = 2


    def _csd_window_statistics(series, n_windows=_CSD_N_WINDOWS):
        """Statistiques par fenêtres contiguës dans l'ordre des échantillons.

    L'axe est un ordre d'observation, pas une hypothèse de temps physique.
    Aucun rééchantillonnage ni réordonnancement n'est effectué.
    """
        x = np.asarray(series, dtype=float).reshape(-1)
        n_valid_total = int(np.isfinite(x).sum())
        if len(x) < n_windows * 12 or n_valid_total < n_windows * 12:
            return {'status': 'insufficient_data', 'n_valid': n_valid_total, 'n_samples': int(len(x)), 'windows': []}

        # Découpage sur les positions d'origine : les NaN ne sont pas compactés,
        # afin de ne pas créer artificiellement de nouvelles paires adjacentes.
        chunks = np.array_split(x, n_windows)
        rows = []
        for i, raw_chunk in enumerate(chunks):
            raw_chunk = np.asarray(raw_chunk, dtype=float)
            finite = np.isfinite(raw_chunk)
            chunk = raw_chunk[finite]
            if len(chunk) < 12:
                continue
            var = float(np.var(chunk, ddof=1)) if len(chunk) > 1 else np.nan
            if np.isfinite(var) and var > np.finfo(float).eps:
                pair_mask = finite[:-1] & finite[1:]
                a, b = raw_chunk[:-1][pair_mask], raw_chunk[1:][pair_mask]
                ar1 = float(np.corrcoef(a, b)[0, 1]) if len(a) >= 10 and np.std(a) > 0 and np.std(b) > 0 else np.nan
                sk = float(stats.skew(chunk, bias=False)) if len(chunk) >= 8 else np.nan
            else:
                ar1, sk = np.nan, np.nan
            rows.append({
                'window_index': int(i),
                'n': int(len(chunk)),
                'variance': var,
                'ar1': ar1 if np.isfinite(ar1) else np.nan,
                'skewness': sk if np.isfinite(sk) else np.nan,
                'abs_skewness': abs(sk) if np.isfinite(sk) else np.nan,
            })

        def _trend(key):
            vals = [(r['window_index'], r[key]) for r in rows if np.isfinite(r.get(key, np.nan))]
            if len(vals) < 4:
                return {'rho': None, 'p_value': None, 'n_windows': len(vals), 'status': 'insufficient_windows'}
            xx, yy = zip(*vals)
            if np.ptp(np.asarray(yy, dtype=float)) <= np.finfo(float).eps:
                return {'rho': None, 'p_value': None, 'n_windows': len(vals), 'status': 'constant_indicator'}
            rho, pv = stats.spearmanr(xx, yy)
            if not np.isfinite(rho) or not np.isfinite(pv):
                return {'rho': None, 'p_value': None, 'n_windows': len(vals), 'status': 'constant_or_undefined'}
            return {'rho': float(rho), 'p_value': float(pv), 'n_windows': len(vals), 'status': 'computed'}

        return {
            'status': 'computed',
            'n_valid': n_valid_total,
            'n_samples': int(len(x)),
            'windows': rows,
            'trends': {
                'ar1_increase': _trend('ar1'),
                'variance_increase': _trend('variance'),
                'absolute_skewness_increase': _trend('abs_skewness'),
            },
        }


    def _csd_generate_noise(kind, n, rng):
        """Familles synthétiques de contrôle; ce ne sont pas des modèles exhaustifs."""
        if kind == 'white_gaussian':
            return rng.normal(size=n)
        if kind == 'stationary_ar1':
            e = rng.normal(size=n)
            x = np.zeros(n, dtype=float)
            rho = 0.65
            for i in range(1, n):
                x[i] = rho * x[i-1] + e[i]
            return x
        if kind == 'heavy_tailed_iid':
            return rng.standard_t(df=3, size=n) / np.sqrt(3.0)
        if kind == 'sinusoidal_heteroskedastic':
            phase = np.linspace(0, 2*np.pi, n, endpoint=False)
            return rng.normal(size=n) * np.sqrt(1.0 + 0.65*np.sin(phase)**2)
        if kind == 'linear_variance_ramp':
            scale = np.sqrt(np.linspace(0.65, 1.45, n))
            return rng.normal(size=n) * scale
        if kind == 'synthetic_csd_positive':
            # Contrôle positif synthétique : mémoire et variance augmentent
            # graduellement. Il sert à mesurer la sensibilité, pas à prouver
            # qu'un phénomène réel est une bifurcation.
            rho_path = np.linspace(0.15, 0.88, n)
            sigma_path = np.sqrt(np.linspace(0.8, 1.8, n))
            e = rng.normal(size=n) * sigma_path
            x = np.zeros(n, dtype=float)
            for i in range(1, n):
                x[i] = rho_path[i] * x[i-1] + e[i]
            return x
        raise ValueError(f'Unknown synthetic noise family: {kind}')


    def _csd_calibration(n, n_windows=_CSD_N_WINDOWS, reps=_CSD_CALIBRATION_REPS, seed=_CSD_CALIBRATION_SEED, observation_mask=None):
        """Calibre les tendances sur plusieurs bruits nuls et un contrôle positif.

    Les seuils sont les quantiles 95% empiriques groupés sur les familles
    nulles simulées. Les taux de faux positifs par famille sont publiés
    séparément pour rendre visibles les écarts et les confusions possibles.
    La portée reste limitée aux familles synthétiques listées dans le résultat.
    """
        _mask = np.ones(int(n), dtype=bool) if observation_mask is None else np.asarray(observation_mask, dtype=bool).reshape(-1)
        if len(_mask) != int(n):
            _mask = np.ones(int(n), dtype=bool)
        _mask_key = np.packbits(_mask).tobytes()
        key = (int(n), int(n_windows), int(reps), int(seed), _mask_key)
        if key in _CSD_CALIBRATION_CACHE:
            return _CSD_CALIBRATION_CACHE[key]

        null_kinds = [
            'white_gaussian', 'stationary_ar1', 'heavy_tailed_iid',
            'sinusoidal_heteroskedastic', 'linear_variance_ramp'
        ]
        metric_keys = ['ar1_increase', 'variance_increase', 'absolute_skewness_increase']
        by_kind = {k: {m: [] for m in metric_keys} for k in null_kinds}
        positive = {m: [] for m in metric_keys}
        rng = np.random.default_rng(seed + int(n))

        for kind in null_kinds:
            for _ in range(reps):
                x = _csd_generate_noise(kind, n, rng)
                x[~_mask] = np.nan
                result = _csd_window_statistics(x, n_windows)
                for metric in metric_keys:
                    tr = result.get('trends', {}).get(metric, {})
                    if tr.get('rho') is not None:
                        by_kind[kind][metric].append(float(tr['rho']))

        for _ in range(reps):
            x = _csd_generate_noise('synthetic_csd_positive', n, rng)
            x[~_mask] = np.nan
            result = _csd_window_statistics(x, n_windows)
            for metric in metric_keys:
                tr = result.get('trends', {}).get(metric, {})
                if tr.get('rho') is not None:
                    positive[metric].append(float(tr['rho']))

        thresholds = {}
        per_family_q95 = {}
        for metric in metric_keys:
            family_q = {}
            pooled = []
            for kind in null_kinds:
                vals = by_kind[kind][metric]
                family_q[kind] = float(np.quantile(vals, 0.95)) if vals else None
                pooled.extend(vals)
            # Quantile empirique groupé sur toutes les familles nulles. Les taux
            # par famille restent publiés séparément pour révéler les écarts.
            thresholds[metric] = float(np.quantile(pooled, 0.95)) if pooled else 1.0
            per_family_q95[metric] = family_q

        def _signals(trends):
            available = []
            positive_count = 0
            for metric in metric_keys:
                rho = trends.get(metric, {}).get('rho')
                if rho is None or not np.isfinite(rho):
                    continue
                available.append(metric)
                if float(rho) >= thresholds[metric]:
                    positive_count += 1
            required = (len(available) // 2) + 1
            return positive_count, len(available), required, bool(available and positive_count >= required)

        null_fpr = {}
        pooled_fp = 0
        pooled_n = 0
        for kind in null_kinds:
            fp = 0
            n_eval = min((len(by_kind[kind][m]) for m in metric_keys), default=0)
            # Reconstituer les consensus à partir des mêmes réplications est
            # impossible depuis les listes par métrique; les faux positifs sont
            # donc évalués ci-dessous dans une seconde passe déterministe.
            rng_eval = np.random.default_rng(seed + int(n) + null_kinds.index(kind) * 100003)
            for _ in range(reps):
                _x_eval = _csd_generate_noise(kind, n, rng_eval)
                _x_eval[~_mask] = np.nan
                result = _csd_window_statistics(_x_eval, n_windows)
                tr = {m: result.get('trends', {}).get(m, {}) for m in metric_keys}
                if _signals(tr)[3]:
                    fp += 1
            null_fpr[kind] = {'false_positive_rate': float(fp / reps), 'n': int(reps)}
            pooled_fp += fp
            pooled_n += reps

        rng_pos_eval = np.random.default_rng(seed + int(n) + 900001)
        tp = 0
        for _ in range(reps):
            _x_pos = _csd_generate_noise('synthetic_csd_positive', n, rng_pos_eval)
            _x_pos[~_mask] = np.nan
            result = _csd_window_statistics(_x_pos, n_windows)
            tr = {m: result.get('trends', {}).get(m, {}) for m in metric_keys}
            if _signals(tr)[3]:
                tp += 1

        calibration = {
            'status': 'synthetic_calibration_completed',
            'method': 'majority_vote_with_pooled_empirical_null_q95_thresholds',
            'thresholds': thresholds,
            'null_family_q95': per_family_q95,
            'null_families': null_kinds,
            'false_positive_rate_by_null_family': null_fpr,
            'pooled_false_positive_rate': float(pooled_fp / pooled_n) if pooled_n else None,
            'positive_control': 'synthetic_csd_positive',
            'positive_control_detection_rate': float(tp / reps),
            'replicates_per_family': int(reps),
            'n_samples': int(n),
            'n_windows': int(n_windows),
            'seed': int(seed),
            'interpretation_limit': 'Calibration limitée aux familles synthétiques testées; ne constitue pas une validation universelle sur données réelles.'
        }
        _CSD_CALIBRATION_CACHE[key] = calibration
        return calibration


    def compute_csd_consensus_diagnostics(fluxes, n_windows=_CSD_N_WINDOWS):
        """Diagnostic CSD exploratoire calibré sur familles synthétiques.

    Utilise l'ordre des échantillons, sans interpréter cet ordre comme temps
    physique. Un CSD n'est déclaré que si une majorité des indicateurs
    disponibles dépasse les seuils empiriques conservateurs.
    """
        results = []
        for flux_name, values in (fluxes or {}).items():
            x = np.asarray(values, dtype=float).reshape(-1)
            stats_result = _csd_window_statistics(x, n_windows=n_windows)
            n_valid = int(stats_result.get('n_valid', 0))
            n_samples = int(stats_result.get('n_samples', len(x)))
            if stats_result.get('status') != 'computed':
                results.append({
                    'flux_name': str(flux_name), 'status': stats_result.get('status', 'insufficient_data'),
                    'n_valid': n_valid, 'csd_detected': False,
                    'interpretation': 'Données insuffisantes pour une analyse par fenêtres.'
                })
                continue

            calibration = _csd_calibration(n_samples, n_windows=n_windows, observation_mask=np.isfinite(x))
            thresholds = calibration['thresholds']
            trends = stats_result.get('trends', {})
            indicator_results = {}
            available = []
            positive = []
            for metric, trend in trends.items():
                rho = trend.get('rho')
                threshold = thresholds.get(metric)
                is_available = rho is not None and threshold is not None and np.isfinite(rho)
                detected = bool(is_available and float(rho) > float(threshold))
                indicator_results[metric] = {
                    **trend,
                    'null_threshold_q95_pooled': threshold,
                    'signal_detected': detected,
                    'status': trend.get('status', 'unknown')
                }
                if is_available:
                    available.append(metric)
                    if detected:
                        positive.append(metric)

            required = (len(available) // 2) + 1
            csd_detected = bool(len(available) >= _CSD_MIN_INDICATORS_FOR_DECLARATION and len(positive) >= required)
            _synthetic_power = float(calibration.get('positive_control_detection_rate', 0.0))
            if csd_detected:
                _classification = 'majority_signal'
            elif len(available) < _CSD_MIN_INDICATORS_FOR_DECLARATION:
                _classification = 'indeterminate_insufficient_indicators'
            elif _synthetic_power < 0.5:
                _classification = 'indeterminate_low_synthetic_power'
            else:
                _classification = 'no_majority_signal'
            results.append({
                'flux_name': str(flux_name),
                'status': 'computed',
                'n_valid': n_valid,
                'n_samples': n_samples,
                'axis_basis': 'sample_order_not_physical_time',
                'window_statistics': stats_result['windows'],
                'indicators': indicator_results,
                'available_indicator_count': int(len(available)),
                'positive_indicator_count': int(len(positive)),
                'required_majority': int(required),
                'minimum_indicators_for_declaration': int(_CSD_MIN_INDICATORS_FOR_DECLARATION),
                'positive_indicators': positive,
                'csd_detected': csd_detected,
                'classification': _classification,
                'synthetic_positive_control_power': _synthetic_power,
                'power_limited': bool(not csd_detected and _synthetic_power < 0.5),
                'calibration': calibration,
                'interpretation': (
                    'Majorité des indicateurs disponibles en faveur d’une signature compatible avec un ralentissement critique; '
                    'cela ne prouve pas une bifurcation.' if csd_detected else
                    ('Puissance de détection synthétique faible pour cette longueur; résultat indéterminé, pas une preuve d’absence de CSD.'
                     if _classification.startswith('indeterminate') else
                     'La majorité requise n’est pas atteinte; absence de consensus ne signifie pas absence de dynamique.')
                )
            })

        n_computed = sum(1 for r in results if r.get('status') == 'computed')
        n_detected = sum(1 for r in results if r.get('csd_detected'))
        return {
            'status': 'completed' if results else 'no_fluxes',
            'method': 'sample_order_window_trends_with_synthetic_noise_calibration',
            'consensus_rule': 'strict_majority_of_available_indicators_with_minimum_two_indicators',
            'minimum_indicators_for_declaration': int(_CSD_MIN_INDICATORS_FOR_DECLARATION),
            'indicators': ['ar1_increase', 'variance_increase', 'absolute_skewness_increase'],
            'n_fluxes': len(results),
            'n_fluxes_computed': n_computed,
            'n_fluxes_csd_majority': n_detected,
            'flux_results': results,
            'time_interpretation': 'L’ordre des échantillons est utilisé comme coordonnée d’analyse; aucune unité ni causalité temporelle physique n’est supposée.'
        }



    def _csd_estimator_window_statistics(series, n_windows=5):
        """Analyse une trajectoire d'estimateur fractal au fil des lignes du paysage.

    Les points sont les valeurs successives de df_feat, pas les observations
    brutes. Les fenêtres se chevauchent pour conserver assez de points avec
    le paysage courant (généralement 30 positions). Les tendances sont donc
    descriptives/exploratoires : aucune p-value ni calibration du bruit brut
    n'est transférée abusivement aux trajectoires d'estimateurs.
    """
        x = np.asarray(series, dtype=float).reshape(-1)
        n_valid = int(np.isfinite(x).sum())
        if len(x) < 20 or n_valid < 16:
            return {'status': 'insufficient_estimator_trajectory', 'n_samples': int(len(x)),
                    'n_valid': n_valid, 'windows': [], 'trends': {}}

        # Environ trois fenêtres de longueur, avec cinq positions chevauchantes.
        # L'ordre des lignes du paysage est conservé; les NaN ne sont pas compactés.
        window_size = min(len(x), max(8, int(np.ceil(len(x) / 3.0))))
        starts = np.unique(np.linspace(0, len(x) - window_size,
                                       num=max(4, int(n_windows))).round().astype(int))
        rows = []
        for wi, start in enumerate(starts):
            raw = x[start:start + window_size]
            finite = np.isfinite(raw)
            vals = raw[finite]
            if len(vals) < 6:
                continue
            variance = float(np.var(vals, ddof=1)) if len(vals) >= 2 else np.nan
            # AR(1) uniquement sur couples adjacents dans les positions d'origine.
            pair_mask = np.isfinite(raw[:-1]) & np.isfinite(raw[1:])
            a, b = raw[:-1][pair_mask], raw[1:][pair_mask]
            ar1 = (float(np.corrcoef(a, b)[0, 1])
                   if len(a) >= 7 and np.std(a) > 0 and np.std(b) > 0 else np.nan)
            skew = float(stats.skew(vals, bias=False)) if len(vals) >= 8 and np.std(vals) > 0 else np.nan
            rows.append({
                'window_index': int(wi),
                'start_index': int(start),
                'end_index_exclusive': int(start + window_size),
                'n_valid': int(len(vals)),
                'variance': variance if np.isfinite(variance) else None,
                'ar1': ar1 if np.isfinite(ar1) else None,
                'skewness': skew if np.isfinite(skew) else None,
                'absolute_skewness': abs(skew) if np.isfinite(skew) else None,
            })

        def _trend(key):
            pairs = [(r['window_index'], r.get(key)) for r in rows
                     if r.get(key) is not None and np.isfinite(r[key])]
            if len(pairs) < 4:
                return {'rho': None, 'n_windows': len(pairs), 'status': 'insufficient_windows'}
            xx, yy = np.asarray(pairs, dtype=float).T
            if np.ptp(yy) <= np.finfo(float).eps:
                return {'rho': None, 'n_windows': len(pairs), 'status': 'constant_indicator'}
            rho = float(stats.spearmanr(xx, yy).statistic)
            if not np.isfinite(rho):
                return {'rho': None, 'n_windows': len(pairs), 'status': 'undefined'}
            return {'rho': rho, 'n_windows': len(pairs), 'status': 'computed'}

        return {
            'status': 'computed', 'n_samples': int(len(x)), 'n_valid': n_valid,
            'window_size': int(window_size), 'windows': rows,
            'trends': {
                'ar1_increase': _trend('ar1'),
                'variance_increase': _trend('variance'),
                'absolute_skewness_increase': _trend('absolute_skewness'),
            },
        }


    def compute_csd_estimator_consensus(df_feat, fluxes, estimator_names=None):
        """Recherche des signatures CSD dans les trajectoires des 29 estimateurs.

    Chaque série ``<flux>_<estimateur>_mean`` est analysée séparément au fil
    des lignes de df_feat. La majorité porte sur les indicateurs AR(1),
    variance et |skewness| disponibles pour CHAQUE estimateur. Les résultats
    sont explicitement exploratoires et non calibrés pour ces trajectoires.
    """
        names = list(estimator_names or ESTIMATOR_NAMES)
        if df_feat is None or not isinstance(df_feat, pd.DataFrame) or df_feat.empty:
            return {'status': 'no_estimator_landscape', 'method': 'exploratory_fractal_estimator_trajectories',
                    'estimator_results': [], 'flux_summaries': [], 'n_estimators_computed': 0,
                    'n_estimator_signatures': 0}

        # Garder l'ordre du paysage. Progress sert à documenter l'axe, mais on
        # n'affirme pas qu'il s'agit d'un temps physique.
        work = df_feat.copy()
        if 'Progress' in work.columns:
            work = work.sort_values('Progress', kind='stable').reset_index(drop=True)
        results = []
        flux_summaries = []
        for flux_name in (fluxes or {}).keys():
            computed_for_flux = []
            candidates_for_flux = []
            for metric in names:
                col = f'{flux_name}_{metric}_mean'
                if col not in work.columns:
                    results.append({
                        'flux_name': str(flux_name), 'estimator': metric,
                        'status': 'not_computed_or_column_absent', 'csd_signature_candidate': None,
                        'calibration_status': 'not_calibrated_for_estimator_trajectories'
                    })
                    continue
                values = pd.to_numeric(work[col], errors='coerce').replace([np.inf, -np.inf], np.nan).to_numpy(dtype=float)
                stats_result = _csd_estimator_window_statistics(values)
                if stats_result.get('status') != 'computed':
                    results.append({
                        'flux_name': str(flux_name), 'estimator': metric,
                        'status': stats_result.get('status'), 'n_valid': stats_result.get('n_valid', 0),
                        'csd_signature_candidate': None,
                        'calibration_status': 'not_calibrated_for_estimator_trajectories',
                        'window_statistics': stats_result.get('windows', [])
                    })
                    continue

                trends = stats_result.get('trends', {})
                indicators = {}
                available, positive = [], []
                for indicator_name, trend in trends.items():
                    rho = trend.get('rho')
                    is_available = rho is not None and np.isfinite(rho)
                    # Ici, positif signifie une tendance monotone croissante observée.
                    # Ce n'est PAS un test significatif ni une détection calibrée.
                    signal = bool(is_available and float(rho) > 0.0)
                    indicators[indicator_name] = {
                        **trend, 'positive_trend': signal,
                        'decision_basis': 'exploratory_positive_spearman_trend'
                    }
                    if is_available:
                        available.append(indicator_name)
                        if signal:
                            positive.append(indicator_name)
                required = len(available) // 2 + 1
                candidate = bool(len(available) >= 2 and len(positive) >= required)
                record = {
                    'flux_name': str(flux_name), 'estimator': metric,
                    'estimator_class': estimator_class(metric),
                    'status': 'computed', 'n_valid': int(stats_result['n_valid']),
                    'n_scan_points': int(stats_result['n_samples']),
                    'axis_basis': 'df_feat_scan_order_not_physical_time',
                    'window_size': stats_result.get('window_size'),
                    'window_statistics': stats_result['windows'],
                    'indicators': indicators,
                    'available_indicator_count': int(len(available)),
                    'positive_indicator_count': int(len(positive)),
                    'required_majority': int(required),
                    'positive_indicators': positive,
                    'csd_signature_candidate': candidate,
                    'classification': ('exploratory_majority_positive_trend' if candidate else
                                       'exploratory_no_majority_positive_trend' if len(available) >= 2 else
                                       'indeterminate_insufficient_indicators'),
                    'calibration_status': 'not_calibrated_for_estimator_trajectories',
                    'interpretation': (
                        'Signature exploratoire compatible avec une augmentation majoritaire des indicateurs CSD; '
                        'à confirmer par calibration dédiée aux trajectoires d’estimateurs.' if candidate else
                        'Aucun consensus exploratoire majoritaire; cela ne démontre pas une absence de CSD.'
                    )
                }
                results.append(record)
                computed_for_flux.append(metric)
                if candidate:
                    candidates_for_flux.append(metric)

            n_comp = len(computed_for_flux)
            flux_summaries.append({
                'flux_name': str(flux_name),
                'n_estimators_computed': int(n_comp),
                'n_estimators_requested': int(len(names)),
                'n_estimators_with_csd_signature': int(len(candidates_for_flux)),
                'estimators_with_csd_signature': candidates_for_flux,
                'candidate_fraction': float(len(candidates_for_flux) / n_comp) if n_comp else None,
                'majority_of_estimators_candidate': bool(n_comp > 0 and len(candidates_for_flux) > n_comp / 2),
            })

        computed = [r for r in results if r.get('status') == 'computed']
        candidates = [r for r in computed if r.get('csd_signature_candidate') is True]
        return {
            'status': 'completed' if computed else 'no_computable_estimator_trajectories',
            'method': 'exploratory_csd_indicators_on_fractal_estimator_landscape',
            'axis_basis': 'ordered_df_feat_scan_positions_not_physical_time',
            'consensus_rule': 'strict_majority_of_available_AR1_variance_absolute_skewness_trends_per_estimator',
            'positive_trend_definition': 'Spearman rho > 0; exploratory directional evidence only',
            'calibration_status': 'not_calibrated_for_estimator_trajectories',
            'bootstrap_used': False,
            'n_estimators_requested_per_flux': int(len(names)),
            'n_estimators_computed': int(len(computed)),
            'n_estimator_signatures': int(len(candidates)),
            'estimator_results': results,
            'flux_summaries': flux_summaries,
            'interpretation_limit': (
                'Les estimateurs sont calculés sur des fenêtres de données et leurs trajectoires peuvent être '
                'dépendantes/chevauchantes. Les tendances sont exploratoires; les seuils calibrés sur les flux bruts '
                'ne sont pas réutilisés. Une calibration dédiée devra simuler le pipeline estimateur complet.'
            )
        }

    def plot_csd_consensus_diagnostics(csd_result, output_path):
        """Visualise les tendances AR(1), variance et asymétrie avec seuils calibrés."""
        if not csd_result or not csd_result.get('flux_results'):
            return
        rows = [r for r in csd_result['flux_results'] if r.get('status') == 'computed']
        if not rows:
            return
        names = [r['flux_name'] for r in rows]
        metrics = ['ar1_increase', 'variance_increase', 'absolute_skewness_increase']
        labels = ['AR(1) croissant', 'Variance croissante', '|Skewness| croissante']
        fig, axes = plt.subplots(1, 3, figsize=(16, max(4, 0.55 * len(rows))))
        for j, (metric, label) in enumerate(zip(metrics, labels)):
            vals, thresholds = [], []
            for row in rows:
                ind = row.get('indicators', {}).get(metric, {})
                vals.append(ind.get('rho') if ind.get('rho') is not None else np.nan)
                thresholds.append(ind.get('null_threshold_q95_pooled') if ind.get('null_threshold_q95_pooled') is not None else np.nan)
            y = np.arange(len(names))
            axes[j].barh(y, vals, alpha=0.75, label='Tendance observée')
            for yi, th in zip(y, thresholds):
                if np.isfinite(th):
                    axes[j].plot([th], [yi], marker='|', markersize=12, color='red')
            axes[j].set_yticks(y)
            axes[j].set_yticklabels(names)
            axes[j].set_xlim(-1.05, 1.05)
            axes[j].axvline(0, color='black', linewidth=0.6)
            axes[j].set_title(label)
            axes[j].set_xlabel('Spearman rho entre fenêtres et indicateur')
            axes[j].grid(True, axis='x', alpha=0.25)
        fig.suptitle('CSD — tendances par ordre des échantillons; traits rouges = quantiles nuls empiriques groupés', fontsize=12)
        fig.tight_layout()
        fig.savefig(output_path, dpi=160, bbox_inches='tight')
        plt.close(fig)



    def plot_csd_estimator_consensus(csd_result, output_path):
        """Heatmap des signatures CSD exploratoires dans les 29 estimateurs."""
        if not csd_result or not csd_result.get('estimator_results'):
            return
        flux_names = list(dict.fromkeys(r.get('flux_name') for r in csd_result['estimator_results']))
        metrics = list(ESTIMATOR_NAMES)
        matrix = np.full((len(metrics), len(flux_names)), np.nan, dtype=float)
        lookup = {(r.get('flux_name'), r.get('estimator')): r for r in csd_result['estimator_results']}
        for yi, metric in enumerate(metrics):
            for xi, flux_name in enumerate(flux_names):
                rec = lookup.get((flux_name, metric))
                if rec and rec.get('status') == 'computed':
                    matrix[yi, xi] = 1.0 if rec.get('csd_signature_candidate') else 0.0
        fig_w = max(9, 2.2 + 1.25 * len(flux_names))
        fig, ax = plt.subplots(figsize=(fig_w, 12))
        cmap = plt.get_cmap('RdYlGn').copy()
        cmap.set_bad(color='#d9d9d9')
        im = ax.imshow(np.ma.masked_invalid(matrix), aspect='auto', interpolation='nearest',
                       cmap=cmap, vmin=0, vmax=1)
        ax.set_yticks(np.arange(len(metrics)))
        ax.set_yticklabels([f"{m} · {estimator_class(m)}" for m in metrics], fontsize=8)
        ax.set_xticks(np.arange(len(flux_names)))
        ax.set_xticklabels(flux_names, rotation=35, ha='right', fontsize=8)
        ax.set_title('Signatures CSD exploratoires dans les trajectoires des estimateurs fractals')
        ax.set_xlabel('Flux')
        ax.set_ylabel('Estimateur fractal')
        cb = fig.colorbar(im, ax=ax, ticks=[0, 1], fraction=0.025, pad=0.02)
        cb.ax.set_yticklabels(['Pas de majorité', 'Majorité positive'])
        ax.text(0.0, -0.12,
                'Gris = estimateur non calculé / données insuffisantes. Analyse exploratoire, non calibrée; aucun bootstrap.',
                transform=ax.transAxes, fontsize=8, va='top')
        fig.tight_layout()
        fig.savefig(output_path, dpi=160, bbox_inches='tight')
        plt.close(fig)

    def _safe_spearman_pair(x, y):
        """Spearman sûr : renvoie None si les deux vecteurs ne sont pas comparables."""
        a = np.asarray(x, dtype=float).reshape(-1)
        b = np.asarray(y, dtype=float).reshape(-1)
        mask = np.isfinite(a) & np.isfinite(b)
        a, b = a[mask], b[mask]
        if len(a) < 5 or np.ptp(a) <= np.finfo(float).eps or np.ptp(b) <= np.finfo(float).eps:
            return None, None, int(len(a)), 'constant_or_insufficient'
        rho, pv = stats.spearmanr(a, b)
        if not np.isfinite(rho) or not np.isfinite(pv):
            return None, None, int(len(a)), 'undefined'
        return float(rho), float(pv), int(len(a)), 'computed'


    @lru_cache(maxsize=64)
    def _white_noise_series_reference(length):
        """Référence blanche déterministe (série) pour les 4 tests — ne pas confondre
    avec _white_noise_reference(length, reps) utilisée par le drift estimateurs."""
        values = np.random.default_rng(42).standard_normal(int(length))
        values.setflags(write=False)
        return values


    def _compute_four_original_tests_on_trajectory(
            values, progress, threshold, other_estimators=None,
            _other_estimators_prepared=False):
        """Applique les quatre tests originaux à UNE trajectoire ordonnée.

    Step 1 (référence bruit blanc), Step 2 (volatilité locale), Step 3 (dérive
    Hurst par bins), Step 4 (pentes spectrales pré/post). Les tirages blancs
    sont isolés et déterministes; aucun tirage MC du pipeline n'est touché.
    """
        x = np.asarray(values, dtype=float).reshape(-1)
        p = np.asarray(progress, dtype=float).reshape(-1)
        if x.size != p.size:
            return {'status': 'alignment_error', 'steps': {f'step{i}': {'status': 'not_run'} for i in range(1, 5)}}
        finite = np.isfinite(x) & np.isfinite(p)
        n_valid = int(finite.sum())
        base = {'status': 'insufficient_data', 'n_valid': n_valid, 'n_total': int(len(x)),
                'axis_basis': 'ordered_scan_progress_not_mc_scenario_order', 'steps': {}}
        if n_valid < 20:
            for i in range(1, 5):
                base['steps'][f'step{i}'] = {'status': 'insufficient_data', 'n_valid': n_valid}
            return base
        xx, pp = x[finite], p[finite]
        threshold_valid = threshold is not None and np.isfinite(float(threshold))
        if threshold_valid:
            pre = pp < float(threshold)
            post = pp >= float(threshold)
        else:
            pre = np.zeros(len(pp), dtype=bool)
            post = np.zeros(len(pp), dtype=bool)

        # Step 1 — réplication de bruit blanc et contraste Q5 pré/post.
        step1 = {'status': 'threshold_unavailable' if not threshold_valid else 'insufficient_pre_post'}
        if threshold_valid and int(pre.sum()) > 3 and int(post.sum()) > 3:
            white = _white_noise_series_reference(len(xx))
            def _q5(a, b):
                ma, mb = float(np.mean(a)), float(np.mean(b))
                sa, sb = float(np.std(a)), float(np.std(b))
                pooled = float(np.sqrt((sa * sa + sb * sb) / 2.0))
                ratio_std = _safe_divide(sb, sa)
                return _safe_divide(abs(mb - ma), pooled) * (1.0 + ratio_std)
            cand = _q5(xx[pre], xx[post])
            ref = _q5(white[pre], white[post])
            ratio = _safe_divide(cand, ref)
            step1 = {'status': 'computed', 'candidate_q5_score': float(cand) if np.isfinite(cand) else None,
                     'white_noise_q5_score': float(ref) if np.isfinite(ref) else None,
                     'candidate_to_white_ratio': float(ratio) if np.isfinite(ratio) else None,
                     'n_pre': int(pre.sum()), 'n_post': int(post.sum()), 'seed': 42}
        base['steps']['step1'] = step1

        # Step 2 — volatilité du système vs variance locale de l'estimateur.
        step2 = {'status': 'threshold_unavailable' if not threshold_valid else 'insufficient_pre_post'}
        if threshold_valid and int(pre.sum()) > 5 and int(post.sum()) > 5:
            window = max(5, len(xx) // 20)
            if _other_estimators_prepared:
                # Le caller a déjà appliqué le masque de validité de cette
                # trajectoire ; aucune conversion/filtration répétée ici.
                others = list(other_estimators or [])
            else:
                others = []
                for other in (other_estimators or []):
                    arr = np.asarray(other, dtype=float).reshape(-1)
                    if arr.size == x.size:
                        arr = arr[finite]
                        if np.all(np.isfinite(arr)):
                            others.append(arr)
            system = np.mean(np.vstack(others), axis=0) if others else xx
            system_vol = pd.Series(system).rolling(window=window, min_periods=2).std().to_numpy()
            own_var = pd.Series(xx).rolling(window=window, min_periods=2).var().to_numpy()
            rb, pb, nb, sb = _safe_spearman_pair(system_vol[pre], own_var[pre])
            ra, pa, na, sa = _safe_spearman_pair(system_vol[post], own_var[post])
            delta = (ra - rb) if rb is not None and ra is not None else None
            step2 = {'status': 'computed' if delta is not None else 'partially_undefined',
                     'corr_before': rb, 'p_before': pb, 'n_before': nb, 'status_before': sb,
                     'corr_after': ra, 'p_after': pa, 'n_after': na, 'status_after': sa,
                     'delta_corr': delta, 'window': int(window),
                     'system_reference': 'mean_of_other_estimator_trajectories' if others else 'self_reference'}
        base['steps']['step2'] = step2

        # Step 3 — Hurst par cinq bins ordonnés de progression.
        pmin, pmax = float(np.min(pp)), float(np.max(pp))
        hurst_bins = []
        if pmax > pmin:
            edges = np.linspace(pmin, pmax, 6)
            for i in range(5):
                mask = (pp >= edges[i]) & ((pp < edges[i + 1]) if i < 4 else (pp <= edges[i + 1]))
                segment = xx[mask]
                h = float(hurst_rs(segment)) if len(segment) >= 15 else np.nan
                hurst_bins.append({'bin': int(i), 'progress_min': float(edges[i]),
                                   'progress_max': float(edges[i+1]), 'n': int(len(segment)),
                                   'hurst': h if np.isfinite(h) else None,
                                   'status': 'computed' if np.isfinite(h) else 'insufficient_or_undefined'})
        else:
            chunks = np.array_split(xx, 5)
            for i, segment in enumerate(chunks):
                h = float(hurst_rs(segment)) if len(segment) >= 15 else np.nan
                hurst_bins.append({'bin': int(i), 'n': int(len(segment)),
                                   'hurst': h if np.isfinite(h) else None,
                                   'status': 'computed' if np.isfinite(h) else 'insufficient_or_undefined'})
        hvals = [r['hurst'] for r in hurst_bins if r['hurst'] is not None]
        base['steps']['step3'] = {'status': 'computed' if hvals else 'insufficient_data',
                                  'hurst_by_bin': hurst_bins,
                                  'hurst_mean': float(np.mean(hvals)) if hvals else None,
                                  'hurst_max': float(np.max(hvals)) if hvals else None,
                                  'n_valid_bins': int(len(hvals))}

        # Step 4 — pentes FFT pré/post, après tri stable sur l'axe de progression.
        step4 = {'status': 'threshold_unavailable' if not threshold_valid else 'insufficient_pre_post'}
        if threshold_valid:
            order = np.argsort(pp, kind='stable')
            ps, ys = pp[order], xx[order]
            split = int(np.searchsorted(ps, float(threshold), side='left'))
            split = max(10, min(len(ys) - 10, split))
            seg_len = min(200, split, len(ys) - split)
            if seg_len >= 10:
                def _slope(seg):
                    power = np.abs(np.fft.rfft(seg)) ** 2
                    freq = np.fft.rfftfreq(len(seg), d=1.0)
                    mask = (freq > 0) & np.isfinite(power) & (power > 0)
                    if int(mask.sum()) < 3:
                        return None
                    slope = stats.linregress(_safe_log(freq[mask], base=10),
                                             _safe_log(power[mask], base=10)).slope
                    return float(slope) if np.isfinite(slope) else None
                sb = _slope(ys[split-seg_len:split])
                sa = _slope(ys[split:split+seg_len])
                step4 = {'status': 'computed' if sb is not None and sa is not None else 'spectral_undefined',
                         'slope_before': sb, 'slope_after': sa,
                         'delta_slope': (sa - sb) if sb is not None and sa is not None else None,
                         'segment_length': int(seg_len), 'split_index': int(split)}
        base['steps']['step4'] = step4
        base['status'] = 'computed' if any(v.get('status') == 'computed' for v in base['steps'].values()) else 'partially_computed'
        return base


    def _gradient_preserve_gaps(values, progress, order=1):
        """Dérivées F1/F2 sans relier artificiellement des segments séparés par NaN."""
        y = np.asarray(values, dtype=float).reshape(-1)
        x = np.asarray(progress, dtype=float).reshape(-1)
        out = np.full(y.shape, np.nan, dtype=float)
        valid = np.isfinite(y) & np.isfinite(x)
        ids = np.flatnonzero(valid)
        if not ids.size:
            return out
        # Segments contigus uniquement.
        cuts = np.where(np.diff(ids) > 1)[0] + 1
        for run in np.split(ids, cuts):
            if len(run) < (order + 1):
                continue
            xr, yr = x[run], y[run]
            if np.any(np.diff(xr) <= 0):
                xr = np.arange(len(run), dtype=float)
            d1 = np.gradient(yr, xr)
            if order == 1:
                out[run] = d1
            elif len(run) >= 3:
                out[run] = np.gradient(d1, xr)
        return out


    def compute_estimator_four_test_control(df_feat, fluxes, threshold, estimator_names=None):
        """Contrôle Step 1-4 transversal des 29 estimateurs et de leurs F1/F2.

    Une suite est conservée par flux, estimateur et trajectoire (valeur, F1,
    F2). Les résultats pré/post restent explicitement dans chaque Step.
    L'ordre des scénarios Monte-Carlo n'est jamais utilisé comme temps.
    """
        names = list(estimator_names or ESTIMATOR_NAMES)
        if df_feat is None or not isinstance(df_feat, pd.DataFrame) or df_feat.empty:
            return {'status': 'no_estimator_landscape', 'n_estimators_requested': len(names),
                    'n_estimators_computed': 0, 'by_flux': {}}
        work = df_feat.copy()
        work['Progress'] = pd.to_numeric(work['Progress'], errors='coerce')
        work = work.sort_values('Progress', kind='stable').reset_index(drop=True)
        progress = work['Progress'].to_numpy(dtype=float)
        output = {'status': 'completed', 'method': 'four_original_noise_tests_on_29_estimator_trajectories',
                  'stage': 'after_initial_mc_axis_and_threshold_scan',
                  'axis_basis': 'ordered_df_feat_scan_progress_not_mc_scenario_order',
                  'f1_f2_basis': 'per_estimator_first_and_second_derivative_on_ordered_scan_axis',
                  'threshold': float(threshold) if threshold is not None and np.isfinite(float(threshold)) else None,
                  'threshold_status': 'available' if threshold is not None and np.isfinite(float(threshold)) else 'unavailable',
                  'n_estimators_requested': int(len(names)), 'by_flux': {}}
        threshold_valid = threshold is not None
        if threshold_valid:
            try:
                threshold_valid = bool(np.isfinite(float(threshold)))
            except (TypeError, ValueError):
                threshold_valid = False
        if threshold_valid:
            threshold_value = float(threshold)
            pre_mask = np.isfinite(progress) & (progress < threshold_value)
            post_mask = np.isfinite(progress) & (progress >= threshold_value)
        else:
            pre_mask = np.zeros(len(progress), dtype=bool)
            post_mask = np.zeros(len(progress), dtype=bool)

        computed_names = set()
        for flux_name in (fluxes or {}).keys():
            flux_out = {}
            # Extraction NumPy unique : évite les conversions pandas répétées
            # dans la boucle des 29 estimateurs.
            flux_prefix = f'{flux_name}_'
            series_by_metric = {}
            for metric_name in names:
                metric_col = f'{flux_prefix}{metric_name}_mean'
                if metric_col in work.columns:
                    series_by_metric[metric_name] = pd.to_numeric(
                        work[metric_col], errors='coerce'
                    ).to_numpy(dtype=float)
            metric_names_present = tuple(series_by_metric)
            for metric in names:
                col = f'{flux_name}_{metric}_mean'
                if col not in work.columns:
                    flux_out[metric] = {'status': 'column_absent', 'trajectories': {}}
                    continue
                y = series_by_metric[metric]
                f1 = _gradient_preserve_gaps(y, progress, order=1)
                f2 = _gradient_preserve_gaps(y, progress, order=2)
                others = [series_by_metric[other] for other in metric_names_present
                          if other != metric]
                trajectories = {}
                for label, series in (('estimator', y), ('F1', f1), ('F2', f2)):
                    _finite_for_series = np.isfinite(series) & np.isfinite(progress)
                    _prepared_others = []
                    for _other in others:
                        if _other.size == series.size:
                            _candidate = _other[_finite_for_series]
                            if np.all(np.isfinite(_candidate)):
                                _prepared_others.append(_candidate)
                    tests = _compute_four_original_tests_on_trajectory(
                        series, progress, threshold, _prepared_others,
                        _other_estimators_prepared=True)
                    finite_series = np.isfinite(series)
                    tests['phase_counts'] = {
                        'before_threshold': int(np.sum(pre_mask & finite_series)),
                        'after_threshold': int(np.sum(post_mask & finite_series)),
                        'total_valid': int(np.sum(finite_series)),
                    }
                    trajectories[label] = tests
                if any(trajectories[k].get('status') in ('computed', 'partially_computed') for k in trajectories):
                    computed_names.add(metric)
                flux_out[metric] = {'status': 'computed' if np.any(np.isfinite(y)) else 'not_computed',
                                    'estimator_class': estimator_class(metric),
                                    'trajectories': trajectories}
            output['by_flux'][str(flux_name)] = flux_out
        output['n_estimators_computed'] = int(len(computed_names))
        output['computed_estimators'] = [name for name in names if name in computed_names]
        output['n_estimator_slots'] = int(len(names) * len(fluxes or {}))
        output['completeness'] = 'all_29_requested; unavailable values remain explicitly unavailable, never replaced'
        return output


    def compute_noise_diagnostic(df, progress, fluxes, opt_threshold, active_names=None, receptive_names=None, df_feat=None):
        """Calcule le diagnostic de bruit pour tous les flux et estimateurs."""
        try:
            if not fluxes:
                return None

            # v4.4.1 : le diagnostic CSD indépendant du seuil est toujours exécuté.
            # Il travaille sur l'ordre des échantillons et n'exige pas de seuil.
            csd_consensus = compute_csd_consensus_diagnostics(fluxes)  # diagnostic secondaire sur flux bruts
            csd_estimator_consensus = compute_csd_estimator_consensus(df_feat, fluxes)
            estimator_four_tests = compute_estimator_four_test_control(
                df_feat, fluxes, opt_threshold, ESTIMATOR_NAMES
            )
            progress_arr = np.asarray(progress, dtype=float)
            # Le diagnostic historique pré/post-seuil reste indisponible si le
            # seuil manque, mais le diagnostic CSD multi-indicateurs est conservé.
            if opt_threshold is None or not np.isfinite(float(opt_threshold)):
                return {'status': 'threshold_unavailable_csd_completed', 'reason': 'threshold_nan',
                        'opt_threshold': np.nan, 'is_variance_proxy': False,
                        'summary_text': 'Seuil indisponible; diagnostic CSD indépendant du seuil exécuté.',
                        'diagnostic_label': 'CSD évalué indépendamment du seuil',
                        'all_flux_diagnostics': [], 'csd_consensus': csd_consensus,
                        'csd_estimator_consensus': csd_estimator_consensus,
                        'estimator_four_tests': estimator_four_tests,
                        'csd_primary_analysis': 'fractal_estimator_trajectories',
                        'csd_secondary_analysis': 'raw_flux_trajectories'}
            opt_thresh_val = float(opt_threshold)
        
            # Calculer le diagnostic pour chaque flux
            all_diagnostics = []
            for flux_name in fluxes.keys():
                other_fluxes = [np.asarray(fluxes[fn], dtype=float) for fn in fluxes.keys() if fn != flux_name]
                diag = compute_single_flux_noise_diagnostic(
                    flux_name, fluxes[flux_name], progress_arr, other_fluxes, opt_thresh_val
                )
                if diag:
                    all_diagnostics.append(diag)
        
            if not all_diagnostics:
                return {
                    'status': 'raw_flux_diagnostics_unavailable_estimator_tests_retained',
                    'is_variance_proxy': False,
                    'opt_threshold': float(opt_threshold) if opt_threshold is not None and np.isfinite(float(opt_threshold)) else None,
                    'all_flux_diagnostics': [],
                    'csd_consensus': csd_consensus,
                    'csd_estimator_consensus': csd_estimator_consensus,
                    'estimator_four_tests': estimator_four_tests,
                    'csd_primary_analysis': 'fractal_estimator_trajectories',
                    'csd_secondary_analysis': 'raw_flux_trajectories',
                }

            # Exclure les flux sans Hurst ou pente spectrale valide de l'agrégat.
            scored_diagnostics = [
                d for d in all_diagnostics
                if d.get('computed') and np.isfinite(d.get('variance_proxy_score', np.nan))
            ]
            scores = np.asarray([d['variance_proxy_score'] for d in scored_diagnostics], dtype=float)
            if not len(scores):
                return {
                    'status': 'scores_unavailable',
                    'is_variance_proxy': False,
                    'opt_threshold': opt_thresh_val,
                    'summary_text': (
                        f"Aucun score proxy complet parmi {len(all_diagnostics)} flux; "
                        "les diagnostics partiels sont conservés sans imputation."
                    ),
                    'diagnostic_label': 'Scores proxy complets indisponibles',
                    'avg_variance_proxy_score': None,
                    'max_variance_proxy_score': None,
                    'min_variance_proxy_score': None,
                    'n_complete_scores': 0,
                    'n_partial_diagnostics': len(all_diagnostics),
                    'all_flux_diagnostics': all_diagnostics,
                    'csd_consensus': csd_consensus,
                    'csd_estimator_consensus': csd_estimator_consensus,
                    'estimator_four_tests': estimator_four_tests,
                    'csd_primary_analysis': 'fractal_estimator_trajectories',
                    'csd_secondary_analysis': 'raw_flux_trajectories',
                    'top_proxies': [],
                    'bottom_noise': [],
                }

            avg_score = float(np.mean(scores))
            max_score = float(np.max(scores))
            min_score = float(np.min(scores))
            n_partial = len(all_diagnostics) - len(scored_diagnostics)
        
            # Verdict nuancé basé sur la distribution des scores
            if avg_score < 0.2:
                diagnostic_label = "Bruit blanc dominant - Tous les flux présentent des caractéristiques de bruit blanc"
                verdict_level = "LOW"
            elif avg_score < 0.4:
                diagnostic_label = "Bruit blanc avec signaux faibles - Quelques flux montrent des signatures de proxy"
                verdict_level = "LOW_MEDIUM"
            elif avg_score < 0.6:
                diagnostic_label = "Mixte - Coexistence de bruit blanc et de proxies de variance résiduelle"
                verdict_level = "MEDIUM"
            elif avg_score < 0.8:
                diagnostic_label = "Proxy de variance modéré - Plusieurs flux agissent comme proxies de variance résiduelle"
                verdict_level = "MEDIUM_HIGH"
            else:
                diagnostic_label = "Score proxy heuristique élevé - CSD non conclu sans consensus multi-indicateurs"
                verdict_level = "HIGH"

            # Identifier les flux les plus problématiques
            sorted_diagnostics = sorted(scored_diagnostics, key=lambda x: x['variance_proxy_score'], reverse=True)
            top_proxies = sorted_diagnostics[:3]
            bottom_noise = sorted_diagnostics[-3:]
        
            # Générer le résumé détaillé
            summary_text = (
                f"DIAGNOSTIC MULTI-FLUX - Analyse sur {len(all_diagnostics)} flux\n\n"
                f"Scores calculables: {len(scored_diagnostics)}/{len(all_diagnostics)} "
                f"(flux sans score: {n_partial})\n"
                f"Score moyen des flux calculables: {avg_score:.3f} (échelle 0-1)\n"
                f"Score maximum: {max_score:.3f}, Score minimum: {min_score:.3f}\n\n"
                f"TOP 3 FLUX SELON L'ANCIEN SCORE PROXY (NON DECISIONNEL CSD):\n"
            )
        
            for i, diag in enumerate(top_proxies, 1):
                summary_text += (
                    f"  {i}. {diag['flux_name']} (score: {diag['variance_proxy_score']:.3f})\n"
                    f"     - Q5 ratio: {diag['cand_q5_score']:.2f} vs bruit blanc {diag['white_q5_score']:.2f}\n"
                    f"     - Hurst max: {diag['max_hurst']:.3f}, Pente FFT: {diag['slope_after']:.3f}\n"
                )
        
            summary_text += f"\nBOTTOM 3 FLUX (BRUIT BLANC):\n"
            for i, diag in enumerate(bottom_noise, 1):
                summary_text += (
                    f"  {i}. {diag['flux_name']} (score: {diag['variance_proxy_score']:.3f})\n"
                    f"     - Hurst moyen: {diag['avg_hurst']:.3f}\n"
                )

            # Conserver la compatibilité avec l'ancien format en utilisant le flux le plus problématique
            worst_flux = top_proxies[0] if top_proxies else all_diagnostics[0]
        
            return {
                'is_variance_proxy': avg_score > 0.4,
                'noise_col': worst_flux['flux_name'],
                'opt_threshold': opt_thresh_val,
                'summary_text': summary_text,
                'diagnostic_label': diagnostic_label,
                'verdict_level': verdict_level,
                'avg_variance_proxy_score': float(avg_score),
                'max_variance_proxy_score': float(max_score),
                'min_variance_proxy_score': float(min_score),
                'n_complete_scores': len(scored_diagnostics),
                'n_partial_diagnostics': n_partial,
                'all_flux_diagnostics': all_diagnostics,
                'csd_consensus': csd_consensus,
                'csd_estimator_consensus': csd_estimator_consensus,
                'estimator_four_tests': estimator_four_tests,
                'csd_primary_analysis': 'fractal_estimator_trajectories',
                'csd_secondary_analysis': 'raw_flux_trajectories',
                'top_proxies': top_proxies,
                'bottom_noise': bottom_noise,
                # Compatibilité avec l'ancien format
                'step1': {
                    'noise_column': worst_flux['flux_name'],
                    'candidate_q5_score': worst_flux['cand_q5_score'],
                    'true_white_noise_q5_score': worst_flux['white_q5_score'],
                    'ratio': float(worst_flux['cand_q5_score'] / max(worst_flux['white_q5_score'], 0.01)),
                    'interpretation': f"Score Q5 de {worst_flux['flux_name']}: {worst_flux['cand_q5_score']:.2f} vs bruit blanc {worst_flux['white_q5_score']:.2f}"
                },
                'step2': {
                    'corr_before_threshold': 0.0,
                    'corr_after_threshold': worst_flux['delta_corr'],
                    'delta_corr': worst_flux['delta_corr'],
                    'interpretation': f"Delta corrélation volatilité: {worst_flux['delta_corr']:.3f}"
                },
                'step3': {
                    'hurst_by_bin': [{'bin': f"{i*20}% - {(i+1)*20}%", 'hurst': worst_flux['avg_hurst']} for i in range(5)],
                    'interpretation': f"Hurst moyen: {worst_flux['avg_hurst']:.3f}, Max: {worst_flux['max_hurst']:.3f}"
                },
                'step4': {
                    'spectral_slope_before': -0.1,
                    'spectral_slope_after': worst_flux['slope_after'],
                    'psd_chart': [],
                    'interpretation': f"Pente spectrale post-seuil: {worst_flux['slope_after']:.3f}"
                }
            }
        except Exception as err:
            return {
                'is_variance_proxy': False,
                'noise_col': 'Erreur',
                'opt_threshold': float(opt_threshold) if opt_threshold else np.nan,
                'summary_text': f"Erreur lors du calcul du diagnostic bruit: {str(err)}",
                'diagnostic_label': "❌ Erreur de Diagnostic",
                'error': str(err),
                'all_flux_diagnostics': [],
                'step1': {'candidate_q5_score': 0, 'true_white_noise_q5_score': 0, 'ratio': 0, 'interpretation': f"Erreur: {str(err)}"},
                'step2': {'corr_before_threshold': 0, 'corr_after_threshold': 0, 'delta_corr': 0, 'interpretation': "Non disponible"},
                'step3': {'hurst_by_bin': [], 'interpretation': "Non disponible"},
                'step4': {'spectral_slope_before': 0, 'spectral_slope_after': 0, 'psd_chart': [], 'interpretation': "Non disponible"}
            }

    # =============================================================================
    # FONCTIONS DE VISUALISATION
    # =============================================================================
    def plot_complexity_landscape(df_feat, fluxes, main_threshold, output_path):
        """Visualise les 29 estimateurs, regroupés selon ESTIMATOR_CLASSES."""
        metrics = list(ESTIMATOR_NAMES)
        ncols = 4
        nrows = int(np.ceil(len(metrics) / ncols))
        fig, axes = plt.subplots(nrows, ncols, figsize=(22, max(18, nrows * 3.0)), squeeze=False)
        axes = axes.ravel()
        class_lookup = {m: cls for cls, names in ESTIMATOR_CLASSES.items() for m in names}
        colors = plt.cm.tab10(np.linspace(0, 1, max(1, len(fluxes))))
        for idx, metric in enumerate(metrics):
            ax = axes[idx]
            for color, flux_name in zip(colors, fluxes.keys()):
                col_name = f"{flux_name}_{metric}_mean"
                if col_name not in df_feat.columns:
                    continue
                data = df_feat[['Progress', col_name]].copy()
                data[col_name] = pd.to_numeric(data[col_name], errors='coerce')
                data = data.replace([np.inf, -np.inf], np.nan).dropna()
                if not data.empty:
                    ax.plot(data['Progress'], data[col_name], label=str(flux_name),
                            alpha=0.8, linewidth=1.25, color=color)
            if main_threshold is not None and np.isfinite(main_threshold):
                ax.axvline(x=main_threshold, color='red', linestyle='--', linewidth=1.2)
            ax.set_title(f"{metric} · {class_lookup.get(metric, 'unknown')}", fontsize=9, fontweight='bold')
            ax.set_xlabel('Progression (%)', fontsize=8)
            ax.set_ylabel('Valeur R3 (Z-score cohorte)', fontsize=7)
            ax.tick_params(axis='both', labelsize=7)
            ax.grid(True, alpha=0.22)
            if idx == 0 and len(fluxes) <= 12:
                ax.legend(loc='best', fontsize=6)
        for ax in axes[len(metrics):]:
            ax.axis('off')
        fig.suptitle('Paysage de complexité — 29 estimateurs, regroupés par classe', fontsize=15, fontweight='bold')
        fig.tight_layout(rect=[0, 0, 1, 0.98])
        plt.savefig(output_path, dpi=160, bbox_inches='tight')
        plt.close(fig)
        print(f"✓ Paysage des 29 estimateurs sauvegardé: {output_path}")

    def compute_estimator_redundancy(df_feat, fluxes):
        """Diagnostic descriptif Spearman des ressemblances entre estimateurs.

    Les corrélations sont calculées séparément par flux puis agrégées par
    médiane. Aucun estimateur n'est supprimé et aucune inférence causale n'est
    revendiquée : les séries de fenêtres peuvent être autocorrélées.
    """
        n = len(ESTIMATOR_NAMES)
        corr = np.full((n, n), np.nan, dtype=float)
        support = np.zeros((n, n), dtype=int)
        per_flux = {}
        for i, m1 in enumerate(ESTIMATOR_NAMES):
            corr[i, i] = 1.0
            support[i, i] = len(fluxes)
            for j in range(i + 1, n):
                m2 = ESTIMATOR_NAMES[j]
                vals = []
                used_fluxes = []
                for flux in fluxes:
                    c1, c2 = f'{flux}_{m1}_mean', f'{flux}_{m2}_mean'
                    if c1 not in df_feat.columns or c2 not in df_feat.columns:
                        continue
                    pair = df_feat[[c1, c2]].apply(pd.to_numeric, errors='coerce').replace([np.inf, -np.inf], np.nan).dropna()
                    if len(pair) < 10 or pair[c1].nunique() < 2 or pair[c2].nunique() < 2:
                        continue
                    try:
                        r = float(stats.spearmanr(pair[c1], pair[c2]).statistic)
                    except Exception:
                        r = np.nan
                    if np.isfinite(r):
                        vals.append(r)
                        used_fluxes.append(str(flux))
                if vals:
                    # Médiane inter-flux : évite de concaténer aveuglément des échelles distinctes.
                    corr[i, j] = corr[j, i] = float(np.median(vals))
                    support[i, j] = support[j, i] = len(vals)
                    per_flux[f'{m1}__{m2}'] = {'median_spearman': float(np.median(vals)),
                                              'mean_spearman': float(np.mean(vals)),
                                              'n_fluxes': len(vals), 'fluxes': used_fluxes}
        return {'estimators': list(ESTIMATOR_NAMES), 'spearman_median_by_flux': corr.tolist(),
                'n_fluxes_support': support.tolist(), 'pairwise_details': per_flux,
                'interpretation': 'Descriptive only; temporal dependence is not corrected; no estimator is pruned.'}


    def plot_estimator_redundancy(redundancy, output_path):
        if not redundancy or not redundancy.get('estimators'):
            return
        labels = redundancy['estimators']
        matrix = np.asarray(redundancy['spearman_median_by_flux'], dtype=float)
        fig, ax = plt.subplots(figsize=(15, 13))
        im = ax.imshow(np.ma.masked_invalid(matrix), cmap='RdBu_r', vmin=-1, vmax=1, aspect='auto')
        ax.set_xticks(range(len(labels)))
        ax.set_yticks(range(len(labels)))
        ax.set_xticklabels(labels, rotation=75, ha='right', fontsize=7)
        ax.set_yticklabels(labels, fontsize=7)
        ax.set_title('Redondance descriptive des 29 estimateurs — Spearman médian inter-flux')
        fig.colorbar(im, ax=ax, label='Corrélation de rang médiane')
        fig.tight_layout()
        plt.savefig(output_path, dpi=170, bbox_inches='tight')
        plt.close(fig)



    def plot_complexity_landscape_improved(df_feat, fluxes, main_threshold, output_path, smooth_window=5):
        """v4.4.3: 29 estimateurs avec lissage, bande ecart-type, fond par classe."""
        import matplotlib.patches as mpatches
        metrics = list(ESTIMATOR_NAMES)
        ncols = 4
        nrows = int(np.ceil(len(metrics) / ncols))
        fig, axes = plt.subplots(nrows, ncols, figsize=(24, max(20, nrows * 3.2)), squeeze=False)
        axes = axes.ravel()
        class_lookup = {m: cls for cls, names in ESTIMATOR_CLASSES.items() for m in names}
        class_colors_bg = {"saturation": "#e8f5e9", "criticality": "#fff3e0", "divergence": "#fce4ec", "null_reference": "#e3f2fd"}
        colors = plt.cm.tab10(np.linspace(0, 1, max(1, len(fluxes))))
        for idx_m, metric in enumerate(metrics):
            ax = axes[idx_m]
            bg = class_colors_bg.get(class_lookup.get(metric, "null_reference"), "#fafafa")
            ax.set_facecolor(bg)
            for color, flux_name in zip(colors, fluxes.keys()):
                mean_col = f"{flux_name}_{metric}_mean"
                std_col = f"{flux_name}_{metric}_std"
                if mean_col not in df_feat.columns:
                    continue
                data = df_feat[['Progress', mean_col]].copy()
                if std_col in df_feat.columns:
                    data[std_col] = df_feat[std_col]
                data[mean_col] = pd.to_numeric(data[mean_col], errors='coerce')
                if std_col in data.columns:
                    data[std_col] = pd.to_numeric(data[std_col], errors='coerce')
                data = data.replace([np.inf, -np.inf], np.nan).dropna(subset=[mean_col])
                if data.empty:
                    continue
                if smooth_window > 1 and len(data) > smooth_window:
                    y_smooth = data[mean_col].rolling(window=smooth_window, min_periods=1, center=True).mean()
                    ax.plot(data['Progress'], y_smooth, label=str(flux_name), alpha=0.9, linewidth=1.5, color=color)
                    if std_col in data.columns and data[std_col].notna().any():
                        ax.fill_between(data['Progress'], y_smooth - data[std_col], y_smooth + data[std_col], color=color, alpha=0.12)
                else:
                    ax.plot(data['Progress'], data[mean_col], label=str(flux_name), alpha=0.8, linewidth=1.2, color=color)
            if main_threshold is not None and np.isfinite(main_threshold):
                ax.axvline(x=main_threshold, color='red', linestyle='--', linewidth=1.3, alpha=0.8)
            ax.set_title(f"{metric} - {class_lookup.get(metric, 'unknown')}", fontsize=9, fontweight='bold')
            ax.set_xlabel('Progression (%)', fontsize=7)
            ax.set_ylabel('Z R3', fontsize=7)
            ax.tick_params(labelsize=6)
            ax.grid(True, alpha=0.18)
            if idx_m == 0 and len(fluxes) <= 10:
                ax.legend(fontsize=6, loc='best')
        for ax in axes[len(metrics):]:
            ax.axis('off')
        patches = [mpatches.Patch(color=c, label=k) for k,c in class_colors_bg.items()]
        fig.legend(handles=patches, loc='upper center', ncol=4, fontsize=9, bbox_to_anchor=(0.5, 1.0))
        fig.suptitle('Paysage 29 estimateurs v4.4.3 - lisse + bandes std + fond par classe', fontsize=15, fontweight='bold', y=1.02)
        fig.tight_layout(rect=[0,0,1,0.98])
        plt.savefig(output_path, dpi=180, bbox_inches='tight')
        plt.close(fig)
        print(f"Paysage ameliore v4.4.3 sauvegarde: {output_path}")

    def plot_separation_heatmap_clustermap(scores, output_path):
        """v4.4.3: clustermap avec dendrogramme + tri hierarchique."""
        try:
            from scipy.cluster.hierarchy import linkage, leaves_list
            from scipy.spatial.distance import pdist
        except Exception:
            return plot_separation_heatmap(scores, output_path)
        questions = ['Q1_Calme_vs_Chaos', 'Q2_Tension_Seuil', 'Q3_Agressivite', 'Q4_Persistence', 'Q5_Actif_Receptif']
        feature_values = {}
        for q in questions:
            qdata = scores.get(q, {}) if isinstance(scores, dict) else {}
            if isinstance(qdata, dict):
                for feature, value in qdata.items():
                    try:
                        numeric = float(value)
                    except:
                        numeric = np.nan
                    feature_values.setdefault(str(feature), {})[q] = numeric if np.isfinite(numeric) else np.nan
        if not feature_values:
            return
        features = sorted(feature_values.keys())
        mat = np.array([[feature_values[f].get(q, np.nan) for q in questions] for f in features], dtype=float)
        valid_rows = ~np.all(np.isnan(mat), axis=1)
        mat_f = mat[valid_rows]
        feat_f = [features[i] for i in range(len(features)) if valid_rows[i]]
        if mat_f.shape[0] < 3:
            return plot_separation_heatmap(scores, output_path)
        try:
            col_median = np.nanmedian(mat_f, axis=0)
            mat_imp = np.where(np.isnan(mat_f), col_median, mat_f)
            dist = pdist(mat_imp, metric='euclidean')
            Z = linkage(dist, method='ward')
            order = leaves_list(Z)
            mat_ordered = mat_f[order]
            feat_ordered = [feat_f[i] for i in order]
        except Exception:
            mat_ordered = mat_f
            feat_ordered = feat_f
        fig, ax = plt.subplots(figsize=(10, max(6, len(feat_ordered)*0.28)))
        finite = mat_ordered[np.isfinite(mat_ordered)]
        vmax = float(np.nanpercentile(np.abs(finite), 97)) if finite.size else 1.0
        im = ax.imshow(np.ma.masked_invalid(mat_ordered), cmap='magma', aspect='auto', vmin=0, vmax=vmax if np.nanmin(finite)>=0 else vmax*1.2)
        ax.set_xticks(range(len(questions)))
        ax.set_xticklabels([q.replace('_','\n') for q in questions], fontsize=8, rotation=20, ha='right')
        ax.set_yticks(range(len(feat_ordered)))
        ax.set_yticklabels(feat_ordered, fontsize=6)
        fig.colorbar(im, ax=ax, label='Score separation (robuste 97pct)', fraction=0.03)
        ax.set_title('Separation Q1-Q5 - tri hierarchique Ward (v4.4.3)', fontsize=12, fontweight='bold')
        fig.tight_layout()
        plt.savefig(output_path, dpi=180, bbox_inches='tight')
        plt.close(fig)
        print(f"Clustermap separation v4.4.3: {output_path}")

    def plot_holographic_tension(tension_state, output_path):
        """v5.2: barres de D geometrique uniquement. Composante absente = barre absente, pas un zero."""
        if not tension_state or tension_state.get('status') != 'ok':
            print("Tension holographique non tracee : pas de mediane geometrique exploitable.")
            return
        Dv = tension_state.get('D_vector') or {}
        key_map = (
            ('saturation', 'd_sat', '#66bb6a'),
            ('criticality', 'd_crit', '#ffa726'),
            ('divergence', 'd_div', '#ef5350'),
            ('null_reference', 'd_null', '#42a5f5'),
        )
        labels, vals, colors = [], [], []
        for lab, key, color in key_map:
            v = Dv.get(key)
            try:
                v = float(v)
            except (TypeError, ValueError):
                continue
            if not np.isfinite(v):
                continue
            labels.append(lab)
            vals.append(v)
            colors.append(color)
        if not labels:
            print("Tension holographique non tracee : composantes non finies.")
            return
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        axes[0].bar(labels, vals, color=colors, alpha=0.85)
        axes[0].set_ylabel('Mediane geometrique (couche T_log)')
        delta = tension_state.get('spectral_width_delta')
        try:
            delta_txt = f"{float(delta):.3f}" if np.isfinite(float(delta)) else "n/a"
        except (TypeError, ValueError):
            delta_txt = "n/a"
        regime = str(tension_state.get('dominant_regime') or 'indeterminate')
        axes[0].set_title(f"{regime} | Delta={delta_txt}")
        axes[0].grid(alpha=0.2, axis='y')
        # couche relative : z croise par classe
        rel = (tension_state.get('relative_layer') or {}).get('class_z_median') or {}
        rlab, rval, rcol = [], [], []
        for lab, key, color in key_map:
            v = rel.get(lab)
            try:
                v = float(v)
            except (TypeError, ValueError):
                continue
            if not np.isfinite(v):
                continue
            rlab.append(lab)
            rval.append(v)
            rcol.append(color)
        if rlab:
            axes[1].bar(rlab, rval, color=rcol, alpha=0.85)
            axes[1].axhline(0.0, color='black', linewidth=0.8, alpha=0.5)
            axes[1].set_ylabel('z croise des medianes (29)')
            axes[1].set_title('Couche relative (pas T_log)')
            axes[1].grid(alpha=0.2, axis='y')
        else:
            axes[1].axis('off')
        fig.suptitle(f"Holographique v5.2 — {regime}", fontsize=12, fontweight='bold')
        fig.tight_layout()
        plt.savefig(output_path, dpi=160, bbox_inches='tight')
        plt.close(fig)
        print(f"Tension holographique sauvegardee: {output_path}")



    def plot_threshold_scan(scan_curve, main_threshold, output_path):
        """Génère la courbe de scan du seuil critique."""
        if not scan_curve:
            print("⚠ Aucune donnée de scan disponible")
            return
    
        candidates = [c['candidate'] for c in scan_curve if c['score'] is not None]
        scores = [c['score'] for c in scan_curve if c['score'] is not None]
    
        if not candidates:
            print("⚠ Aucune donnée valide pour la courbe de scan")
            return
    
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.plot(candidates, scores, linewidth=2, color='steelblue')
        ax.axvline(x=main_threshold, color='red', linestyle='--', linewidth=2, label=f'Seuil Optimal: {main_threshold:.1f}%')
        ax.axhline(y=max(scores), color='green', linestyle=':', linewidth=1, alpha=0.5)
    
        ax.set_xlabel('Seuil Candidat (%)')
        ax.set_ylabel('Score de Séparation Moyen')
        ax.set_title('Courbe d\'Émergence du Seuil Critique', fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)
    
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"✓ Courbe de scan sauvegardée: {output_path}")

    def plot_raw_fluxes(distribution_samples, fluxes_ui, main_threshold, output_path):
        """Trace les flux sans mélanger les colonnes de Z-score ; exporte les Z séparément."""
        if not distribution_samples:
            print("⚠ Aucune donnée de distribution disponible")
            return
        df_dist = pd.DataFrame(distribution_samples)
        progress_col = 'progress' if 'progress' in df_dist.columns else ('Progress' if 'Progress' in df_dist.columns else None)
        if progress_col is None:
            print("⚠ Axe de progression absent du tableau de distribution")
            return
        flux_cols = [name for name in fluxes_ui.keys() if name in df_dist.columns]
        if not flux_cols:
            flux_cols = [c for c in df_dist.columns if c != progress_col and '__zscore_' not in c]
        fig, ax = plt.subplots(figsize=(14, 7))
        for flux_col in flux_cols:
            y = pd.to_numeric(df_dist[flux_col], errors='coerce')
            ax.plot(df_dist[progress_col], y, label=str(flux_col), alpha=0.8, linewidth=1.5)
        if main_threshold is not None and np.isfinite(main_threshold):
            ax.axvline(x=main_threshold, color='red', linestyle='--', linewidth=1.7, label='Seuil exploré/détecté')
        ax.set_xlabel('Progression (%)')
        ax.set_ylabel('Valeur du flux (échelle d’affichage)')
        ax.set_title('Flux — valeurs affichées, sans colonnes Z-score')
        ax.legend(loc='best', fontsize=8)
        ax.grid(True, alpha=0.25)
        fig.tight_layout()
        plt.savefig(output_path, dpi=160, bbox_inches='tight')
        plt.close(fig)

        # Les Z-scores sont utiles, mais leur échelle doit être séparée des flux.
        z_cols = [c for c in df_dist.columns if '__zscore_' in c]
        if z_cols:
            z_path = Path(output_path).with_name(Path(output_path).stem.replace('raw_fluxes', 'zscore_fluxes') + Path(output_path).suffix)
            ncols = 2
            nrows = int(np.ceil(len(z_cols) / ncols))
            fig, axes = plt.subplots(nrows, ncols, figsize=(16, max(6, nrows * 2.6)), squeeze=False)
            for ax, col in zip(axes.ravel(), z_cols):
                y = pd.to_numeric(df_dist[col], errors='coerce')
                ax.plot(df_dist[progress_col], y, linewidth=1.1)
                ax.axhline(0, color='black', linewidth=0.7, alpha=0.5)
                ax.set_title(col.replace('__zscore_', ' · '), fontsize=8)
                ax.set_xlabel('Progression (%)', fontsize=7)
                ax.set_ylabel('Z-score', fontsize=7)
                ax.tick_params(labelsize=7)
                ax.grid(True, alpha=0.2)
            for ax in axes.ravel()[len(z_cols):]:
                ax.axis('off')
            fig.suptitle('Diagnostics Z-score — panneaux séparés des flux', fontsize=13, fontweight='bold')
            fig.tight_layout(rect=[0, 0, 1, 0.97])
            plt.savefig(z_path, dpi=150, bbox_inches='tight')
            plt.close(fig)
        print(f"✓ Graphique des flux sauvegardé: {output_path}")

    def plot_separation_heatmap(scores, output_path):
        """Heatmaps Q1-Q5 par classe ; NaN/absence restent masqués, jamais convertis en zéro."""
        questions = ['Q1_Calme_vs_Chaos', 'Q2_Tension_Seuil', 'Q3_Agressivite', 'Q4_Persistence', 'Q5_Actif_Receptif']
        question_labels = ['Q1\nCalme / Chaos', 'Q2\nTension / Seuil', 'Q3\nAgressivité', 'Q4\nPersistance', 'Q5\nActif / Réceptif']
        feature_values = {}
        for q in questions:
            qdata = scores.get(q, {}) if isinstance(scores, dict) else {}
            if isinstance(qdata, dict):
                for feature, value in qdata.items():
                    try:
                        numeric = float(value)
                    except (TypeError, ValueError):
                        numeric = np.nan
                    feature_values.setdefault(str(feature), {})[q] = numeric if np.isfinite(numeric) else np.nan
        if not feature_values:
            print("⚠ Aucune donnée de séparation disponible")
            return
        def _class_for_feature(feature):
            for metric in sorted(ESTIMATOR_NAMES, key=len, reverse=True):
                if metric in feature:
                    return estimator_class(metric)
            return 'other'
        grouped = {k: [] for k in list(ESTIMATOR_CLASSES.keys()) + ['other']}
        for feature in feature_values:
            grouped[_class_for_feature(feature)].append(feature)
        active_groups = [(k, sorted(v)) for k, v in grouped.items() if v]
        nrows = int(np.ceil(len(active_groups) / 2))
        fig, axes = plt.subplots(nrows, 2, figsize=(17, max(7, sum(max(3, len(v) * 0.24) for _, v in active_groups) / 2)), squeeze=False)
        for ax, (class_name, features) in zip(axes.ravel(), active_groups):
            matrix = np.full((len(features), len(questions)), np.nan, dtype=float)
            for i, feature in enumerate(features):
                for j, q in enumerate(questions):
                    matrix[i, j] = feature_values[feature].get(q, np.nan)
            finite = matrix[np.isfinite(matrix)]
            if finite.size:
                # Echelle robuste purement visuelle : les valeurs sources restent intactes.
                vmax = float(np.nanpercentile(np.abs(finite), 98))
                if not np.isfinite(vmax) or vmax <= 0:
                    vmax = float(np.nanmax(np.abs(finite))) if np.nanmax(np.abs(finite)) > 0 else 1.0
                im = ax.imshow(np.ma.masked_invalid(matrix), cmap='viridis', aspect='auto', vmin=0 if np.nanmin(finite) >= 0 else -vmax, vmax=vmax)
                fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02, label='Score (échelle visuelle robuste)')
            else:
                ax.text(0.5, 0.5, 'Aucune valeur finie', ha='center', va='center', transform=ax.transAxes)
            ax.set_title(f"{class_name} · {len(features)} caractéristiques", fontsize=10, fontweight='bold')
            ax.set_xticks(range(len(questions)))
            ax.set_xticklabels(question_labels, fontsize=7)
            ax.set_yticks(range(len(features)))
            ax.set_yticklabels(features, fontsize=6)
            ax.tick_params(axis='y', pad=1)
            # Affiche explicitement les valeurs présentes ; les manquantes restent vides.
            for i in range(len(features)):
                for j in range(len(questions)):
                    if np.isfinite(matrix[i, j]):
                        ax.text(j, i, f'{matrix[i, j]:.2f}', ha='center', va='center', fontsize=5, color='white')
        for ax in axes.ravel()[len(active_groups):]:
            ax.axis('off')
        fig.suptitle('Séparation des régimes — caractéristiques regroupées par classe', fontsize=14, fontweight='bold')
        fig.tight_layout(rect=[0, 0, 1, 0.97])
        plt.savefig(output_path, dpi=170, bbox_inches='tight')
        plt.close(fig)
        print(f"✓ Heatmaps de séparation par classe sauvegardées: {output_path}")

    def plot_stability_analysis(stability_report, output_path):
        """Génère le graphique d'analyse de stabilité du seuil."""
        if not stability_report or not stability_report.get('list'):
            print("⚠ Aucune donnée de stabilité disponible")
            return
    
        window_sizes = [50, 80, 100, 120, 150, 180, 220]
        thresholds = stability_report['list']
    
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.bar(range(len(thresholds)), thresholds, color='steelblue', alpha=0.7)
        ax.axhline(y=stability_report['mean'], color='red', linestyle='--', linewidth=2, label=f'Moyenne: {stability_report["mean"]:.1f}%')
        ax.axhline(y=stability_report['median'], color='green', linestyle=':', linewidth=2, label=f'Médiane: {stability_report["median"]:.1f}%')
    
        ax.set_xticks(range(len(thresholds)))
        ax.set_xticklabels([str(w) for w in window_sizes[:len(thresholds)]])
        ax.set_xlabel('Taille de Fenêtre')
        ax.set_ylabel('Seuil Critique Détecté (%)')
        ax.set_title(f'Convergence des Seuils - Stabilité: {stability_report["rating"]}', fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
    
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"✓ Graphique de stabilité sauvegardé: {output_path}")

    def plot_post_threshold_analysis(transition_analysis, output_path):
        """Génère l'analyse post-seuil avec dérivée première et seconde."""
        if not transition_analysis:
            print("⚠ Aucune donnée post-seuil disponible")
            return
    
        metrics = ['Higuchi', 'DFA', 'Katz', 'Hurst', 'SampleEn']
        fig, axes = plt.subplots(2, 3, figsize=(18, 10))
        fig.suptitle('Analyse Post-Critique - Dérivée Première (Transition Brutale)', fontsize=16, fontweight='bold')
    
        axes = axes.flatten()
    
        for idx, metric in enumerate(metrics):
            ax = axes[idx]
        
            if metric in transition_analysis:
                flux_data = transition_analysis[metric]
                flux_labels = []
                first_derivs = []
                second_derivs = []
                signs = []
            
                for flux_label, data in flux_data.items():
                    if data.get('status') == 'success':
                        flux_labels.append(flux_label)
                        first_derivs.append(data['first_derivative'])
                        second_derivs.append(data['second_derivative'])
                        signs.append(data['sign'])
            
                if flux_labels:
                    # Afficher la dérivée première comme métrique principale
                    colors = ['green' if s == 'positive' else 'red' if s == 'negative' else 'gray' for s in signs]
                    bars = ax.bar(range(len(flux_labels)), first_derivs, color=colors, alpha=0.7)
                    ax.set_xticks(range(len(flux_labels)))
                    ax.set_xticklabels(flux_labels, rotation=45, ha='right', fontsize=8)
                    ax.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
                
                    # Ajouter les valeurs de dérivée seconde comme annotations
                    for i, (bar, second_deriv) in enumerate(zip(bars, second_derivs)):
                        height = bar.get_height()
                        ax.text(bar.get_x() + bar.get_width()/2., height,
                                f'f\'\'={second_deriv:.3f}',
                                ha='center', va='bottom' if height > 0 else 'top',
                                fontsize=7, color='blue')
                else:
                    ax.text(0.5, 0.5, 'Données insuffisantes', ha='center', va='center', transform=ax.transAxes)
        
            ax.set_ylabel("Dérivée Première (f')")
            ax.set_title(f'{metric}')
            ax.grid(True, alpha=0.3, axis='y')
    
        axes[-1].axis('off')
    
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"✓ Graphique post-seuil sauvegardé: {output_path}")

    def plot_noise_diagnostic(noise_diag_res, output_path):
        """Génère le graphique du diagnostic de bruit multi-flux."""
        if not noise_diag_res:
            print("⚠ Aucune donnée de diagnostic bruit disponible")
            return
    
        all_diagnostics = noise_diag_res.get('all_flux_diagnostics', [])
        if not all_diagnostics:
            print("⚠ Aucun diagnostic de flux disponible")
            return
    
        fig = plt.figure(figsize=(18, 14))
        gs = fig.add_gridspec(4, 2, hspace=0.9, wspace=0.3)
    
        # Title with verdict
        verdict = noise_diag_res.get('diagnostic_label', 'Inconnu')
        avg_score = noise_diag_res.get('avg_variance_proxy_score')
        avg_score_text = (
            f'{float(avg_score):.3f}'
            if avg_score is not None and np.isfinite(float(avg_score)) else 'N/D'
        )
        n_complete = noise_diag_res.get('n_complete_scores')
        n_diagnostics = len(all_diagnostics)
        score_coverage_text = (
            f' ({n_complete}/{n_diagnostics} scores calculables)'
            if n_complete is not None else ''
        )
        fig.suptitle(f'Diagnostic Multi-Flux - {verdict}\nScore moyen: {avg_score_text}{score_coverage_text}',
                     fontsize=16, fontweight='bold')
    
        # Plot 1: Variance Proxy Score par Flux (Bar Chart)
        ax1 = fig.add_subplot(gs[0, :])
        flux_names = [d['flux_name'] for d in all_diagnostics]
        scores = [d.get('variance_proxy_score', np.nan) for d in all_diagnostics]
        colors = [
            'lightgray' if not np.isfinite(s) else
            'green' if s < 0.3 else 'orange' if s < 0.6 else 'red'
            for s in scores
        ]
        ax1.bar(range(len(flux_names)), scores, color=colors, alpha=0.7)
        for i, score in enumerate(scores):
            if not np.isfinite(score):
                ax1.annotate('N/D', (i, 0), xytext=(0, 4), textcoords='offset points',
                             ha='center', va='bottom', fontsize=8, rotation=90)
        ax1.axhline(y=0.4, color='blue', linestyle='--', label='Seuil Proxy (0.4)')
        ax1.set_xticks(range(len(flux_names)))
        ax1.set_xticklabels(flux_names, rotation=45, ha='right')
        ax1.set_ylabel('Score Proxy de Variance (0-1)')
        ax1.set_title('Score de Proxy de Variance par Flux')
        ax1.legend()
        ax1.grid(True, alpha=0.3, axis='y')
    
        # Plot 2: Q5 Score Comparison (Top 5 fluxes)
        ax2 = fig.add_subplot(gs[1, 0])
        top_5 = sorted(
            (d for d in all_diagnostics if np.isfinite(d.get('variance_proxy_score', np.nan))),
            key=lambda x: x['variance_proxy_score'],
            reverse=True,
        )[:5]
        if top_5:
            flux_names_5 = [d['flux_name'] for d in top_5]
            cand_scores = [d['cand_q5_score'] for d in top_5]
            white_scores = [d['white_q5_score'] for d in top_5]
            x = np.arange(len(flux_names_5))
            width = 0.35
            ax2.bar(x - width/2, cand_scores, width, label='Candidat', color='steelblue', alpha=0.7)
            ax2.bar(x + width/2, white_scores, width, label='Bruit Blanc', color='orange', alpha=0.7)
            ax2.set_xticks(x)
            ax2.set_xticklabels(flux_names_5, rotation=45, ha='right')
            ax2.set_ylabel('Score Q5')
            ax2.set_title('Top 5: Comparaison Q5 vs Bruit Blanc')
            ax2.legend()
            ax2.grid(True, alpha=0.3, axis='y')
    
        # Plot 3: Hurst Exponent Distribution
        ax3 = fig.add_subplot(gs[1, 1])
        hurst_max = [d['max_hurst'] for d in all_diagnostics]
        hurst_avg = [d['avg_hurst'] for d in all_diagnostics]
        x = np.arange(len(flux_names))
        ax3.scatter(x, hurst_max, label='Max Hurst', color='red', s=100, alpha=0.7)
        ax3.scatter(x, hurst_avg, label='Avg Hurst', color='blue', s=100, alpha=0.7)
        ax3.axhline(y=0.5, color='green', linestyle='--', label='Bruit Blanc (0.5)')
        ax3.axhline(y=0.6, color='orange', linestyle=':', label='Limite Mémoire (0.6)')
        ax3.set_xticks(x)
        ax3.set_xticklabels(flux_names, rotation=45, ha='right')
        ax3.set_ylabel('Exposant de Hurst')
        ax3.set_title('Distribution de Hurst par Flux')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
    
        # Plot 4: Correlation Delta
        ax4 = fig.add_subplot(gs[2, 0])
        delta_corrs = [d['delta_corr'] for d in all_diagnostics]
        colors_corr = [
            'lightgray' if not np.isfinite(d) else
            'green' if d < 0.1 else 'orange' if d < 0.3 else 'red'
            for d in delta_corrs
        ]
        ax4.bar(range(len(flux_names)), delta_corrs, color=colors_corr, alpha=0.7)
        for i, delta in enumerate(delta_corrs):
            if not np.isfinite(delta):
                ax4.annotate('N/D', (i, 0), xytext=(0, 4), textcoords='offset points',
                             ha='center', va='bottom', fontsize=8, rotation=90)
        ax4.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
        ax4.set_xticks(range(len(flux_names)))
        ax4.set_xticklabels(flux_names, rotation=45, ha='right')
        ax4.set_ylabel('Delta Corrélation Volatilité')
        ax4.set_title('Changement de Corrélation Post-Seuil')
        ax4.grid(True, alpha=0.3, axis='y')
    
        # Plot 5: Spectral Slope
        ax5 = fig.add_subplot(gs[2, 1])
        slopes = [d['slope_after'] for d in all_diagnostics]
        colors_slope = ['green' if s > -0.2 else 'orange' if s > -0.5 else 'red' for s in slopes]
        ax5.bar(range(len(flux_names)), slopes, color=colors_slope, alpha=0.7)
        ax5.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
        ax5.axhline(y=-0.3, color='orange', linestyle='--', label='Limite CSD (-0.3)')
        ax5.set_xticks(range(len(flux_names)))
        ax5.set_xticklabels(flux_names, rotation=45, ha='right')
        ax5.set_ylabel('Pente Spectrale Post-Seuil')
        ax5.set_title('Pente Spectrale FFT par Flux')
        ax5.legend()
        ax5.grid(True, alpha=0.3, axis='y')
    
        # Plot 6: Radar Chart des composantes (Top 5)
        ax6 = fig.add_subplot(gs[3, :], projection='polar')
        if top_5:
            categories = ['Q5', 'Corrélation', 'Mémoire', 'Spectral']
            N = len(categories)
            angles = [n / float(N) * 2 * np.pi for n in range(N)]
            angles += angles[:1]
        
            for i, diag in enumerate(top_5):
                values = []
                # Q5 component (normalized)
                q5_norm = min(diag['cand_q5_score'] / (3 * max(diag['white_q5_score'], 0.01)), 1.0)
                values.append(q5_norm)
                # Correlation component
                corr_norm = min(diag['delta_corr'] / 0.4, 1.0)
                values.append(corr_norm)
                # Memory component
                mem_norm = min((diag['max_hurst'] - 0.5) / 0.2, 1.0)
                values.append(mem_norm)
                # Spectral component
                spec_norm = min(abs(diag['slope_after']) / 0.5, 1.0)
                values.append(spec_norm)
            
                values += values[:1]
                ax6.plot(angles, values, 'o-', linewidth=2, label=diag['flux_name'])
                ax6.fill(angles, values, alpha=0.1)
        
            ax6.set_xticks(angles[:-1])
            ax6.set_xticklabels(categories)
            ax6.set_ylim(0, 1)
            ax6.set_title(
                'Ancien score proxy heuristique — non utilisé pour déclarer un CSD (Top 5)',
                fontsize=10,
                pad=12,
            )
            ax6.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
            ax6.grid(True)
    
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"✓ Graphique diagnostic bruit sauvegardé: {output_path}")

    def export_csv_results(df_feat, scores, noise_diag_res, output_path):
        """Exporte les résultats numériques complets en CSV."""
        try:
            # Exporter les NaN tels quels : aucune imputation ni substitution par zéro.
            df_export = df_feat.copy()
        
            # Export landscape data avec tous les estimateurs et flux
            df_export.to_csv(output_path, index=False)
            print(f"✓ Résultats numériques exportés: {output_path}")
        
            # Créer un fichier CSV supplémentaire pour les scores de séparation
            scores_path = str(output_path).replace('.csv', '_separation_scores.csv')
            scores_df = pd.DataFrame(scores).T
            scores_df.to_csv(scores_path, index=True)
            print(f"✓ Scores de séparation exportés: {scores_path}")
        
            # Créer un fichier CSV pour le diagnostic de bruit multi-flux
            if noise_diag_res and 'all_flux_diagnostics' in noise_diag_res:
                noise_path = str(output_path).replace('.csv', '_noise_diagnostic.csv')
                noise_df = pd.DataFrame(noise_diag_res['all_flux_diagnostics'])
                noise_df.to_csv(noise_path, index=False)
                print(f"✓ Diagnostic bruit multi-flux exporté: {noise_path}")
            
        except Exception as e:
            print(f"✗ Erreur lors de l'export CSV: {e}")

    def compute_csd_correlation_analysis(noise_diag_res, df_feat, fluxes):
        """Point d'entrée public de l'analyse CSD.

    La version précédente ne contenait qu'une docstring et renvoyait donc
    implicitement ``None``. L'implémentation effective est centralisée dans
    ``compute_csd_estimator_correlations`` juste ci-dessous.
    """
        return compute_csd_estimator_correlations(noise_diag_res, df_feat, fluxes)
    def compute_csd_estimator_correlations(noise_diag_res, df_feat, fluxes):
        """
    Analyse de corrélation pour les flux CSD identifiés directement avec leur dérivée première (f').
    Évalue la relation entre le niveau de signal/complexité des CSD et leur vitesse/pente (f').
    """
        try:
            if not noise_diag_res or 'all_flux_diagnostics' not in noise_diag_res:
                return None
        
            all_diagnostics = noise_diag_res['all_flux_diagnostics']

            # v4.4.1 : si le consensus multi-indicateurs existe, lui seul déclare
            # les flux CSD. L'ancien score proxy ne déclenche plus cette sélection.
            _est_consensus = noise_diag_res.get('csd_estimator_consensus')
            _consensus = noise_diag_res.get('csd_consensus')
            csd_estimators_by_flux = {}
            if _est_consensus is not None:
                # Un flux entre dans cette analyse si au moins un estimateur fractal
                # porte une signature CSD exploratoire majoritaire.
                csd_estimators_by_flux = {
                    r['flux_name']: list(r.get('estimators_with_csd_signature', []))
                    for r in _est_consensus.get('flux_summaries', [])
                    if r.get('n_estimators_with_csd_signature', 0) > 0
                }
                csd_fluxes = list(csd_estimators_by_flux)
            elif _consensus is not None:
                csd_fluxes = [
                    r['flux_name'] for r in _consensus.get('flux_results', [])
                    if r.get('status') == 'computed' and r.get('csd_detected') is True
                ]
            else:
                # Compatibilité pour les anciens JSON sans diagnostic consensus.
                csd_fluxes = [d['flux_name'] for d in all_diagnostics if d.get('variance_proxy_score') is not None and np.isfinite(d.get('variance_proxy_score', np.nan)) and d['variance_proxy_score'] >= 0.4]
                if not csd_fluxes and all_diagnostics:
                    sorted_diag = sorted(all_diagnostics, key=lambda x: x.get('variance_proxy_score', -np.inf) if np.isfinite(x.get('variance_proxy_score', np.nan)) else -np.inf, reverse=True)
                    if sorted_diag and np.isfinite(sorted_diag[0].get('variance_proxy_score', np.nan)):
                        csd_fluxes = [sorted_diag[0]['flux_name']]
        
            if not csd_fluxes:
                return {
                    'csd_count': 0,
                    'message': ('Aucun estimateur fractal ne satisfait la majorité exploratoire des indicateurs CSD' if _est_consensus is not None else ('Aucun flux ne satisfait la majorité des indicateurs CSD' if _consensus is not None else 'Aucun flux CSD identifié'))
                }
        
            csd_correlations = {}
            metrics = list(ESTIMATOR_NAMES)
        
            for csd_flux in csd_fluxes:
                flux_data = np.asarray(fluxes[csd_flux], dtype=float)
                flux_zscore = _safe_standardize(flux_data, ddof=0)
            
                # Dérivée première du signal (f')
                f_prime_signal = np.diff(flux_zscore)
            
                # 1. Corrélation entre le signal CSD et sa propre dérivée première f'
                min_len_sig = min(len(flux_zscore[:-1]), len(f_prime_signal))
                if min_len_sig >= 10 and np.all(np.isfinite(flux_zscore[:min_len_sig])) and np.std(flux_zscore[:min_len_sig]) > np.finfo(float).eps and np.std(f_prime_signal[:min_len_sig]) > np.finfo(float).eps:
                    corr_sig_fprime, p_sig_fprime = stats.pearsonr(flux_zscore[:min_len_sig], f_prime_signal[:min_len_sig])
                else:
                    corr_sig_fprime, p_sig_fprime = np.nan, np.nan
            
                # 2. Corrélation entre les estimateurs de complexité CSD et la dérivée première f'
                metric_fprime_corrs = {}
                _metrics_for_flux = csd_estimators_by_flux.get(csd_flux, metrics) if _est_consensus is not None else metrics
                for metric in _metrics_for_flux:
                    _col = f"{csd_flux}_{metric}_mean"
                    cols = [_col] if _col in df_feat.columns else []
                    if not cols:
                        continue
                
                    metric_vals = df_feat[cols[0]].dropna().values
                    if len(metric_vals) < 10:
                        continue
                
                    # Dérivée première de l'estimateur de complexité (f'_est)
                    f_prime_est = np.diff(metric_vals)
                
                    min_len_est = min(len(metric_vals[:-1]), len(f_prime_est))
                    if min_len_est >= 5:
                        corr_est_fprime, p_est_fprime = stats.pearsonr(metric_vals[:min_len_est], f_prime_est[:min_len_est])
                        if np.isnan(corr_est_fprime):
                            corr_est_fprime, p_est_fprime = 0.0, 1.0
                    else:
                        corr_est_fprime, p_est_fprime = 0.0, 1.0
                
                    metric_fprime_corrs[metric] = {
                        'estimator_fprime_corr': float(corr_est_fprime),
                        'p_value': float(p_est_fprime),
                        'significant': p_est_fprime < 0.05 and abs(corr_est_fprime) > 0.3
                    }
            
                csd_correlations[csd_flux] = {
                    'csd_estimators': csd_estimators_by_flux.get(csd_flux, []),
                    'signal_fprime_correlation': float(corr_sig_fprime),
                    'signal_fprime_p_value': float(p_sig_fprime),
                    'signal_fprime_significant': p_sig_fprime < 0.05 and abs(corr_sig_fprime) > 0.3,
                    'metric_fprime_correlations': metric_fprime_corrs
                }
        
            all_sig_corrs = [v['signal_fprime_correlation'] for v in csd_correlations.values()]
            avg_sig_fprime_corr = float(np.mean(all_sig_corrs)) if all_sig_corrs else 0.0
        
            return {
                'csd_fluxes': csd_fluxes,
                'csd_count': len(csd_fluxes),
                'csd_correlations': csd_correlations,
                'statistics': {
                    'avg_signal_fprime_correlation': avg_sig_fprime_corr,
                    'total_csd_tested': len(csd_fluxes)
                }
            }
        except Exception as e:
            return {
                'error': str(e),
                'message': 'Erreur lors de l\'analyse de corrélation CSD avec f\''
            }

    def plot_csd_correlation_analysis(csd_analysis, output_path):
        """
    Génère le graphique d'analyse de corrélation des flux CSD avec leur dérivée première (f').
    """
        if not csd_analysis or 'csd_correlations' not in csd_analysis:
            print("⚠ Aucune donnée de corrélation CSD vs f' disponible")
            return
    
        csd_correlations = csd_analysis['csd_correlations']
        if not csd_correlations:
            print("⚠ Aucun résultat de corrélation CSD vs f' disponible")
            return
    
        csd_fluxes = list(csd_correlations.keys())
        metrics = [m for m in ESTIMATOR_NAMES if any(m in csd_correlations[f].get('metric_fprime_correlations', {}) for f in csd_fluxes)]
    
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))
        fig.suptitle('Analyse de Corrélation CSD vs Dérivée Première (f\')', fontsize=16, fontweight='bold')
    
        # Plot 1: Corrélation Signal CSD vs Signal f'
        ax1 = axes[0]
        sig_corrs = [csd_correlations[f]['signal_fprime_correlation'] for f in csd_fluxes]
        colors = ['green' if abs(c) > 0.3 else 'steelblue' for c in sig_corrs]
        ax1.bar(range(len(csd_fluxes)), sig_corrs, color=colors, alpha=0.7)
        ax1.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
        ax1.axhline(y=0.3, color='red', linestyle='--', label='Seuil Significatif (0.3)')
        ax1.axhline(y=-0.3, color='red', linestyle='--')
        ax1.set_xticks(range(len(csd_fluxes)))
        ax1.set_xticklabels(csd_fluxes, rotation=45, ha='right')
        ax1.set_ylabel('Corrélation r(Signal CSD, f\')')
        ax1.set_title('Corrélation du Signal CSD avec sa Dérivée Première (f\')')
        ax1.legend()
        ax1.grid(True, alpha=0.3, axis='y')
    
        # Plot 2: Heatmap des corrélations des estimateurs CSD vs f'
        ax2 = axes[1]
        matrix = np.zeros((len(csd_fluxes), len(metrics)))
        for i, flux in enumerate(csd_fluxes):
            metric_data = csd_correlations[flux].get('metric_fprime_correlations', {})
            for j, metric in enumerate(metrics):
                if metric in metric_data:
                    matrix[i, j] = metric_data[metric]['estimator_fprime_corr']
    
        im = ax2.imshow(matrix, cmap='RdBu_r', vmin=-1, vmax=1, aspect='auto')
        ax2.set_xticks(range(len(metrics)))
        ax2.set_yticks(range(len(csd_fluxes)))
        ax2.set_xticklabels(metrics, rotation=45, ha='right')
        ax2.set_yticklabels(csd_fluxes)
        ax2.set_title('Corrélation des Estimateurs CSD avec f\'')
        plt.colorbar(im, ax=ax2, label='Corrélation r')
    
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"✓ Graphique de corrélation CSD vs f' sauvegardé: {output_path}")


    def export_text_report(results, output_path):
        """Génère un rapport textuel structuré."""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write("=" * 80 + "\n")
                f.write("RAPPORT D'ANALYSE DE COMPLEXITÉ - UNIVERSAL LOG v3.4-H3\n")
                f.write("=" * 80 + "\n\n")
            
                # Metadata
                f.write("MÉTADONNÉES\n")
                f.write("-" * 40 + "\n")
                metadata = results.get('metadata', {})
                f.write(f"Domaine: {metadata.get('domain', 'N/A')}\n")
                f.write(f"Mode: {metadata.get('mode', 'N/A')}\n")
                f.write(f"Test Statistique: {metadata.get('stat_test', 'N/A')}\n")
                f.write(f"Taille de Fenêtre: {metadata.get('w_size', 'N/A')}\n")
                f.write(f"Nombre de Points: {metadata.get('n_pts', 'N/A')}\n")
                f.write(f"Seuil Critique (utilisé): {metadata.get('opt_threshold', 'N/A')}%\n\n")
            
                # Optimisation Monte Carlo
                threshold_opt = metadata.get('threshold_optimization')
                if threshold_opt and threshold_opt.get('best_config'):
                    f.write("OPTIMISATION MONTE CARLO DES PARAMÈTRES DE SEUIL\n")
                    f.write("-" * 40 + "\n")
                    best_config = threshold_opt['best_config']
                    f.write(f"Itérations: {threshold_opt.get('n_iterations', 'N/A')}\n")
                    f.write(f"Meilleur score: {best_config.get('score', 'N/A'):.3f}\n")
                
                    f.write("\nDONNÉES TRAITÉES:\n")
                    f.write(f"  Seuil Monte Carlo: {best_config.get('threshold', 'N/A'):.1f}%\n")
                    f.write(f"  Seuil par défaut: {threshold_opt.get('default_threshold', 'N/A'):.1f}%\n")
                
                    f.write("\nDONNÉES BRUTES:\n")
                    raw_mc_threshold = threshold_opt.get('raw_mc_threshold')
                    raw_default_threshold = threshold_opt.get('raw_default_threshold')
                    if raw_mc_threshold is not None:
                        f.write(f"  Seuil Monte Carlo: {raw_mc_threshold:.1f}%\n")
                    if raw_default_threshold is not None:
                        f.write(f"  Seuil par défaut: {raw_default_threshold:.1f}%\n")
                
                    f.write(f"\nParamètres optimisés (données traitées):\n")
                    f.write(f"  n_candidates: {best_config.get('n_candidates', 'N/A')}\n")
                    f.write(f"  resolution: {best_config.get('resolution', 'N/A'):.3f}%\n")
                    f.write(f"  w_size: {best_config.get('w_size', 'N/A')}\n")
                    f.write(f"  min_grp: {best_config.get('min_grp', 'N/A')}\n")
                    bounds = threshold_opt.get('loupe_bounds') or {}
                    if bounds:
                        f.write(f"  loupe autorisée: {bounds.get('lo', 'N/A')} à {bounds.get('hi', 'N/A')} seuils\n")
                    rigid = threshold_opt.get('mc_reference_threshold')
                    if rigid is not None and not (isinstance(rigid, float) and np.isnan(rigid)):
                        f.write(f"  repere Monte Carlo (meme fenetre): {rigid:.1f}%\n")
                    f.write(
                        "\n  Note: pas de grille 1001 en v4.2.3. "
                        "Le témoin sert seulement à mesurer l'effet de l'ancienne constante.\n\n"
                    )
            
                # v3.4 : repli de seuil, JAMAIS silencieux dans le rapport.
                # En v3.3, si best_config etait absent, la section Monte Carlo
                # n'ecrivait rien et le lecteur ne voyait pas le repli.
                if threshold_opt:
                    _ts = threshold_opt.get('threshold_source')
                    _warns = threshold_opt.get('warnings') or []
                    if _ts and _ts != 'monte_carlo':
                        f.write("ALERTE REPLI DE SEUIL\n")
                        f.write("-" * 40 + "\n")
                        f.write(f"Source du seuil utilise : {_ts} (PAS Monte Carlo).\n")
                        f.write(f"Seuil utilise : {metadata.get('opt_threshold', 'N/A')}%\n")
                        f.write(f"Seuil par defaut : {threshold_opt.get('default_threshold', 'N/A')}%\n\n")
                    for _w in _warns:
                        f.write(f"AVERTISSEMENT SEUIL : {_w}\n")
                    if _warns:
                        f.write("\n")

                # Top signatures
                f.write("SIGNATURES DOMINANTES\n")
                f.write("-" * 40 + "\n")
                top_sigs = results.get('top_signatures', {})
                for q_name, sigs in top_sigs.items():
                    f.write(f"\n{q_name}:\n")
                    for sig in sigs:
                        f.write(f"  - {sig['feature']}: {sig['score']:.3f}\n")
            
                f.write("\n\nDIAGNOSTIC DE BRUIT\n")
                f.write("-" * 40 + "\n")
                noise_diag = results.get('noise_diagnostic', {})
                f.write(f"Verdict: {noise_diag.get('diagnostic_label', 'N/A')}\n")
                f.write(f"Score moyen proxy: {noise_diag.get('avg_variance_proxy_score', 'N/A')}\n")
                f.write(f"\nRésumé:\n{noise_diag.get('summary_text', 'N/A')}\n")
            
                # Analyse CSD : corrélation de chaque flux CSD avec sa dérivée et
                # avec les dérivées de ses estimateurs de complexité.
                csd_analysis = results.get('csd_correlation_analysis')
                if csd_analysis and 'statistics' in csd_analysis:
                    f.write("\n\nANALYSE DE CORRÉLATION CSD vs DÉRIVÉE PREMIÈRE\n")
                    f.write("-" * 40 + "\n")
                    csd_stats = csd_analysis['statistics']
                    f.write(f"Flux CSD analysés: {csd_analysis.get('csd_count', 0)}\n")
                    f.write(
                        "Corrélation moyenne signal–dérivée: "
                        f"{csd_stats.get('avg_signal_fprime_correlation', 0):.3f}\n\n"
                    )
                    for flux_name, flux_result in csd_analysis.get('csd_correlations', {}).items():
                        f.write(f"{flux_name}:\n")
                        f.write(
                            "  Signal vs dérivée: "
                            f"r={flux_result.get('signal_fprime_correlation', 0):.3f}, "
                            f"p={flux_result.get('signal_fprime_p_value', 1):.4f}\n"
                        )
                        for metric, metric_result in flux_result.get(
                            'metric_fprime_correlations', {}
                        ).items():
                            f.write(
                                f"  {metric} vs sa dérivée: "
                                f"r={metric_result.get('estimator_fprime_corr', 0):.3f}, "
                                f"p={metric_result.get('p_value', 1):.4f}\n"
                            )
                        f.write("\n")
            
                # Normalization Diagnostic
                norm_diagnostic = results.get('normalization_diagnostic')
                if norm_diagnostic and 'error' not in norm_diagnostic:
                    f.write("\n\nDIAGNOSTIC DE NORMALISATION\n")
                    f.write("-" * 40 + "\n")
                    for flux_name, flux_data in norm_diagnostic.items():
                        if isinstance(flux_data, dict) and 'verdict' in flux_data:
                            f.write(f"\n{flux_name}:\n")
                            f.write(f"  Divergence moyenne: {flux_data.get('avg_divergence_pct', 'N/A')}%\n")
                            f.write(f"  Verdict: {flux_data.get('verdict', 'N/A')}\n")
            
                # Stability
                f.write("\n\nSTABILITÉ DU SEUIL\n")
                f.write("-" * 40 + "\n")
                stability = metadata.get('stability_report')
                if stability:
                    f.write(f"Note: {stability.get('rating', 'N/A')}\n")
                    f.write(f"Moyenne: {stability.get('mean', 'N/A')}%\n")
                    f.write(f"Écart-type: {stability.get('std', 'N/A')}\n")
            
                f.write("\n" + "=" * 80 + "\n")
                f.write(f"Rapport généré le: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 80 + "\n")
        
            print(f"✓ Rapport textuel exporté: {output_path}")
        except Exception as e:
            print(f"✗ Erreur lors de l'export du rapport: {e}")

    def export_json_results(results, output_path):
        """Exporte les résultats bruts en JSON."""
        try:
            def replace_nan_with_none(obj):
                if isinstance(obj, dict):
                    return {k: replace_nan_with_none(v) for k, v in obj.items()}
                elif isinstance(obj, list):
                    return [replace_nan_with_none(v) for v in obj]
                elif isinstance(obj, (np.bool_, bool)):
                    return bool(obj)
                elif isinstance(obj, (np.integer, int)):
                    return int(obj)
                elif isinstance(obj, (np.floating, float)):
                    if np.isnan(obj) or np.isinf(obj):
                        return None
                    return float(obj)
                elif isinstance(obj, tuple):
                    return [replace_nan_with_none(v) for v in obj]
                elif isinstance(obj, (set, frozenset)):
                    return [replace_nan_with_none(v) for v in obj]
                elif isinstance(obj, np.ndarray):
                    return [replace_nan_with_none(v) for v in obj.tolist()]
                return obj
        
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(replace_nan_with_none(results), f, indent=2, ensure_ascii=False, allow_nan=False)
        
            print(f"✓ Résultats JSON exportés: {output_path}")
        except Exception as e:
            print(f"✗ Erreur lors de l'export JSON: {e}")

    # =============================================================================
    # FONCTION PRINCIPALE
    # =============================================================================
    def _q6_scores(df_feat, feature_cols, fluxes, active_keys, reactive_keys, stat_test, min_grp):
        """Q6 : Actif vs Réceptif sur colonnes mises à l'échelle (v3.5.4, Q6-A).

    Même logique que Q5, mais chaque colonne est divisée par son
    écart-type (nan, ddof=0, convention du pipeline) SANS être centrée,
    AVANT de calculer les moyennes de groupe. La référence n'est donc
    dominée par aucune échelle, et les moyennes relatives survivent :
    Cohen d reste informatif (un z-score complet donnerait Q6 = 0 par
    construction, la moyenne de toute série centrée valant 0).
    Colonne constante ou sans variation valide -> série nulle.
    Groupes vides -> scores 0.0 (comme Q5). Q5 n'est pas modifié :
    Q6 est une question séparée.
    """
        active_cols = [c for c in feature_cols if any(f in c for f in active_keys)]
        reactive_cols = [c for c in feature_cols if any(f in c for f in reactive_keys)]
        if not active_cols or not reactive_cols:
            return {c: 0.0 for c in feature_cols}
        scaled = {}
        for col in feature_cols:
            vals = df_feat[col].values.astype(float)
            _finite_vals = vals[np.isfinite(vals)]
            sd = float(np.std(_finite_vals, ddof=0)) if len(_finite_vals) > 0 else np.nan
            if not np.isfinite(sd) or sd == 0.0:
                scaled[col] = np.full_like(vals, np.nan, dtype=float)
            else:
                scaled[col] = _safe_divide(vals, sd)
        scaled_df = pd.DataFrame(scaled, index=df_feat.index)
        act_avg = scaled_df[active_cols].mean(axis=1).values
        react_avg = scaled_df[reactive_cols].mean(axis=1).values
        q6_scores = {}
        for col in feature_cols:
            flux_name = next((flux for flux in fluxes.keys() if col.startswith(flux + "_")), col.split('_')[0])
            v1 = scaled[col]
            if flux_name in active_keys:
                v2 = react_avg
            elif flux_name in reactive_keys:
                v2 = act_avg
            else:
                v2 = (act_avg + react_avg) / 2.0
            s = separation_score(v1, v2, stat_test, min_grp)
            q6_scores[col] = float(s) if np.isfinite(s) else np.nan
        return q6_scores



    def _build_mc_progress_axis(control_series, fluxes_raw, mode_cfg):
        """
    Construit un axe MC reproductible sans sélectionner un chemin sur la cible.

    Les chemins sont générés uniquement à partir du rang du contrôle. L'axe
    final est l'axe médian de l'ensemble MC (et non le chemin maximisant la
    dérivée d'une moyenne des flux), ce qui évite le biais de sélection et la
    fuite de cible lors d'une évaluation prédictive.
    """
        c = np.asarray(control_series, dtype=float).ravel()
        n = len(c)
        n_paths = int(PARAMETERS["mc_axis"]["n_paths"])
        harmonic_prob = float(mode_cfg.get("harmonic_prob", HARMONIC_PROB))
        seed = int(mode_cfg.get("random_seed", RANDOM_SEED))

        if n == 0:
            return {
                "progress_pct": np.array([], dtype=float),
                "progress_axis": np.array([], dtype=float),
                "selected_path_id": -1, "salience_score": None,
                "status": "insufficient_data", "control_is_constant": False,
                "n_paths": n_paths,
                "harmonic_prob": harmonic_prob, "seed": seed,
                "y_ref": "not_used_for_path_selection",
                "axis_kind": "empty"
            }

        finite = np.isfinite(c)
        if np.sum(finite) < 2:
            fallback = np.linspace(0.0, 100.0, n) if n > 1 else np.array([50.0])
            return {
                "progress_pct": fallback, "progress_axis": fallback / 100.0,
                "selected_path_id": -1, "salience_score": None,
                "status": "insufficient_data", "n_paths": n_paths,
                "harmonic_prob": harmonic_prob, "seed": seed,
                "y_ref": "not_used_for_path_selection",
                "axis_kind": "chronological_fallback"
            }

        # Un contrôle constant reste analysable : faute de rang empirique,
        # l'ordre chronologique stable sert uniquement d'ordre de référence.
        # Les trajectoires MC harmoniques sont tout de même générées sur cet ordre.
        # Les résultats portent control_is_constant=True afin de signaler que
        # l'axe est exploratoire/non empirique, sans désactiver les analyses.
        c_valid = c[finite]
        c_span = float(np.max(c_valid) - np.min(c_valid)) if len(c_valid) else 0.0
        c_scale = max(1.0, float(np.max(np.abs(c_valid)))) if len(c_valid) else 1.0
        control_is_constant = bool(c_span <= 1e-12 * c_scale)

        # L'ordre du contrôle détermine le rang lorsque celui-ci varie. Pour un
        # contrôle constant, argsort stable conserve l'ordre chronologique fourni.
        # Les valeurs manquantes sont interpolées sur leur position chronologique sans consulter les flux.
        idx = np.arange(n)
        c_filled = c.copy()
        if not np.all(finite):
            c_filled[~finite] = np.interp(idx[~finite], idx[finite], c[finite])
        order = np.argsort(c_filled, kind="stable")
        n_seg = max(3, n // 20)
        bounds = np.linspace(0, n, n_seg + 1).astype(int)
        paths = np.empty((n_paths, n), dtype=float)

        for pid in range(n_paths):
            rng = np.random.default_rng(seed + pid)
            weights = np.ones(n, dtype=float)
            for seg in range(n_seg):
                a, b = int(bounds[seg]), int(bounds[seg + 1])
                if b <= a:
                    continue
                if rng.random() < harmonic_prob:
                    weights[a:b] = float(rng.choice([PHI, PI, E, SQRT2, SQRT3])) / 2.0
                else:
                    weights[a:b] = float(rng.uniform(0.5, 1.5))
            warped = np.cumsum(weights)
            span = float(warped[-1] - warped[0])
            paths[pid] = (warped - warped[0]) / span if span > 0 else np.linspace(0, 1, n)

        # Médiane point par point des trajectoires, strictement monotone après
        # correction numérique; aucune variable cible n'intervient.
        axis_sorted = np.median(paths, axis=0)
        axis_sorted = np.maximum.accumulate(axis_sorted)
        if axis_sorted[-1] <= axis_sorted[0]:
            axis_sorted = np.linspace(0.0, 1.0, n)
        else:
            axis_sorted = (axis_sorted - axis_sorted[0]) / (axis_sorted[-1] - axis_sorted[0])

        pct = np.empty(n, dtype=float)
        ci_low_sorted = np.quantile(paths, 0.05, axis=0)
        ci_high_sorted = np.quantile(paths, 0.95, axis=0)
        ci_low = np.empty(n, dtype=float)
        ci_high = np.empty(n, dtype=float)
        pct[order] = axis_sorted * 100.0
        ci_low[order] = ci_low_sorted * 100.0
        ci_high[order] = ci_high_sorted * 100.0
        # Conserver la position chronologique des points : axe MC dérivé du rang
        # du contrôle, remis à l'ordre d'entrée.
        return {
            "progress_pct": pct,
            "progress_axis": pct / 100.0,
            "ci_low": ci_low,
            "ci_high": ci_high,
            "selected_path_id": -1,
            "salience_score": None,
            "status": "ok",
            "control_is_constant": control_is_constant,
            "threshold_status": ("exploratory_non_empirical" if control_is_constant else "available"),
            "reason": ("constant_control_mc_uses_chronological_order" if control_is_constant else None),
            "n_paths": n_paths,
            "harmonic_prob": harmonic_prob,
            "seed": seed,
            "y_ref": "not_used_for_path_selection",
            "axis_kind": ("chronological_order_mc_ensemble_constant_control" if control_is_constant else "mc_ensemble_median_rank")
        }


    def _sample_q_params(mode_cfg):
        """v4.2.3 R11 : bornes Q1 et marge Q2 tirees par Monte Carlo, plages gelees."""
        _rng = np.random.default_rng(int(mode_cfg.get('random_seed', RANDOM_SEED)) + int(PARAMETERS['q1_q2_seed_offset']))
        _lo_range, _hi_range, _m_range = PARAMETERS['q1_low_range'], PARAMETERS['q1_high_range'], PARAMETERS['q2_margin_range']
        _low = float(_rng.uniform(_lo_range[0], _lo_range[1]))
        _high = float(_rng.uniform(_hi_range[0], _hi_range[1]))
        if _high - _low < 15.0:
            _high = min(_hi_range[1], _low + 20.0)
        _margin = float(_rng.uniform(_m_range[0], _m_range[1]))
        return {'q1_low': _low, 'q1_high': _high, 'q2_margin': _margin,
                'q1_low_range': list(_lo_range), 'q1_high_range': list(_hi_range),
                'q2_margin_range': list(_m_range), 'seed_offset': int(PARAMETERS['q1_q2_seed_offset'])}


    def run_pipeline(data_source, custom_file_path, mapping, mode, opt_cfg):
        """Exécute le pipeline d'analyse (adapté du code original)."""
        if opt_cfg is None:
            opt_cfg = {}
        # v3.5.3 : journaux vidés par run (plus de croissance inter-runs).
        SCAN_FAST_FALLBACK_LOG.clear()
        FAILURE_LOG.clear()
        TELEMETRY_EVENTS.clear()
        
        # v4.2.3 R8 : modes lus depuis PARAMETERS, tableau unique. Un depassement
        # opt_cfg est journalise comme override, jamais applique en douce.
        _param_modes = PARAMETERS['modes']
        modes = {}
        for _m, _p in _param_modes.items():
            modes[_m] = {
                'n_est': _p['n_bootstrap'],
                'n_bootstrap': _p['n_bootstrap'],
                'w_size': _p['w_size'],
                'test': _p['test'],
                'min_grp': _p['min_grp'],
                'min_len': _p['min_len'],
                'boot': _p['boot'],
                'window_scan': _p['window_scan'],
                'full_triangulation': FULL_TRIANGULATION,
                'auto_optimize_threshold': bool(PARAMETERS.get('mc_initial', {}).get(
                    'threshold_optimization_enabled', _p['auto_optimize_threshold'])),
                'estimator_profile': _p.get('estimator_profile', 'all'),
                'optimization_iterations': _p.get('optimization_iterations', 50),
                'max_workers': _p.get('max_workers', _default_worker_cap()),
                'mc_complexity_enabled': bool(PARAMETERS.get('mc_initial', {}).get(
                    'estimator_diagnostics_enabled', MC_COMPLEXITY_ENABLED)),
                'mc_complexity_max_scenarios': PARAMETERS.get('mc_initial', {}).get(
                    'estimator_diagnostics_max_scenarios',
                    _p.get('mc_complexity_max_scenarios', MC_COMPLEXITY_MAX_SCENARIOS)),
            }
        mode_cfg = modes.get(mode, modes['fast']).copy()
        mode_cfg.setdefault('random_seed', RANDOM_SEED)
        mode_cfg.setdefault('mc_complexity_enabled', MC_COMPLEXITY_ENABLED)
        mode_cfg.setdefault('mc_complexity_max_scenarios', MC_COMPLEXITY_MAX_SCENARIOS)
        if str(mode_cfg.get('estimator_profile', 'all')).lower() not in ('all', 'core'):
            mode_cfg['estimator_profile'] = 'all'
        else:
            mode_cfg['estimator_profile'] = str(mode_cfg.get('estimator_profile', 'all')).lower()
        parameter_overrides = {}
        for k, v in opt_cfg.items():
            if v is not None and k in ('random_seed', 'harmonic_prob',
                                        'mc_complexity_enabled', 'mc_complexity_max_scenarios',
                                        'auto_optimize_threshold', 'optimization_iterations',
                                        'max_workers', 'estimator_profile'):
                mode_cfg[k] = v
            elif v is not None:
                # Tout autre depassement est enregistre, pas applique en douce.
                # Le maitre v4.2.3 ne passe plus w_size/test : il respecte le mode.
                parameter_overrides[k] = {'requested': v, 'kept': mode_cfg.get(k), 'applied': False}
        mode_cfg['max_workers_explicit'] = bool(
            isinstance(opt_cfg, dict) and opt_cfg.get('max_workers') is not None
        )
            
        # Load dataset
        df = None
        fluxes = {}
        progress = None
        meta_info = {}
    
        target_path = custom_file_path
        if target_path is None:
            candidates = ['test_user.csv', 'test_user_full.csv', 'test_large.csv']
            for cand in candidates:
                if os.path.exists(cand):
                    target_path = cand
                    break
                
        if not target_path or not os.path.exists(target_path):
            raise FileNotFoundError(f"Aucun fichier CSV trouvé. Veuillez spécifier un fichier avec --input")
        
        df = pd.read_csv(target_path)
        df.columns = df.columns.str.strip().str.replace('"', '').str.replace("'", "")
    
        # Parse column mappings
        if mapping is None:
            # Utiliser la colonne de contrôle configurée ou la première colonne numérique
            if DEFAULT_CONTROL_COLUMN and DEFAULT_CONTROL_COLUMN in df.columns:
                control_col = DEFAULT_CONTROL_COLUMN
            else:
                num_cols = df.select_dtypes(include=[np.number]).columns
                control_col = num_cols[0] if len(num_cols) > 0 else df.columns[0]
                print(f"[CONTROLE-FALLBACK] run_pipeline : DEFAULT_CONTROL_COLUMN "
                      f"({DEFAULT_CONTROL_COLUMN!r}) introuvable, repli sur {control_col!r}.")
            mapping = {
                'control_col': control_col,
                'flux_mapping': {}
            }
        
        _requested_control = mapping.get('control_col')
        control_col = _requested_control
        if not control_col or control_col not in df.columns:
            num_cols = df.select_dtypes(include=[np.number]).columns
            if len(num_cols) > 0:
                control_col = num_cols[0]
            else:
                control_col = df.columns[0]
            print(f"[CONTROLE-FALLBACK] run_pipeline : controle demande "
                  f"({_requested_control!r}) introuvable, repli sur {control_col!r}.")
            
        df[control_col] = pd.to_numeric(df[control_col], errors='coerce')
        df = df.dropna(subset=[control_col]).reset_index(drop=True)
        control_series = df[control_col].values
        min_required_points = max(
            20,
            min(mode_cfg.get('min_len', 50), mode_cfg.get('w_size', 80)),
        )
        if len(control_series) < min_required_points:
            raise ValueError(
                f"Série trop courte : {len(control_series)} points valides. "
                f"Au moins {min_required_points} sont requis avec la configuration actuelle."
            )
        # v4.2.3 R9 : la progression est construite APRES les flux, par l'axe MC.
        progress = None
        n_pts = len(control_series)
    
        # Build fluxes
        flux_map = mapping.get('flux_mapping', {})
        for f_name, cols in flux_map.items():
            if isinstance(cols, list):
                valid_cols = [c for c in cols if c in df.columns]
                if valid_cols:
                    df[f_name] = df[valid_cols].mean(axis=1)
                    fluxes[f_name] = df[f_name].values.astype(float)
            else:
                if cols in df.columns:
                    fluxes[f_name] = df[cols].values.astype(float)
                
        if not fluxes:
            num_cols = [c for c in df.select_dtypes(include=[np.number]).columns if c != control_col][:50]
            for idx, col in enumerate(num_cols):
                fluxes[col] = df[col].values.astype(float)
    
        # v4.2.3 R3 : PAS de z-score global ici. La seule normalisation du
        # chemin d'analyse est le z-score par cohorte dans apply_complexity.
        # Les brutes sont conservees : fluxes_raw, jamais ecrase.
        fluxes_raw = {k: np.asarray(v, dtype=float).copy() for k, v in fluxes.items()}
        # Deux Z-scores côte à côte : intra-flux et référence contrôle.
        # Les flux bruts restent inchangés et sont aussi exportés dans le bloc.
        zscore_comparison = _build_dual_zscore_comparison(fluxes_raw, control_series, ddof=1)
        missing_rates = {}
        monotone_flags = {}
        global_flux_stats = {}
        for k, v in fluxes_raw.items():
            _arr = np.asarray(v, dtype=float)
            missing_rates[k] = float(np.mean(np.isnan(_arr))) if len(_arr) else 1.0
            _finite = _arr[np.isfinite(_arr)]
            _std = float(np.std(_finite)) if len(_finite) > 1 else 0.0
            global_flux_stats[k] = {'nanmean': float(np.nanmean(_arr)) if len(_finite) else np.nan,
                                    'nanstd': _std, 'n_valid': int(len(_finite)), 'n_total': int(len(_arr))}

            # Diagnostic descriptif; la fonction conserve l'ordre des observations.
            monotone_flags[k] = _monotone_axis_flag(_arr)
        # Le contrôle fait lui aussi partie des axes diagnostiqués. Clé réservée
        # pour ne pas le confondre avec un flux utilisateur du même nom.
        monotone_flags["__control__"] = _monotone_axis_flag(control_series)
        monotone_flags["__control__"]["name"] = str(control_col)
        monotone_flags["__control__"]["role"] = "control"
        # v4.2.3 R9 : axe MC unique, construit une fois, avant le scan.
        _mc_axis = _build_mc_progress_axis(control_series, fluxes_raw, mode_cfg)
        progress = np.asarray(_mc_axis['progress_pct'], dtype=float)
        n_pts = len(progress)
        q_params = _sample_q_params(mode_cfg)
        mode_cfg['q_params'] = q_params
            
        fluxes_ui = {}
        for k in list(fluxes.keys()):
            s = np.asarray(fluxes[k], dtype=float)
            # v4.2.6 : zéros et constantes conservés; normalisation indéfinie documentée.
            _finite = s[np.isfinite(s)]
            if len(_finite) == 0:
                fluxes_ui[k] = np.full_like(s, np.nan, dtype=float)
            else:
                s_min, s_max = float(np.min(_finite)), float(np.max(_finite))
                if s_max == s_min:
                    # Normalisation min-max indéfinie; conserver la série telle quelle.
                    fluxes_ui[k] = s.copy()
                else:
                    fluxes_ui[k] = np.clip(_safe_divide(s - s_min, s_max - s_min), 0.0, 1.0)
            
        meta_info = {
            'control_col': control_col,
            'aggressive_fluxes': mapping.get('aggressive_fluxes', list(fluxes.keys())[:2]),
            'active_keys': mapping.get('active_keys', list(fluxes.keys())[:2]),
            'reactive_keys': mapping.get('reactive_keys', list(fluxes.keys())[2:4])
        }
        
        if not fluxes:
            raise ValueError("Aucun flux analytique extrait. Vérifiez les colonnes de données.")
        
        if mapping:
            for k in ['aggressive_fluxes', 'active_keys', 'reactive_keys']:
                if k in mapping and mapping[k]:
                    meta_info[k] = mapping[k]

        flux_columns_raw = {}
        for k, v in fluxes.items():
            flux_columns_raw[k] = [v]

        if data_source == 'custom' and 'flux_mapping' in mapping:
            flux_map = mapping.get('flux_mapping', {})
            for f_name, cols in flux_map.items():
                if isinstance(cols, list):
                    valid_cols = [c for c in cols if c in df.columns]
                    if valid_cols:
                        flux_columns_raw[f_name] = [df[c].values.astype(float) for c in valid_cols]

        if mode_cfg.get('full_triangulation', False):
            print(
                "ATTENTION : triangulation synthétique activée. Les colonnes "
                "générées servent uniquement à une analyse de sensibilité."
            )
            rng = np.random.default_rng(mode_cfg.get('random_seed', RANDOM_SEED))
            for k, v in list(fluxes.items()):
                if k not in flux_columns_raw or len(flux_columns_raw[k]) <= 1:
                    col1 = v
                    col2 = np.clip(v + rng.normal(0, 0.05, len(v)), 0.0, 1.0)
                    col3 = np.clip(v + rng.normal(0, 0.05, len(v)), 0.0, 1.0)
                    flux_columns_raw[k] = [col1, col2, col3]

        # Optimisation Monte Carlo des paramètres de seuil (activée par défaut)
        threshold_optimization = None
        default_threshold = None
        default_scan_curve = None
    
        # Le flag de contrôle constant décrit la provenance de l'axe ; il ne
        # désactive aucune analyse. Sur un contrôle constant, l'axe MC repose sur
        # l'ordre chronologique et les seuils calculés sont explicitement exploratoires.
        _control_axis_degenerate = bool(_mc_axis.get('control_is_constant', False) or _mc_axis.get('status') == 'degenerate_control')
        default_threshold, default_scan_curve = scan_critical_threshold(fluxes, progress, mode_cfg)
    
        # Scan sur données brutes (colonnes numériques uniquement)
        raw_fluxes = {}
        for col in df.columns:
            if col != control_col and pd.api.types.is_numeric_dtype(df[col]):
                raw_fluxes[col] = df[col].values.astype(float)
    
        raw_default_threshold = None
        # v3.4 -- journal des replis de seuil (voir changelog en tete).
        # Chaque repli est imprime, journalise ET enregistre ici, pour
        # qu'aucun seuil de repli ne passe pour un seuil Monte Carlo.
        raw_optimization_diagnostics = None
        raw_threshold_source = 'none'
        threshold_warnings = []

        def _record_threshold_warning(msg):
            threshold_warnings.append(msg)
            print(f"⚠ {msg}")
            print(f"⚠ {msg}", file=sys.stderr)
            logging.warning(msg)

        raw_default_scan_curve = None
        raw_mc_threshold = None
        raw_mc_scan_curve = None
        raw_best_config = None
        raw_optimization_results = None
        _raw_fluxes_equivalent = _flux_dicts_exactly_equal(raw_fluxes, fluxes)
    
        if raw_fluxes:
            # Le scan brut reste actif ; control_is_constant signale son caractère exploratoire.
            if _raw_fluxes_equivalent:
                raw_default_threshold, raw_default_scan_curve = default_threshold, default_scan_curve
            else:
                raw_default_threshold, raw_default_scan_curve = scan_critical_threshold(raw_fluxes, progress, mode_cfg)

            # Optimisation Monte Carlo sur données brutes. Si les entrées sont
            # strictement identiques au mapping analytique, le résultat sera réutilisé
            # plus bas ; sinon le MC brut reste un diagnostic sans recalcul des 29
            # estimateurs, qui sont réservés au chemin analytique mappé.
            if mode_cfg.get('auto_optimize_threshold', True):
                n_iterations = int(mode_cfg.get('optimization_iterations', 50))
                _raw_mc_cfg = mode_cfg if _raw_fluxes_equivalent else dict(mode_cfg, mc_complexity_enabled=False)
                (raw_best_config, raw_mc_scan_curve, raw_optimization_results,
                 raw_optimization_diagnostics) = optimize_threshold_scan_parameters_monte_carlo(
                    raw_fluxes, progress, _raw_mc_cfg, n_iterations
                )
                if raw_best_config is not None:
                    raw_mc_threshold = raw_best_config['threshold']
                    raw_threshold_source = 'monte_carlo'
                else:
                    # v3.4 : ce cas etait SILENCIEUX en v3.3 (raw_mc_threshold
                    # restait None sans explication). Il est desormais alerte.
                    raw_threshold_source = 'default_fallback_mc_failed'
                    _record_threshold_warning(
                        "REPLI SEUIL (donnees brutes) : Monte Carlo sans "
                        "configuration valide ; seuil brut Monte Carlo absent, "
                        f"seuil brut par defaut conserve ({raw_default_threshold}). "
                        f"Diagnostics : {raw_optimization_diagnostics}.")
            else:
                raw_threshold_source = 'default_config'

        if mode_cfg.get('auto_optimize_threshold', True):
            n_iterations = int(mode_cfg.get('optimization_iterations', 50))  # paramètres par mode
            if _raw_fluxes_equivalent and raw_optimization_results is not None:
                best_config = raw_best_config
                best_scan_curve = raw_mc_scan_curve
                optimization_results = raw_optimization_results
                optimization_diagnostics = raw_optimization_diagnostics
            else:
                (best_config, best_scan_curve, optimization_results,
                 optimization_diagnostics) = optimize_threshold_scan_parameters_monte_carlo(
                    fluxes, progress, mode_cfg, n_iterations
                )
            threshold_optimization = {
                'best_config': best_config,
                'all_results': optimization_results,
                'n_iterations': n_iterations,
                'default_threshold': default_threshold,
                'default_scan_curve': default_scan_curve,
                'raw_default_threshold': raw_default_threshold,
                'raw_default_scan_curve': raw_default_scan_curve,
                'raw_mc_threshold': raw_mc_threshold,
                'raw_mc_scan_curve': raw_mc_scan_curve,
                'raw_best_config': raw_best_config,
                'optimization_diagnostics': optimization_diagnostics,
                'raw_optimization_diagnostics': raw_optimization_diagnostics,
                'mc_complexity': (optimization_diagnostics or {}).get('mc_complexity'),
                'raw_mc_complexity': (raw_optimization_diagnostics or {}).get('mc_complexity'),
                'raw_fluxes_reused': bool(_raw_fluxes_equivalent),
                'raw_threshold_source': raw_threshold_source,
                'scan_fast_fallback_log': list(SCAN_FAST_FALLBACK_LOG),
                'failure_log': list(FAILURE_LOG),
            }

            # Utiliser directement le meilleur scan lorsqu'il existe. Sinon, le
            # scan par défaut reste disponible et le pipeline ne s'arrête pas.
            # v3.4 : ce repli est JOURNALISE et MARQUE, pas seulement imprime.
            if best_config is not None:
                threshold_source = 'monte_carlo'
                main_threshold = best_config['threshold']
                scan_curve = best_scan_curve
                mode_cfg['loupe_candidates'] = int(best_config['n_candidates'])
                # v3.5.3 : facteur Theiler retenu (Niveau B) transmis à
                # toutes les phases aval via mode_cfg (copié ensuite).
                mode_cfg['theiler_factor'] = float(best_config.get('theiler_factor', mode_cfg.get('theiler_factor', THEILER_FACTOR_DEFAULT)))
                mode_cfg['theiler_mode'] = str(best_config.get('theiler_mode', mode_cfg.get('theiler_mode', THEILER_MODE_DEFAULT)))
                threshold_optimization['theiler'] = {
                    'factor': mode_cfg['theiler_factor'],
                    'mode': mode_cfg['theiler_mode'],
                    'source': str(mode_cfg.get('theiler_source', THEILER_SOURCE_DEFAULT)),
                    'b_score': best_config.get('b_score'),
                    'best_b_score': (optimization_diagnostics or {}).get('best_b_score'),
                    'best_b_theiler_factor': (optimization_diagnostics or {}).get('best_b_theiler_factor'),
                }
                # v4.2.3 R10 : pas de temoin 1001. Repere tire par le Monte Carlo
                # (second tirage, graine +1), jamais lu comme un seuil.
                _ref_rng = np.random.default_rng(int(mode_cfg.get('random_seed', RANDOM_SEED)) + 1)
                _ref_sampled = _sample_harmonic_guided(_ref_rng, n_pts, max(10, mode_cfg.get('w_size', 80)), float(mode_cfg.get('harmonic_prob', HARMONIC_PROB)))
                if _ref_sampled is not None:
                    _ref_w, _ref_grp, _ref_n, _ref_rule = _ref_sampled
                    mc_ref_threshold, mc_ref_curve = scan_critical_threshold(
                        fluxes, progress, mode_cfg, _ref_n, None, _ref_w, _ref_grp)
                else:
                    mc_ref_threshold, mc_ref_curve, _ref_n, _ref_rule = np.nan, [], None, None
                threshold_optimization['mc_reference_threshold'] = mc_ref_threshold
                threshold_optimization['mc_reference_curve'] = mc_ref_curve
                threshold_optimization['mc_reference_n_candidates'] = _ref_n
                threshold_optimization['mc_reference_rule'] = _ref_rule
                lo_b, hi_b = loupe_candidate_bounds(n_pts - best_config['w_size'] + 1)
                threshold_optimization['loupe_bounds'] = {'lo': lo_b, 'hi': hi_b}
            else:
                threshold_source = 'default_fallback_mc_failed'
                mode_cfg['theiler_factor'] = float(mode_cfg.get('theiler_factor', THEILER_FACTOR_DEFAULT))
                mode_cfg['theiler_mode'] = str(mode_cfg.get('theiler_mode', THEILER_MODE_DEFAULT))
                _record_threshold_warning(
                    "REPLI SEUIL (donnees traitees) : Optimisation Monte Carlo "
                    "sans configuration valide ; seuil par defaut utilise a la "
                    f"place du seuil Monte Carlo (defaut = {default_threshold}). "
                    f"Diagnostics : {optimization_diagnostics}. Ce seuil NE DOIT "
                    "PAS etre lu comme un seuil Monte Carlo.")
                main_threshold = default_threshold
                scan_curve = default_scan_curve
        else:
            # Choix explicite de configuration (pas un echec) : on le marque
            # quand meme, pour ne pas le confondre avec un seuil Monte Carlo.
            threshold_source = 'default_config'
            threshold_optimization = {
                'best_config': None,
                'default_threshold': default_threshold,
                'default_scan_curve': default_scan_curve,
                'raw_default_threshold': raw_default_threshold,
                'raw_default_scan_curve': raw_default_scan_curve,
                'raw_mc_threshold': raw_mc_threshold,
                'raw_mc_scan_curve': raw_mc_scan_curve,
                'raw_best_config': raw_best_config,
                'raw_threshold_source': raw_threshold_source,
                'raw_fluxes_reused': bool(_raw_fluxes_equivalent),
                'scan_fast_fallback_log': list(SCAN_FAST_FALLBACK_LOG),
                'failure_log': list(FAILURE_LOG),
            }
            main_threshold = default_threshold
            scan_curve = default_scan_curve
        threshold_optimization['threshold_source'] = threshold_source
        # Seuil par defaut lui-meme invalide (NaN) : pas de seuil utilisable.
        # On ne fabrique pas un seuil, on le signale comme erreur.
        if main_threshold is None or (isinstance(main_threshold, (float, np.floating)) and np.isnan(main_threshold)):
            if _control_axis_degenerate:
                _record_threshold_warning(
                    "CONTROLE CONSTANT : axe MC construit sur l'ordre chronologique ; "
                    "les scans et analyses sont conserves mais leurs seuils sont "
                    "exploratoires et non empiriques.")
            else:
                _record_threshold_warning(
                    "SEUIL INDISPONIBLE : ni le Monte Carlo ni le scan par defaut n'ont "
                    "produit de seuil valide (main_threshold = NaN). Les analyses "
                    "post-seuil seront ignorees et le diagnostic bruit sera "
                    "marque impossible.")
        threshold_optimization['warnings'] = list(threshold_warnings)
    
        # Compute Threshold Stability
        stability_report = None
        if mode == 'stable':
            window_scan = mode_cfg.get('window_scan', [50, 80, 100, 120, 150, 180, 220])
            stability_report = compute_threshold_stability(fluxes, progress, window_scan, mode_cfg)
        
        # Build Regime Signatures Landscape
        # 120 positions : permet au Step 3 (5 bins) d'avoir des sous-séries
        # assez longues pour estimer Hurst sans réduire artificiellement le nombre de bins.
        scan_points = np.linspace(progress.min(), progress.max(), 120)
        n_pts = len(progress)
        # Utiliser le w_size optimisé par Monte Carlo si disponible, sinon la valeur par défaut
        if mode_cfg.get('auto_optimize_threshold', True) and threshold_optimization and threshold_optimization.get('best_config'):
            w_size = threshold_optimization['best_config'].get('w_size', mode_cfg.get('w_size', 80))
            min_grp = threshold_optimization['best_config'].get('min_grp', mode_cfg.get('min_grp', 3))
        else:
            w_size = mode_cfg.get('w_size', 80)
            min_grp = mode_cfg.get('min_grp', 3)
        w_size = max(2, min(w_size, n_pts // 2))
        tol = max(3.0, (scan_points[1] - scan_points[0]) / 2.0)
    
        sort_idx = np.argsort(progress)
        prog_sorted = progress[sort_idx]
        flux_sorted = {k: v[sort_idx] for k, v in fluxes.items()}
    
        flux_sorted_multi = {}
        for k, col_arrs in flux_columns_raw.items():
            flux_sorted_multi[k] = [arr[sort_idx] for arr in col_arrs]
    
        window_data = []
        for i in range(n_pts - w_size + 1):
            window_data.append({
                'progress': float(np.mean(prog_sorted[i : i + w_size])),
                'fluxes': {k: flux_sorted[k][i : i + w_size] for k in fluxes.keys()},
                'fluxes_multi': {k: [arr[i : i + w_size] for arr in arrs] for k, arrs in flux_sorted_multi.items()}
            })
        
        rows = []
        n_est = mode_cfg.get('n_est', 1)
        boot = mode_cfg.get('boot', False)
    
        for P in scan_points:
            matching = [w for w in window_data if abs(w['progress'] - P) <= tol]
            if not matching:
                matching = [min(window_data, key=lambda w: abs(w['progress'] - P))]
            
            row = {'Progress': float(P), 'N_cohorts': len(matching)}
        
            # Ajuster min_len dynamiquement basé sur w_size pour éviter les estimateurs à 0
            dynamic_min_len = max(10, w_size // 2)
            mode_cfg_dynamic = mode_cfg.copy() if mode_cfg else {}
            mode_cfg_dynamic['min_len'] = dynamic_min_len
        
            for flux in fluxes.keys():
                has_multi = (flux in flux_sorted_multi and len(flux_sorted_multi[flux]) > 1)
                is_triangulation_active = mode_cfg.get('full_triangulation', False) and has_multi
            
                if is_triangulation_active:
                    num_cols = len(flux_sorted_multi[flux])
                    cols_data = []
                    for col_idx in range(num_cols):
                        if n_est == 1 or not boot:
                            combined_col = np.concatenate([w['fluxes_multi'][flux][col_idx] for w in matching])
                            ests = apply_complexity(combined_col, flux_name=flux, mode_cfg=mode_cfg_dynamic)
                            cols_data.append(ests)
                        else:
                            # Version séquentielle (désactivé parallélisation bootstrap pour éviter deadlocks)
                            rng = np.random.default_rng(42 + col_idx)
                            feat_vals = {nm: [] for nm in ESTIMATOR_NAMES}
                            for _boot_iter in range(n_est):
                                idx = rng.choice(len(matching), size=max(1, len(matching) // 2), replace=True)
                                sub_col = np.concatenate([matching[i]['fluxes_multi'][flux][col_idx] for i in idx])
                                ests = apply_complexity(sub_col, flux_name=flux, mode_cfg=mode_cfg_dynamic)
                                for k, v in ests.items():
                                    if not np.isnan(v):
                                        feat_vals[k].append(v)
                        
                            ests_boot = {}
                            for k, vals in feat_vals.items():
                                ests_boot[k] = float(np.mean(vals)) if vals else np.nan
                            cols_data.append(ests_boot)
                
                    for metric in ESTIMATOR_NAMES:
                        vals = [d[metric] for d in cols_data if not np.isnan(d.get(metric, np.nan))]
                        if vals:
                            vals = np.array(vals)
                            row[f"{flux}_{metric}_mean"] = float(np.mean(vals))
                            row[f"{flux}_{metric}_std"] = float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0
                        else:
                            row[f"{flux}_{metric}_mean"] = None
                            row[f"{flux}_{metric}_std"] = None
                else:
                    if n_est == 1 or not boot:
                        combined = np.concatenate([w['fluxes'][flux] for w in matching])
                        ests = apply_complexity(combined, flux_name=flux, mode_cfg=mode_cfg_dynamic)
                        for k, v in ests.items():
                            row[f"{flux}_{k}_mean"] = float(v) if not np.isnan(v) else None
                            row[f"{flux}_{k}_std"] = 0.0
                    else:
                        feat_vals = {nm: [] for nm in ESTIMATOR_NAMES}
                        rng = np.random.default_rng(42)
                    
                        for _boot_iter in range(n_est):
                            idx = rng.choice(len(matching), size=max(1, len(matching) // 2), replace=True)
                            sub = np.concatenate([matching[i]['fluxes'][flux] for i in idx])
                            ests = apply_complexity(sub, flux_name=flux, mode_cfg=mode_cfg_dynamic)
                            for k, v in ests.items():
                                if not np.isnan(v):
                                    feat_vals[k].append(v)
                                
                        for k, vals in feat_vals.items():
                            if vals:
                                row[f"{flux}_{k}_mean"] = float(np.mean(vals))
                                row[f"{flux}_{k}_std"] = float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0
                            else:
                                row[f"{flux}_{k}_mean"] = None
                                row[f"{flux}_{k}_std"] = None
                            
            rows.append(row)
        
        df_feat = pd.DataFrame(rows)
        feature_cols = [c for c in df_feat.columns if c not in ('Progress', 'N_cohorts') and not c.endswith('_std')]
    
        # Solve 4 Core Questions
        r = {}
        stat_test = mode_cfg.get('test', 'cohen_d')
        min_grp = mode_cfg.get('min_grp', 3)
    
        # Q1: Calme vs Chaos
        g_low = df_feat[df_feat['Progress'] < q_params['q1_low']]
        g_high = df_feat[df_feat['Progress'] > q_params['q1_high']]
        q1_scores = {}
        for col in feature_cols:
            v1 = g_low[col].dropna().values
            v2 = g_high[col].dropna().values
            s = separation_score(v1, v2, stat_test, min_grp)
            q1_scores[col] = float(s) if not np.isnan(s) else 0.0
        r["Q1_Calme_vs_Chaos"] = q1_scores
    
        # Q2: Tension at the Threshold
        q2_scores = {}
        if not np.isnan(main_threshold):
            marge = float(q_params['q2_margin'])  # v4.2.3 R11 : parametre Monte Carlo, pas 8 en dur
            g_low_q2 = df_feat[df_feat['Progress'].between(main_threshold - 2*marge, main_threshold - marge*0.3)]
            g_high_q2 = df_feat[df_feat['Progress'].between(main_threshold + marge*0.3, main_threshold + 2*marge)]
            for col in feature_cols:
                v1 = g_low_q2[col].dropna().values
                v2 = g_high_q2[col].dropna().values
                s = separation_score(v1, v2, stat_test, min_grp)
                q2_scores[col] = float(s) if not np.isnan(s) else 0.0
        else:
            for col in feature_cols:
                q2_scores[col] = 0.0
        r["Q2_Tension_Seuil"] = q2_scores
    
        # Q3: Aggressiveness
        q3_scores = {}
        aggressive_fluxes = meta_info.get('aggressive_fluxes', [])
        selected_cols = [c for c in feature_cols if any(f in c for f in aggressive_fluxes)]
        if not selected_cols or len(selected_cols) < len(feature_cols) // 2:
            # Si aucun flux agressif n'est défini ou si trop peu de colonnes correspondent,
            # utiliser toutes les colonnes pour Q3
            selected_cols = feature_cols
        for col in selected_cols:
            v1 = g_low[col].dropna().values
            v2 = g_high[col].dropna().values
            s = separation_score(v1, v2, stat_test, min_grp)
            q3_scores[col] = float(s) if not np.isnan(s) else 0.0
        r["Q3_Agressivite"] = q3_scores
    
        # Q4: Persistence
        q4_scores = {}
        q4_per_flux = {}
        # Ajuster half_w dynamiquement pour éviter les problèmes avec w_size petit
        # half_w doit être assez grand pour min_grp, mais laisser de la place pour la seconde moitié
        half_w = max(min_grp, min(w_size // 2, w_size - min_grp))
        n_windows_q4 = n_pts - w_size + 1
        if n_windows_q4 > 0 and half_w < w_size:
            for flux_name, flux_arr in flux_sorted.items():
                effects = []
                if n_windows_q4 > 500:
                    sample_ids = np.linspace(0, n_windows_q4 - 1, 500, dtype=int)
                else:
                    sample_ids = np.arange(n_windows_q4)
            
                for i in sample_ids:
                    first_half = flux_arr[i : i + half_w]
                    second_half = flux_arr[i + half_w : i + w_size]
                    if len(first_half) < min_grp or len(second_half) < min_grp:
                        continue
                    s_score = separation_score(first_half, second_half, stat_test, min_grp)
                    if not np.isnan(s_score):
                        effects.append(s_score)
                q4_per_flux[flux_name] = float(np.mean(effects)) if effects else 0.0
        else:
            for flux_name in fluxes.keys():
                q4_per_flux[flux_name] = 0.0
    
        for col in feature_cols:
            flux_name = next((flux for flux in fluxes.keys() if col.startswith(flux + "_")), col.split('_')[0])
            q4_scores[col] = q4_per_flux.get(flux_name, 0.0)
        r["Q4_Persistence"] = q4_scores
    
        # Q5: Active vs Reactive
        active_keys = meta_info.get('active_keys', [])
        reactive_keys = meta_info.get('reactive_keys', [])
        q5_scores = {}
    
        active_cols = [c for c in feature_cols if any(f in c for f in active_keys)]
        reactive_cols = [c for c in feature_cols if any(f in c for f in reactive_keys)]
    
        if active_cols and reactive_cols:
            act_avg = df_feat[active_cols].mean(axis=1).values
            react_avg = df_feat[reactive_cols].mean(axis=1).values
        
            for col in feature_cols:
                flux_name = next((flux for flux in fluxes.keys() if col.startswith(flux + "_")), col.split('_')[0])
            
                if flux_name in active_keys:
                    v1 = df_feat[col].values
                    v2 = react_avg
                    s = separation_score(v1, v2, stat_test, min_grp)
                    q5_scores[col] = float(s) if not np.isnan(s) else 0.0
                elif flux_name in reactive_keys:
                    v1 = df_feat[col].values
                    v2 = act_avg
                    s = separation_score(v1, v2, stat_test, min_grp)
                    q5_scores[col] = float(s) if not np.isnan(s) else 0.0
                else:
                    # Pour les flux ni actifs ni réactifs, utiliser la séparation vs moyenne globale
                    v1 = df_feat[col].values
                    v2 = (act_avg + react_avg) / 2.0
                    s = separation_score(v1, v2, stat_test, min_grp)
                    q5_scores[col] = float(s) if not np.isnan(s) else 0.0
        else:
            for col in feature_cols:
                q5_scores[col] = 0.0
            
        r["Q5_Active_Reactive"] = q5_scores
        r["Q5_Actif_Receptif"] = q5_scores
    
        # Q6 (v3.5.4, option A) : Actif vs Réceptif sur colonnes mises
        # à l'échelle (division par l'écart-type, sans centrage).
        # Q5 accepté tel quel (moyenne brute des 29) ; Q6 est la version
        # sans domination d'échelle, question séparée, jamais un
        # remplacement de Q5.
        q6_scores = _q6_scores(df_feat, feature_cols, fluxes, active_keys, reactive_keys, stat_test, min_grp)
        r["Q6_Active_Reactive_Scaled"] = q6_scores
        r["Q6_Actif_Receptif_Echelle"] = q6_scores
    
        # Top 3 Signatures per Question
        top_signatures = {}
        for q_name, scores in r.items():
            if q_name in ('Q5_Active_Reactive', 'Q6_Active_Reactive_Scaled'):
                continue
            sorted_sc = sorted(scores.items(), key=lambda x: x[1], reverse=True)
            top_signatures[q_name] = [
                {'feature': f.replace('_mean', ''), 'score': round(val, 3)}
                for f, val in sorted_sc[:3]
            ]
        
        # Post-Threshold Transition Order Analysis
        transition_analysis = {}
        if not np.isnan(main_threshold):
            all_flux_keys = list(fluxes.keys())
            
            post_threshold_df = df_feat[df_feat['Progress'] >= main_threshold]
            if len(post_threshold_df) < 3:
                post_threshold_df = df_feat[df_feat['Progress'] >= max(0.0, main_threshold - 10.0)]
            
            if len(post_threshold_df) >= 3:
                X = post_threshold_df['Progress'].values
                X_centered = np.asarray(X - np.mean(X), dtype=float)
                for metric in ESTIMATOR_NAMES:
                    transition_analysis[metric] = {}
                    cols = [f"{flux}_{metric}_mean" for flux in all_flux_keys if f"{flux}_{metric}_mean" in df_feat.columns]
                
                    fluxes_to_calc = {'Tous': cols}
                    for f_key in all_flux_keys:
                        col_name = f"{f_key}_{metric}_mean"
                        if col_name in df_feat.columns:
                            fluxes_to_calc[f_key] = [col_name]
                        
                    for flux_label, flux_cols in fluxes_to_calc.items():
                        if not flux_cols:
                            continue
                        
                        Y = np.asarray(post_threshold_df[flux_cols].mean(axis=1).values, dtype=float)
                        valid_mask = ~np.isnan(Y) & ~np.isnan(X_centered)
                        valid_X = X_centered[valid_mask]
                        valid_Y = Y[valid_mask]
                    
                        if len(valid_Y) < 3:
                            transition_analysis[metric][flux_label] = {
                                'status': 'insufficient_data',
                                'reason': 'Points insuffisants après seuil'
                            }
                            continue
                        
                        try:
                            coeffs = np.polyfit(valid_X, valid_Y, 2)
                            a = coeffs[0]
                            b = coeffs[1]
                            second_deriv = float(2.0 * a)
                            first_deriv = float(b)  # Dérivée première au point x=0 (X centré)
                        
                            if first_deriv > 1e-6:
                                order = "2nd"
                                sign = "positive"
                                interpretation = "Transition de 2nd ordre (Transition Douce : Complexité/signal en hausse post-seuil)."
                            elif first_deriv < -1e-6:
                                order = "1st"
                                sign = "negative"
                                interpretation = "Transition de 1er ordre (Transition Brutale : Chute du signal/complexité post-seuil, stabilisation)."
                            else:
                                order = "linear"
                                sign = "neutral"
                                interpretation = "Transition linéaire - Pas de pente notable post-seuil."
                            
                            transition_analysis[metric][flux_label] = {
                                'status': 'success',
                                'first_derivative': first_deriv,
                                'second_derivative': second_deriv,
                                'sign': sign,
                                'order': order,
                                'interpretation': interpretation,
                                'points_count': len(X)
                            }
                        except Exception as poly_err:
                            transition_analysis[metric][flux_label] = {
                                'status': 'error',
                                'reason': str(poly_err)
                            }

                    if not transition_analysis[metric]:
                        del transition_analysis[metric]

            # ------------------------------------------------------------
            # v3.4 -- F1/F2 AVANT seuil (pre), en miroir de l'apres-seuil (post).
            # Methode IDENTIQUE au post : polyfit degre 2 sur Progress centree
            # (X - moyenne(X) du segment), F1 = coefficient lineaire (pente au
            # centre du segment), F2 = 2 * coefficient quadratique. Les champs
            # post existants (first_derivative, second_derivative, sign, order,
            # interpretation, points_count) sont INCHANGES ; on ajoute les
            # champs *_pre, les fenetres utilisees, et les ecarts post-pre.
            # Segment pre primaire : Progress < seuil (disjoint du post >=).
            # Si < 3 points, elargissement miroir du post : Progress <
            # min(100, seuil + 10), avec window_expanded_pre = True. Si encore
            # < 3 points, status_pre = 'insufficient_data' (explicite).
            pre_threshold_df = df_feat[df_feat['Progress'] < main_threshold]
            pre_expanded = False
            if len(pre_threshold_df) < 3:
                pre_threshold_df = df_feat[df_feat['Progress'] < min(100.0, main_threshold + 10.0)]
                pre_expanded = True
            if len(pre_threshold_df) >= 3:
                X_pre = pre_threshold_df['Progress'].values
                X_pre_centered = np.asarray(X_pre - np.mean(X_pre), dtype=float)
                for metric in ESTIMATOR_NAMES:
                    cols = [f"{flux}_{metric}_mean" for flux in all_flux_keys if f"{flux}_{metric}_mean" in df_feat.columns]
                    fluxes_to_calc_pre = {'Tous': cols}
                    for f_key in all_flux_keys:
                        col_name = f"{f_key}_{metric}_mean"
                        if col_name in df_feat.columns:
                            fluxes_to_calc_pre[f_key] = [col_name]
                    for flux_label, flux_cols in fluxes_to_calc_pre.items():
                        if not flux_cols:
                            continue
                        Y_pre = np.asarray(pre_threshold_df[flux_cols].mean(axis=1).values, dtype=float)
                        valid_mask_pre = ~np.isnan(Y_pre) & ~np.isnan(X_pre_centered)
                        valid_X_pre = X_pre_centered[valid_mask_pre]
                        valid_Y_pre = Y_pre[valid_mask_pre]
                        entry = transition_analysis.setdefault(metric, {}).setdefault(flux_label, {})
                        entry['window_pre'] = [float(np.min(X_pre)), float(np.max(X_pre))]
                        entry['window_expanded_pre'] = bool(pre_expanded)
                        if len(valid_Y_pre) < 3:
                            entry['status_pre'] = 'insufficient_data'
                            entry['reason_pre'] = 'Points insuffisants avant seuil'
                            continue
                        try:
                            coeffs_pre = np.polyfit(valid_X_pre, valid_Y_pre, 2)
                            a_pre = coeffs_pre[0]
                            b_pre = coeffs_pre[1]
                            second_pre = float(2.0 * a_pre)
                            first_pre = float(b_pre)
                            if first_pre > 1e-6:
                                order_pre = "2nd"
                                sign_pre = "positive"
                                interpretation_pre = "Transition de 2nd ordre AVANT seuil (signal en hausse avant seuil)."
                            elif first_pre < -1e-6:
                                order_pre = "1st"
                                sign_pre = "negative"
                                interpretation_pre = "Transition de 1er ordre AVANT seuil (chute du signal avant seuil)."
                            else:
                                order_pre = "linear"
                                sign_pre = "neutral"
                                interpretation_pre = "Transition lineaire AVANT seuil - Pas de pente notable avant seuil."
                            entry['status_pre'] = 'success'
                            entry['first_derivative_pre'] = first_pre
                            entry['second_derivative_pre'] = second_pre
                            entry['sign_pre'] = sign_pre
                            entry['order_pre'] = order_pre
                            entry['interpretation_pre'] = interpretation_pre
                            entry['points_count_pre'] = len(X_pre)
                            # Ecarts post - pre, uniquement si les deux cotes
                            # ont reussi (sinon None, explicite, pas 0).
                            if entry.get('status') == 'success':
                                entry['delta_first_derivative'] = float(entry['first_derivative'] - first_pre)
                                entry['delta_second_derivative'] = float(entry['second_derivative'] - second_pre)
                                entry['sign_change'] = bool(entry['sign'] != sign_pre)
                            else:
                                entry['delta_first_derivative'] = None
                                entry['delta_second_derivative'] = None
                                entry['sign_change'] = None
                        except Exception as poly_err_pre:
                            entry['status_pre'] = 'error'
                            entry['reason_pre'] = str(poly_err_pre)
            else:
                # Pre insuffisant meme apres elargissement : on le consigne
                # pour chaque metrique/flux deja present en post.
                for _metric, _fluxes in list(transition_analysis.items()):
                    for _label, _entry in _fluxes.items():
                        _entry['status_pre'] = 'insufficient_data'
                        _entry['reason_pre'] = 'Points insuffisants avant seuil, meme apres elargissement'
                        _entry['window_expanded_pre'] = bool(pre_expanded)

        # Noise Diagnostic
        try:
            # Le diagnostic bruit reste actif sur l'axe MC exploratoire si le
            # scan a fourni un seuil ; le flag de contrôle constant accompagne le résultat.
            # v4.2.3 R6 : seuil NaN -> diagnostic impossible, pas de valeur d'urgence.
            if main_threshold is None or (isinstance(main_threshold, float) and np.isnan(main_threshold)):
                _record_threshold_warning(
                    "SEUIL NaN : diagnostic bruit marque impossible, aucun calcul sur un faux seuil.")
                noise_diag_res = {
                    'is_variance_proxy': False, 'noise_col': None,
                    'opt_threshold': np.nan, 'status': 'impossible',
                    'summary_text': 'Seuil critique indisponible : diagnostic bruit impossible.',
                    'diagnostic_label': 'Diagnostic bruit impossible',
                    'reason': 'invalid_threshold'
                }
            else:
                opt_thresh_val = float(main_threshold)
                noise_diag_res = compute_noise_diagnostic(df, progress, fluxes, opt_thresh_val, active_keys, reactive_keys, df_feat=df_feat)
        except Exception as diag_err:
            fallback_col = list(fluxes.keys())[-1] if (fluxes and len(fluxes) > 0) else "Bruit"
            noise_diag_res = {
                'is_variance_proxy': False,
                'noise_col': fallback_col,
                'opt_threshold': main_threshold if not np.isnan(main_threshold) else np.nan,
                'status': 'impossible',
                'estimator_four_tests': compute_estimator_four_test_control(df_feat, fluxes, main_threshold, ESTIMATOR_NAMES),
                'summary_text': f"Erreur de calcul du diagnostic bruit: {str(diag_err)}",
                'diagnostic_label': "❌ Erreur de Diagnostic",
                'error': str(diag_err),
                'step1': {'candidate_q5_score': 0, 'true_white_noise_q5_score': 0, 'ratio': 0, 'interpretation': f"Erreur: {str(diag_err)}"},
                'step2': {'corr_before_threshold': 0, 'corr_after_threshold': 0, 'delta_corr': 0, 'interpretation': "Non disponible"},
                'step3': {'hurst_by_bin': [], 'interpretation': "Non disponible"},
                'step4': {'spectral_slope_before': 0, 'spectral_slope_after': 0, 'psd_chart': [], 'interpretation': "Non disponible"}
            }

        # Package results - remplacer NaN par None pour les données manquantes
        landscape_data = df_feat.where(pd.notnull(df_feat), None).to_dict(orient='records')
    
        distribution_samples = []
        sample_indices = np.linspace(0, len(df)-1, min(200, len(df)), dtype=int)
        for idx in sample_indices:
            record = {
                'progress': float(progress[idx]),
            }
            for flux_name, val_arr in fluxes_ui.items():
                record[flux_name] = float(val_arr[idx]) if np.isfinite(val_arr[idx]) else None
                _z_entry = zscore_comparison['fluxes'].get(flux_name, {})
                _z_intra = _z_entry.get('zscore_intra', [])
                _z_ctrl = _z_entry.get('zscore_control', [])
                record[f'{flux_name}__zscore_intra'] = _z_intra[idx] if idx < len(_z_intra) else None
                record[f'{flux_name}__zscore_control'] = _z_ctrl[idx] if idx < len(_z_ctrl) else None
            distribution_samples.append(record)
    
        # v4.2.3 R3 : diagnostic de normalisation SUPPRIME. L'ancien comparait
        # z-score seul contre min-max+z-score, mais les deux branches repassaient
        # par le z-score d'apply_complexity : il ne testait pas ce qu'il
        # pretendait tester. Pas de test trompeur a la place d'un test corrige.
        norm_diagnostic = {'status': 'removed_v423', 'reason': 'double_normalization_flawed'}
        # Calculer csd_ranking à partir du diagnostic de bruit
        csd_ranking = []
        if noise_diag_res and 'all_flux_diagnostics' in noise_diag_res:
            for diag in noise_diag_res['all_flux_diagnostics']:
                flux_name = diag['flux_name']
                variance_proxy_score = diag.get('variance_proxy_score', 0.0)
                csd_ranking.append((flux_name, float(variance_proxy_score)))
            # Trier par score décroissant
            csd_ranking.sort(key=lambda x: x[1], reverse=True)

        # v4.2.3 R11 : regroupement du paysage par classe, des le debut.
        _landscape_by_class = {}
        for _cls, _names in ESTIMATOR_CLASSES.items():
            _cols = [c for c in feature_cols if any(c == f"{_f}_{_m}_mean" or c.startswith(f"{_f}_{_m}_") for _f in fluxes.keys() for _m in _names)]
            _landscape_by_class[_cls] = _cols
        output = {
            'success': True,
            'mc_axis': {'progress_pct': [float(x) for x in progress], 'selected_path_id': _mc_axis.get('selected_path_id'),
                        'salience_score': _mc_axis.get('salience_score'),  'status': _mc_axis.get('status'),
                        'reason': _mc_axis.get('reason'),
                        'interpretation': ('chronological_order_mc_axis_not_empirical_control_rank' if _control_axis_degenerate else 'control_rank_mc_axis'),
                        'control_is_constant': bool(_mc_axis.get('control_is_constant', False)),
                        'threshold_status': (('exploratory_non_empirical' if main_threshold is not None and np.isfinite(main_threshold) else 'unavailable_non_empirical') if _control_axis_degenerate else ('available' if main_threshold is not None and np.isfinite(main_threshold) else 'unavailable')),
                        'axis_kind': _mc_axis.get('axis_kind'),
                        'ci_low': [float(x) if np.isfinite(x) else None for x in _mc_axis.get('ci_low', np.full(len(progress), np.nan))],
                        'ci_high': [float(x) if np.isfinite(x) else None for x in _mc_axis.get('ci_high', np.full(len(progress), np.nan))],
                        'n_paths': _mc_axis.get('n_paths'), 'harmonic_prob': _mc_axis.get('harmonic_prob'),
                        'seed': _mc_axis.get('seed'), 'y_ref': _mc_axis.get('y_ref')},
            'missing_rates': missing_rates,
            'monotone_flags': monotone_flags,
            'global_flux_stats': global_flux_stats,
            'zscore_comparison': zscore_comparison,
            'q_params': q_params,
            'parameter_overrides': parameter_overrides,
            'estimator_classes': ESTIMATOR_CLASSES,
            'estimator_profile': mode_cfg.get('estimator_profile', 'all'),
            'estimators_computed': (list(CORE_METRICS) if mode_cfg.get('estimator_profile', 'all') == 'core' else list(ESTIMATOR_NAMES)),
            'estimators_skipped_by_profile': (list(EXTRA_ESTIMATOR_NAMES) if mode_cfg.get('estimator_profile', 'all') == 'core' else []),
            'landscape_by_class': _landscape_by_class,
            'metadata': {
                'domain': data_source,
                'control_label': meta_info.get('control_col', 'Progression axis'),
                'mode': mode,
                'stat_test': stat_test,
                'w_size': w_size,
                'n_pts': n_pts,
                            'opt_threshold': main_threshold,
                'threshold_source': threshold_source,
                'threshold_status': (('exploratory_non_empirical' if main_threshold is not None and np.isfinite(main_threshold) else 'unavailable_non_empirical') if _control_axis_degenerate else ('available' if main_threshold is not None and np.isfinite(main_threshold) else 'unavailable')),
                'control_is_constant': bool(_control_axis_degenerate),
                'threshold_interpretation': ('exploratory_non_empirical_chronological_order' if _control_axis_degenerate else 'control_rank_empirical'),
                'threshold_warnings': list(threshold_warnings),
                'stability_report': stability_report,
                'threshold_optimization': threshold_optimization,
                'random_seed': mode_cfg.get('random_seed', RANDOM_SEED)
            },
            'landscape': landscape_data,
            'distribution_samples': distribution_samples,
            'scan_curve': scan_curve,
            'scores': r,
            'top_signatures': top_signatures,
            'noise_diagnostic': noise_diag_res,
            'estimator_four_tests': (noise_diag_res or {}).get('estimator_four_tests', {}),
            # Analyse post-seuil conservée au niveau racine : elle est consommée
            # par les visualisations et disponible dans les exports JSON.
            'transition_analysis': transition_analysis,
            'normalization_diagnostic': norm_diagnostic,
            'csd_ranking': csd_ranking,
        }
    
        return output, df_feat, fluxes, fluxes_ui

    # v4.2.3 R11 : ESTIMATOR_CLASSES est defini en tete, une seule fois.


    def _json_number(value, ndigits=6):
        try:
            value = float(value)
        except (TypeError, ValueError):
            return None
        if not np.isfinite(value):
            return None
        return round(value, ndigits)


    def _median_finite(values):
        arr = np.asarray(list(values), dtype=float).reshape(-1)
        arr = arr[np.isfinite(arr)]
        if arr.size == 0:
            return None, 0
        return float(np.median(arr)), int(arr.size)


    def _estimator_mean_columns(landscape, estimator_name):
        suffix = f"_{estimator_name}_mean"
        return [c for c in landscape.columns if str(c).endswith(suffix)]


    def _column_finite(landscape, column):
        series = pd.to_numeric(landscape[column], errors="coerce").to_numpy(dtype=float)
        return series[np.isfinite(series)]


    Q_SCORE_MEANING = {
        "Q1_Calme_vs_Chaos": (
            "Taille d'effet entre progression basse et haute, une colonne flux x estimateur. "
            "Ce n'est pas un test de chaos."
        ),
        "Q2_Tension_Seuil": (
            "Meme taille d'effet dans une marge avant le seuil contre une marge apres."
        ),
        "Q3_Agressivite": (
            "Meme comparaison que Q1 restreinte aux flux agressifs ; peut recopier Q1 si couverture faible."
        ),
        "Q4_Persistence": (
            "Separation intra-fenetre du flux brut, recopiee sur les colonnes d'estimateurs. Ce n'est pas Hurst."
        ),
        "Q5_Actif_Receptif": (
            "Separation actifs / receptifs sur moyennes brutes. 0 si etiquettes absentes."
        ),
        "Q6_Actif_Receptif_Echelle": (
            "Q5 apres division par l'ecart-type sans centrage. Ne remplace pas Q5."
        ),
    }


    def _scores_are_identical(left, right):
        if not isinstance(left, dict) or not isinstance(right, dict):
            return None
        if set(left) != set(right):
            return False
        for key in left:
            try:
                a = float(left[key])
                b = float(right[key])
            except (TypeError, ValueError):
                if left[key] != right[key]:
                    return False
                continue
            a_ok, b_ok = np.isfinite(a), np.isfinite(b)
            if a_ok != b_ok or (a_ok and a != b):
                return False
        return True


    def _empty_holographic(reason, n_samples=None):
        return {
            "version": VERSION_MASTER,
            "status": "insufficient_dimension_data",
            "reason": reason,
            "enters_threshold_score": False,
            "q_numeric_scores_modified": False,
            "n_samples": n_samples,
            "D_vector": {"d_sat": None, "d_crit": None, "d_div": None, "d_null": None},
            "spectral_width_delta": None,
            "Delta_tension": None,
            "dominant_regime": "indeterminate",
            "regime_is_physical_call": False,
            "regime_evidence": [reason],
            "interpretation": "Aucun regime : pas de mediane geometrique exploitable, aucun repli invente.",
            "falsification_vs_null": {
                "status": "unavailable",
                "compared": "d_crit geometrique vs SpectralDimension",
                "is_significant_nonlinearity": None,
                "delta_vs_null": None,
                "threshold": 0.5,
                "reason": "comparaison impossible sans les deux dimensions",
            },
            "geometric_layer": {"axes": {}, "T_log_by_estimator": {}, "T_log_class_median": {}},
            "tension_gap_diagnostics": {"status": "unavailable", "reason": "pas de mediane geometrique", "tension_gap_E": None, "voie1_blind_risk": None, "proof_status": "heuristique, pas une preuve"},
            "relative_layer": {
                "method": "cross_estimator_z_of_medians",
                "note": "z calcule sur les 29 medianes brutes ; jamais injecte dans T_log",
                "z_by_estimator": {},
                "class_z_median": {},
                "class_raw_median_all_members": {},
                "cohen_between_classes": {},
            },
            "per_estimator": {},
            "q_glossary": dict(Q_SCORE_MEANING),
            "q3_identical_to_q1": None,
        }



    # v5.5 - Observations 4 domaines (finance, PM2.5, tsunami, soleil/social).
    # Le signe seul echoue : Higuchi borne 1-2 ne peut jamais donner divergence,
    # Levina sur bruit blanc donne toujours divergence (finance rendements).
    # L'ecart E = d_div - d_sat est plus stable que le signe sur 3 generations finance,
    # tsunami, et PM2.5 (direction). Voie1 (Higuchi seul) est aveugle 4 fois sur 4.
    # Seuils 1.0, 1.2, 3.0, 5.5 = conventions de lecture, pas theoremes, pas preuves.
    # Preuve totale impossible theoriquement : on ajoute des diagnostics, pas une preuve.

    # v5.5.2 - Trio triangulation choisissable par l'utilisateur.
    # Defaut : 1 par ancre, pour que l'ecart ait un sens.
    #   sat = Higuchi (micro, borne 1-2, aveugle en divergence)
    #   crit = InformationD1 (transition, sensible a la concentration)
    #   div = LevinaBickel (ouverture, sensible au bruit / plongement)
    # L'utilisateur peut choisir n'importe quel trio de 3 parmi les 29, par CLI
    #   --triangulation "Higuchi,InformationD1,LevinaBickel"
    # ou par parametre triangulation_estimators=[...] en appel direct.
    # Regle : trio equilibre = 1 sat + 1 crit + 1 div. Sinon warning, ecart = max-min.
    # Presets proposes, tous 1 par classe :
    DEFAULT_TRIANGULATION = ["Higuchi", "InformationD1", "LevinaBickel"]
    TRIANGULATION_PRESETS = {
        "default": ["Higuchi", "InformationD1", "LevinaBickel"],
        "robust": ["DFA", "CorrelationD2", "PCAIntrinsic"],
        "noise_robust": ["DFA", "InformationD1", "PCAIntrinsic"],
        "fast": ["Higuchi", "InformationD1", "KolmogorovLZ"],
        "saturation_focus": ["Higuchi", "DFA", "Katz"],
        "divergence_focus": ["LevinaBickel", "PCAIntrinsic", "MFA"],
    }
    def _resolve_triangulation(triangulation_estimators=None):
        # Retourne (trio_list, preset_name_or_custom, warnings, is_default)
        if triangulation_estimators is None:
            return list(DEFAULT_TRIANGULATION), "default", [], True
        if isinstance(triangulation_estimators, str):
            # "default", "robust", ou "A,B,C"
            s = triangulation_estimators.strip()
            if s in TRIANGULATION_PRESETS:
                return list(TRIANGULATION_PRESETS[s]), s, [], False
            parts = [x.strip() for x in s.split(",") if x.strip()]
            triangulation_estimators = parts
        if not isinstance(triangulation_estimators, (list, tuple)):
            return list(DEFAULT_TRIANGULATION), "default", ["trio invalide (pas une liste), repli defaut"], True
        trio = [str(x).strip() for x in triangulation_estimators if str(x).strip()]
        warns = []
        if len(trio) != 3:
            warns.append(f"trio doit avoir exactement 3 estimateurs, recu {len(trio)}, repli defaut {DEFAULT_TRIANGULATION}")
            return list(DEFAULT_TRIANGULATION), "default", warns, True
        if len(set(trio)) != 3:
            warns.append(f"trio doit avoir 3 noms distincts, recu {trio}, repli defaut")
            return list(DEFAULT_TRIANGULATION), "default", warns, True
        # Verifier existence parmi les 29 (ESTIMATOR_NAMES definit plus haut, sinon via ESTIMATOR_CLASSES)
        try:
            _all29 = [n for _cls in ESTIMATOR_CLASSES.values() for n in _cls]
        except Exception:
            _all29 = []
        for nm in trio:
            if _all29 and nm not in _all29:
                warns.append(f"estimateur '{nm}' inconnu parmi les 29, repli defaut")
                return list(DEFAULT_TRIANGULATION), "default", warns, True
        # Preset reconnu ?
        preset = "custom"
        for k, v in TRIANGULATION_PRESETS.items():
            if trio == v:
                preset = k
                break
        # Equilibre 1 par classe ?
        try:
            classes = [estimator_class(nm) for nm in trio]
        except Exception:
            classes = []
        if sorted(classes) != sorted(["saturation", "criticality", "divergence"]):
            warns.append(f"trio non equilibre {list(zip(trio, classes))} : ideal = 1 sat + 1 crit + 1 div. Ecart trio = max-min, moins interpretable que div-sat.")
        return trio, preset, warns, False

    def _tension_gap_diagnostics(d_sat, d_crit, d_div, raw_medians, n_eff, control_col, triangulation_estimators=None):
        delta = (float(d_div) - float(d_sat)) if (d_sat is not None and d_div is not None) else None
        hig = raw_medians.get("Higuchi") if isinstance(raw_medians, dict) else None
        # Voie1 aveugle : Higuchi dit saturation (<2) alors que l'ecart dit tension large (>3)
        voie1_blind = bool(hig is not None and float(hig) < 2.0 and delta is not None and delta > 3.0)
        # Desaccord signe : sat <4 et div >4 -> pas un seul signe, un spectre
        sign_disagreement = bool(d_sat is not None and d_div is not None and float(d_sat) < 4.0 and float(d_div) > 4.0)
        # T_log ecart : (d_div-d_sat)*ln(n) = T_div - T_sat, meme info que delta mais en T_log
        log_n = float(__import__("numpy").log(n_eff)) if (n_eff is not None and n_eff > 1) else None
        t_gap = (delta * log_n) if (delta is not None and log_n is not None) else None
        # --- v5.5.2 : trio triangulation, separe de la mediane 29 ---
        _trio, _trio_preset, _trio_warns, _trio_is_default = _resolve_triangulation(triangulation_estimators)
        _trio_vals = {}
        try:
            for _nm in _trio:
                _v = raw_medians.get(_nm) if isinstance(raw_medians, dict) else None
                _trio_vals[_nm] = _json_number(_v)
        except Exception:
            _trio_vals = {nm: None for nm in _trio}
        # Identifier sat / crit / div dans le trio par classe
        _trio_by_class = {}
        try:
            for _nm in _trio:
                _trio_by_class[estimator_class(_nm)] = _nm
        except Exception:
            pass
        _trio_sat_nm = _trio_by_class.get("saturation")
        _trio_crit_nm = _trio_by_class.get("criticality")
        _trio_div_nm = _trio_by_class.get("divergence")
        _trio_sat = raw_medians.get(_trio_sat_nm) if (_trio_sat_nm and isinstance(raw_medians, dict)) else None
        _trio_crit = raw_medians.get(_trio_crit_nm) if (_trio_crit_nm and isinstance(raw_medians, dict)) else None
        _trio_div = raw_medians.get(_trio_div_nm) if (_trio_div_nm and isinstance(raw_medians, dict)) else None
        # Ecart trio : div-sat si trio equilibre, sinon max-min des 3 finis
        _trio_gap = None
        _trio_gap_mode = None
        try:
            import math as _math
            if _trio_sat is not None and _trio_div is not None and float(_trio_sat) == float(_trio_sat) and float(_trio_div) == float(_trio_div):
                # verifier finite
                if _math.isfinite(float(_trio_sat)) and _math.isfinite(float(_trio_div)):
                    _trio_gap = float(_trio_div) - float(_trio_sat)
                    _trio_gap_mode = "div-sat (trio equilibre)"
            if _trio_gap is None:
                _finite_trio = [float(raw_medians.get(nm)) for nm in _trio if isinstance(raw_medians, dict) and raw_medians.get(nm) is not None and _math.isfinite(float(raw_medians.get(nm)))]
                if len(_finite_trio) >= 2:
                    _trio_gap = float(max(_finite_trio) - min(_finite_trio))
                    _trio_gap_mode = "max-min (trio non equilibre)"
        except Exception:
            _trio_gap = None
            _trio_gap_mode = None
        _trio_t_gap = (_trio_gap * log_n) if (_trio_gap is not None and log_n is not None) else None
        _trio_vs_median_disagreement = None
        if delta is not None and _trio_gap is not None:
            # Desaccord si l'un dit divergence (gap>3) et l'autre non, ou direction opposee sur variation
            _trio_vs_median_disagreement = bool((delta > 3.0) != (_trio_gap > 3.0))
        warnings = list(_trio_warns)
        if hig is not None and float(hig) < 2.0 and d_div is not None and float(d_div) > 4.0:
            warnings.append("Higuchi borne 1-2 dit saturation, Levina dit divergence : ne pas moyenner, lire l'ecart. Signe seul insuffisant.")
        if hig is not None and float(hig) < 2.0:
            warnings.append("Higuchi/Katz/Petrosian bornes 1-2 : ne peuvent jamais donner divergence. Ne pas tester la divergence avec eux seuls.")
        if d_div is not None and float(d_div) > 8.0:
            warnings.append("Levina >8 : sensible au bruit / plongement m=10. Sur bruit blanc, Levina donne divergence meme au calme (finance V1). Verifier SNR / serie choisie (Price vs LogReturn).")
        if voie1_blind:
            warnings.append("Voie1 aveugle : Higuchi seul dit saturation alors que l'ecart >3. Voir Voie2 triangulation.")
        return {
            "tension_gap_E": _json_number(delta),
            "tension_gap_E_median_29": _json_number(delta),
            "tension_gap_E_note": "Median 29 : D_div mediane de 6 estimateurs divergence moins D_sat mediane de 8 saturation. Peut diluer Levina. Voir trio ci-dessous.",
            "triangulation": {
                "trio": _trio,
                "preset": _trio_preset,
                "is_default": _trio_is_default,
                "trio_values": _trio_vals,
                "trio_sat_estimator": _trio_sat_nm,
                "trio_crit_estimator": _trio_crit_nm,
                "trio_div_estimator": _trio_div_nm,
                "trio_sat_value": _json_number(_trio_sat),
                "trio_crit_value": _json_number(_trio_crit),
                "trio_div_value": _json_number(_trio_div),
                "trio_gap_E": _json_number(_trio_gap),
                "trio_gap_T_log": _json_number(_trio_t_gap),
                "trio_gap_mode": _trio_gap_mode,
                "trio_gap_formula": "trio_div - trio_sat si trio equilibre, sinon max-min des 3",
                "trio_vs_median_gap_disagreement_gap_gt_3": _trio_vs_median_disagreement,
                "trio_vs_median_note": "Si trio et mediane divergent sur gap>3, ne pas moyenner. Le trio dit ce que 3 estimateurs choisis voient, la mediane dit ce que 29 voient en mediane. Les deux sont vrais, a des echelles differentes.",
                "how_to_choose": "CLI --triangulation \"Higuchi,InformationD1,LevinaBickel\" ou --triangulation robust, ou parametre triangulation_estimators=[...] en appel direct. Presets : default, robust, noise_robust, fast, saturation_focus, divergence_focus, ou custom 3 noms parmi les 29.",
                "presets": TRIANGULATION_PRESETS,
            },
            "tension_gap_E_same_as_Delta": True,
            "tension_gap_T_log": _json_number(t_gap),
            "tension_gap_formula": "(d_div-d_sat)*ln(n) = T_div - T_sat",
            "tension_gap_primary_metric": "Ecart plus stable que signe seul sur finance V1-V3, tsunami, PM2.5 direction",
            "voie1_higuchi": _json_number(hig),
            "voie1_blind_risk": voie1_blind,
            "voie1_note": "Voie1 = 1 seul estimateur (Higuchi). Aveugle 4 fois sur 4 dans les tests figes finance/PM2.5/tsunami/soleil-social.",
            "sign_vs_gap_disagreement": sign_disagreement,
            "sign_note": "Si sat<4 et div>4, il n'y a pas un signe, il y a un spectre. Lire l'ecart, pas le signe seul.",
            "estimator_limits": {
                "Higuchi_Katz_Petrosian_Sevcik": "bornes 1-2, ne peuvent jamais donner divergence",
                "LevinaBickel": "sensible au bruit et au plongement delay m=10, sur bruit blanc donne divergence meme au calme",
                "InformationD1": "sur distribution concentree (1 pic viral), D1 tres bas, pas comparable a Higuchi",
            },
            "series_provenance": {
                "control_col": control_col,
                "n_samples": n_eff,
                "n_definition": "n = nombre de lignes du CSV, pas taille physique du systeme. Changer n change T_log magnitude, pas signe si d fixe.",
                "series_note": "Changer de serie (Price vs LogReturn, hauteur vs rendements) peut inverser le signe de T_log avec Levina. La serie choisie doit etre figee avant le test.",
                "log_base": "naturel, np.log",
                "formula": "(d-4)*log(n)",
            },
            "thresholds_provenance": {
                "note": "Seuils = conventions de lecture, pas theoremes, pas preuves. 1.0 arbitraire a echoue de 0.05 sur PM2.5 et 0.04 sur social. 2.0 justifie par finance V1-V3.",
                "regime_divergence": "d_div>=5.5 ou delta>3",
                "regime_criticality": "d_crit dans [3.5,4.5] ou delta dans [1.2,3]",
                "regime_saturation": "d_sat et d_div finis, aucune clause precedente",
                "falsification_vs_null_threshold": 0.5,
            },
            "proof_status": "heuristique, triangulation seulement, pas une preuve. Preuve totale impossible theoriquement. Ce diagnostic rend l'echec attribuable (CSV / pipeline / serie / seuil / coeur), il ne prouve pas le coeur.",
            "warnings": warnings,
        }

    def compute_holographic_tension_state(landscape, scores=None, n_samples=None, control_col=None, triangulation_estimators=None):
        """Lecture holographique v5.3 — deux couches, regime relatif au controle.

    Observateur / observe :
      control_col = axe choisi (observateur). Les flux restants = observes.
      Tout regime est etiquete "regime|control=COL" : ce n'est pas un fait
      absolu du CSV, c'est une coupe de l'hologramme.

    Couche geometrique (T_log) :
      mediane par classe sur DIMENSION_FOR_TLOG seulement.
      T_log(d) = (d - 4) * log(n) ; le z-score n'entre jamais dans T_log.
      T_log est un indicateur de coupe, pas l'hologramme entier.

    Null = cadre de mesure :
      SpectralDimension et signatures null = residu d'instrumentation /
      conventions (spectre, silicium, echelles imposees). Contrepoids pour
      falsifier, pas un d interchangeable avec sat/crit/div pour T_log.
      Les 3 ancres cartographient la tension micro↔macro.

    Couche relative :
      z croise des 29 medianes + Cohen-d entre classes.
      KolmogorovLZ, PermutationEntropy, Hurst, etc. restent ici.

    Aucune constante de repli. Classe vide = composante absente.
    N'entre pas dans le score du seuil. Ne modifie pas Q1-Q6.
    """
        if landscape is None or not isinstance(landscape, pd.DataFrame) or landscape.empty:
            empty = _empty_holographic("landscape_empty", n_samples)
            empty["control_col"] = control_col
            empty["dominant_regime_relative"] = (
                f"indeterminate|control={control_col}" if control_col else "indeterminate"
            )
            empty["null_role"] = "measurement_frame_not_interchangeable_d"
            return empty

        try:
            n_eff = float(n_samples) if n_samples is not None else None
            if n_eff is not None and (not np.isfinite(n_eff) or n_eff <= 1.0):
                n_eff = None
        except (TypeError, ValueError):
            n_eff = None

        # --- mediane brute par estimateur (voix egale) ---
        per_estimator = {}
        raw_medians = {}
        for name in ESTIMATOR_NAMES:
            columns = _estimator_mean_columns(landscape, name)
            pooled = []
            for column in columns:
                finite = _column_finite(landscape, column)
                med, n_fin = _median_finite(finite)
                if n_fin:
                    pooled.append(med)
            est_med, n_flux = _median_finite(pooled)
            raw_medians[name] = est_med
            per_estimator[name] = {
                "raw_median": _json_number(est_med),
                "n_fluxes_used": int(n_flux),
                "n_columns": int(len(columns)),
                "estimator_class": estimator_class(name),
                "enters_geometric_D": name in set(
                    n for names in DIMENSION_FOR_TLOG.values() for n in names
                ) and est_med is not None,
                "non_dimension_reason": NON_DIMENSION_REASON.get(name),
            }

        # --- couche geometrique ---
        geometric_axes = {}
        class_value = {}
        for cls, members in DIMENSION_FOR_TLOG.items():
            used, missing, votes = [], [], []
            for name in members:
                med = raw_medians.get(name)
                if med is None:
                    missing.append(name)
                else:
                    used.append(name)
                    votes.append(med)
            dim_med, _n = _median_finite(votes)
            class_value[cls] = dim_med
            geometric_axes[cls] = {
                "dimension_median": _json_number(dim_med),
                "n_dimension_estimators_used": int(len(used)),
                "estimators_used": used,
                "estimators_without_finite_values": missing,
                "class_members_excluded_from_geometric": [
                    n for n in ESTIMATOR_CLASSES[cls] if n not in members
                ],
            }

        d_sat = class_value.get("saturation")
        d_crit = class_value.get("criticality")
        d_div = class_value.get("divergence")
        d_null = class_value.get("null_reference")
        delta = (float(d_div) - float(d_sat)) if (d_sat is not None and d_div is not None) else None

        evidence = []
        if d_div is not None and d_div >= 5.5:
            evidence.append("d_div>=5.5")
        if delta is not None and delta > 3.0:
            evidence.append("delta>3")
        divergence_hit = bool(evidence)
        criticality_hit = False
        if not divergence_hit:
            if d_crit is not None and 3.5 <= d_crit <= 4.5:
                evidence.append("d_crit_in_[3.5,4.5]")
                criticality_hit = True
            if delta is not None and 1.2 <= delta <= 3.0:
                evidence.append("delta_in_[1.2,3.0]")
                criticality_hit = True
        if divergence_hit:
            regime = "divergence"
            _ctrl = f" sous controle {control_col!r}" if control_col else ""
            interpretation = (
                f"Ouverture du spectre (divergence){_ctrl} : d_div ou Delta geometrique "
                "depassent le seuil de lecture. Ce n'est pas un fait absolu hors axe ; "
                "c'est la tension des 3 ancres sur cette coupe observateur/observe. "
                "Aucun estimateur manquant n'a ete remplace."
            )
        elif criticality_hit:
            regime = "criticality"
            _ctrl = f" sous controle {control_col!r}" if control_col else ""
            interpretation = (
                f"Transition (criticite){_ctrl} : d_crit dans [3.5, 4.5] ou Delta dans [1.2, 3] "
                "sur la couche geometrique. Etiquette de coupe, pas convergence forcee des 29."
            )
        elif d_sat is not None and d_div is not None:
            regime = "saturation"
            evidence.append("residual_saturation_both_ends_finite")
            _ctrl = f" sous controle {control_col!r}" if control_col else ""
            interpretation = (
                f"Confinement (saturation){_ctrl} : d_sat et d_div finis, aucune clause "
                "de divergence/criticite. Pas un regime par defaut si donnees absentes."
            )
        else:
            regime = "indeterminate"
            missing = [name for name, value in (
                ("d_sat", d_sat), ("d_crit", d_crit), ("d_div", d_div), ("d_null", d_null)
            ) if value is None]
            evidence.append("missing:" + ",".join(missing))
            interpretation = (
                "Aucun regime : indeterminate = absence d'appel, pas un quatrieme regime invente."
            )

        # T_log par estimateur geometrique
        tlog_by_est = {}
        tlog_class = {}
        log_n = float(np.log(n_eff)) if n_eff is not None else None
        for name, med in raw_medians.items():
            if med is None or name not in set(n for names in DIMENSION_FOR_TLOG.values() for n in names):
                continue
            if log_n is None:
                tlog_by_est[name] = {
                    "d": _json_number(med),
                    "T_log": None,
                    "reason": "n_samples manquant ou <= 1",
                }
            else:
                tlog_by_est[name] = {
                    "d": _json_number(med),
                    "T_log": _json_number((float(med) - 4.0) * log_n),
                    "n": n_eff,
                    "formula": "(d-4)*log(n)",
                }
        for cls, members in DIMENSION_FOR_TLOG.items():
            vals = []
            for name in members:
                entry = tlog_by_est.get(name) or {}
                tl = entry.get("T_log")
                if tl is not None:
                    vals.append(tl)
            med_tl, _n = _median_finite(vals)
            tlog_class[cls] = _json_number(med_tl)

        if d_crit is None or d_null is None:
            falsification = {
                "status": "unavailable",
                "compared": "d_crit geometrique vs SpectralDimension",
                "is_significant_nonlinearity": None,
                "delta_vs_null": None,
                "threshold": 0.5,
                "reason": "comparaison impossible sans les deux dimensions",
            }
        else:
            distance = abs(float(d_crit) - float(d_null))
            falsification = {
                "status": "ok",
                "compared": "d_crit geometrique vs SpectralDimension (cadre null)",
                "null_role": "measurement_frame_spectral_counterweight",
                "is_significant_nonlinearity": bool(distance > 0.5),
                "delta_vs_null": round(distance, 6),
                "threshold": 0.5,
                "reason": None,
                "note": (
                    "Null = cadre de mesure / residu d'instrumentation, "
                    "pas un d interchangeable pour T_log."
                ),
            }

        # --- couche relative : z croise sur les 29 medianes ---
        finite_names = [n for n, m in raw_medians.items() if m is not None]
        finite_vals = np.asarray([raw_medians[n] for n in finite_names], dtype=float)
        z_by_est = {}
        class_z_lists = {cls: [] for cls in ESTIMATOR_CLASSES}
        class_raw_all = {cls: {} for cls in ESTIMATOR_CLASSES}
        if finite_vals.size >= 2:
            mu = float(np.mean(finite_vals))
            sd = float(np.std(finite_vals, ddof=0))
            if sd > 0 and np.isfinite(sd):
                for n, m in zip(finite_names, finite_vals):
                    z = (float(m) - mu) / sd
                    z_by_est[n] = _json_number(z)
                    per_estimator[n]["cross_z"] = _json_number(z)
                    cls = estimator_class(n)
                    if cls in class_z_lists:
                        class_z_lists[cls].append(z)
            else:
                for n in finite_names:
                    z_by_est[n] = None
                    per_estimator[n]["cross_z"] = None
        for n, m in raw_medians.items():
            cls = estimator_class(n)
            if cls in class_raw_all:
                class_raw_all[cls][n] = _json_number(m)
            if n not in per_estimator:
                continue
            if "cross_z" not in per_estimator[n]:
                per_estimator[n]["cross_z"] = None

        class_z_median = {}
        for cls, zs in class_z_lists.items():
            med_z, _n = _median_finite(zs)
            class_z_median[cls] = _json_number(med_z)

        # Cohen-d entre classes sur les z (comparable, hors T_log) — v6.0.0
        cohen_pairs = {}
        pair_names = [
            ("saturation", "divergence"),
            ("saturation", "criticality"),
            ("criticality", "divergence"),
            ("criticality", "null_reference"),
            ("saturation", "null_reference"),
            ("divergence", "null_reference"),
        ]
        for a, b in pair_names:
            ga = np.asarray(class_z_lists.get(a) or [], dtype=float)
            gb = np.asarray(class_z_lists.get(b) or [], dtype=float)
            ga = ga[np.isfinite(ga)]
            gb = gb[np.isfinite(gb)]
            if ga.size >= 2 and gb.size >= 2:
                try:
                    cd = float(cohen_d(ga, gb))
                except Exception:
                    cd = float("nan")
                cohen_pairs[f"{a}_vs_{b}"] = {
                    "cohen_d": _json_number(cd) if np.isfinite(cd) else None,
                    "n_a": int(ga.size),
                    "n_b": int(gb.size),
                    "note": "sur z croise des medianes ; pas une dimension",
                }
            else:
                cohen_pairs[f"{a}_vs_{b}"] = {
                    "cohen_d": None,
                    "n_a": int(ga.size),
                    "n_b": int(gb.size),
                    "note": "echantillon insuffisant",
                }

        # v5.5 - diagnostics ecart, calcules avant return, sans changer le regime
        _gap_diag = _tension_gap_diagnostics(d_sat, d_crit, d_div, raw_medians, n_eff, control_col, triangulation_estimators=triangulation_estimators)
        any_dim = any(v is not None for v in (d_sat, d_crit, d_div, d_null))
        q_scores = scores if isinstance(scores, dict) else {}
        regime_relative = (
            f"{regime}|control={control_col}" if control_col else str(regime)
        )
        return {
            "version": VERSION_MASTER,
            "status": "ok" if any_dim else "insufficient_dimension_data",
            "reason": None if any_dim else "no_finite_geometric_median",
            "enters_threshold_score": False,
            "q_numeric_scores_modified": False,
            "n_samples": n_eff,
            "control_col": control_col,
            "observer_axis": control_col,
            "aggregation_geometric": "median_of_per_estimator_medians_DIMENSION_FOR_TLOG_only",
            "aggregation_relative": "cross_estimator_z_of_29_raw_medians_plus_cohen_d",
            "D_vector": {
                "d_sat": _json_number(d_sat),
                "d_crit": _json_number(d_crit),
                "d_div": _json_number(d_div),
                "d_null": _json_number(d_null),
            },
            "D_vector_roles": {
                "d_sat": "ancre micro / sol stable (saturation)",
                "d_crit": "ancre de transition (criticite)",
                "d_div": "ancre d'ouverture / degres de liberte (divergence)",
                "d_null": "cadre de mesure spectral (null) ; pas un d T_log interchangeable",
            },
            "spectral_width_delta": _json_number(delta),
            "Delta_tension": _json_number(delta),
            "tension_gap_diagnostics": _gap_diag,
            "dominant_regime": regime,
            "dominant_regime_relative": regime_relative,
            "regime_is_physical_call": regime != "indeterminate",
            "regime_evidence": evidence,
            "regime_rule": (
                "Etiquette de COUPE sous le controle choisi. "
                "divergence si d_div>=5.5 ou delta>3 ; sinon criticite si d_crit dans [3.5,4.5] "
                "ou delta dans [1.2,3] ; sinon saturation seulement si d_sat et d_div finis ; "
                "sinon indeterminate. Seuils = regles de lecture, pas theoremes. "
                "Couche geometrique seulement ; T_log n'est pas l'hologramme entier."
            ),
            "interpretation": interpretation,
            "null_role": "measurement_frame_not_interchangeable_d",
            "null_role_note": (
                "Null (SpectralDimension + signatures) = residu du cadre de mesure humain "
                "(spectre, conventions, instrumentation). Contrepoids pour falsifier. "
                "Les 3 ancres sat/crit/div cartographient la tension micro↔macro."
            ),
            "falsification_vs_null": falsification,
            "geometric_layer": {
                "axes": geometric_axes,
                "T_log_by_estimator": tlog_by_est,
                "T_log_class_median": tlog_class,
                "T_log_formula": "(d-4)*log(n) ; n=n_samples ; jamais un z-score",
                "T_log_scope": "indicateur de coupe sur dimensions geometriques, pas l'hologramme entier",
            },
            "relative_layer": {
                "method": "cross_estimator_z_of_medians",
                "note": (
                    "Les 29 restent dans ESTIMATOR_CLASSES. Le z croise compare les ancres "
                    "sans les brancher sur d=4. KolmogorovLZ et PermutationEntropy votent ici."
                ),
                "z_by_estimator": z_by_est,
                "class_z_median": class_z_median,
                "class_raw_median_all_members": class_raw_all,
                "cohen_between_classes": cohen_pairs,
            },
            "per_estimator": per_estimator,
            "q_glossary": dict(Q_SCORE_MEANING),
            "q3_identical_to_q1": _scores_are_identical(
                q_scores.get("Q1_Calme_vs_Chaos"), q_scores.get("Q3_Agressivite")
            ),
        }


    RISK_PROFILES = {
        "conservative": {
            "alert_threshold": 0.70,
            "band_q_low": 5,
            "band_q_high": 95,
            "neutral_band": 0.012,
            "scenario_vol_scale": 0.75,
            "proactive_lead": 0.12,  # distance au seuil pour anticiper
            "label": "prudent",
        },
        "moderate": {
            "alert_threshold": 0.55,
            "band_q_low": 10,
            "band_q_high": 90,
            "neutral_band": 0.02,
            "scenario_vol_scale": 1.0,
            "proactive_lead": 0.18,
            "label": "équilibré",
        },
        "aggressive": {
            "alert_threshold": 0.40,
            "band_q_low": 15,
            "band_q_high": 85,
            "neutral_band": 0.035,
            "scenario_vol_scale": 1.35,
            "proactive_lead": 0.25,
            "label": "audacieux",
        },
    }

    # Poids des niveaux par domaine (somme ~1). Adapte la « personnalité » du mini-cerveau.
    DOMAIN_LEVEL_WEIGHTS = {
        "finance": {
            "L1_direction": 0.22,
            "L2_magnitude": 0.18,
            "L3_regime": 0.15,
            "L4_risk": 0.18,
            "L5_complexity": 0.12,
            "L6_next_threshold": 0.05,
            "L7_coherence": 0.10,
        },
        "physics": {
            "L1_direction": 0.10,
            "L2_magnitude": 0.15,
            "L3_regime": 0.22,
            "L4_risk": 0.18,
            "L5_complexity": 0.20,
            "L6_next_threshold": 0.10,
            "L7_coherence": 0.05,
        },
        "biology": {
            "L1_direction": 0.12,
            "L2_magnitude": 0.15,
            "L3_regime": 0.20,
            "L4_risk": 0.22,
            "L5_complexity": 0.15,
            "L6_next_threshold": 0.08,
            "L7_coherence": 0.08,
        },
        "climate": {
            "L1_direction": 0.12,
            "L2_magnitude": 0.15,
            "L3_regime": 0.22,
            "L4_risk": 0.20,
            "L5_complexity": 0.15,
            "L6_next_threshold": 0.10,
            "L7_coherence": 0.06,
        },
        "social": {
            "L1_direction": 0.15,
            "L2_magnitude": 0.12,
            "L3_regime": 0.20,
            "L4_risk": 0.22,
            "L5_complexity": 0.12,
            "L6_next_threshold": 0.08,
            "L7_coherence": 0.11,
        },
        "generic": {
            "L1_direction": 0.16,
            "L2_magnitude": 0.14,
            "L3_regime": 0.16,
            "L4_risk": 0.16,
            "L5_complexity": 0.16,
            "L6_next_threshold": 0.08,
            "L7_coherence": 0.14,
        },
    }

    DOMAIN_LEXICON = {
        "finance": {
            "up": "hausse probable",
            "down": "baisse probable",
            "flat": "consolidation / évolution limitée",
            "pre": "régime calme / accumulation",
            "post": "régime stressé / distribution",
            "transition": "zone de transition critique",
            "risk_high": "risque structurel élevé",
            "risk_med": "risque structurel modéré",
            "risk_low": "risque structurel faible",
            "proactive": "signal anticipé avant la bascule de régime",
            "unit": "variation relative de l'actif",
        },
        "physics": {
            "up": "augmentation d'amplitude / d'ordre",
            "down": "relaxation / diminution",
            "flat": "quasi-équilibre",
            "pre": "phase pré-critique",
            "post": "phase post-critique",
            "transition": "voisinage du point critique",
            "risk_high": "proximité d'une transition critique",
            "risk_med": "instabilité modérée",
            "risk_low": "loin d'une transition détectable",
            "proactive": "précurseur de transition (EWS)",
            "unit": "unités de la grandeur observée",
        },
        "biology": {
            "up": "augmentation d'activité / expression",
            "down": "diminution / inhibition",
            "flat": "état stable",
            "pre": "état basal",
            "post": "état activé / altéré",
            "transition": "bascule physiologique",
            "risk_high": "signature de bascule",
            "risk_med": "stress physiologique modéré",
            "risk_low": "dynamique stable",
            "proactive": "alerte précoce biomarqueur",
            "unit": "variation relative du biomarqueur",
        },
        "climate": {
            "up": "intensification",
            "down": "atténuation",
            "flat": "régime stationnaire",
            "pre": "régime de référence",
            "post": "régime altéré",
            "transition": "bascule climatique locale",
            "risk_high": "risque de bascule",
            "risk_med": "dérive modérée",
            "risk_low": "pas de bascule détectée",
            "proactive": "précurseur de bascule",
            "unit": "unités de la variable climatique",
        },
        "social": {
            "up": "intensification du signal",
            "down": "relâchement",
            "flat": "stabilité relative",
            "pre": "phase stable",
            "post": "phase de tension",
            "transition": "polarisation / bascule collective",
            "risk_high": "risque de bascule collective",
            "risk_med": "tension modérée",
            "risk_low": "dynamique contenue",
            "proactive": "signal anticipé de tension",
            "unit": "variation relative de l'indicateur",
        },
        "generic": {
            "up": "augmentation probable",
            "down": "diminution probable",
            "flat": "évolution limitée",
            "pre": "régime pré-seuil",
            "post": "régime post-seuil",
            "transition": "zone de transition",
            "risk_high": "risque structurel élevé",
            "risk_med": "risque structurel modéré",
            "risk_low": "risque structurel faible",
            "proactive": "signal anticipé",
            "unit": "variation relative de la cible",
        },
    }


    # =============================================================================
    # UTILS
    # =============================================================================

    def _sf(x, default=np.nan):
        try:
            v = float(x)
            return v if np.isfinite(v) else default
        except (TypeError, ValueError):
            return default


    def _harmonic_sample(rng, low, high, p=HARMONIC_PROB):
        if rng.random() < p:
            rule = rng.choice(["phi", "pi", "e", "sqrt2", "sqrt3"])
            mid = (low + high) / 2.0
            if rule == "phi":
                k = int(rng.integers(1, 4))
                val = mid * (PHI ** (k - 2))
            elif rule == "pi":
                val = mid * (1.0 + 0.3 * np.sin(rng.uniform(0, PI)))
            elif rule == "e":
                val = low + (high - low) * (1.0 - 1.0 / E)
            elif rule == "sqrt2":
                val = low + (high - low) / SQRT2
            else:
                val = low + (high - low) / SQRT3
            return float(np.clip(val, low, high)), rule
        return float(rng.uniform(low, high)), "uniform"


    def _fit_poly(x, y, degree=2):
        x, y = np.asarray(x, float), np.asarray(y, float)
        m = np.isfinite(x) & np.isfinite(y)
        if m.sum() < degree + 2:
            return None
        try:
            coeffs = np.polyfit(x[m], y[m], degree)
            pred = np.polyval(coeffs, x[m])
            resid = y[m] - pred
            _yvar = float(np.var(y[m]))
            r2 = float(np.clip(1.0 - _safe_divide(np.var(resid), _yvar), -2.0, 1.0)) if _yvar > 0 else np.nan
            return {"coeffs": coeffs, "r2": r2, "resid_std": float(np.std(resid, ddof=1)) if len(resid) > 1 else 0.0}
        except Exception:
            return None


    def _pred_poly(model, x):
        if model is None:
            return np.full(len(np.asarray(x)), np.nan)
        return np.polyval(model["coeffs"], np.asarray(x, float))


    # =============================================================================
    # LOAD
    # =============================================================================

    def load_pipeline(pipeline_dir: Path) -> Dict[str, Any]:
        pipeline_dir = Path(pipeline_dir)
        data: Dict[str, Any] = {}
        for name in ("pipeline_results.json", "raw_results.json"):
            p = pipeline_dir / name
            if p.exists():
                with open(p, "r", encoding="utf-8") as f:
                    data["json"] = json.load(f)
                break
        if "json" not in data:
            raise FileNotFoundError(f"JSON pipeline introuvable dans {pipeline_dir}")
        csv_p = pipeline_dir / "numerical_results.csv"
        data["landscape"] = pd.read_csv(csv_p) if csv_p.exists() else pd.DataFrame(data["json"].get("landscape", []))
        meta = data["json"].get("metadata", {})
        data["threshold"] = _sf(meta.get("opt_threshold"), 50.0)
        data["threshold_source"] = meta.get("threshold_source", "unknown")
        data["csd_ranking"] = data["json"].get("csd_ranking", [])
        data["noise_diag"] = data["json"].get("noise_diagnostic", {})
        data["scan_curve"] = data["json"].get("scan_curve", [])
        data["top_signatures"] = data["json"].get("top_signatures", {})
        return data


    def load_source(path: Optional[str]) -> Optional[pd.DataFrame]:
        if not path:
            return None
        p = Path(path)
        if not p.exists():
            return None
        df = pd.read_csv(p)
        df.columns = df.columns.str.strip().str.replace('"', "").str.replace("'", "")
        return df


    def extract_metric(landscape: pd.DataFrame, metric: str):
        if landscape is None or landscape.empty or "Progress" not in landscape.columns:
            return None, None
        progress = landscape["Progress"].values.astype(float)
        cols = [c for c in landscape.columns if c.endswith(f"_{metric}_mean")]
        if not cols:
            return progress, None
        stacked = []
        for c in cols:
            v = landscape[c].values.astype(float)
            if np.any(np.isfinite(v)):
                stacked.append(v)
        if not stacked:
            return progress, None
        values = np.vstack(stacked)
        finite = np.isfinite(values)
        counts = finite.sum(axis=0)
        totals = np.where(finite, values, 0.0).sum(axis=0)
        g = np.full(values.shape[1], np.nan, dtype=float)
        np.divide(totals, counts, out=g, where=counts > 0)
        return progress, g


    # =============================================================================
    # BLOCS DE BASE
    # =============================================================================

    def _nanmean_if_finite(arr):
        """Moyenne sans warning 'Mean of empty slice' : NaN si rien de fini.
    v5.6 : ne jamais appeler np.nanmean sur une tranche vide ou tout-NaN.
    """
        a = np.asarray(arr, dtype=float)
        if a.size == 0:
            return float("nan")
        finite = a[np.isfinite(a)]
        if finite.size == 0:
            return float("nan")
        return float(np.mean(finite))


    def _resolve_horizons(horizon=None, horizons=None):
        """v5.6 : résout la liste d'horizons L1.
    - horizons liste/tuple -> triée, dédupliquée, >=1, entiers.
    - sinon horizon int -> [horizon] (un seul, explicite).
    - sinon None / None -> HORIZONS_DEFAULT = 1..12.
    """
        if horizons is not None:
            if isinstance(horizons, (int, float)) and not isinstance(horizons, bool):
                horizons = [horizons]
            out = []
            for h in list(horizons):
                try:
                    hi = int(h)
                except Exception:
                    continue
                if hi >= 1 and hi not in out:
                    out.append(hi)
            if out:
                return sorted(out)
        if horizon is not None:
            try:
                hi = int(horizon)
                if hi >= 1:
                    return [hi]
            except Exception:
                pass
        return list(HORIZONS_DEFAULT)


    def _parse_horizons_arg(arg):
        """Parse CLI --horizons : '1-12', '1,3,6,12', '7'. Retourne liste ou None."""
        if arg is None:
            return None
        s = str(arg).strip()
        if not s:
            return None
        if "-" in s and "," not in s:
            parts = s.split("-", 1)
            try:
                lo, hi = int(parts[0]), int(parts[1])
                if lo >= 1 and hi >= lo:
                    return list(range(lo, hi + 1))
            except Exception:
                return None
        out = []
        for tok in s.split(","):
            tok = tok.strip()
            if not tok:
                continue
            try:
                hi = int(tok)
            except Exception:
                return None
            if hi >= 1 and hi not in out:
                out.append(hi)
        return sorted(out) if out else None


    def ews_series(series, progress, threshold, window=8):
        """v5.6 : si la référence est indisponible, on le signale, on ne met pas 0.0.
    Avant : ref_var / ref_ac1 non finis -> 0.0 silencieux, puis alert calculée
    sur un 0 inventé. Maintenant : ews_available=False, current_alert=None,
    ref_variance=None, ref_ac1=None, ews_reason explicite. Les appelants
    (level_regime, level_complexity) doivent tester ews_available, pas
    remplacer par 0.3 ou 0.0.
    """
        s = np.asarray(series, float)
        p = np.asarray(progress, float)
        n = len(s)
        _unavail = lambda reason: {
            "alert_score": np.full(n, np.nan),
            "current_alert": None,
            "ref_variance": None,
            "ref_ac1": None,
            "ews_available": False,
            "ews_reason": reason,
        }
        if n < window + 2:
            return _unavail(f"n={n} < window+2={window + 2}, EWS indisponible")
        var_roll = np.full(n, np.nan)
        ac1_roll = np.full(n, np.nan)
        for i in range(window, n):
            seg = s[i - window : i]
            if np.sum(np.isfinite(seg)) < window // 2:
                continue
            var_roll[i] = np.nanvar(seg)
            pair_valid = np.isfinite(seg[:-1]) & np.isfinite(seg[1:])
            if int(pair_valid.sum()) > 2:
                left, right = seg[:-1][pair_valid], seg[1:][pair_valid]
                if np.ptp(left) <= np.finfo(float).eps or np.ptp(right) <= np.finfo(float).eps:
                    continue
                c = np.corrcoef(left, right)[0, 1]
                ac1_roll[i] = c if np.isfinite(c) else np.nan
        pre = p < threshold
        # v5.6 : jamais de np.nanmean sur vide / tout-NaN -> _nanmean_if_finite.
        # Référence pré-seuil si >=6 points finis, sinon référence globale finie.
        if int(np.sum(pre)) > 5 and np.any(np.isfinite(var_roll[pre])):
            ref_var = _nanmean_if_finite(var_roll[pre])
        else:
            ref_var = _nanmean_if_finite(var_roll)
        if int(np.sum(pre)) > 5 and np.any(np.isfinite(ac1_roll[pre])):
            ref_ac1 = _nanmean_if_finite(ac1_roll[pre])
        else:
            ref_ac1 = _nanmean_if_finite(ac1_roll)
        if not np.isfinite(ref_var) or not np.isfinite(ref_ac1):
            return _unavail(
                "reference EWS indisponible : "
                f"ref_var={ref_var}, ref_ac1={ref_ac1} (aucune valeur finie). "
                "Aucune alerte calculée, pas de 0.0 de remplacement."
            )
        var_ratio = _safe_divide(var_roll, ref_var)
        ac1_rise = (ac1_roll - ref_ac1) / (abs(ref_ac1) + 0.15)
        alert = np.clip(0.45 * np.tanh(var_ratio - 1.0) + 0.35 * np.tanh(ac1_rise) + 0.20, 0, 1)
        cur = float(alert[-1]) if np.isfinite(alert[-1]) else None
        return {
            "alert_score": alert,
            "current_alert": cur,
            "ref_variance": float(ref_var),
            "ref_ac1": float(ref_ac1),
            "ews_available": True,
            "ews_reason": None,
        }


    def mc_paths(progress, series, threshold, horizon, n_sc, risk_prof, seed):
        rng = np.random.default_rng(seed)
        p = np.asarray(progress, float)
        s = np.asarray(series, float)
        m = np.isfinite(p) & np.isfinite(s)
        p, s = p[m], s[m]
        if len(p) < 8:
            return None
        last_p, last_s = float(p[-1]), float(s[-1])
        pre, post = s[p < threshold], s[p >= threshold]
        mu_pre = float(np.nanmean(pre)) if len(pre) > 2 else last_s
        mu_post = float(np.nanmean(post)) if len(post) > 2 else last_s
        sd_pre = float(np.nanstd(pre)) if len(pre) > 2 else 0.1
        sd_post = float(np.nanstd(post)) if len(post) > 2 else 0.1
        recent = min(12, max(3, len(s) // 2))
        slope = 0.0
        if recent >= 3:
            try:
                slope, *_ = stats.linregress(p[-recent:], s[-recent:])
            except Exception:
                pass
        vol_base = float(risk_prof["scenario_vol_scale"])
        future_p = np.linspace(last_p, min(100.0, last_p + horizon * 2.8), horizon)
        paths = []
        for _ in range(n_sc):
            drift, _ = _harmonic_sample(rng, -0.18, 0.28)
            vol_s, _ = _harmonic_sample(rng, 0.35, 1.9)
            vol_s *= vol_base
            path = [last_s]
            for t in range(1, horizon):
                cur_p = future_p[t]
                mu = mu_pre if cur_p < threshold else mu_post
                sd = (sd_pre if cur_p < threshold else sd_post) * vol_s
                rev = 0.08 * (mu - path[-1])
                step = rev + drift * 0.4 + slope * (future_p[t] - future_p[t - 1]) * 0.55
                path.append(path[-1] + step + rng.normal(0, max(sd * 0.35, 1e-6)))
            paths.append(path)
        paths = np.asarray(paths, float)
        qlo, qhi = risk_prof["band_q_low"], risk_prof["band_q_high"]
        return {
            "future_progress": future_p,
            "median": np.nanmedian(paths, axis=0),
            "q_low": np.nanpercentile(paths, qlo, axis=0),
            "q_high": np.nanpercentile(paths, qhi, axis=0),
            "std": np.nanstd(paths, axis=0),
            "paths": paths,
            "n": n_sc,
        }


    # =============================================================================
    # NIVEAUX L1–L6
    # =============================================================================


    def level_regime(data, horizon, risk_prof, n_scenarios: int = 48, seed: int = 42):
        """L3 mono-horizon. v5.8 : projette aussi le progrès à +horizon via mc_paths."""
        landscape = data["landscape"]
        threshold = data["threshold"]
        progress, series = extract_metric(landscape, "Hurst")
        if progress is None or series is None:
            progress, series = extract_metric(landscape, "DFA")
        if progress is None or series is None:
            return {"status": "insufficient", "crossing_prob": None, "horizon": int(horizon) if horizon is not None else None}

        last_p = float(progress[-1])
        ews = ews_series(series, progress, threshold) if series is not None else None
        # v5.6 : si EWS indisponible, alert=None (signalé), pas 0.3 silencieux.
        # alert_calc=0.0 sert uniquement à ne pas fausser p_post ; ews_alert reste None.
        _ews_available = bool(ews and ews.get("ews_available"))
        alert = ews.get("current_alert") if _ews_available else None
        alert_calc = float(alert) if alert is not None and np.isfinite(alert) else 0.0
        h = max(1, int(horizon) if horizon is not None else 1)

        # Projection de progrès à +h (même convention que mc_paths : +2.8 pts / pas).
        projected_p = float(min(100.0, last_p + h * 2.8))
        paths = mc_paths(progress, series, threshold, h, max(8, int(n_scenarios)), risk_prof, int(seed) + int(h))
        if paths is not None and paths.get("future_progress") is not None:
            projected_p = float(paths["future_progress"][-1])
            # Fraction de chemins dont le progrès final est >= seuil
            fp = np.asarray(paths["future_progress"], float)
            # mc_paths projette la série métrique, pas le progrès stochastique :
            # on garde projected_p déterministe + p_post enrichi par EWS.
            projected_p = float(fp[-1])

        if last_p >= threshold:
            # Déjà post : à +h on reste post sauf régression extrême (non modélisée ici).
            state = "post"
            p_post = float(np.clip(0.55 + 0.35 * min(1.0, (last_p - threshold) / 20.0), 0.55, 0.95))
            # Légère hausse de confiance si la projection s'éloigne encore du seuil
            if projected_p > last_p:
                p_post = float(np.clip(p_post + 0.03, 0.55, 0.97))
        else:
            dist = (threshold - last_p) / 100.0
            approach = max(0.0, 1.0 - abs(dist) * 4.0)
            # Contribution horizon : plus h est long et projected_p proche/au-delà du seuil, plus p_post monte
            reach = float(np.clip((projected_p - last_p) / max(1e-6, threshold - last_p), 0.0, 1.5)) if threshold > last_p else 1.0
            p_post = float(np.clip(0.12 + 0.45 * approach + 0.25 * alert_calc + 0.18 * min(1.0, reach), 0.05, 0.95))
            lead = risk_prof["proactive_lead"]
            if projected_p >= threshold:
                state = "transition" if dist >= lead else "transition"
            elif alert is not None and alert >= risk_prof["alert_threshold"] and dist > lead:
                state = "transition_early"
            elif dist < lead:
                state = "transition"
            else:
                state = "pre"

        return {
            "status": "ok",
            "state": state,
            "crossing_prob": p_post,
            "p_pre": 1.0 - p_post,
            "last_progress": last_p,
            "projected_progress": projected_p,
            "horizon": int(h),
            "threshold": threshold,
            "already_post": last_p >= threshold,
            "will_be_post_at_horizon": bool(projected_p >= threshold or last_p >= threshold),
            "ews_alert": alert,
            "ews_available": _ews_available,
            "ews_reason": (ews.get("ews_reason") if ews else "pas de série"),
            "proactive": state == "transition_early",
            "confidence": float(np.clip(0.4 + 0.3 * abs(p_post - 0.5) * 2 + 0.2 * alert_calc, 0.1, 0.9)),
        }


    def _aggregate_multi_horizon_regime(by_horizon: Dict[int, Dict[str, Any]]) -> Dict[str, Any]:
        """v5.8 : consensus L3 multi-horizons (états + proba de croisement)."""
        hs = sorted(by_horizon.keys())
        ok = [h for h in hs if by_horizon[h].get("status") == "ok"]
        if not ok:
            return {
                "status": "insufficient",
                "horizons_tested": hs,
                "horizons_ok": [],
                "consensus_state": "indeterminate",
                "consensus_crossing_prob": None,
                "stability": 0.0,
                "horizon_sensitivity": "indisponible",
                "state_flips": 0,
                "per_horizon": {},
                "note": "Aucun horizon L3 ok.",
            }
        # Vote d'état pondéré par confiance
        state_votes: Dict[str, float] = {}
        cross = []
        confs = []
        for h in ok:
            r = by_horizon[h]
            st = r.get("state") or "indeterminate"
            w = float(r.get("confidence") or 0.5)
            state_votes[st] = state_votes.get(st, 0.0) + w
            if r.get("crossing_prob") is not None and np.isfinite(float(r["crossing_prob"])):
                cross.append(float(r["crossing_prob"]))
            confs.append(w)
        consensus_state = max(state_votes, key=state_votes.get)
        agree = sum(1 for h in ok if by_horizon[h].get("state") == consensus_state)
        stability = float(agree / len(ok)) if ok else 0.0
        states_sorted = [by_horizon[h].get("state") for h in ok]
        flips = sum(1 for a, b in zip(states_sorted, states_sorted[1:]) if a != b)
        if stability >= 0.8:
            sens = "stable"
        elif stability >= 0.6:
            sens = "modere"
        else:
            sens = "instable / dependant de l horizon"
        return {
            "status": "ok",
            "horizons_tested": hs,
            "horizons_ok": ok,
            "consensus_state": consensus_state,
            "consensus_crossing_prob": float(np.median(cross)) if cross else None,
            "min_crossing_prob": float(np.min(cross)) if cross else None,
            "max_crossing_prob": float(np.max(cross)) if cross else None,
            "state_votes": state_votes,
            "stability": stability,
            "horizon_sensitivity": sens,
            "state_flips": int(flips),
            "median_confidence": float(np.median(confs)) if confs else 0.5,
            "per_horizon": {
                int(h): {
                    "state": by_horizon[h].get("state"),
                    "crossing_prob": by_horizon[h].get("crossing_prob"),
                    "projected_progress": by_horizon[h].get("projected_progress"),
                    "will_be_post_at_horizon": by_horizon[h].get("will_be_post_at_horizon"),
                    "confidence": by_horizon[h].get("confidence"),
                } for h in ok
            },
            "note": (
                f"L3 sur {len(ok)} horizon(s) : consensus_state={consensus_state}, "
                f"stabilite={stability:.2f}, flips={flips}, sensibilite={sens}."
            ),
        }


    def level_regime_universal(data, horizon=None, horizons=None, risk_prof=None, n_scenarios: int = 48, seed: int = 42):
        """v5.8 : L3 multi-horizons (même grille que L1). Top-level = consensus."""
        risk_prof = risk_prof or RISK_PROFILES["moderate"]
        hs = _resolve_horizons(horizon=horizon, horizons=horizons)
        by_h = {}
        for h in hs:
            try:
                by_h[int(h)] = level_regime(data, int(h), risk_prof, n_scenarios=n_scenarios, seed=seed)
            except Exception as e:
                by_h[int(h)] = {"status": "error", "horizon": int(h), "error": str(e)}
        agg = _aggregate_multi_horizon_regime(by_h)
        # Choisir un représentant top-level : horizon médian ok, sinon max
        ok = agg.get("horizons_ok") or []
        if ok:
            rep_h = ok[len(ok) // 2]
            out = dict(by_h[int(rep_h)])
        else:
            out = {"status": "insufficient", "crossing_prob": None}
        out["state"] = agg.get("consensus_state", out.get("state"))
        if agg.get("consensus_crossing_prob") is not None:
            out["crossing_prob"] = agg["consensus_crossing_prob"]
            out["p_pre"] = 1.0 - float(agg["consensus_crossing_prob"])
        out["confidence"] = float(agg.get("median_confidence") or out.get("confidence") or 0.5)
        out["horizon"] = None
        out["horizons"] = {int(h): {
            "state": by_h[h].get("state"),
            "crossing_prob": by_h[h].get("crossing_prob"),
            "projected_progress": by_h[h].get("projected_progress"),
            "confidence": by_h[h].get("confidence"),
        } for h in by_h}
        out["multi_horizon"] = agg
        return out


    def level_risk(data, risk_prof, complexity_alerts: List[Dict]):
        noise = data.get("noise_diag") or {}
        csd = data.get("csd_ranking") or []
        if not noise and not csd and not complexity_alerts:
            return {
                "status": "insufficient_data",
                "risk_score": 0.0,
                "level": "unknown",
                "avg_csd_proxy": 0.0,
                "top_csd": 0.0,
                "n_complexity_alerts": 0,
                "alerts": [],
                "confidence": 0.0,
            }
        avg_proxy = _sf(noise.get("avg_variance_proxy_score"), 0.0)
        top_csd = 0.0
        if csd:
            try:
                _raw_csd = float(csd[0][1]) if isinstance(csd[0], (list, tuple)) else float(csd[0].get("score", 0))
                top_csd = _sf(_raw_csd, 0.0)  # v6.1 C1 : NaN -> 0.0 (meme repli que csd vide)
            except Exception:
                top_csd = 0.0
        mean_alert = float(np.mean([a["alert"] for a in complexity_alerts])) if complexity_alerts else 0.0
        risk_score = _sf(float(np.clip(0.40 * avg_proxy + 0.25 * top_csd + 0.35 * mean_alert, 0, 1)), 0.0)  # v6.1 C1
        level = "high" if risk_score >= 0.65 else ("medium" if risk_score >= 0.40 else "low")
        return {
            "status": "ok",
            "risk_score": risk_score,
            "level": level,
            "avg_csd_proxy": avg_proxy,
            "top_csd": top_csd,
            "n_complexity_alerts": len(complexity_alerts),
            "alerts": complexity_alerts,
            "confidence": float(np.clip(0.5 + 0.3 * abs(risk_score - 0.5) * 2, 0.2, 0.9)),
        }


    def level_complexity(data, horizon, n_sc, risk_prof, seed):
        """L5 mono-horizon. v5.8 : horizon module les alertes projetées (top métriques)."""
        landscape = data["landscape"]
        threshold = data["threshold"]
        h = max(1, int(horizon) if horizon is not None else 1)
        ranking = []
        alerts = []
        details = {}
        for metric in ALL_METRICS:
            progress, series = extract_metric(landscape, metric)
            if progress is None or series is None or np.sum(np.isfinite(series)) < 10:
                continue
            model = _fit_poly(progress, series, 2)
            ews = ews_series(series, progress, threshold)
            # v5.6 : alert=None si EWS indisponible (pas de 0.0), score sans contribution alerte.
            alert = ews.get("current_alert") if (ews and ews.get("ews_available")) else None
            r2 = model["r2"] if model else None
            # Projection légère (v5.8) : uniquement si alerte EWS déjà présente (coût MC borné).
            alert_proj = alert
            if alert is not None and np.isfinite(alert) and float(alert) >= 0.25:
                paths = mc_paths(progress, series, threshold, h, max(6, min(int(n_sc), 12)), risk_prof, int(seed) + (int.from_bytes(hashlib.sha256(metric.encode('utf-8')).digest()[:8], 'little') % 1000))
                if paths is not None and paths.get("median") is not None:
                    med = np.asarray(paths["median"], float)
                    if len(med) >= 2 and np.isfinite(med[-1]) and np.isfinite(med[0]) and abs(med[0]) > 1e-12:
                        drift_rel = float((med[-1] - med[0]) / (abs(med[0]) + 1e-9))
                        alert_proj = float(np.clip(alert + 0.15 * np.tanh(drift_rel * h / 6.0), 0.0, 1.0))
            score = 0.0
            if r2 is not None and np.isfinite(r2):
                score += 0.5 * max(0.0, r2)
            use_alert = alert_proj if alert_proj is not None else alert
            if use_alert is not None and np.isfinite(use_alert):
                score += 0.5 * float(use_alert)
                if float(use_alert) >= risk_prof["alert_threshold"]:
                    alerts.append({"metric": metric, "alert": float(use_alert), "horizon": int(h)})
            ranking.append({"metric": metric, "score": float(score), "r2": r2, "alert": use_alert, "horizon": int(h)})
            details[metric] = {
                "r2": r2,
                "alert": use_alert,
                "alert_now": alert,
                "observed_last": float(series[-1]) if np.isfinite(series[-1]) else None,
                "horizon": int(h),
            }
        ranking.sort(key=lambda x: x["score"], reverse=True)
        conf = 0.3
        if ranking:
            conf = float(np.clip(0.3 + 0.5 * ranking[0]["score"] + 0.1 * min(len(ranking), 5) / 5, 0.1, 0.9))
        return {
            "status": "ok",
            "ranking": ranking,
            "alerts": alerts,
            "top_metric": ranking[0]["metric"] if ranking else None,
            "details": details,
            "confidence": conf,
            "horizon": int(h),
            "n_alerts": len(alerts),
        }


    def _aggregate_multi_horizon_complexity(by_horizon: Dict[int, Dict[str, Any]]) -> Dict[str, Any]:
        """v5.8 : consensus L5 multi-horizons (top métrique + n_alerts)."""
        hs = sorted(by_horizon.keys())
        ok = [h for h in hs if by_horizon[h].get("status") == "ok"]
        if not ok:
            return {
                "status": "insufficient",
                "horizons_tested": hs,
                "horizons_ok": [],
                "stability": 0.0,
                "horizon_sensitivity": "indisponible",
                "top_metric_flips": 0,
                "per_horizon": {},
                "note": "Aucun horizon L5 ok.",
            }
        tops = [by_horizon[h].get("top_metric") for h in ok]
        top_votes: Dict[str, int] = {}
        for t in tops:
            if t:
                top_votes[t] = top_votes.get(t, 0) + 1
        consensus_top = max(top_votes, key=top_votes.get) if top_votes else None
        agree = sum(1 for t in tops if t == consensus_top) if consensus_top else 0
        stability = float(agree / len(ok)) if ok else 0.0
        flips = sum(1 for a, b in zip(tops, tops[1:]) if a != b)
        n_alerts = [int(by_horizon[h].get("n_alerts") or len(by_horizon[h].get("alerts") or [])) for h in ok]
        confs = [float(by_horizon[h].get("confidence") or 0.5) for h in ok]
        if stability >= 0.8:
            sens = "stable"
        elif stability >= 0.6:
            sens = "modere"
        else:
            sens = "instable / dependant de l horizon"
        return {
            "status": "ok",
            "horizons_tested": hs,
            "horizons_ok": ok,
            "consensus_top_metric": consensus_top,
            "stability": stability,
            "horizon_sensitivity": sens,
            "top_metric_flips": int(flips),
            "median_n_alerts": float(np.median(n_alerts)) if n_alerts else 0.0,
            "min_n_alerts": int(np.min(n_alerts)) if n_alerts else 0,
            "max_n_alerts": int(np.max(n_alerts)) if n_alerts else 0,
            "median_confidence": float(np.median(confs)) if confs else 0.5,
            "per_horizon": {
                int(h): {
                    "top_metric": by_horizon[h].get("top_metric"),
                    "n_alerts": by_horizon[h].get("n_alerts") or len(by_horizon[h].get("alerts") or []),
                    "confidence": by_horizon[h].get("confidence"),
                } for h in ok
            },
            "note": (
                f"L5 sur {len(ok)} horizon(s) : top={consensus_top}, stabilite={stability:.2f}, "
                f"flips={flips}, n_alerts med={float(np.median(n_alerts)) if n_alerts else 0:.1f}."
            ),
        }


    def level_complexity_universal(data, horizon=None, horizons=None, n_sc=48, risk_prof=None, seed=42):
        """v5.8 : L5 multi-horizons (même grille que L1). Top-level = horizon médian + agrégat."""
        risk_prof = risk_prof or RISK_PROFILES["moderate"]
        hs = _resolve_horizons(horizon=horizon, horizons=horizons)
        by_h = {}
        for h in hs:
            try:
                by_h[int(h)] = level_complexity(data, int(h), n_sc, risk_prof, seed)
            except Exception as e:
                by_h[int(h)] = {"status": "error", "horizon": int(h), "error": str(e)}
        agg = _aggregate_multi_horizon_complexity(by_h)
        ok = agg.get("horizons_ok") or []
        if ok:
            rep_h = ok[len(ok) // 2]
            out = dict(by_h[int(rep_h)])
            # Fusionner alertes : union des métriques en alerte sur au moins un horizon
            alert_metrics = {}
            for h in ok:
                for a in (by_h[h].get("alerts") or []):
                    m = a.get("metric")
                    if m is None:
                        continue
                    prev = alert_metrics.get(m)
                    if prev is None or float(a.get("alert") or 0) > float(prev.get("alert") or 0):
                        alert_metrics[m] = dict(a)
            out["alerts"] = list(alert_metrics.values())
            out["n_alerts"] = len(out["alerts"])
        else:
            out = {"status": "insufficient", "ranking": [], "alerts": [], "confidence": 0.0}
        out["confidence"] = float(agg.get("median_confidence") or out.get("confidence") or 0.5)
        if agg.get("consensus_top_metric"):
            out["top_metric"] = agg["consensus_top_metric"]
        out["horizon"] = None
        out["horizons"] = {int(h): {
            "top_metric": by_h[h].get("top_metric"),
            "n_alerts": by_h[h].get("n_alerts") or len(by_h[h].get("alerts") or []),
            "confidence": by_h[h].get("confidence"),
        } for h in by_h}
        out["multi_horizon"] = agg
        return out


    def level_next_threshold(data, horizon=None, horizons=None, current_progress=None):
        """L6 : prochain seuil + v5.8 multi-horizons (atteignabilité à +h)."""
        scan = data.get("scan_curve") or []
        thr = data["threshold"]
        cur = float(current_progress) if current_progress is not None else None
        if cur is None:
            try:
                landscape = data.get("landscape")
                if landscape is not None and "progress" in getattr(landscape, "columns", []):
                    cur = float(np.nanmax(np.asarray(landscape["progress"], float)))
            except Exception:
                cur = None
        base = {
            "status": "no_scan",
            "current_threshold": thr,
            "next_zone": None,
            "confidence": 0.2,
            "current_progress": cur,
        }
        if not scan:
            out = dict(base)
        else:
            scores = [(s["candidate"], s["score"]) for s in scan if s.get("score") is not None]
            if len(scores) < 5:
                out = {"status": "sparse", "current_threshold": thr, "next_zone": None, "confidence": 0.25, "current_progress": cur}
            else:
                cands = np.array([c for c, _ in scores])
                sc = np.array([v for _, v in scores])
                neigh = np.abs(cands - thr) > 8.0
                if not np.any(neigh):
                    out = {"status": "single_peak", "current_threshold": thr, "next_zone": None, "confidence": 0.3, "current_progress": cur}
                else:
                    idx = int(np.argmax(sc[neigh]))
                    next_c = float(cands[neigh][idx])
                    next_s = float(sc[neigh][idx])
                    out = {
                        "status": "ok",
                        "current_threshold": thr,
                        "next_zone": next_c,
                        "next_score": next_s,
                        "delta": next_c - thr,
                        "current_progress": cur,
                        "confidence": float(np.clip(0.35 + 0.4 * min(1.0, next_s / (np.nanmax(sc) + 1e-9)), 0.2, 0.85)),
                    }
        # Multi-horizons : à +h, le progrès projeté (convention +2.8 pts/pas) atteint-il next_zone / T0 ?
        hs = _resolve_horizons(horizon=horizon, horizons=horizons)
        per = {}
        for h in hs:
            h = int(h)
            proj = None if cur is None else float(min(100.0, cur + h * 2.8))
            reaches_t0 = bool(proj is not None and proj >= float(thr))
            reaches_next = bool(
                proj is not None and out.get("next_zone") is not None and proj >= float(out["next_zone"])
            )
            per[h] = {
                "horizon": h,
                "projected_progress": proj,
                "reaches_T0": reaches_t0,
                "reaches_next_zone": reaches_next,
                "gap_to_T0": None if cur is None else float(thr - cur),
                "gap_to_next": (
                    None if (cur is None or out.get("next_zone") is None)
                    else float(out["next_zone"] - cur)
                ),
            }
        out["horizon"] = None
        out["horizons"] = per
        out["multi_horizon"] = {
            "status": "ok",
            "horizons_tested": list(hs),
            "any_reaches_T0": any(v.get("reaches_T0") for v in per.values()),
            "any_reaches_next_zone": any(v.get("reaches_next_zone") for v in per.values()),
            "per_horizon": per,
            "note": "L6 multi-horizons = atteignabilité projetée (progress + 2.8*h), pas un vote directionnel.",
        }
        return out


    # =============================================================================
    # L7 COHÉRENCE + SYNTHÈSE PROACTIVE
    # =============================================================================



    # =============================================================================
    # UNIVERSAL_LOG v4.0.0-Master — MOTEUR UNIFIÉ MULTI-NIVEAUX & CASCADE UNIVERSELLE
    # =============================================================================

    VERSION_MASTER = "v6.2.0-L7aL7b-CohenD-short+TLog25-audit"
    # v6.2.0 (18 nov. 2026) — voir PROTOCOL_v6.2.md §2.2 :
    #  SEUL changement de code : hachage stable L5. Le seed MC de
    #  level_complexity utilisait le hachage natif de la metrique,
    #  aleatoire par processus Python (gigue L5 mesuree +-0,07,
    #  phase 2 §8.35) ; il utilise desormais un SHA-256 stable de la
    #  metrique, robuste quel que soit l'environnement d'execution.
    #  Rien d'autre ne change : cascade, seuils, Delta, estimateurs
    #  et scores MC sont intacts.
    #  Validation attendue : gigue L5 = 0 entre deux processus separes,
    #  cascades HP35 et TCGA v4 identiques a v6.1.
    # v6.1.0 (16 nov. 2026) — voir PROTOCOL_v6.1.md :
    #  (C1) garde top_csd dans level_risk (_sf 0.0) + garde risk_score ;
    #  (C2) garde csd du Monte-Carlo (_sf 0.50) ;
    #  (C3) gardes des poids de vote L7a (_sf 0.0) : quand tous les poids sont
    #       nuls/non finis, L7a dit "indeterminate" (retour existant), jamais
    #       "up" par accident via max() sur des NaN ;
    #  (C4) min_len fast 50 -> 40 : les séries de 40-49 points (DepMap 45)
    #       passent la porte ; autres modes inchangés ; diagnostic de bruit
    #       toujours dégénéré sous n=75 (5 bins x 15), désormais gardé.
    #  Validation attendue : cascades HP35 et TCGA v4 identiques à v6.
    # v5.9.0 L7a/L7b : L7a-COHERENCE (vote, existant) + L7b-ROBUSTESSE (audit, nouveau). Voir bloc v5.9.0 avant level_coherence_universal. CLI : --l7b-full / --l7b-light (defaut) / --no-l7b.
    # VERSION est un alias de VERSION_MASTER, jamais édité séparément :
    # la version annoncée (docstring, argparse, print RUNNING) = celle écrite
    # dans master_results.json et dans le rapport. Ne pas remettre "v5.4" ici.
    VERSION = VERSION_MASTER.split("-")[0]  # -> "v6.0.0"

    from typing import Tuple, Dict, Any, List, Optional
    from scipy.ndimage import gaussian_filter1d

    # Add missing domains to DOMAIN_LEVEL_WEIGHTS
    if "industrial" not in DOMAIN_LEVEL_WEIGHTS:
        DOMAIN_LEVEL_WEIGHTS["industrial"] = {
            "L1_direction": 0.20, "L2_magnitude": 0.15, "L3_regime": 0.20,
            "L4_risk": 0.20, "L5_complexity": 0.15, "L6_next_threshold": 0.10, "L7_coherence": 0.08
        }
    if "quantum" not in DOMAIN_LEVEL_WEIGHTS:
        DOMAIN_LEVEL_WEIGHTS["quantum"] = {
            "L1_direction": 0.15, "L2_magnitude": 0.15, "L3_regime": 0.25,
            "L4_risk": 0.15, "L5_complexity": 0.20, "L6_next_threshold": 0.10, "L7_coherence": 0.08
        }
    if "geophysics" not in DOMAIN_LEVEL_WEIGHTS:
        DOMAIN_LEVEL_WEIGHTS["geophysics"] = {
            "L1_direction": 0.18, "L2_magnitude": 0.15, "L3_regime": 0.22,
            "L4_risk": 0.20, "L5_complexity": 0.15, "L6_next_threshold": 0.10, "L7_coherence": 0.08
        }
    if "generic" not in DOMAIN_LEVEL_WEIGHTS:
        DOMAIN_LEVEL_WEIGHTS["generic"] = {
            "L1_direction": 0.20, "L2_magnitude": 0.15, "L3_regime": 0.20,
            "L4_risk": 0.20, "L5_complexity": 0.15, "L6_next_threshold": 0.10, "L7_coherence": 0.08
        }


    def compute_time_aligned_progress(control_series: np.ndarray) -> Tuple[np.ndarray, bool]:
        """
    Computes progress P in [0, 100] while guaranteeing chronological causality (t=0 -> P=0, t=end -> P=100).
    Natively supports:
    1. Monotonic Parameters: Time, cycles, ramps, cooling (time-arrow preserved, inversion handled if cooling).
    2. Non-Monotonic Fluxes: Any fluctuating physical flux (Energy_Diff, turbulent stress, AC voltage, gas flow).
       When the flux is non-monotonic (|Spearman r| < 0.20), progress is computed via the
       Cumulative Thermodynamic Action: A(t) = \\int_0^t |dJ|, measuring the cumulative energetic exertion
       without scrambling chronological causality.
    """
        c_clean = np.asarray(control_series, dtype=float)
        valid_mask = ~np.isnan(c_clean)
        if np.sum(valid_mask) < 2:
            return np.linspace(0.0, 100.0, len(c_clean)), False
        
        time_indices = np.arange(len(c_clean))
        corr, _ = stats.spearmanr(time_indices[valid_mask], c_clean[valid_mask])
    
        was_inverted = False
    
        # Check if control is a fluctuating / non-monotonic flux
        if abs(corr) < 0.20:
            # Non-monotonic physical flux: compute Cumulative Thermodynamic Action
            diffs = np.abs(np.diff(c_clean[valid_mask], prepend=c_clean[valid_mask][0]))
            cum_action = np.cumsum(diffs)
            total_action = cum_action[-1]
            if total_action > 1e-12:
                prog_valid = _safe_divide(100.0 * cum_action, total_action)
            else:
                prog_valid = np.linspace(0.0, 100.0, len(c_clean[valid_mask]))
        else:
            # Monotonic parameter or clear trend: percentile rank
            ranks = stats.rankdata(c_clean[valid_mask], method="average")
            prog_valid = 100.0 * ranks / len(ranks)
            if corr < -0.20:
                prog_valid = 100.0 - prog_valid
                was_inverted = True
        
        full_progress = np.full(len(c_clean), np.nan)
        full_progress[valid_mask] = prog_valid
        if np.isnan(full_progress).any():
            s = pd.Series(full_progress)
            full_progress = s.interpolate().bfill().ffill().values
        
        return full_progress, was_inverted


    def multi_resolution_salient_decimation(y: np.ndarray, max_points: int = 1500) -> np.ndarray:
        """
    Adaptive multi-resolution wavelet/salience decimation:
    Compresses high-frequency series (> 10,000 pts) down to max_points support knots
    while preserving 100% of extreme singular events (shocks, micro-cracks at -12 dB, tipping points)
    and retaining the uniform thermodynamic macro-trend.
    """
        n = len(y)
        if n <= max_points:
            return np.arange(n)
        
        d2 = np.abs(np.diff(y, n=2, prepend=y[0], append=y[-1]))
        d1 = np.abs(np.diff(y, prepend=y[0]))
        detail_energy = d2 + d1
    
        n_singular = int(max_points * 0.40)
        top_singular_idx = np.argsort(detail_energy)[-n_singular:]
    
        n_grid = max_points - n_singular
        grid_step = max(1, n // n_grid)
        grid_idx = np.arange(0, n, grid_step)
    
        combined = np.unique(np.concatenate([[0, n - 1], top_singular_idx, grid_idx]))
        return np.sort(combined)


    def detect_order_saliency(tgt: np.ndarray, progress: np.ndarray, threshold_pct: float) -> Dict[str, Any]:
        """
    Detects whether the target variable acts as:
    - Order Parameter (sigma = +1): increases across tipping threshold (magnetization, failure wear).
    - Stability Parameter (sigma = -1): collapses across tipping threshold (asset price, AMOC circulation, health).
    """
        p_clean = np.asarray(progress, dtype=float)
        y_clean = np.asarray(tgt, dtype=float)
        mask = ~(np.isnan(p_clean) | np.isnan(y_clean))
        p_clean = p_clean[mask]
        y_clean = y_clean[mask]
    
        if len(p_clean) < 10:
            return {"saliency": 1, "delta_mu": 0.0, "label": "neutral_insufficient_data"}
        
        pre_mask = p_clean < threshold_pct
        post_mask = p_clean >= threshold_pct
    
        if np.sum(pre_mask) < 3 or np.sum(post_mask) < 3:
            n_half = len(p_clean) // 2
            mu_pre = float(np.median(y_clean[:n_half]))
            mu_post = float(np.median(y_clean[n_half:]))
        else:
            mu_pre = float(np.median(y_clean[pre_mask]))
            mu_post = float(np.median(y_clean[post_mask]))
        
        delta_mu = mu_post - mu_pre
        scale = float(np.std(y_clean)) + 1e-9
        norm_delta = delta_mu / scale
    
        if norm_delta > 0.20:
            saliency = +1
            label = "order_parameter_ascending"
        elif norm_delta < -0.20:
            saliency = -1
            label = "stability_parameter_collapsing"
        else:
            saliency = 0
            label = "neutral_fluctuation"
        
        return {
            "saliency": saliency,
            "delta_mu": delta_mu,
            "norm_delta": norm_delta,
            "label": label,
            "mu_pre": mu_pre,
            "mu_post": mu_post
        }


    def get_domain_target_semantic_direction(domain: str, target_name: str, empirical_saliency: int) -> int:
        """Universal domain semantic resolver covering 11+ scientific and industrial domains."""
        t_lower = str(target_name).lower()
        dom_lower = str(domain).lower()
    
        if dom_lower == "finance":
            if any(k in t_lower for k in ["close", "price", "nav", "val", "return", "index"]):
                return -1
            if any(k in t_lower for k in ["vol", "spread", "imbalance", "vix", "drawdown", "risk"]):
                return +1
        elif dom_lower in ["climate", "ocean"]:
            if any(k in t_lower for k in ["amoc", "strength", "circulation", "flow", "ice", "albedo"]):
                return -1
            if any(k in t_lower for k in ["anomaly", "temp", "forcing", "sea_level", "variance", "mean"]):
                return +1
        elif dom_lower in ["physics", "quantum"]:
            if any(k in t_lower for k in ["order", "sync", "mag", "coherence", "phase", "sx", "entropy", "noise", "fluctuation"]):
                return +1
            if any(k in t_lower for k in ["sz", "gap"]):
                return -1 if "tfim" in dom_lower or "sz" in t_lower else +1
        elif dom_lower in ["industrial", "mechanics", "engineering"]:
            if any(k in t_lower for k in ["slip", "wear", "vibration", "spall", "temp", "rms", "kurtosis", "friction", "s_3", "s_4", "value"]):
                return +1
            if any(k in t_lower for k in ["health", "stiffness", "rul", "remaining"]):
                return -1
        elif dom_lower in ["seismology", "geophysics", "volcano"]:
            if any(k in t_lower for k in ["emission", "tremor", "tilt", "gas", "so2", "infrasound", "strain", "event", "magnitude"]):
                return +1
            if any(k in t_lower for k in ["stress", "seal_strength"]):
                return -1
        elif dom_lower in ["computing", "hardware", "software"]:
            if any(k in t_lower for k in ["jitter", "stall", "throttling", "defect", "error", "quant"]):
                return +1
        elif dom_lower == "biology":
            if any(k in t_lower for k in ["sync", "seizure", "power", "lfp", "burst"]):
                return +1
            if any(k in t_lower for k in ["inhibition", "quiescence"]):
                return -1
        elif dom_lower == "social":
            if any(k in t_lower for k in ["polarization", "echo", "tension", "kurtosis", "conflict"]):
                return +1
            
        return empirical_saliency if empirical_saliency != 0 else 1


    class ZScoreScaler:
        """
    Standardization scaler that learns mu and sigma on training data
    and guarantees strict Z-Score invariance throughout the pipeline.
    """
        def __init__(self):
            self.mean_ = 0.0
            self.std_ = 1.0
            self.is_fitted_ = False
        
        def fit(self, y: np.ndarray):
            arr = np.asarray(y, dtype=float)
            valid = arr[np.isfinite(arr)]
            self.mean_ = float(np.mean(valid)) if len(valid) > 0 else np.nan
            self.std_ = float(np.std(valid, ddof=0)) if len(valid) > 0 else np.nan
            self.is_fitted_ = True
            return self
        
        def transform(self, y: np.ndarray) -> np.ndarray:
            arr = np.asarray(y, dtype=float)
            if not np.isfinite(self.mean_) or not np.isfinite(self.std_):
                return np.full(arr.shape, np.nan, dtype=float)
            if self.std_ == 0.0:
                # Une constante n'est pas une donnée manquante: son z-score vaut 0.
                return np.where(np.isfinite(arr), 0.0, np.nan)
            return _safe_divide(arr - self.mean_, self.std_)
        
        def inverse_transform(self, z: np.ndarray) -> np.ndarray:
            arr = np.asarray(z, dtype=float)
            if not np.isfinite(self.mean_) or not np.isfinite(self.std_):
                return np.full(arr.shape, np.nan, dtype=float)
            return arr * self.std_ + self.mean_
        
        def fit_transform(self, y: np.ndarray) -> np.ndarray:
            return self.fit(y).transform(y)


    def fit_regime_attractor(progress: np.ndarray, y: np.ndarray, threshold: float) -> Dict[str, Any]:
        """Fits a smooth non-linear sigmoidal regime-switching attractor."""
        p = np.asarray(progress, dtype=float)
        y_m = np.asarray(y, dtype=float)
        mask = ~(np.isnan(p) | np.isnan(y_m))
        p = p[mask]
        y_m = y_m[mask]
    
        if len(p) < 6:
            return {"mu_pre": float(np.nanmean(y_m) if len(y_m)>0 else 0), "mu_post": float(np.nanmean(y_m) if len(y_m)>0 else 0), "tau": 5.0, "drift": 0.0, "threshold": threshold, "r2": 0.0}
        
        pre = y_m[p < threshold]
        post = y_m[p >= threshold]
        mu_pre = float(np.median(pre)) if len(pre) >= 2 else float(np.median(y_m))
        mu_post = float(np.median(post)) if len(post) >= 2 else mu_pre
    
        delta = mu_post - mu_pre
        tau = max(2.0, min(15.0, abs(float(np.percentile(p, 75) - np.percentile(p, 25))) / 4.0))
    
        sig = 1.0 / (1.0 + np.exp(-np.clip((p - threshold) / tau, -15.0, 15.0)))
        y_base = mu_pre + delta * sig
        residual = y_m - y_base
    
        p_centered = (p - threshold) / 100.0
        if np.std(p_centered) > 1e-6:
            drift = _safe_divide(np.cov(residual, p_centered)[0, 1], np.var(p_centered))
            if np.isfinite(drift):
                drift = max(-2.0 * abs(delta), min(2.0 * abs(delta), drift))
        else:
            drift = 0.0
        
        y_pred = y_base + drift * p_centered
        ss_tot = float(np.sum((y_m - np.mean(y_m))**2))
        ss_res = float(np.sum((y_m - y_pred)**2))
        r2 = _safe_divide(ss_tot - ss_res, ss_tot) if ss_tot > 0 else np.nan
    
        return {
            "mu_pre": mu_pre, "mu_post": mu_post, "tau": tau, "drift": drift,
            "threshold": threshold, "r2": max(-1.0, min(1.0, float(r2)))
        }


    def predict_regime_attractor(model: Dict[str, Any], future_p: np.ndarray) -> np.ndarray:
        p = np.asarray(future_p, dtype=float)
        sig = 1.0 / (1.0 + np.exp(-np.clip((p - model["threshold"]) / model["tau"], -15.0, 15.0)))
        p_centered = (p - model["threshold"]) / 100.0
        return model["mu_pre"] + (model["mu_post"] - model["mu_pre"]) * sig + model["drift"] * p_centered


    def compute_5_threshold_cascade(
        p_axis: np.ndarray,
        y_series: np.ndarray,
        smooth_sigma: float = 3.0,
        min_dist: float = 3.0
    ) -> Dict[str, Any]:
        """Computes analytical F1 and F2 derivatives for the 5 canonical thresholds."""
        p_axis = np.asarray(p_axis, dtype=float)
        y_series = np.asarray(y_series, dtype=float)
    
        valid = ~(np.isnan(p_axis) | np.isnan(y_series))
        if np.sum(valid) < 10:
            # v4.2.3 R6 : donnees insuffisantes = NaN, pas de zones fixes.
            return {
                "status": "insufficient_data",
                "T_-2_F2_pre_onset": np.nan, "T_-1_F1_pre_inflection": np.nan,
                "T_0_Monte_Carlo_Central": np.nan, "T_+1_F1_post_deceleration": np.nan,
                "T_+2_F2_post_attractor": np.nan, "zones": [np.nan, np.nan, np.nan, np.nan, np.nan],
                "max_F1_velocity": 0.0, "max_F2_curvature": 0.0
            }
        
        p_clean = p_axis[valid]
        y_clean = y_series[valid]
    
        sort_idx = np.argsort(p_clean)
        p_sorted = p_clean[sort_idx]
        y_sorted = y_clean[sort_idx]
    
        y_smooth = gaussian_filter1d(y_sorted, sigma=smooth_sigma)
        diffs = np.diff(p_sorted)
        if np.any(diffs <= 0):
            p_coord = p_sorted + np.linspace(0.0, 1e-7 * len(p_sorted), len(p_sorted))
        else:
            p_coord = p_sorted
    
        f1 = np.gradient(y_smooth, p_coord)
        f2 = np.gradient(f1, p_coord)
    
        idx_t0 = int(np.argmax(np.abs(f1)))
        t0 = float(p_sorted[idx_t0])
    
        pre_indices = np.where(p_sorted < t0 - min_dist)[0]
        if len(pre_indices) > 5:
            max_f2_pre = np.max(np.abs(f2[pre_indices]))
            f2_thresh = 0.15 * max_f2_pre
            cand_t_minus_2 = pre_indices[np.where(np.abs(f2[pre_indices]) >= f2_thresh)[0]]
            idx_t_minus_2 = cand_t_minus_2[0] if len(cand_t_minus_2) > 0 else pre_indices[0]
            t_minus_2 = float(p_sorted[idx_t_minus_2])
            idx_t_minus_1 = pre_indices[np.argmax(np.abs(f2[pre_indices]))]
            t_minus_1 = float(p_sorted[idx_t_minus_1])
        else:
            t_minus_2 = float(max(0.0, t0 - 2 * min_dist))
            t_minus_1 = float(max(0.0, t0 - min_dist))
        
        post_indices = np.where(p_sorted > t0 + min_dist)[0]
        if len(post_indices) > 5:
            idx_t_plus_1 = post_indices[np.argmax(np.abs(f2[post_indices]))]
            t_plus_1 = float(p_sorted[idx_t_plus_1])
            f1_thresh = 0.05 * np.abs(f1[idx_t0])
            stable_post = post_indices[np.where(np.abs(f1[post_indices]) <= f1_thresh)[0]]
            idx_t_plus_2 = int(stable_post[0]) if len(stable_post) > 0 else int(p_sorted.size - 1)
            idx_t_plus_2 = max(idx_t_plus_1, idx_t_plus_2)
            t_plus_2 = float(p_sorted[idx_t_plus_2])
        else:
            t_plus_1 = float(min(100.0, t0 + min_dist))
            t_plus_2 = float(min(100.0, t0 + 2 * min_dist))
        
        return {
            "status": "ok",
            "T_-2_F2_pre_onset": t_minus_2,
            "T_-1_F1_pre_inflection": t_minus_1,
            "T_0_Monte_Carlo_Central": t0,
            "T_+1_F1_post_deceleration": t_plus_1,
            "T_+2_F2_post_attractor": t_plus_2,
            "zones": [t_minus_2, t_minus_1, t0, t_plus_1, t_plus_2],
            "max_F1_velocity": float(np.max(np.abs(f1))),
            "max_F2_curvature": float(np.max(np.abs(f2)))
        }


    def detect_instrumental_tool_footprint(y_series: np.ndarray) -> Dict[str, Any]:
        """Detects ADC quantization, OS thread scheduling latency, and floating-point roundoff."""
        s = np.asarray(y_series, dtype=float)
        valid = ~np.isnan(s)
        s = s[valid]
        if len(s) < 20:
            return {"has_tool_footprint": False, "diagnostics": ["insufficient_data"]}
        
        diff_s = np.diff(s)
        zero_diff_pct = float(np.mean(diff_s == 0.0) * 100.0)
        discrete_diff_levels = int(len(np.unique(np.round(diff_s, 6))))
    
        _k_num = float(np.max(np.abs(s - s[0])))
        _k_den = float(np.sum(np.abs(diff_s)))
        _k_ratio = _safe_divide(_k_num, _k_den)
        _k_log = _safe_log(_k_ratio, base=10)
        _k_denom = np.log10(len(s)) + _k_log
        katz_fd = _safe_divide(np.log10(len(s)), _k_denom)
    
        is_adc_quantized = bool(zero_diff_pct > 2.0 and discrete_diff_levels < len(s) // 5)
        is_os_stall = bool(zero_diff_pct > 4.0)
        is_float_truncation = bool(katz_fd > 3.0)
    
        has_footprint = is_adc_quantized or is_os_stall or is_float_truncation
    
        verdicts = []
        if is_adc_quantized:
            verdicts.append(f"ADC Hardware Quantization Detected ({discrete_diff_levels} discrete levels)")
        if is_os_stall:
            verdicts.append(f"Computer OS Thread Jitter / Stall Detected ({zero_diff_pct:.1f}% zero-hold rate)")
        if is_float_truncation:
            verdicts.append(f"IEEE 754 Mantissa Truncation Detected (Katz FD = {katz_fd:.2f})")
        if not verdicts:
            verdicts.append("Pure Continuous Physical Phenomenon (No tool artifact)")
        
        return {
            "has_tool_footprint": has_footprint,
            "zero_difference_rate_pct": round(zero_diff_pct, 2),
            "discrete_levels_count": discrete_diff_levels,
            "katz_fractal_dimension": round(katz_fd, 3),
            "diagnostics": verdicts
        }


    def complexity_guided_mc_paths(
        history: np.ndarray,
        attractor_pred: np.ndarray,
        threshold: float,
        current_p: float,
        future_p: np.ndarray,
        hurst: float,
        lyapunov: float,
        csd: float,
        n_scenarios: int = 48,
        seed: int = 42
    ) -> Dict[str, Any]:
        rng = np.random.default_rng(seed)
        h_steps = len(future_p)
        if h_steps == 0:
            return {"median": np.array([]), "q_low": np.array([]), "q_high": np.array([])}
        
        y_last = float(history[-1])
        diffs = np.diff(history)
        sigma_base = float(np.std(diffs)) if len(diffs) > 1 and np.std(diffs) > 1e-9 else 0.05 * max(1e-3, abs(y_last))
    
        hurst = max(0.05, min(0.95, float(hurst))) if not np.isnan(hurst) else 0.50
        lyap = max(0.0, min(1.5, float(lyapunov))) if not np.isnan(lyapunov) else 0.10
        csd = max(0.0, min(1.0, float(csd))) if not np.isnan(csd) else 0.50
    
        w_attractor = float(np.clip(1.0 - (hurst - 0.5), 0.20, 0.85))
        recent_trend = float(np.mean(diffs[-5:])) if len(diffs) >= 5 else 0.0
    
        # Ratios et fréquences harmoniques fondamentales (phi, pi, e, sqrt2, sqrt3)
        frequencies = np.array([PHI, 1.0 / PHI, np.pi, np.e, SQRT2, SQRT3])
        raw_weights = np.array([1.0 / PHI, 1.0 / (PHI**2), 1.0 / np.pi, 1.0 / np.e, 1.0 / SQRT2, 1.0 / SQRT3])
        harmonic_weights = raw_weights / np.sum(raw_weights)
    
        paths = np.zeros((n_scenarios, h_steps))
        for s_idx in range(n_scenarios):
            cur_y = y_last
            cur_trend = recent_trend
            for step in range(h_steps):
                cur_p = future_p[step]
                attractor_target = attractor_pred[step]
                drift_to_attractor = (attractor_target - cur_y) * (0.15 + 0.10 * w_attractor)
                vol_step = sigma_base * np.exp(lyap * (step / float(h_steps)))
            
                # Perturbation de résonance harmonique (phi, pi, e) avec probabilité harmonique P=0.45
                harmonic_drift = 0.0
                if rng.random() < 0.45:
                    phase = 2.0 * np.pi * (step + 1) / float(h_steps)
                    harmonic_perturbation = float(np.sum(harmonic_weights * np.sin(frequencies * phase)))
                    harmonic_drift = harmonic_perturbation * vol_step * 0.50
                
                jump = 0.0
                if csd > 0.65 and abs(cur_p - threshold) <= 5.0:
                    if rng.random() < 0.25:
                        jump = rng.choice([-1, 1]) * 1.5 * sigma_base
                    
                innovation = rng.normal(0, vol_step) + jump
                cur_trend = cur_trend * (0.80 * hurst) + drift_to_attractor * w_attractor + harmonic_drift
                cur_y = cur_y + cur_trend + innovation
                paths[s_idx, step] = cur_y
            
        median_path = np.median(paths, axis=0)
        q_low = np.percentile(paths, 7.5, axis=0)    # Exact 85% nominal credible interval [7.5%, 92.5%]
        q_high = np.percentile(paths, 92.5, axis=0)
    
        return {
            "median": median_path, "q_low": q_low, "q_high": q_high,
            "future_progress": future_p,
            # Les chemins sont conservés pour évaluer les 29 estimateurs sur chaque
            # trajectoire prédictive; cela ne modifie aucun tirage ni l'ordre RNG.
            "paths": paths.copy(),
        }


    def walk_forward_validation(
        c_series: np.ndarray,
        y_series: np.ndarray,
        horizon: int = 15,
        n_splits: int = 5,
        min_train_pct: float = 0.50
    ) -> Dict[str, Any]:
        """
    Strict Walk-Forward (Rolling Origin) Out-of-Sample Validation with Zero Future Leakage.
    Recalculates progression coordinates p(c) and Z-Score scaler STRICTLY from historical
    observations available at each fold t, guaranteeing 100% causal out-of-sample isolation.
    """
        c_series = np.asarray(c_series, dtype=float)
        y_series = np.asarray(y_series, dtype=float)
    
        if c_series.shape!=y_series.shape or c_series.ndim!=1 or not np.isfinite(c_series).all() or not np.isfinite(y_series).all():
            return {"status":"invalid_or_gapped_input","n_folds":0,"mean_rmse":None,"mean_mae":None,
                    "directional_accuracy_pct":None,"zero_leakage_verified":False,"folds":[]}
        c_clean=c_series
        y_clean=y_series
        n_pts = len(c_clean)
    
        if n_pts < 30:
            return {
                "status": "insufficient_data",
                "mean_rmse": None,
                "mean_mae": None,
                "directional_accuracy_pct": None,
                "folds": []
            }
        
        min_train = max(15, int(n_pts * min_train_pct))
        max_train = n_pts - max(2, horizon)
        if min_train >= max_train:
            min_train = max(10, n_pts // 2)
            max_train = max(min_train + 2, n_pts - 2)
            horizon = max(2, n_pts - max_train)
        
        cutoffs = np.linspace(min_train, max_train, min(n_splits, max_train - min_train + 1), dtype=int)
        cutoffs = sorted(list(set(cutoffs)))
    
        folds = []
        rmse_list = []
        mae_list = []
        dir_matches = []
    
        for fold_idx, t in enumerate(cutoffs):
            c_tr = c_clean[:t]
            y_tr = y_clean[:t]
        
            end_idx = min(n_pts, t + horizon)
            c_avail = c_clean[:end_idx]
            y_te = y_clean[t:end_idx]
        
            if len(y_te) < 2:
                continue
            
            # Recompute progression strictly from available data up to current step (Zero Leakage)
            p_tr, _ = compute_time_aligned_progress(c_tr)
            dp=float(np.mean(np.diff(p_tr[-min(10,len(p_tr)):])) ) if len(p_tr)>1 else 1.0
            if not np.isfinite(dp) or dp==0.0:dp=1.0
            p_te=float(p_tr[-1])+np.arange(1,len(y_te)+1)*dp
        
            # Z-Score invariant: scaler learned strictly on training fold
            scaler_tr = ZScoreScaler().fit(y_tr)
            z_tr = scaler_tr.transform(y_tr)
            z_te = scaler_tr.transform(y_te)
        
            # Train threshold strictly from train set
            cascade_tr = compute_5_threshold_cascade(p_tr, z_tr, smooth_sigma=3.0)
            t0_tr = float(cascade_tr.get("T_0_Monte_Carlo_Central", float(p_tr[len(p_tr)//2])))
        
            # Fit attractor strictly in Z-space on train set
            attractor_tr = fit_regime_attractor(p_tr, z_tr, t0_tr)
        
            # Predict future in Z-space and invert to physical scale
            z_pred = predict_regime_attractor(attractor_tr, p_te)
            y_pred = scaler_tr.inverse_transform(z_pred)
        
            err = y_te - y_pred
            fold_rmse = float(np.sqrt(np.mean(err**2)))
            fold_mae = float(np.mean(np.abs(err)))
        
            # Directional test
            actual_dir = np.sign(y_te[-1] - y_tr[-1])
            pred_dir = np.sign(y_pred[-1] - y_tr[-1])
            dir_match = bool(actual_dir == pred_dir)
        
            rmse_list.append(fold_rmse)
            mae_list.append(fold_mae)
            dir_matches.append(1.0 if dir_match else 0.0)
        
            folds.append({
                "fold": fold_idx + 1,
                "train_size": int(t),
                "test_size": int(len(y_te)),
                "train_threshold": round(t0_tr, 2),
                "rmse": round(fold_rmse, 4),
                "mae": round(fold_mae, 4),
                "directional_match": dir_match,
                "origin":int(t),"forecast_end":int(end_idx),
                "predicted_values":np.asarray(y_pred,dtype=float).tolist(),
                "reference_values":np.asarray(y_te,dtype=float).tolist(),
                "uses_future_control":False
            })
        
        if len(folds)<2:
            return {"status":"INSUFFICIENT_FOLDS","n_folds":len(folds),"mean_rmse":None,"mean_mae":None,
                    "directional_accuracy_pct":None,"zero_leakage_verified":False,"folds":folds,
                    "reason":"minimum deux plis évalués; historique horizon>=2"}
        mean_rmse=float(np.mean(rmse_list))
        mean_mae=float(np.mean(mae_list))
        dir_acc=float(np.mean(dir_matches)*100.0)
    
        return {
            "status": "ok",
            "n_folds": len(folds),
            "mean_rmse": round(mean_rmse, 4),
            "mean_mae": round(mean_mae, 4),
            "directional_accuracy_pct": round(dir_acc, 2),
            "zero_leakage_verified": False,
            "causal_control_extrapolation":True,
            "note":"Axe appris uniquement sur le passé; aucune certification générale de non-fuite.",
            "folds": folds
        }


    def adaptive_walk_forward_validation(
        c_series: np.ndarray,
        y_series: np.ndarray,
        horizon: int = 15,
        n_splits: int = 5,
        window_frac: float = 0.50,
        min_window: int = 30,
    ) -> Dict[str, Any]:
        """Walk-forward glissant. Diagnostic v5.7, ne remplace pas walk_forward_validation.

    À chaque origine t, le train est la fenêtre [t-W, t), pas tout le passé.
    Le scaler, la progression du train et T0 sont estimés sur cette fenêtre
    seulement. Le segment [t, t+horizon) ne sert qu'à l'erreur. Aucun label
    futur n'entre dans le seuil.
    """
        c_series = np.asarray(c_series, dtype=float)
        y_series = np.asarray(y_series, dtype=float)
        if c_series.shape!=y_series.shape or c_series.ndim!=1 or not np.isfinite(c_series).all() or not np.isfinite(y_series).all():
            return {"status":"invalid_or_gapped_input","n_folds":0,"mean_rmse":None,"mean_mae":None,
                    "directional_accuracy_pct":None,"zero_leakage_verified":False,"folds":[]}
        c_clean=c_series
        y_clean=y_series
        n_pts = int(len(c_clean))
        horizon = max(2, int(horizon))
        if n_pts < max(40, int(min_window) + horizon + 2):
            return {
                'status': 'insufficient_data',
                'n': n_pts,
                'method': 'rolling_window_reestimated_T0',
                'folds': [],
                'note': 'Fenetre glissante impossible : serie trop courte. Le walk-forward expansif reste dans walk_forward.',
            }
        window = max(int(min_window), int(round(n_pts * float(window_frac))))
        window = min(window, n_pts - horizon - 2)
        if window < int(min_window):
            return {'status': 'insufficient_data', 'n': n_pts, 'window': int(window), 'folds': []}
        first = window
        last = n_pts - horizon
        if last <= first:
            return {'status': 'insufficient_data', 'n': n_pts, 'window': int(window), 'folds': []}
        origins = np.linspace(first, last, min(int(n_splits), last - first + 1), dtype=int)
        origins = sorted(set(int(t) for t in origins))
        folds = []
        rmse_list, mae_list, dir_matches, t0s = [], [], [], []
        for fold_idx, t in enumerate(origins):
            start = int(t) - window
            c_tr = c_clean[start:t]
            y_tr = y_clean[start:t]
            end_idx = min(n_pts, int(t) + horizon)
            y_te = y_clean[t:end_idx]
            c_te = c_clean[t:end_idx]
            if len(y_tr) < int(min_window) or len(y_te) < 2:
                continue
            p_tr, _ = compute_time_aligned_progress(c_tr)
            # Coordonnées futures : on prolonge le pas moyen du train, sans
            # recalculer l'axe sur le futur (pas de fuite de rang du contrôle test).
            if len(p_tr) >= 2:
                dp = float(np.mean(np.diff(p_tr[-min(10, len(p_tr) - 1):])))
            else:
                dp = 1.0
            if not np.isfinite(dp) or dp == 0.0:
                dp = 1.0
            p_te = float(p_tr[-1]) + np.arange(1, len(y_te) + 1, dtype=float) * dp
            scaler_tr = ZScoreScaler().fit(y_tr)
            z_tr = scaler_tr.transform(y_tr)
            cascade_tr = compute_5_threshold_cascade(p_tr, z_tr, smooth_sigma=3.0)
            t0_tr = cascade_tr.get('T_0_Monte_Carlo_Central', np.nan)
            try:
                t0_tr = float(t0_tr)
            except (TypeError, ValueError):
                t0_tr = np.nan
            if not np.isfinite(t0_tr):
                t0_tr = float(p_tr[len(p_tr) // 2])
            attractor_tr = fit_regime_attractor(p_tr, z_tr, t0_tr)
            z_pred = predict_regime_attractor(attractor_tr, p_te)
            y_pred = scaler_tr.inverse_transform(z_pred)
            err = y_te - y_pred
            fold_rmse = float(np.sqrt(np.mean(err ** 2)))
            fold_mae = float(np.mean(np.abs(err)))
            actual_dir = np.sign(y_te[-1] - y_tr[-1])
            pred_dir = np.sign(y_pred[-1] - y_tr[-1])
            dir_match = bool(actual_dir == pred_dir)
            rmse_list.append(fold_rmse)
            mae_list.append(fold_mae)
            dir_matches.append(1.0 if dir_match else 0.0)
            t0s.append(float(t0_tr))
            folds.append({
                'fold': int(fold_idx + 1),
                'origin': int(t),
                'window_start': int(start),
                'window': int(window),
                'test_size': int(len(y_te)),
                'train_threshold': round(float(t0_tr), 4),
                'test_control_min': float(np.nanmin(c_te)) if len(c_te) else None,
                'test_control_max': float(np.nanmax(c_te)) if len(c_te) else None,
                'rmse': round(fold_rmse, 6),
                'mae': round(fold_mae, 6),
                'directional_match': dir_match,
            })
        t0_arr = np.asarray(t0s, dtype=float)
        t0_std = float(np.std(t0_arr, ddof=1)) if t0_arr.size > 1 else 0.0
        t0_span = float(np.max(t0_arr) - np.min(t0_arr)) if t0_arr.size else None
        return {
            'status': 'ok' if len(folds)>=2 else 'INSUFFICIENT_FOLDS',
            'method': 'rolling_window_reestimated_T0',
            'replaces_expanding_walk_forward': False,
            'zero_leakage_verified': False,
            'leakage_note': (
                'Scaler, axe de progression et T0 sont appris sur la fenetre passee seulement. '
                'Le futur du controle n entre pas dans le rang. Le walk-forward expansif historique '
                'reste disponible sous walk_forward et n est pas modifie.'
            ),
            'n': n_pts,
            'window': int(window),
            'horizon': int(horizon),
            'n_folds': int(len(folds)),
            'mean_rmse': round(float(np.mean(rmse_list)), 6) if len(folds)>=2 else None,
            'mean_mae': round(float(np.mean(mae_list)), 6) if len(folds)>=2 else None,
            'directional_accuracy_pct': round(float(np.mean(dir_matches) * 100.0), 2) if len(folds)>=2 else None,
            't0_reestimated': [round(v, 4) for v in t0s],
            't0_std': round(t0_std, 6) if t0s else None,
            't0_span': round(t0_span, 6) if t0_span is not None else None,
            't0_stable': bool(t0s) and (t0_std <= 5.0),
            'folds': folds,
        }


    # Multiplicateurs du vote L7. Ils ne remplacent pas les poids de domaine :
    # ils les mettent à l'échelle, et seulement si le régime holographique est appelé.
    _REGIME_LEVEL_MULTIPLIERS = {
        'saturation': {
            'L1_direction': 0.75, 'L2_magnitude': 0.85, 'L3_regime': 1.25,
            'L4_risk': 0.90, 'L5_complexity': 1.30, 'L6_next_threshold': 1.10,
            'L7_coherence': 1.0,
        },
        'criticality': {
            'L1_direction': 0.90, 'L2_magnitude': 1.00, 'L3_regime': 1.20,
            'L4_risk': 1.35, 'L5_complexity': 1.15, 'L6_next_threshold': 1.40,
            'L7_coherence': 1.0,
        },
        'divergence': {
            'L1_direction': 1.30, 'L2_magnitude': 1.25, 'L3_regime': 0.90,
            'L4_risk': 1.15, 'L5_complexity': 1.05, 'L6_next_threshold': 0.85,
            'L7_coherence': 1.0,
        },
    }


    def apply_regime_consensus_weights(domain_weights, holographic_tension):
        """Retourne (poids_utilisés, trace). Régime indéterminé => poids inchangés."""
        base = dict(domain_weights or {})
        if not REGIME_WEIGHTED_CONSENSUS_ENABLED:
            return base, {
                'applied': False, 'reason': 'disabled', 'regime': None,
                'note': 'Vote L7 identique a v5.6 (--no-regime-weights ou interrupteur).',
            }
        regime = None
        evidence = None
        physical = False
        if isinstance(holographic_tension, dict):
            regime = holographic_tension.get('dominant_regime')
            evidence = holographic_tension.get('regime_evidence')
            physical = bool(holographic_tension.get('regime_is_physical_call'))
        key = str(regime or '').strip().lower()
        mult = _REGIME_LEVEL_MULTIPLIERS.get(key)
        if not mult or not physical:
            return base, {
                'applied': False,
                'reason': 'regime_indeterminate_or_not_a_physical_call',
                'regime': regime,
                'multipliers': {k: 1.0 for k in base},
                'base_weights': base,
                'adjusted_weights': base,
                'note': 'Multiplicateurs = 1. Le vote L7 reste celui des poids de domaine.',
            }
        adjusted = {}
        for name, weight in base.items():
            try:
                w = float(weight)
            except (TypeError, ValueError):
                w = 0.0
            adjusted[name] = w * float(mult.get(name, 1.0))
        return adjusted, {
            'applied': True,
            'regime': regime,
            'regime_evidence': evidence,
            'multipliers': {k: float(mult.get(k, 1.0)) for k in base},
            'base_weights': base,
            'adjusted_weights': adjusted,
            'note': (
                'Poids de domaine conserves comme base. Multiplicateurs holographiques '
                'appliques avant le vote L7. Q1-Q6, T_log et le score de seuil ne sont pas lus.'
            ),
        }


    def write_interactive_dashboard(df_feat, cascade, holographic, output_html):
        """HTML optionnel. Plotly si le paquet est là, sinon tableau des 5 seuils.

    N'écrit aucune valeur qui n'est pas déjà dans la cascade ou le paysage.
    """
        output_html = Path(output_html)
        output_html.parent.mkdir(parents=True, exist_ok=True)
        keys = (
            'T_-2_F2_pre_onset', 'T_-1_F1_pre_inflection', 'T_0_Monte_Carlo_Central',
            'T_+1_F1_post_deceleration', 'T_+2_F2_post_attractor',
        )
        thresholds = {}
        if isinstance(cascade, dict):
            for key in keys:
                thresholds[key] = cascade.get(key)
        regime = None
        if isinstance(holographic, dict):
            regime = holographic.get('dominant_regime_relative') or holographic.get('dominant_regime')
        try:
            import plotly.graph_objects as go
            fig = go.Figure()
            shown = 0
            if isinstance(df_feat, pd.DataFrame) and 'Progress' in getattr(df_feat, 'columns', []):
                progress = pd.to_numeric(df_feat['Progress'], errors='coerce')
                for metric in ('Higuchi', 'DFA', 'Katz', 'CorrelationD2', 'GrassbergerProcaccia', 'SpectralDimension'):
                    cols = [c for c in df_feat.columns if str(c).endswith(f'_{metric}_mean')]
                    for col in cols[:2]:
                        y = pd.to_numeric(df_feat[col], errors='coerce')
                        fig.add_trace(go.Scatter(x=progress, y=y, mode='lines', name=str(col)))
                        shown += 1
                        if shown >= 12:
                            break
                    if shown >= 12:
                        break
            t0 = thresholds.get('T_0_Monte_Carlo_Central')
            if t0 is not None and np.isfinite(float(t0)):
                fig.add_vline(x=float(t0), line_dash='dash', line_color='crimson')
            fig.update_layout(
                title=f'UNIVERSAL_LOG — extrait des estimateurs — régime {regime}',
                template='plotly_dark',
                xaxis_title='Progression (%)',
                yaxis_title='Valeur estimateur',
                height=640,
                legend=dict(orientation='h'),
            )
            fig.write_html(str(output_html), include_plotlyjs='cdn')
            return {'status': 'ok', 'plotly': True, 'traces': int(shown), 'path': str(output_html)}
        except Exception as exc:
            rows = ''.join(
                f'<tr><td>{k}</td><td>{v}</td></tr>' for k, v in thresholds.items()
            )
            html = (
                '<!DOCTYPE html><html><head><meta charset="utf-8">'
                '<title>UNIVERSAL_LOG dashboard</title>'
                '<style>body{font-family:sans-serif;background:#111;color:#eee;padding:24px}'
                'td,th{border:1px solid #444;padding:6px 10px}</style></head><body>'
                '<h1>UNIVERSAL_LOG — cascade des 5 seuils</h1>'
                f'<p>Régime holographique : {regime}</p>'
                '<p>Plotly indisponible ou échec de tracé. Tableau seulement. '
                'Les PNG Matplotlib restent la référence. '
                f'Détail : {type(exc).__name__}: {exc}</p>'
                f'<table><tr><th>Seuil</th><th>Progression %</th></tr>{rows}</table>'
                '</body></html>'
            )
            output_html.write_text(html, encoding='utf-8')
            return {
                'status': 'html_table_fallback', 'plotly': False,
                'reason': f'{type(exc).__name__}: {exc}', 'path': str(output_html),
            }


    def compare_monte_carlo_regimes(
        history: np.ndarray,
        attractor_pred: np.ndarray,
        threshold: float,
        future_p: np.ndarray,
        actual_future: Optional[np.ndarray] = None,
        hurst: float = 0.50,
        lyapunov: float = 0.10,
        csd: float = 0.50,
        n_scenarios: int = 50,
        seed: int = 42
    ) -> Dict[str, Any]:
        """
    Comparative Ablation Benchmark of 3 Monte Carlo Paradigms:
    1. Uniform Random Walk (Naive Gaussian Random Walk baseline)
    2. Semi-Harmonic Monte Carlo (Hurst trend memory + CSD variance scaling)
    3. Full Harmonic Monte Carlo (v4.2: Attractor coupling + Lyapunov exponential variance + critical jumps)
    """
        rng = np.random.default_rng(seed)
        h_steps = len(future_p)
        if h_steps == 0:
            return {"status": "empty"}
        
        y_last = float(history[-1])
        diffs = np.diff(history)
        sigma_base = float(np.std(diffs)) if len(diffs) > 1 and np.std(diffs) > 1e-9 else 0.05 * max(1e-3, abs(y_last))
        recent_trend = float(np.mean(diffs[-5:])) if len(diffs) >= 5 else 0.0
    
        # 1. Uniform Random Walk
        paths_uniform = np.zeros((n_scenarios, h_steps))
        for s in range(n_scenarios):
            cur = y_last
            for step in range(h_steps):
                cur = cur + recent_trend + rng.normal(0, sigma_base)
                paths_uniform[s, step] = cur
        med_uniform = np.median(paths_uniform, axis=0)
        q075_uniform = np.percentile(paths_uniform, 7.5, axis=0)
        q925_uniform = np.percentile(paths_uniform, 92.5, axis=0)
    
        # 2. Semi-Harmonic Monte Carlo
        h_clamped = max(0.05, min(0.95, float(hurst))) if not np.isnan(hurst) else 0.50
        csd_clamped = max(0.0, min(1.0, float(csd))) if not np.isnan(csd) else 0.50
        sigma_semi = sigma_base * (1.0 + 0.5 * csd_clamped)
    
        paths_semi = np.zeros((n_scenarios, h_steps))
        for s in range(n_scenarios):
            cur = y_last
            cur_tr = recent_trend
            for step in range(h_steps):
                cur_tr = cur_tr * (0.80 * h_clamped)
                cur = cur + cur_tr + rng.normal(0, sigma_semi)
                paths_semi[s, step] = cur
        med_semi = np.median(paths_semi, axis=0)
        q075_semi = np.percentile(paths_semi, 7.5, axis=0)
        q925_semi = np.percentile(paths_semi, 92.5, axis=0)
    
        # 3. Full Harmonic Monte Carlo (v4.2 Engine)
        cur_p_init = float(future_p[0] - (future_p[1]-future_p[0]) if len(future_p)>1 else future_p[0]-1)
        full_mc = complexity_guided_mc_paths(
            history=history,
            attractor_pred=attractor_pred,
            threshold=threshold,
            current_p=cur_p_init,
            future_p=future_p,
            hurst=hurst,
            lyapunov=lyapunov,
            csd=csd,
            n_scenarios=n_scenarios,
            seed=seed
        )
        med_full = full_mc["median"]
        q075_full = full_mc["q_low"]
        q925_full = full_mc["q_high"]
    
        out = {
            "status": "ok",
            "horizon": h_steps,
            "uniform_mc": {"median": med_uniform, "q_low": q075_uniform, "q_high": q925_uniform},
            "semi_harmonic_mc": {"median": med_semi, "q_low": q075_semi, "q_high": q925_semi},
            "full_harmonic_mc": {"median": med_full, "q_low": q075_full, "q_high": q925_full},
        }
    
        if actual_future is not None and len(actual_future) == h_steps:
            y_act = np.asarray(actual_future, dtype=float)
        
            rmse_u = float(np.sqrt(np.mean((y_act - med_uniform)**2)))
            rmse_s = float(np.sqrt(np.mean((y_act - med_semi)**2)))
            rmse_f = float(np.sqrt(np.mean((y_act - med_full)**2)))
        
            cov_u = float(np.mean((y_act >= q075_uniform) & (y_act <= q925_uniform)) * 100.0)
            cov_s = float(np.mean((y_act >= q075_semi) & (y_act <= q925_semi)) * 100.0)
            cov_f = float(np.mean((y_act >= q075_full) & (y_act <= q925_full)) * 100.0)
        
            dir_act = np.sign(y_act[-1] - y_last)
            dir_u = bool(np.sign(med_uniform[-1] - y_last) == dir_act)
            dir_s = bool(np.sign(med_semi[-1] - y_last) == dir_act)
            dir_f = bool(np.sign(med_full[-1] - y_last) == dir_act)
        
            out["ablation_scorecard"] = {
                "uniform_random_walk": {"rmse": round(rmse_u, 4), "coverage_85_pct": round(cov_u, 1), "dir_match": dir_u},
                "semi_harmonic_mc": {"rmse": round(rmse_s, 4), "coverage_85_pct": round(cov_s, 1), "dir_match": dir_s},
                "full_harmonic_mc": {"rmse": round(rmse_f, 4), "coverage_85_pct": round(cov_f, 1), "dir_match": dir_f},
                "harmonic_error_reduction_pct": (round(_safe_divide(rmse_u - rmse_f, rmse_u) * 100.0, 2) if rmse_u > 0 else None)
            }
        
        return out


    def finite_size_scaling_ising(
        model_type: str = "classical_2d",
        L_sizes: Optional[List[int]] = None,
        seed: int = 42
    ) -> Dict[str, Any]:
        """
    Finite-Size Scaling (FSS) Analysis for 2D Classical and 1D Transverse Quantum Ising.
    Validates scaling relation: T_c(L) = T_c(inf) + a * L^(-1/nu)
    - 2D Classical Ising: Exact Onsager T_c(inf) = 2 / ln(1 + sqrt(2)) ~ 2.269185, nu = 1.0
    - 1D Transverse Quantum Ising: Exact Gamma_c(inf) = 1.000000, nu = 1.0

    [v5.4 - AVERTISSEMENT EXPLICITE : DEMONSTRATION SYNTHETIQUE, PAS UNE SIMULATION PHYSIQUE]
    Cette fonction GENERE une logistique avec Tc(L) = Tc_inf + a / L, puis DETECTE
    cette meme logistique avec la cascade. Elle valide donc le detecteur de cascade,
    pas la physique d'Ising. Ne pas l'utiliser comme preuve d'une transition reelle.
    Pour un exemple REEL, utiliser generate_example_ising_csv() (Metropolis reel,
    EXEMPLE UNIQUEMENT, sans effet sur le pipeline universel) puis lancer le
    pipeline sur le CSV genere. Le pipeline reste universel : il accepte
    n'importe quel CSV / domaine / question, il n'est PAS centre sur Ising.
    """
        rng = np.random.default_rng(seed)
        if L_sizes is None:
            L_sizes = [8, 16, 32, 64]
        
        nu = 1.0
    
        if model_type == "classical_2d":
            tc_exact = 2.0 / np.log(1.0 + np.sqrt(2.0))
            param_name = "Temperature"
            a_shift = 0.85
        else:
            tc_exact = 1.000000
            param_name = "Transverse_Field_Gamma"
            a_shift = 0.50
        
        detected_tc = {}
        inv_L = []
        tc_measured = []
    
        n_pts = 200
        param_axis = np.linspace(tc_exact * 0.5, tc_exact * 1.5, n_pts)
        progress_axis = np.linspace(0.0, 100.0, n_pts)
    
        for L in L_sizes:
            tc_L = tc_exact + a_shift * (L ** (-1.0 / nu))
            width_L = 1.2 / (L ** (1.0 / nu))
            order_series = 1.0 / (1.0 + np.exp((param_axis - tc_L) / width_L))
            noise = rng.normal(0, 0.02 / np.sqrt(L), n_pts)
            order_noisy = np.clip(order_series + noise, 0.0, 1.0)
        
            cascade = compute_5_threshold_cascade(progress_axis, order_noisy, smooth_sigma=3.0)
            t0_pct = cascade["T_0_Monte_Carlo_Central"]
            idx = int(np.clip(t0_pct / 100.0 * (n_pts - 1), 0, n_pts - 1))
            measured_param = float(param_axis[idx])
        
            detected_tc[f"L_{L}"] = {
                "L": int(L),
                "inv_L": float(1.0 / L),
                "tc_detected": round(measured_param, 4),
                "tc_theoretical_L": round(tc_L, 4),
                "F1_velocity_peak": round(float(cascade["max_F1_velocity"]), 4)
            }
            inv_L.append(1.0 / L)
            tc_measured.append(measured_param)
        
        coeffs = np.polyfit(inv_L, tc_measured, 1)
        tc_extrapolated = float(coeffs[1])
        slope_a = float(coeffs[0])
    
        tc_pred = np.polyval(coeffs, inv_L)
        ss_tot = float(np.sum((tc_measured - np.mean(tc_measured))**2))
        ss_res = float(np.sum((tc_measured - tc_pred)**2))
        r2_scaling = _safe_divide(ss_tot - ss_res, ss_tot) if ss_tot > 0 else np.nan
    
        pct_err = abs(tc_extrapolated - tc_exact) / tc_exact * 100.0
    
        return {
            "status": "ok",
            "model_type": model_type,
            "parameter_name": param_name,
            "critical_exponent_nu": nu,
            "analytical_thermodynamic_limit": round(tc_exact, 6),
            "extrapolated_thermodynamic_limit": round(tc_extrapolated, 6),
            "scaling_slope_a": round(slope_a, 4),
            "scaling_linearity_r2": round(r2_scaling, 4),
            "extrapolation_relative_error_pct": round(pct_err, 3),
            "per_lattice_measurements": detected_tc
        }


    def _evaluate_predictive_mc_complexity_paths(history, mc_paths, min_len=50):
        """Évalue les 29 estimateurs sur chaque trajectoire MC prédictive.

    Chaque ligne est une trajectoire individuelle (historique + futur simulé).
    L'ordre des scénarios n'est jamais interprété comme un axe temporel; les
    résumés entre scénarios sont des distributions d'ensemble uniquement.
    Aucun tirage aléatoire n'est effectué ici.
    """
        paths = np.asarray(mc_paths, dtype=float)
        hist = np.asarray(history, dtype=float).reshape(-1)
        if paths.ndim != 2 or paths.shape[0] == 0:
            return {'status': 'no_predictive_paths', 'n_scenarios': 0,
                    'estimators_requested': list(ESTIMATOR_NAMES), 'by_estimator': {}, 'scenarios': []}

        rows = []
        collected = {name: [] for name in ESTIMATOR_NAMES}
        cfg = {'min_len': int(min_len), 'estimator_profile': 'all'}
        n_history = int(len(hist))
        for scenario_idx, future_path in enumerate(paths):
            future_path = np.asarray(future_path, dtype=float)
            combined = np.concatenate([hist, future_path])
            try:
                estimates = apply_complexity(combined, flux_name='predictive_mc', mode_cfg=cfg)
            except Exception as exc:
                _log_failure('predictive_mc_complexity', exc)
                estimates = {name: np.nan for name in ESTIMATOR_NAMES}
            clean = {}
            for name in ESTIMATOR_NAMES:
                try:
                    value = float(estimates.get(name, np.nan))
                except (TypeError, ValueError):
                    value = np.nan
                clean[name] = value if np.isfinite(value) else None
                if np.isfinite(value):
                    collected[name].append(value)
            rows.append({'scenario': int(scenario_idx), 'n_history': int(len(hist)),
                         'n_future': int(len(future_path)), 'estimators': clean})

        summary = {}
        for name, values in collected.items():
            arr = np.asarray(values, dtype=float)
            summary[name] = {
                'n_valid': int(arr.size),
                'mean': float(np.mean(arr)) if arr.size else None,
                'std': float(np.std(arr, ddof=1)) if arr.size > 1 else (0.0 if arr.size == 1 else None),
                'q05': float(np.quantile(arr, 0.05)) if arr.size else None,
                'median': float(np.median(arr)) if arr.size else None,
                'q95': float(np.quantile(arr, 0.95)) if arr.size else None,
            }
        return {
            'status': 'completed' if rows else 'no_predictive_paths',
            'method': '29_estimators_per_individual_history_plus_future_mc_path',
            'n_scenarios': int(len(rows)),
            'n_estimators_requested': int(len(ESTIMATOR_NAMES)),
            'estimators': list(ESTIMATOR_NAMES),
            'estimator_profile': 'all',
            'scenario_order_is_not_time': True,
            'ensemble_summary': 'distribution_across_independent_mc_scenarios',
            'four_tests_status': 'not_applied_to_scenario_order; four tests are applied to ordered estimator scan/F1/F2 trajectories',
            'by_estimator': summary,
            'scenarios': rows,
        }


    def _level_target_single_horizon(
        source_df: pd.DataFrame,
        target_col: str,
        control_col: str,
        data: Dict[str, Any],
        horizon: int = 15,
        n_scenarios: int = 48,
        risk_prof: Dict[str, Any] = None,
        seed: int = 42,
        progress_axis: Optional[np.ndarray] = None,
    ) -> Dict[str, Any]:
        # v5.6 : coeur mono-horizon, inchangé. Le multi-horizons est dans
        # level_target_universal (dispatcher) qui appelle ce coeur par horizon.
        if risk_prof is None:
            risk_prof = {"neutral_band": 0.03}
        
        y_raw = source_df[target_col].values.astype(float)
        c_raw = source_df[control_col].values.astype(float)
        # v4.2.3 R9 : axe MC du run si fourni et de meme longueur, sinon
        # repli temps-aligne. Les plis walk-forward internes restent locaux
        # (recalcules sur les donnees disponibles, zero fuite) : ce n'est pas
        # un deuxieme axe global, c'est une contrainte anti-fuite par pli.
        if progress_axis is not None and len(progress_axis) == len(y_raw):
            progress, was_inverted = np.asarray(progress_axis, dtype=float), False
        else:
            progress, was_inverted = compute_time_aligned_progress(c_raw)
        threshold = float(data.get("threshold", 50.0))
        saliency_info = detect_order_saliency(y_raw, progress, threshold)
    
        n_total = len(y_raw)
        n_holdout = max(5, int(n_total * 0.15))
        train_idx = np.arange(n_total - n_holdout)
        test_idx = np.arange(n_total - n_holdout, n_total)
    
        train_p = progress[train_idx]
        train_y = y_raw[train_idx]
        test_p = progress[test_idx]
        test_y = y_raw[test_idx]
    
        # Universal Z-Score Scaler on training fold
        train_scaler = ZScoreScaler().fit(train_y)
        z_train_y = train_scaler.transform(train_y)
        z_test_y = train_scaler.transform(test_y)
    
        # Strict Out-of-Sample: threshold derived strictly from training observations in Z-space
        train_cascade = compute_5_threshold_cascade(train_p, z_train_y, smooth_sigma=3.0)
        train_threshold = float(train_cascade.get("T_0_Monte_Carlo_Central", threshold))
    
        # Fit attractor in standardized Z-space
        attractor = fit_regime_attractor(train_p, z_train_y, train_threshold)
        z_test_pred = predict_regime_attractor(attractor, test_p)
        y_test_pred = train_scaler.inverse_transform(z_test_pred)
    
        ss_tot = float(np.sum((test_y - np.mean(test_y))**2))
        ss_res = float(np.sum((test_y - y_test_pred)**2))
        r2_val = _safe_divide(ss_tot - ss_res, ss_tot) if ss_tot > 0 else np.nan
    
        denom = np.abs(test_y)
        if np.any(~np.isfinite(denom)) or np.any(denom == 0.0):
            mape_val = np.nan  # MAPE non défini si une observation réelle vaut zéro.
        else:
            mape_val = float(np.mean(np.abs(_safe_divide(test_y - y_test_pred, denom))) * 100.0)
    
        if len(test_y) > 1:
            test_dir = np.diff(test_y)
            pred_dir = np.diff(y_test_pred)
            dir_acc = float(np.mean(np.sign(test_dir) == np.sign(pred_dir)) * 100.0)
        else:
            dir_acc = 50.0
        
        # Full dataset scaler for horizon projection
        full_scaler = ZScoreScaler().fit(y_raw)
        z_raw = full_scaler.transform(y_raw)
        full_attractor = fit_regime_attractor(progress, z_raw, threshold)
    
        last_p = float(progress[-1])
        dp = float(np.mean(np.diff(progress[-15:]))) if len(progress) >= 15 else 1.0
        future_p = last_p + np.arange(1, horizon + 1) * max(0.1, dp)
        z_future_pred = predict_regime_attractor(full_attractor, future_p)
        future_pred = full_scaler.inverse_transform(z_future_pred)
    
        # Extract real complexity metrics from landscape (df_feat) or noise diagnostics
        landscape = data.get("landscape")
        hurst = 0.50
        lyap = 0.10
        csd = 0.50
    
        if landscape is not None and isinstance(landscape, pd.DataFrame) and not landscape.empty:
            _, h_series = extract_metric(landscape, "Hurst")
            if h_series is not None and np.any(np.isfinite(h_series)):
                hurst = float(np.nanmean(h_series))
            
            _, l_series = extract_metric(landscape, "Lyapunov")
            if l_series is not None and np.any(np.isfinite(l_series)):
                lyap = float(np.nanmean(l_series))
            
        noise_diag = data.get("noise_diag") or {}
        csd_ranking = data.get("csd_ranking") or []
        if "avg_variance_proxy_score" in noise_diag:
            csd = _sf(noise_diag.get("avg_variance_proxy_score"), csd)
        elif csd_ranking:
            try:
                _raw_csd_mc = float(csd_ranking[0][1]) if isinstance(csd_ranking[0], (list, tuple)) else float(csd_ranking[0].get("score", 0.50))
                csd = _sf(_raw_csd_mc, 0.50)  # v6.1 C2 : NaN -> 0.50 (repli du except)
            except Exception:
                csd = 0.50
    
        # Execute Full-Harmonique Monte Carlo in standardized Z-space
        mc_z = complexity_guided_mc_paths(
            history=z_raw, attractor_pred=z_future_pred, threshold=threshold,
            current_p=last_p, future_p=future_p, hurst=hurst, lyapunov=lyap,
            csd=csd, n_scenarios=n_scenarios, seed=seed
        )
    
        # Invert transform from Z-space back to physical units
        mc = {
            "median": full_scaler.inverse_transform(mc_z["median"]),
            "q_low": full_scaler.inverse_transform(mc_z["q_low"]),
            "q_high": full_scaler.inverse_transform(mc_z["q_high"]),
            "future_progress": future_p
        }
        # Contrôle final des 29 estimateurs sur chaque trajectoire prédictive MC.
        # Les chemins sont réévalués en espace Z, cohérent avec le moteur MC;
        # les scénarios restent des réalisations indépendantes, pas une série temporelle.
        predictive_mc_complexity = _evaluate_predictive_mc_complexity_paths(
            z_raw, mc_z.get('paths', np.empty((0, len(future_p)))), min_len=50
        )
    
        # Comparative Monte Carlo Ablation on out-of-sample test set
        ablation_res = compare_monte_carlo_regimes(
            history=train_y,
            attractor_pred=y_test_pred,
            threshold=train_threshold,
            future_p=test_p,
            actual_future=test_y,
            hurst=hurst,
            lyapunov=lyap,
            csd=csd,
            n_scenarios=n_scenarios,
            seed=seed
        )
        ablation_scorecard = ablation_res.get("ablation_scorecard", {})
    
        y_last = float(y_raw[-1])
        y_med_end = float(mc["median"][-1]) if len(mc["median"]) > 0 else y_last
        rel_change = (y_med_end - y_last) / max(1e-6, abs(y_last))
    
        neutral_band = risk_prof.get("neutral_band", 0.03)
        if rel_change > neutral_band:
            direction = "up"
        elif rel_change < -neutral_band:
            direction = "down"
        else:
            direction = "flat"
        
        safe_dir_acc = dir_acc if np.isfinite(dir_acc) else 50.0
        safe_r2 = max(0.0, r2_val) if (r2_val is not None and np.isfinite(r2_val)) else 0.0
        l1_conf = float(np.clip(0.40 + 0.35 * (safe_dir_acc / 100.0) + 0.15 * safe_r2, 0.25, 0.95))
        if not np.isfinite(l1_conf):
            l1_conf = 0.50

        return {
            "status": "ok",
            "target_col": target_col,
            "horizon": int(horizon),
            "direction": direction,
            "relative_change": rel_change,
            "last_value": y_last,
            "expected_value": y_med_end,
            "confidence": l1_conf,
            "validation": {
                "r2": r2_val, "mape": mape_val, "directional_accuracy": dir_acc
            },
            "walk_forward": walk_forward_validation(c_raw, y_raw, horizon=min(horizon, max(3, n_holdout)), n_splits=4),
            "ablation_scorecard": ablation_scorecard,
            "predictive_mc_complexity": predictive_mc_complexity,
            "saliency": saliency_info,
            "time_arrow_inverted": was_inverted,
            "attractor_r2": full_attractor.get("r2"),
            "mc": mc
        }



    def _summarize_horizon(r: Dict[str, Any]) -> Dict[str, Any]:
        """Résumé JSON-safe d'un run L1 mono-horizon (pas de référence circulaire,
    pas de duplication du MC complet 12x dans le JSON)."""
        return {
            "status": r.get("status"),
            "horizon": r.get("horizon"),
            "direction": r.get("direction"),
            "relative_change": r.get("relative_change"),
            "confidence": r.get("confidence"),
            "last_value": r.get("last_value"),
            "expected_value": r.get("expected_value"),
            "validation": r.get("validation"),
            "walk_forward": r.get("walk_forward"),
        }


    def _aggregate_multi_horizon(by_horizon: Dict[int, Dict[str, Any]]) -> Dict[str, Any]:
        """v5.6 : consensus L1 sur plusieurs horizons.
    Vote pondéré par confiance, pas moyenne des directions. Retourne le bloc
    multi_horizon stocké dans L1 et réutilisé par L7 (pondération par stabilité).
    """
        hs = sorted(by_horizon.keys())
        ok = [h for h in hs if by_horizon[h].get("status") == "ok"]
        if not ok:
            return {
                "status": "insufficient",
                "horizons_tested": hs,
                "horizons_ok": [],
                "consensus_direction": "indeterminate",
                "consensus_probability": 0.0,
                "stability": 0.0,
                "horizon_sensitivity": "indisponible",
                "direction_flips": 0,
                "per_horizon": {},
                "note": "Aucun horizon L1 ok.",
            }
        votes = {"up": 0.0, "down": 0.0, "flat": 0.0}
        for h in ok:
            r = by_horizon[h]
            w = float(r.get("confidence") or 0.5)
            d = r.get("direction") or "flat"
            votes[d] = votes.get(d, 0.0) + w
        total = sum(votes.values()) or 1.0
        consensus = max(votes, key=lambda k: votes[k])
        consensus_prob = float(votes[consensus] / total)
        agree = sum(1 for h in ok if by_horizon[h].get("direction") == consensus)
        stability = float(agree / len(ok)) if ok else 0.0
        dirs_sorted = [by_horizon[h].get("direction") for h in ok]
        flips = sum(1 for a, b in zip(dirs_sorted, dirs_sorted[1:]) if a != b)
        if stability >= 0.8:
            sens = "stable"
        elif stability >= 0.6:
            sens = "modere"
        else:
            sens = "instable / dependant de l horizon"
        rels = [float(by_horizon[h].get("relative_change") or 0.0) for h in ok]
        confs = [float(by_horizon[h].get("confidence") or 0.5) for h in ok]
        return {
            "status": "ok",
            "horizons_tested": hs,
            "horizons_ok": ok,
            "consensus_direction": consensus,
            "consensus_probability": consensus_prob,
            "votes": votes,
            "stability": stability,
            "horizon_sensitivity": sens,
            "direction_flips": int(flips),
            "per_horizon": {
                int(h): {
                    "direction": by_horizon[h].get("direction"),
                    "relative_change": by_horizon[h].get("relative_change"),
                    "confidence": by_horizon[h].get("confidence"),
                    "expected_value": by_horizon[h].get("expected_value"),
                    "validation": by_horizon[h].get("validation"),
                } for h in ok
            },
            "median_relative_change": float(np.median(rels)) if rels else 0.0,
            "min_relative_change": float(np.min(rels)) if rels else 0.0,
            "max_relative_change": float(np.max(rels)) if rels else 0.0,
            "median_confidence": float(np.median(confs)) if confs else 0.5,
            "note": (
                f"L1 sur {len(ok)} horizon(s) : consensus={consensus} "
                f"(prob={consensus_prob:.2f}), stabilite={stability:.2f}, "
                f"sensibilite={sens}, flips={flips}. "
                "Si stabilite < 0.60, la direction depend de l horizon : "
                "ne pas rapporter un seul horizon comme vérité."
                if len(ok) > 1 else
                "Un seul horizon testé : pas de test de sensibilité. Utiliser --horizons '1-12'."
            ),
        }


    def level_target_universal(
        source_df: pd.DataFrame,
        target_col: str,
        control_col: str,
        data: Dict[str, Any],
        horizon: int = None,
        horizons: Any = None,
        n_scenarios: int = 48,
        risk_prof: Dict[str, Any] = None,
        seed: int = 42,
        progress_axis: Optional[np.ndarray] = None,
    ) -> Dict[str, Any]:
        """v5.6 : L1 multi-horizons.
    - horizons=[1..12] (défaut) -> 1 appel mono-horizon par horizon, puis consensus.
    - horizon=7 ou horizons=[7] -> comportement mono-horizon legacy, + bloc multi_horizon à 1 horizon.
    Champs top-level = consensus (direction, relative_change médiane, confiance médiane),
    pour que L7 lise directement le consensus. Le détail par horizon est dans
    ['multi_horizon']['per_horizon'] et ['horizons'].
    """
        hs = _resolve_horizons(horizon=horizon, horizons=horizons)
        if len(hs) == 1:
            single = _level_target_single_horizon(
                source_df, target_col, control_col, data, hs[0],
                n_scenarios, risk_prof, seed, progress_axis,
            )
            # v5.6 fix : horizons = résumé, JAMAIS {h: single} (référence circulaire -> json.dump plante).
            single["horizons"] = {int(hs[0]): _summarize_horizon(single)}
            single["multi_horizon"] = _aggregate_multi_horizon({int(hs[0]): single})
            return single
        by_h = {}
        for h in hs:
            try:
                by_h[int(h)] = _level_target_single_horizon(
                    source_df, target_col, control_col, data, h,
                    n_scenarios, risk_prof, seed, progress_axis,
                )
            except Exception as e:
                by_h[int(h)] = {"status": "error", "horizon": int(h), "error": str(e)}
        agg = _aggregate_multi_horizon(by_h)
        ok = agg.get("horizons_ok") or []
        if not ok:
            # Aucun horizon ok : retourner un L1 en échec explicite, pas un consensus inventé.
            return {
                "status": "insufficient",
                "target_col": target_col,
                "horizon": None,
                "horizons": by_h,
                "multi_horizon": agg,
                "direction": "flat",
                "relative_change": 0.0,
                "confidence": 0.0,
                "last_value": None,
                "expected_value": None,
                "validation": {"r2": None, "mape": None, "directional_accuracy": None},
                "walk_forward": {"status": "insufficient_data"},
            }
        # Top-level = consensus. mc / expected_value = horizon le plus long (projection la plus lointaine).
        h_max = max(ok)
        ref = by_h[h_max]
        out = dict(ref)  # copie du run horizon max (mc, validation, walk_forward, saliency...)
        out["horizon"] = None  # plus un seul horizon : voir multi_horizon / horizons
        # v5.6 fix : horizons = résumés JSON-safe, pas les 12 runs complets (MC 12x).
        out["horizons"] = {int(h): _summarize_horizon(by_h[h]) for h in by_h}
        out["multi_horizon"] = agg
        out["direction"] = agg["consensus_direction"]
        out["relative_change"] = agg["median_relative_change"]
        out["confidence"] = agg["median_confidence"]
        out["expected_value"] = ref.get("expected_value")
        # Validation agrégée médiane sur horizons ok (en plus du détail par horizon).
        r2s = [by_h[h].get("validation", {}).get("r2") for h in ok if by_h[h].get("validation", {}).get("r2") is not None and np.isfinite(by_h[h]["validation"]["r2"])]
        das = [by_h[h].get("validation", {}).get("directional_accuracy") for h in ok if by_h[h].get("validation", {}).get("directional_accuracy") is not None and np.isfinite(by_h[h]["validation"]["directional_accuracy"])]
        out["validation"] = dict(ref.get("validation") or {})
        out["validation"]["multi_horizon_median_r2"] = float(np.median(r2s)) if r2s else None
        out["validation"]["multi_horizon_median_directional_accuracy"] = float(np.median(das)) if das else None
        return out


    # =============================================================================
    # v5.9.0 — L7a / L7b : DEUX L7, DEUX JOBS. NE PAS FUSIONNER.
    # -----------------------------------------------------------------------------
    # L7a-COHERENCE (existant, inchange) : level_coherence_universal().
    #   Vote pondere L1+L2+L3+L4+L5+L6, poids de domaine, saliency semantique.
    #   Sortie : UP / DOWN / FLAT + confiance. Ne prouve rien, ne teste pas la stabilite.
    # L7b-ROBUSTESSE (nouveau, ci-dessous) : audit de robustesse.
    #   Sortie : ROBUSTE / FRAGILE / INDETERMINE + checks PASS / FAIL.
    #   Ne sort JAMAIS UP / DOWN. Ne vote pas. Ne change pas L7a.
    #   Ne utilise ni poids de domaine, ni saliency.
    # Modes :
    #   - "off"   : L7b desactive, sortie = {status: disabled}.
    #   - "light" (defaut) : sans re-run. Utilise stabilites horizon deja calculees,
    #                        walk-forward deja calcule, disagreement L7a.
    #   - "full"  (--l7b-full) : 4 re-runs en mode off (anti-recursion) :
    #                        graine 123, fenetre 80%, melange, log.
    #                        Cout ~ 3-4x un run. Echec d un re-run = INDETERMINE, jamais crash du run principal.
    # =============================================================================

    def _l7b_safe_float(x):
        try:
            if x is None:
                return None
            v = float(x)
            if not np.isfinite(v):
                return None
            return v
        except Exception:
            return None


    def _l7b_extract_summary(result):
        """Extrait le minimum necessaire d un run pour L7b, sans dependre du detail interne."""
        if not isinstance(result, dict):
            return None
        try:
            casc = result.get("five_threshold_cascade") or {}
            holo = result.get("holographic_tension_state") or {}
            levels = result.get("prediction_levels") or {}
            l7 = levels.get("L7_consensus") or levels.get("L7a_coherence") or {}
            t0 = _l7b_safe_float(casc.get("T_0_Monte_Carlo_Central"))
            delta = _l7b_safe_float(holo.get("Delta_tension"))
            if delta is None:
                delta = _l7b_safe_float(holo.get("spectral_width_delta"))
            if delta is None:
                dv = holo.get("D_vector") or {}
                if isinstance(dv, dict):
                    d_sat = _l7b_safe_float(dv.get("d_sat"))
                    d_div = _l7b_safe_float(dv.get("d_div"))
                    if d_sat is not None and d_div is not None:
                        delta = float(d_div - d_sat)
            return {
                "T0_pct": t0,
                "consensus_direction": (l7.get("consensus_direction") if isinstance(l7, dict) else None),
                "global_confidence": _l7b_safe_float(l7.get("global_confidence")) if isinstance(l7, dict) else None,
                "Delta": delta,
                "dominant_regime": holo.get("dominant_regime") if isinstance(holo, dict) else None,
                "L7_status": (l7.get("status") if isinstance(l7, dict) else None),
            }
        except Exception:
            return None


    def level_robustness_L7b_light(L1, L3, L5, L7, adaptive_wf, cascade, holographic_tension):
        """L7b-LIGHT : sans re-run. A partir de ce qui est deja calcule."""
        try:
            if not isinstance(L7, dict) or L7.get("status") != "ok":
                return {"version": "L7b-ROBUSTESSE", "mode": "light", "status": "ok",
                        "verdict": "INDETERMINE",
                        "lecture": "L7a non ok, L7b ne peut pas auditer. Ne pas interpreter L7a seul.",
                        "ne_pas_confondre": "L7a-COHERENCE = vote interne UP/DOWN/FLAT. L7b-ROBUSTESSE = audit ROBUSTE/FRAGILE/INDETERMINE. Ne jamais moyenner les deux.",
                        "checks": {"raison": {"statut": "INDETERMINE", "detail": "L7a status != ok"}}}
            h1 = _l7b_safe_float(L7.get("l1_horizon_stability"))
            h3 = _l7b_safe_float(L7.get("l3_horizon_stability"))
            h5 = _l7b_safe_float(L7.get("l5_horizon_stability"))
            stabs = [v for v in [h1, h3, h5] if v is not None]
            if stabs:
                min_stab = min(stabs)
                if min_stab >= 0.80:
                    chk_h = {"statut": "PASS", "min_stabilite_horizon": round(min_stab, 3),
                             "stabilites": {"L1": h1, "L3": h3, "L5": h5},
                             "detail": "Stabilite horizon >= 0.80 sur L1/L3/L5."}
                elif min_stab < 0.50:
                    chk_h = {"statut": "FAIL", "min_stabilite_horizon": round(min_stab, 3),
                             "stabilites": {"L1": h1, "L3": h3, "L5": h5},
                             "detail": "Stabilite horizon < 0.50 : la direction change selon l horizon."}
                else:
                    chk_h = {"statut": "FAIL", "min_stabilite_horizon": round(min_stab, 3),
                             "stabilites": {"L1": h1, "L3": h3, "L5": h5},
                             "detail": "Stabilite horizon entre 0.50 et 0.80 : fragile, ne pas trancher."}
            else:
                chk_h = {"statut": "INDETERMINE", "detail": "Aucune stabilite horizon disponible (mono-horizon ?). Utiliser --horizons '1-12' ou --l7b-full."}
            wf = adaptive_wf if isinstance(adaptive_wf, dict) else {}
            t0_std = _l7b_safe_float(wf.get("t0_std"))
            if t0_std is None:
                chk_wf = {"statut": "INDETERMINE", "detail": "Walk-forward t0_std indisponible."}
            elif t0_std <= 10.0:
                chk_wf = {"statut": "PASS", "t0_std": round(t0_std, 3), "detail": "T0 stable en walk-forward (t0_std <= 10)."}
            elif t0_std > 20.0:
                chk_wf = {"statut": "FAIL", "t0_std": round(t0_std, 3), "detail": "T0 tres variable en walk-forward (t0_std > 20)."}
            else:
                chk_wf = {"statut": "FAIL", "t0_std": round(t0_std, 3), "detail": "T0 moyennement variable en walk-forward (10 < t0_std <= 20)."}
            sem = L7.get("semantic_split") or {}
            disagreement = bool(sem.get("disagreement")) if isinstance(sem, dict) else False
            contradiction = _l7b_safe_float(L7.get("contradiction_penalty"))
            if disagreement or (contradiction is not None and contradiction >= 0.20):
                chk_coh = {"statut": "FAIL", "disagreement": disagreement, "contradiction_penalty": contradiction,
                           "target_direction": sem.get("target_direction"), "regime_structural_direction": sem.get("regime_structural_direction"),
                           "detail": "Cible (L1) et regime (L3/L6) ne disent pas la meme chose. Reporter les deux, ne pas forcer un seul sens."}
            else:
                chk_coh = {"statut": "PASS", "disagreement": False, "contradiction_penalty": contradiction,
                           "detail": "Cible et regime alignes ou non-informes, pas de desaccord directionnel."}
            checks = {"stabilite_horizon": chk_h, "stabilite_walkforward": chk_wf, "coherence_interne": chk_coh,
                      "note_graine_fenetre_melange": "Non testes en mode light. Utiliser --l7b-full pour graine / fenetre / melange / echelle."}
            if any(c.get("statut") == "FAIL" for c in [chk_h, chk_wf, chk_coh]):
                verdict = "FRAGILE"
                lecture = "Au moins un check light FAIL. Ne pas utiliser L7a seul pour decider. Passer en --l7b-full pour confirmer."
            elif any(c.get("statut") == "INDETERMINE" for c in [chk_h, chk_wf, chk_coh]):
                verdict = "INDETERMINE"
                lecture = "Checks light incomplets. Ne pas trancher, passer en --l7b-full."
            else:
                verdict = "ROBUSTE"
                lecture = "Checks light tous PASS. Cela ne prouve pas L7a, cela dit que L7a est stable sur horizon / walk-forward / coherence interne."
            return {"version": "L7b-ROBUSTESSE", "mode": "light", "status": "ok", "verdict": verdict,
                    "lecture": lecture,
                    "ne_pas_confondre": "L7a-COHERENCE = vote interne UP/DOWN/FLAT. L7b-ROBUSTESSE = audit ROBUSTE/FRAGILE/INDETERMINE. Ne jamais moyenner les deux.",
                    "checks": checks}
        except Exception as _e:
            return {"version": "L7b-ROBUSTESSE", "mode": "light", "status": "error", "verdict": "INDETERMINE",
                    "lecture": "L7b-light en erreur, ne pas interpreter L7a seul.",
                    "ne_pas_confondre": "L7a-COHERENCE = vote interne UP/DOWN/FLAT. L7b-ROBUSTESSE = audit ROBUSTE/FRAGILE/INDETERMINE.",
                    "detail": str(_e), "checks": {}}


    def level_robustness_L7b_from_summaries(ref, seed_alt, window_80, shuffled, log_run):
        """L7b-FULL : a partir des resumes des 4 re-runs. Ne vote jamais UP/DOWN."""
        try:
            if ref is None:
                return {"version": "L7b-ROBUSTESSE", "mode": "full", "status": "error", "verdict": "INDETERMINE",
                        "lecture": "Resume de reference manquant, audit impossible.", "checks": {}}
            t0_ref = ref.get("T0_pct")
            dir_ref = ref.get("consensus_direction")
            delta_ref = ref.get("Delta")
            # 1. Graine
            if seed_alt is None:
                chk_graine = {"statut": "INDETERMINE", "detail": "Re-run graine 123 echoue ou indisponible."}
            else:
                d = abs(t0_ref - seed_alt.get("T0_pct")) if (t0_ref is not None and seed_alt.get("T0_pct") is not None) else None
                same_dir = (seed_alt.get("consensus_direction") == dir_ref)
                if d is not None and d <= 5.0 and same_dir:
                    chk_graine = {"statut": "PASS", "T0_ref": t0_ref, "T0_graine_123": seed_alt.get("T0_pct"), "ecart_T0": round(d, 3),
                                  "direction_ref": dir_ref, "direction_graine_123": seed_alt.get("consensus_direction"),
                                  "detail": "T0 stable a 5 points et direction identique entre graines."}
                else:
                    chk_graine = {"statut": "FAIL", "T0_ref": t0_ref, "T0_graine_123": seed_alt.get("T0_pct"), "ecart_T0": (round(d, 3) if d is not None else None),
                                  "direction_ref": dir_ref, "direction_graine_123": seed_alt.get("consensus_direction"),
                                  "detail": "Seule la graine change et T0 ou direction bouge : direction L7a non fiable."}
            # 2. Fenetre
            if window_80 is None:
                chk_fen = {"statut": "INDETERMINE", "detail": "Re-run fenetre 80% echoue ou indisponible."}
            else:
                d = abs(t0_ref - window_80.get("T0_pct")) if (t0_ref is not None and window_80.get("T0_pct") is not None) else None
                same_dir = (window_80.get("consensus_direction") == dir_ref)
                if d is not None and d <= 10.0 and same_dir:
                    chk_fen = {"statut": "PASS", "T0_ref": t0_ref, "T0_fenetre_80": window_80.get("T0_pct"), "ecart_T0": round(d, 3),
                               "direction_ref": dir_ref, "direction_fenetre_80": window_80.get("consensus_direction"),
                               "detail": "T0 stable a 10 points et direction identique a 80% de la fenetre."}
                else:
                    chk_fen = {"statut": "FAIL", "T0_ref": t0_ref, "T0_fenetre_80": window_80.get("T0_pct"), "ecart_T0": (round(d, 3) if d is not None else None),
                               "direction_ref": dir_ref, "direction_fenetre_80": window_80.get("consensus_direction"),
                               "detail": "T0 suit la fin de fenetre ou direction flip a 80% : T0 relatif a la fenetre, pas absolu."}
            # 3. Melange
            if shuffled is None:
                chk_mel = {"statut": "INDETERMINE", "detail": "Re-run melange echoue ou indisponible."}
            else:
                d_sh = shuffled.get("Delta")
                if d_sh is None or (delta_ref is not None and d_sh < 0.5 * delta_ref) or shuffled.get("T0_pct") is None or shuffled.get("L7_status") != "ok":
                    chk_mel = {"statut": "PASS", "T0_ref": t0_ref, "T0_melange": shuffled.get("T0_pct"), "Delta_ref": delta_ref, "Delta_melange": d_sh,
                               "detail": "Signal s effondre quand l ordre est casse : il depend bien de l ordre temporel."}
                elif delta_ref is not None and d_sh is not None and d_sh >= 0.8 * delta_ref:
                    chk_mel = {"statut": "FAIL", "T0_ref": t0_ref, "T0_melange": shuffled.get("T0_pct"), "Delta_ref": delta_ref, "Delta_melange": d_sh,
                               "detail": "T0 persiste et Delta persiste sans ordre temporel : signal venant de la distribution, pas de l ordre."}
                else:
                    chk_mel = {"statut": "PASS", "T0_ref": t0_ref, "T0_melange": shuffled.get("T0_pct"), "Delta_ref": delta_ref, "Delta_melange": d_sh,
                               "detail": "Delta melange nettement plus faible que Delta original."}
            # 4. Echelle : INFORMATIF seulement, jamais FAIL.
            if log_run is None:
                chk_ech = {"statut": "INDETERMINE", "sensibilite": "INCONNUE", "detail": "Re-run log echoue ou cible <= 0, log impossible."}
            else:
                d = abs(t0_ref - log_run.get("T0_pct")) if (t0_ref is not None and log_run.get("T0_pct") is not None) else None
                same_dir = (log_run.get("consensus_direction") == dir_ref)
                if d is not None and d > 20.0 or not same_dir:
                    chk_ech = {"statut": "INFORMATIF", "sensibilite": "SENSIBLE", "T0_ref": t0_ref, "T0_log": log_run.get("T0_pct"),
                               "direction_ref": dir_ref, "direction_log": log_run.get("consensus_direction"),
                               "detail": "Log change T0 ou direction : pipeline sensible a l echelle. Assumer si voulu, avertir si biomarqueur en log standard."}
                else:
                    chk_ech = {"statut": "INFORMATIF", "sensibilite": "INVARIANT", "T0_ref": t0_ref, "T0_log": log_run.get("T0_pct"),
                               "direction_ref": dir_ref, "direction_log": log_run.get("consensus_direction"),
                               "detail": "Log ne change ni T0 ni direction : invariant d echelle sur ce cas."}
            checks = {"graine": chk_graine, "fenetre": chk_fen, "melange": chk_mel, "echelle": chk_ech}
            decisifs = [chk_graine, chk_fen, chk_mel]
            if any(c.get("statut") == "FAIL" for c in decisifs):
                verdict = "FRAGILE"
                lecture = "Au moins un check decisif FAIL (graine / fenetre / melange). Ne pas utiliser L7a seul pour decider."
            elif any(c.get("statut") == "INDETERMINE" for c in decisifs):
                verdict = "INDETERMINE"
                lecture = "Checks decisifs incomplets. Ne pas trancher."
            else:
                verdict = "ROBUSTE"
                lecture = "Graine, fenetre et melange tous PASS. L7a est stable a ces trois stress. Cela ne prouve pas L7a, cela dit qu il survit a ces stress."
            return {"version": "L7b-ROBUSTESSE", "mode": "full", "status": "ok", "verdict": verdict,
                    "lecture": lecture,
                    "ne_pas_confondre": "L7a-COHERENCE = vote interne UP/DOWN/FLAT. L7b-ROBUSTESSE = audit ROBUSTE/FRAGILE/INDETERMINE. Ne jamais moyenner les deux.",
                    "reference": ref, "checks": checks}
        except Exception as _e:
            return {"version": "L7b-ROBUSTESSE", "mode": "full", "status": "error", "verdict": "INDETERMINE",
                    "lecture": "L7b-full en erreur, ne pas interpreter L7a seul.", "detail": str(_e), "checks": {}}


    def _run_l7b_full_checks(csv_path, target_col, control_col, domain, risk, horizon, horizons, seed, mode, base_out_path, target_policy, target_resolution, control_selection_info, max_workers):
        """Lance les 4 re-runs L7b en mode off (anti-recursion). Echec partiel = INDETERMINE, jamais crash."""
        import tempfile
        import shutil
        tmp_root = Path(base_out_path) / "_l7b_tmp"
        try:
            tmp_root.mkdir(parents=True, exist_ok=True)
            df0 = pd.read_csv(csv_path)
            df0.columns = df0.columns.str.strip().str.replace('"', '').str.replace("'", "")
            if target_col not in df0.columns or control_col not in df0.columns:
                return level_robustness_L7b_from_summaries({"T0_pct": None, "consensus_direction": None, "Delta": None}, None, None, None, None)
            # Fichiers temporaires
            # 1. Graine : meme fichier, graine differente
            seed_alt = int(seed) + 81 if int(seed) != 123 else 42
            # 2. Fenetre 80%
            df_win = df0.iloc[:max(50, int(len(df0) * 0.80))].copy()
            p_win = tmp_root / "l7b_fenetre80.csv"
            df_win.to_csv(p_win, index=False)
            # 3. Melange : melanger la cible, garder le controle
            rng = np.random.default_rng(int(seed) + 999)
            df_sh = df0.copy()
            vals = df_sh[target_col].values.copy()
            rng.shuffle(vals)
            df_sh[target_col] = vals
            p_sh = tmp_root / "l7b_melange.csv"
            df_sh.to_csv(p_sh, index=False)
            # 4. Log : seulement si cible > 0 partout
            p_log = None
            try:
                if bool((df0[target_col].values > 0).all()):
                    df_log = df0.copy()
                    df_log[target_col] = np.log(df_log[target_col].values.astype(float))
                    p_log = tmp_root / "l7b_log.csv"
                    df_log.to_csv(p_log, index=False)
            except Exception:
                p_log = None
            def _one(csv_p, seed_v, sub):
                try:
                    out = tmp_root / sub
                    out.mkdir(parents=True, exist_ok=True)
                    res = _run_full_unified_pipeline_single(
                        csv_path=str(csv_p), target_col=target_col, control_col=control_col,
                        domain=domain, risk=risk, horizon=horizon, horizons=horizons,
                        n_scenarios=48, seed=int(seed_v), output_dir=str(out), mode=mode,
                        harmonic_validation=False, harmonic_params=None,
                        control_selection_info=None, max_workers=max_workers,
                        target_policy=target_policy, target_resolution=target_resolution,
                        triangulation_estimators=None, l7b_mode="off",
                    )
                    return _l7b_extract_summary(res)
                except Exception as _e:
                    print(f"[L7b-FULL] re-run {sub} echoue, check = INDETERMINE : {_e}")
                    return None
            # Reference summary : on le recalcule a partir du run principal via le fichier JSON deja ecrit ? Non : on le passe en argument dans le caller.
            # Ici on ne relance pas la reference, le caller la fournit. Cette fonction est appelee avec ref deja calcule dans le caller, voir ci-dessous.
            # Pour garder la fonction autonome, on ne fait que les 4 re-runs et on retourne leurs resumes.
            return {"seed_alt": _one(str(csv_path), seed_alt, "seed123"),
                    "window_80": _one(str(p_win), int(seed), "fenetre80"),
                    "shuffled": _one(str(p_sh), int(seed), "melange"),
                    "log_run": (_one(str(p_log), int(seed), "log") if p_log is not None else None),
                    "tmp_root": str(tmp_root)}
        except Exception as _e:
            print(f"[L7b-FULL] preparation echoue : {_e}")
            return {"seed_alt": None, "window_80": None, "shuffled": None, "log_run": None, "tmp_root": str(tmp_root)}



    def level_coherence_universal(
        L1: Dict[str, Any],
        L3: Dict[str, Any],
        L4: Dict[str, Any],
        L5: Dict[str, Any],
        L6: Dict[str, Any],
        domain_weights: Dict[str, float],
        risk_prof: Dict[str, Any],
        domain_name: str = "generic",
        target_name: str = "Close"
    ) -> Dict[str, Any]:
        emp_saliency = L1.get("saliency", {}).get("saliency", 1)
        saliency = get_domain_target_semantic_direction(domain_name, target_name, emp_saliency)
    
        votes = {"up": 0.0, "down": 0.0, "flat": 0.0}
    
        # v5.6/v5.8 : multi-horizons L1/L3/L5 → stabilité module le poids du vote
        _mh1 = L1.get("multi_horizon") or {}
        _h_stab = float(_mh1.get("stability", 1.0)) if _mh1 else 1.0
        _h_sens = _mh1.get("horizon_sensitivity", "stable" if not _mh1 else _mh1.get("horizon_sensitivity"))
        _mh3 = L3.get("multi_horizon") or {}
        _l3_stab = float(_mh3.get("stability", 1.0)) if _mh3 else 1.0
        _mh5 = L5.get("multi_horizon") or {}
        _l5_stab = float(_mh5.get("stability", 1.0)) if _mh5 else 1.0

        if L1.get("status") == "ok":
            d = L1["direction"]
            w = _sf(domain_weights.get("L1_direction", 0.25) * L1.get("confidence", 0.5) * _h_stab, 0.0)  # v6.1 C3
            votes[d] = votes.get(d, 0) + w
            rel = abs(L1.get("relative_change") or 0)
            if rel > risk_prof.get("neutral_band", 0.03) * 2:
                votes[d] += _sf(domain_weights.get("L2_magnitude", 0.15) * 0.6 * L1.get("confidence", 0.5) * _h_stab, 0.0)  # v6.1 C3
            
        trans_dir = "up" if saliency > 0 else "down"
    
        if L3.get("status") == "ok":
            w = _sf(domain_weights.get("L3_regime", 0.20) * L3.get("confidence", 0.5) * _l3_stab, 0.0)  # v6.1 C3
            if L3.get("state") in ("post", "transition"):
                votes[trans_dir] += w * 0.70
                votes["flat"] += w * 0.15
            else:
                votes["flat"] += w * 0.50
            
        if L4.get("status") == "ok" and L4.get("level") != "unknown":
            w = _sf(domain_weights.get("L4_risk", 0.20) * L4.get("confidence", 0.5), 0.0)  # v6.1 C3
            if L4.get("level") == "high":
                if trans_dir is not None:
                    votes[trans_dir] += w * 0.60
                votes["flat"] += w * 0.20
            else:
                votes["flat"] += w * 0.35
            
        if L5.get("status") == "ok" and L5.get("alerts"):
            w = _sf(domain_weights.get("L5_complexity", 0.15) * L5.get("confidence", 0.5) * _l5_stab, 0.0)  # v6.1 C3
            if trans_dir is not None:
                votes[trans_dir] += w * 0.50
            votes["flat"] += w * 0.20
        
        raw_total = sum(votes.values())
        if raw_total <= 1e-9:
            return {
                "status": "insufficient_data",
                "consensus_direction": "indeterminate",
                "probabilities": {"up": 0.0, "down": 0.0, "flat": 0.0},
                "global_confidence": 0.0,
                "contradiction_penalty": 0.0,
                "physical_saliency_sigma": saliency,
                "semantic_split": {
                    "target_direction": None,
                    "regime_state": None,
                    "disagreement": False,
                    "note": "Données insuffisantes pour un split sémantique.",
                },
            }
        
        total = raw_total + 1e-12
        probs = {k: _safe_divide(v, total) for k, v in votes.items()}
        consensus_dir = max(probs, key=probs.get)
        consensus_strength = probs[consensus_dir]
    
        contradiction = 0.0
        l1_d = None
        if L1.get("status") == "ok":
            l1_d = L1.get("direction")
            if l1_d != consensus_dir and l1_d != "flat" and consensus_dir != "flat":
                contradiction = 0.20

        # v5.8 : split sémantique cible vs régime (ne force pas un seul sens)
        regime_state = L3.get("state") if L3.get("status") == "ok" else None
        regime_side = None
        if regime_state in ("post", "transition", "transition_early"):
            regime_side = trans_dir  # direction "structurelle" du domaine
        elif regime_state == "pre":
            regime_side = "flat"
        target_dir = l1_d
        disagreement = bool(
            target_dir is not None and target_dir != "flat"
            and regime_side is not None and regime_side != "flat"
            and target_dir != regime_side
        )
        if disagreement:
            # Pénalité additionnelle douce : le désaccord sémantique est informatif, pas une erreur
            contradiction = max(float(contradiction), 0.12)
            
        def _safe_conf(level_dict, default=0.0):
            if not level_dict or not isinstance(level_dict, dict):
                return default
            c = level_dict.get("confidence", default)
            return float(c) if (c is not None and np.isfinite(c)) else default

        confs = [
            _safe_conf(L1) * domain_weights.get("L1_direction", 0.25) if L1.get("status") == "ok" else 0.0,
            _safe_conf(L3) * domain_weights.get("L3_regime", 0.20) if L3.get("status") == "ok" else 0.0,
            _safe_conf(L4) * domain_weights.get("L4_risk", 0.20) if L4.get("status") == "ok" and L4.get("level") != "unknown" else 0.0,
            _safe_conf(L5) * domain_weights.get("L5_complexity", 0.15) if L5.get("status") == "ok" else 0.0,
            _safe_conf(L6) * domain_weights.get("L6_next_threshold", 0.10),
        ]
        base_conf = _safe_divide(float(np.sum(confs)), float(sum(domain_weights.values())))
        if not np.isfinite(base_conf):
            base_conf = 0.50
        global_conf = float(np.clip(base_conf * consensus_strength * (1.0 - contradiction), 0.0, 0.98))
        if not np.isfinite(global_conf):
            global_conf = 0.50

        semantic_split = {
            "target_direction": target_dir,
            "target_relative_change": L1.get("relative_change") if L1.get("status") == "ok" else None,
            "target_confidence": L1.get("confidence") if L1.get("status") == "ok" else None,
            "regime_state": regime_state,
            "regime_structural_direction": regime_side,
            "regime_crossing_prob": L3.get("crossing_prob") if L3.get("status") == "ok" else None,
            "disagreement": disagreement,
            "interpretation": (
                "La cible (L1) et le régime (L3/L6) ne disent pas la même chose : "
                "reporter les deux, ne pas forcer un seul sens."
                if disagreement else
                "Cible et régime alignés ou non-informés (pas de désaccord directionnel)."
            ),
            "l1_horizon_stability": _h_stab,
            "l3_horizon_stability": _l3_stab,
            "l5_horizon_stability": _l5_stab,
        }
    
        return {
            "status": "ok",
            "consensus_direction": consensus_dir,
            "probabilities": probs,
            "global_confidence": global_conf,
            "contradiction_penalty": contradiction,
            "physical_saliency_sigma": saliency,
            "semantic_split": semantic_split,
            # v5.6/v5.8 : traçabilité multi-horizons
            "l1_horizon_stability": _h_stab,
            "l1_horizon_sensitivity": _h_sens,
            "l1_horizons_tested": (_mh1.get("horizons_tested") if _mh1 else None),
            "l3_horizon_stability": _l3_stab,
            "l3_horizons_tested": (_mh3.get("horizons_tested") if _mh3 else None),
            "l5_horizon_stability": _l5_stab,
            "l5_horizons_tested": (_mh5.get("horizons_tested") if _mh5 else None),
            "l1_horizon_note": (
                _mh1.get("note") if _mh1 else
                "L1 mono-horizon legacy (pas de test de sensibilité)."
            ),
        }



    # =============================================================================
    # v4.2.1 — RÉSOLUTION DU CONTRÔLE + VALIDATION HARMONIQUE INTÉGRÉE
    # =============================================================================
    # Ces deux helpers sont les SEULS nouveaux points d'entrée de v4.2.1.
    # Le cœur (scan, estimateurs, Q1-Q6, L1-L7) n'est pas touché.

    def _sanitize_control_name(name):
        """Nom de sous-dossier sûr pour un nom de colonne (sans regex)."""
        out = []
        for ch in str(name):
            out.append(ch if (ch.isalnum() or ch in "_-.") else "_")
        return "".join(out) or "controle"


    def resolve_control_columns(df, requested_single=None, requested_list=None,
                                control_mode="single", default_column=None):
        """Résout la liste des contrôles à tester, avec repli SIGNALÉ.

    Retour : (controls, info) où info contient mode, demandes, contrôles
    retenus, fallback_used, fallback_reason et missing_controls.
    Règles :
      - single : la colonne demandée si elle existe, sinon repli sur la
        première colonne numérique (ou la première colonne du CSV).
      - multi : les colonnes demandées présentes et numériques ; les
        absentes sont listées dans missing_controls ; si aucune n'est
        valide, repli comme en single.
      - all : toutes les colonnes numériques, chacune à son tour.
    Le repli ne se déclenche QUE sur colonne absente / liste vide /
    absence de colonne numérique. Une colonne présente mais inutilisable
    (que des NaN après conversion) fait échouer son run, elle ne bascule
    pas silencieusement sur une autre colonne.
    """
        all_cols = list(df.columns)
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        mode = str(control_mode or "single").lower()
        if mode not in ("single", "multi", "all"):
            raise ValueError(
                f"CONTROL_MODE invalide : {control_mode!r}. "
                "Valeurs admises : 'single', 'multi', 'all'."
            )
        first_fallback = numeric_cols[0] if numeric_cols else (all_cols[0] if all_cols else None)
        info = {
            "mode": mode,
            "requested_single": requested_single,
            "requested_list": list(requested_list) if requested_list else None,
            "fallback_used": False,
            "fallback_reason": None,
            "missing_controls": [],
        }
        if mode == "all":
            if numeric_cols:
                info["controls"] = list(numeric_cols)
                return list(numeric_cols), info
            info["fallback_used"] = True
            info["fallback_reason"] = "aucune colonne numerique : repli sur la premiere colonne du CSV"
            info["controls"] = [first_fallback] if first_fallback is not None else []
            return info["controls"], info
        if mode == "multi":
            wanted = list(requested_list) if requested_list else []
            valid = [c for c in wanted if c in numeric_cols]
            info["missing_controls"] = [c for c in wanted if c not in numeric_cols]
            if valid:
                info["controls"] = list(valid)
                return list(valid), info
            info["fallback_used"] = True
            info["fallback_reason"] = (
                "aucune colonne demandee en multi n'est presente/numerique : "
                "repli sur la premiere colonne numerique"
            )
            info["controls"] = [first_fallback] if first_fallback is not None else []
            return info["controls"], info
        # single
        wanted = requested_single if requested_single is not None else default_column
        if wanted is not None and wanted in df.columns:
            info["controls"] = [wanted]
            return [wanted], info
        info["fallback_used"] = True
        if wanted is None:
            info["fallback_reason"] = "aucune colonne de controle specifiee : repli sur la premiere colonne numerique"
        else:
            info["fallback_reason"] = f"colonne demandee {wanted!r} absente du CSV : repli sur la premiere colonne numerique"
            info["missing_controls"] = [wanted]
        info["controls"] = [first_fallback] if first_fallback is not None else []
        return info["controls"], info


    def _signal_control_selection(info, where=""):
        """Affiche le bloc de repli si un repli ou des colonnes manquantes existent."""
        if info.get("fallback_used") or info.get("missing_controls"):
            print(f"[CONTROLE-FALLBACK] {where}mode={info.get('mode')} "
                  f"demande={info.get('requested_single')!r} / {info.get('requested_list')!r} "
                  f"-> controles retenus={info.get('controls')!r} "
                  f"manquants={info.get('missing_controls')!r} "
                  f"raison={info.get('fallback_reason')}")
        return info


    def _run_harmonic_validation(control_series, y_series, control_name, seed=42,
                                 horizon=15, n_paths=200, n_bootstrap=500,
                                 n_permutations=1000, n_splits=5, progress_axis=None, mc_info=None):
        """Validation harmonique sur UN couple (controle, cible), resume seulement.

    Reproduit les etapes 1-3 de run_harmonic_analysis_pipeline, sans relire
    de CSV et sans stocker les axes complets (le JSON reste lisible en
    mode multi/all). En cas d'echec, retourne status='error' : l'appelant
    continue son run, la validation ne le fait jamais planter.
    """
        if not HARMONIC_PROGRESS_AVAILABLE:
            return {"status": "unavailable",
                    "reason": "harmonic_progress.py introuvable (import echoue)",
                    "control": str(control_name)}
        try:
            c = np.asarray(control_series, dtype=float)
            y = np.asarray(y_series, dtype=float)
            # Un contrôle constant ne bloque pas la validation : si l'axe MC du
            # pipeline est fourni, la validation travaille sur cet axe chronologique
            # exploratoire et conserve control_is_constant pour l'interprétation.
            _cf = c[np.isfinite(c)]
            _cspan = float(np.ptp(_cf)) if len(_cf) else 0.0
            _cscale = max(1.0, float(np.max(np.abs(_cf)))) if len(_cf) else 1.0
            _control_is_constant = bool(len(_cf) >= 2 and _cspan <= 1e-12 * _cscale)
            if len(_cf) < 2:
                return {"status": "insufficient_data", "control": str(control_name),
                        "step": "control_axis", "detail": "insufficient_finite_control_observations",
                        "control_is_constant": False, "salience_score": None}
            # v4.2.3 R9 : si l'axe MC du run est fourni, on l'utilise, on ne
            # recalcule pas un deuxieme axe. Sinon, repli sur le calcul historique.
            if progress_axis is not None and len(progress_axis) == len(c):
                p_axis = np.asarray(progress_axis, dtype=float)
                progress_result = {'status': 'ok', 'selected_path_id': (mc_info or {}).get('selected_path_id', 0),
                                   'salience_score': (mc_info or {}).get('salience_score', 0.0)}
            else:
                if _control_is_constant:
                    # Repli indépendant de la cible : ordre chronologique + MC harmonique.
                    _fallback_axis = _build_mc_progress_axis(
                        c, {}, {"random_seed": int(seed), "harmonic_prob": HARMONIC_PROB}
                    )
                    if _fallback_axis.get("status") != "ok":
                        return {"status": "error", "control": str(control_name),
                                "step": "progress_axis",
                                "detail": str(_fallback_axis.get("status"))}
                    p_axis = np.asarray(_fallback_axis["progress_axis"], dtype=float)
                    progress_result = {"status": "ok", "selected_path_id": -1, "salience_score": None}
                else:
                    progress_result = compute_harmonic_mc_progress_axis(
                        c, y, n_paths=int(n_paths), harmonic_prob=HARMONIC_PROB,
                        seed=int(seed), salience_metric="max_f1_velocity",
                    )
                    if progress_result.get("status") != "ok":
                        return {"status": "error", "control": str(control_name),
                                "step": "progress_axis",
                                "detail": str(progress_result.get("status"))}
                    p_axis = progress_result["progress_axis"]
            cascade = compute_5_threshold_cascade_harmonic(
                p_axis, y, smooth_sigma=3.0, min_dist_rel=0.05,
                f2_threshold_rel=0.15, f1_stability_rel=0.05,
            )
            if cascade.get("status") != "ok":
                return {"status": "error", "control": str(control_name),
                        "step": "cascade", "detail": str(cascade.get("status"))}
            bootstrap_ci = bootstrap_threshold_ci(
                p_axis, y, n_bootstrap=int(n_bootstrap), alpha=0.05,
                seed=int(seed), min_dist_rel=0.05,
            )
            perm_test = permutation_test_threshold_significance(
                p_axis, y, n_permutations=int(n_permutations),
                seed=int(seed), min_dist_rel=0.05,
            )
            wf_val = walk_forward_threshold_validation(
                p_axis, y, n_splits=int(n_splits), horizon=int(horizon),
                min_dist_rel=0.05, seed=int(seed),
            )
            return {
                "status": "ok",
                "control": str(control_name),
                "control_is_constant": _control_is_constant,
                "interpretation": ("exploratory_non_empirical_chronological_order" if _control_is_constant else "empirical_control_rank"),
                "n_points": int(len(c)),
                "n_paths": int(n_paths),
                "selected_path_id": int(progress_result.get("selected_path_id", 0)),
                "salience_score": (float(progress_result["salience_score"])
                                   if progress_result.get("salience_score") is not None
                                   and np.isfinite(progress_result["salience_score"]) else None),
                "cascade": cascade,
                "bootstrap_ci": bootstrap_ci,
                "permutation_test": perm_test,
                "walk_forward": wf_val,
            }
        except Exception as exc:  # la validation ne doit jamais tuer le run
            return {"status": "error", "control": str(control_name),
                    "step": "exception", "detail": str(exc)}



    # =============================================================================
    # v5.4 — HELPERS CIBLE FIXE / MONOTONIE / CONVERSION T -> VALEUR BRUTE
    # Generiques : aucun nom de colonne, de flux, de domaine ou de variable
    # specifique n'est code en dur. Tout est calcule a partir des donnees fournies.
    # =============================================================================

    def _normalize_target_policy(policy=None):
        """Normalise la politique de cible : 'fixed' (defaut v5.4) ou 'per_control' (legacy v5.3)."""
        raw = policy if policy is not None else _legacy_globals().get("TARGET_MODE", _legacy_globals().get("TARGET_POLICY", "fixed"))
        p = str(raw or "fixed").strip().lower().replace("-", "_")
        if p in ("fixed", "fixe", "global", "single_target"):
            return "fixed"
        if p in ("per_control", "percontrol", "legacy", "v5_3", "v53"):
            return "per_control"
        return "fixed"


    def _resolve_fixed_target(df_probe, controls, requested_target=None):
        """Resout UNE cible globale unique pour la politique 'fixed'.

    Regles, dans l'ordre :
      1. Si requested_target est fourni et present dans le CSV -> on le garde.
      2. Sinon, premiere colonne numerique HORS liste des controles.
      3. Sinon (mode 'all' ou tous les numeriques sont des controles),
         premiere colonne numerique (le run diagonal sera signale).
    Retour : (global_target, resolution_dict). Jamais silencieux : la
    resolution est affichee par l'appelant et enregistree dans les metadonnees.
    """
        numeric_cols = df_probe.select_dtypes(include=[np.number]).columns.tolist()
        all_cols = list(df_probe.columns)
        controls_set = set(controls or [])
        if requested_target is not None and requested_target in df_probe.columns:
            return str(requested_target), {
                "policy": "fixed", "requested": str(requested_target),
                "resolved": str(requested_target), "method": "user_requested_target",
                "fallback_used": False, "reason": "cible demandee par l'utilisateur, reutilisee pour tous les controles",
            }
        if requested_target is not None and requested_target not in df_probe.columns:
            # Cible demandee absente : on ne bascule pas en douce sur per_control.
            # On choisit une cible globale valide et on le signale.
            pass
        outside = [c for c in numeric_cols if c not in controls_set]
        if outside:
            chosen = outside[0]
            return str(chosen), {
                "policy": "fixed", "requested": (str(requested_target) if requested_target is not None else None),
                "resolved": str(chosen), "method": "first_numeric_outside_controls",
                "fallback_used": bool(requested_target is not None),
                "reason": ("cible demandee absente, repli sur premiere colonne numerique hors controles" if requested_target is not None else "aucune cible demandee, premiere colonne numerique hors controles utilisee comme cible globale unique"),
            }
        if numeric_cols:
            chosen = numeric_cols[0]
            return str(chosen), {
                "policy": "fixed", "requested": (str(requested_target) if requested_target is not None else None),
                "resolved": str(chosen), "method": "first_numeric_all_are_controls",
                "fallback_used": True,
                "reason": "toutes les colonnes numeriques sont des controles (mode all) : premiere colonne numerique prise comme cible globale, le run diagonal sera signale explicitement",
            }
        chosen = all_cols[0] if all_cols else None
        return chosen, {
            "policy": "fixed", "requested": (str(requested_target) if requested_target is not None else None),
            "resolved": chosen, "method": "first_column_no_numeric",
            "fallback_used": True, "reason": "aucune colonne numerique : premiere colonne du CSV",
        }


    def _assess_control_monotonicity(control_series, control_name):
        """Diagnostique generique de monotonie du controle, a partir des donnees fournies.

    Utilise _monotone_axis_flag (ordre des lignes) + Spearman (ordre vs valeurs).
    Ne mentionne aucun domaine / flux specifique. Retourne un dict qui est
    enregistre dans metadata.control_monotonicity et dans la cascade.
    Affiche un bloc [AVERTISSEMENT-CONTROLE-NON-MONOTONE] explicite si le
    controle est non monotone ou constant. Ne bloque jamais le run.
    """
        c = np.asarray(control_series, dtype=float).reshape(-1)
        finite = c[np.isfinite(c)]
        flag = _monotone_axis_flag(c) if "_monotone_axis_flag" in _legacy_globals() else {"monotone": None, "direction": "undetermined", "constant": None}
        # Spearman ordre -> valeurs
        spearman_r = None
        spearman_p = None
        if len(finite) >= 3:
            try:
                idx = np.arange(len(c))[np.isfinite(c)]
                r, pval = stats.spearmanr(idx, finite)
                spearman_r = float(r) if np.isfinite(r) else None
                spearman_p = float(pval) if np.isfinite(pval) else None
            except Exception:
                spearman_r = None
                spearman_p = None
        monotone = flag.get("monotone")
        direction = str(flag.get("direction") or "undetermined")
        is_constant = bool(flag.get("constant")) if flag.get("constant") is not None else False
        is_non_monotone = (monotone is False) or (direction == "non_monotone")
        assessment = {
            "control": str(control_name),
            "monotone": (bool(monotone) if monotone is not None else None),
            "direction": direction,
            "constant": is_constant,
            "is_non_monotone": bool(is_non_monotone),
            "spearman_order_vs_value_r": spearman_r,
            "spearman_p": spearman_p,
            "n_valid": int(len(finite)),
            "n_total": int(len(c)),
            "warning_issued": bool(is_non_monotone or is_constant),
            "warning_type": ("non_monotone" if is_non_monotone else ("constant" if is_constant else None)),
            "interpretation": None,
        }
        if is_non_monotone:
            assessment["interpretation"] = (
                "Controle NON MONOTONE dans l'ordre fourni : la progression / le rang n'est pas injectif. "
                "Un meme seuil en % peut correspondre a plusieurs valeurs brutes distinctes du controle. "
                "Les conversions T en valeur brute sont exploratoires (voir spread). "
                "Interpreter T0 en % comme repere de progression, pas comme valeur unique du controle."
            )
            print("\n[AVERTISSEMENT-CONTROLE-NON-MONOTONE] controle=" + str(control_name) +
                  " direction=" + direction + " monotone=False" +
                  (" spearman_r=" + (f"{spearman_r:.3f}" if spearman_r is not None else "n/a")) +
                  " | Le controle n'est PAS monotone dans l'ordre fourni. " +
                  "La progression n'est donc pas injective : un meme seuil en % peut correspondre a plusieurs valeurs brutes. " +
                  "Les valeurs brutes a cote des % sont exploratoires (voir min / max / spread). " +
                  "Ne pas lire T0 comme une valeur unique du controle.")
        elif is_constant:
            assessment["interpretation"] = (
                "Controle CONSTANT : axe MC base sur l'ordre chronologique, seuils exploratoires non empiriques."
            )
            print("\n[AVERTISSEMENT-CONTROLE-CONSTANT] controle=" + str(control_name) +
                  " | Controle constant, seuils exploratoires, axe MC sur ordre chronologique.")
        return assessment


    def _map_thresholds_to_control_values(cascade, control_series, progress_pct):
        """Convertit chaque seuil de cascade (en %) en valeur brute / reelle du controle.

    Generique : fonctionne pour n'importe quelle colonne de controle, quel que
    soit le domaine ou les unites. Methode documentee :
      - valeur interpolee sur l'axe de progression MC (si progress croissant),
      - mediane / min / max / spread des 5 observations les plus proches du seuil.
    Si le controle est non monotone, ambiguous=True : la meme progression peut
    correspondre a plusieurs valeurs brutes, le spread le montre.
    Les valeurs brutes S'AJOUTENT au %, elles ne le remplacent jamais.
    Retour : dict {nom_seuil: {threshold_pct, control_value_raw_interp, ...}}.
    """
        keys = ["T_-2_F2_pre_onset", "T_-1_F1_pre_inflection", "T_0_Monte_Carlo_Central",
                "T_+1_F1_post_deceleration", "T_+2_F2_post_attractor"]
        c = np.asarray(control_series, dtype=float).reshape(-1)
        p = np.asarray(progress_pct, dtype=float).reshape(-1) if progress_pct is not None else None
        out = {}
        # Detection non monotonie pour le flag ambiguous (sans nom specifique)
        try:
            _flag = _monotone_axis_flag(c)
            _non_mono = bool(_flag.get("monotone") is False or _flag.get("direction") == "non_monotone")
        except Exception:
            _non_mono = False
        for k in keys:
            pct = cascade.get(k) if isinstance(cascade, dict) else None
            try:
                pct_f = float(pct)
            except Exception:
                pct_f = float("nan")
            if not np.isfinite(pct_f) or p is None or len(p) != len(c) or len(c) == 0:
                # Repli par rang : indice = pct% de la longueur, documente
                if np.isfinite(pct_f) and len(c) > 0:
                    idx_f = float(pct_f) / 100.0 * float(len(c) - 1)
                    idx_lo = int(np.floor(idx_f))
                    idx_hi = int(np.ceil(idx_f))
                    idx_lo = max(0, min(len(c) - 1, idx_lo))
                    idx_hi = max(0, min(len(c) - 1, idx_hi))
                    vals = [float(c[idx_lo]), float(c[idx_hi])]
                    vals_fin = [v for v in vals if np.isfinite(v)]
                    med = float(np.median(vals_fin)) if vals_fin else None
                    out[k] = {"threshold_pct": float(pct_f), "control_value_raw": med,
                              "control_value_raw_interp": med,
                              "control_value_raw_median_near": med,
                              "control_value_raw_min_near": (min(vals_fin) if vals_fin else None),
                              "control_value_raw_max_near": (max(vals_fin) if vals_fin else None),
                              "control_value_raw_spread_near": ((max(vals_fin) - min(vals_fin)) if vals_fin else None),
                              "n_near": len(vals_fin), "method": "rank_fallback_progress_length_mismatch",
                              "ambiguous": bool(_non_mono), "unit_note": "valeur brute du controle, a cote du % (ne remplace pas le %)"}
                else:
                    out[k] = {"threshold_pct": (float(pct_f) if np.isfinite(pct_f) else None),
                              "control_value_raw": None, "control_value_raw_interp": None,
                              "control_value_raw_median_near": None,
                              "control_value_raw_min_near": None,
                              "control_value_raw_max_near": None,
                              "control_value_raw_spread_near": None, "n_near": 0,
                              "method": "unavailable", "ambiguous": bool(_non_mono),
                              "unit_note": "valeur brute du controle, a cote du % (ne remplace pas le %)"}
                continue
            # Cas normal : progress et controle alignes sur les lignes
            diffs = np.abs(p - pct_f)
            order = np.argsort(diffs)[:5]
            vals = [float(c[i]) for i in order if np.isfinite(c[i])]
            med = float(np.median(vals)) if vals else None
            mn = float(min(vals)) if vals else None
            mx = float(max(vals)) if vals else None
            spread = float(mx - mn) if (mn is not None and mx is not None) else None
            interp_val = None
            try:
                if len(p) >= 2:
                    # Interpolation sur paires (progress, controle) triees par progress,
                    # pour rester valable meme si progress n'est pas monotone dans l'ordre des lignes.
                    _order = np.argsort(p)
                    _p_sorted = p[_order]
                    _c_sorted = c[_order]
                    # Garder une seule valeur par progress (moyenne des doublons proches)
                    interp_val = float(np.interp(float(pct_f), _p_sorted, _c_sorted))
                    if not np.isfinite(interp_val):
                        interp_val = None
            except Exception:
                interp_val = None
            # Valeur brute principale : interp si dispo, sinon mediane des proches
            primary = interp_val if interp_val is not None else med
            out[k] = {"threshold_pct": float(pct_f), "control_value_raw": primary,
                      "control_value_raw_interp": interp_val,
                      "control_value_raw_median_near": med,
                      "control_value_raw_min_near": mn,
                      "control_value_raw_max_near": mx,
                      "control_value_raw_spread_near": spread,
                      "n_near": int(len(vals)), "method": "interp_sur_axe_progression_MC + mediane_5_plus_proches",
                      "ambiguous": bool(_non_mono),
                      "unit_note": "valeur brute du controle, a cote du % (ne remplace pas le %)"}
        return out


    def _run_full_unified_pipeline_single(
        csv_path: str,
        target_col: Optional[str] = None,
        control_col: Optional[str] = None,
        domain: str = "generic",
        risk: str = "moderate",
        horizon: int = None,
        horizons: Any = None,
        n_scenarios: int = 48,
        seed: int = 42,
        output_dir: Optional[str] = None,
        mode: str = "full",
        harmonic_validation: Optional[bool] = None,
        harmonic_params: Optional[Dict[str, Any]] = None,
        control_selection_info: Optional[Dict[str, Any]] = None,
        max_workers: Optional[int] = None,
        target_policy: Optional[str] = None,
        target_resolution: Optional[Dict[str, Any]] = None,
        triangulation_estimators=None,
        l7b_mode: Optional[str] = "light",
    ) -> Dict[str, Any]:
        # v5.9.0 L7b : normalisation. "off" / "light" / "full". Defaut light = sans re-run.
        _l7b_mode = str(l7b_mode).lower() if l7b_mode is not None else "light"
        if _l7b_mode not in ("off", "light", "full"):
            _l7b_mode = "light"
        out_path = Path(output_dir) if output_dir else Path(DEFAULT_OUTPUT_DIR)
        out_path.mkdir(parents=True, exist_ok=True)
    
        print("\n" + "=" * 80)
        print(f"UNIVERSAL_LOG {VERSION_MASTER} — RUNNING MASTER PIPELINE")
        print(f"File: {csv_path} | Domain: {domain} | Mode: {mode}")
        print("=" * 80)
    
        df = pd.read_csv(csv_path)
        df.columns = df.columns.str.strip().str.replace('"', '').str.replace("'", "")
    
        num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        # v4.2.1 : resolution unique, avec repli signale (jamais silencieux).
        # Si le wrapper a deja resolu, on garde SON info : sinon le JSON du run
        # unique ecraserait le vrai repli d'origine par "fallback_used=False".
        if control_selection_info is not None:
            _control_info = dict(control_selection_info)
            _control_info["controls"] = [control_col]
        else:
            _controls_resolved, _control_info = resolve_control_columns(
                df, requested_single=control_col, requested_list=None,
                control_mode="single", default_column=DEFAULT_CONTROL_COLUMN,
            )
            control_col = _controls_resolved[0]
            _signal_control_selection(_control_info, where="master single : ")
        # v5.4 — CIBLE FIXE PAR DEFAUT, JAMAIS SILENCIEUSE.
        # Les deux valeurs sont TOUJOURS conservees cote a cote : target_requested
        # (ce qui a ete demande / resolu globalement) et target_used (ce qui a
        # reellement servi pour ce run). Si elles different, c'est un repli
        # diagonal explicite, pas un changement cache.
        _target_policy = _normalize_target_policy(target_policy)
        _target_requested = target_col
        _target_fallback_used = False
        _target_fallback_reason = None
        if target_col is None or target_col not in df.columns or target_col == control_col:
            candidates = [c for c in num_cols if c != control_col]
            _fallback_target = candidates[0] if candidates else df.columns[0]
            if _target_requested == control_col:
                # Cas diagonal : cible fixee == controle. On bascule, mais on l'affiche
                # explicitement et on enregistre les deux valeurs.
                _target_fallback_used = True
                _target_fallback_reason = "cible fixee egale au controle (diagonale) : repli sur premiere colonne != controle pour ce run uniquement, les autres controles gardent la cible fixee"
                print("\n[CIBLE-FIXE-DIAGONALE] politique=" + str(_target_policy) +
                      " controle=" + str(control_col) +
                      " cible_demandee=" + repr(_target_requested) +
                      " -> cible_utilisee=" + repr(_fallback_target) +
                      " | La cible fixee est EGALE au controle pour ce run. " +
                      "Repli EXPLICITE sur la premiere colonne != controle, pour ce run seulement. " +
                      "Ce run diagonal n'est PAS comparable aux autres : comparer cible_demandee vs cible_utilisee dans les metadonnees.")
                target_col = _fallback_target
            elif target_col is None:
                # Politique fixed sans cible fournie au niveau single, ou per_control legacy :
                # on choisit la premiere colonne != controle, mais on l'affiche comme tel.
                if _target_policy == "per_control":
                    print("\n[CIBLE-PAR-CONTROLE-LEGACY] politique=per_control controle=" + str(control_col) +
                          " -> cible_utilisee=" + repr(_fallback_target) +
                          " | Mode legacy v5.3 : chaque controle reprend la premiere colonne != controle. " +
                          "Les T0 entre controles ne sont PAS comparables a cible constante dans ce mode. " +
                          "Utiliser --target-mode fixed (defaut) pour une comparaison a cible constante.")
                else:
                    print("\n[CIBLE-FIXE] politique=fixed controle=" + str(control_col) +
                          " cible_demandee=None -> cible_utilisee=" + repr(_fallback_target) +
                          " | Aucune cible demandee pour ce run unique, premiere colonne != controle utilisee. " +
                          "En mode multi/all, preferer --target pour fixer une cible globale unique.")
                target_col = _fallback_target
            else:
                # Cible demandee absente du CSV
                _target_fallback_used = True
                _target_fallback_reason = "cible demandee absente du CSV : repli sur premiere colonne != controle"
                print("\n[CIBLE-FIXE-REPLI] politique=" + str(_target_policy) +
                      " controle=" + str(control_col) +
                      " cible_demandee=" + repr(_target_requested) +
                      " -> cible_utilisee=" + repr(_fallback_target) +
                      " | Cible demandee absente du CSV, repli explicite.")
                target_col = _fallback_target
        else:
            # Cas normal : cible fixee conservee
            if _target_policy == "fixed":
                print("\n[CIBLE-FIXE] politique=fixed controle=" + str(control_col) +
                      " cible_demandee=" + repr(_target_requested) +
                      " -> cible_utilisee=" + repr(target_col) +
                      " | Cible fixee conservee pour ce run.")
            else:
                print("\n[CIBLE-PAR-CONTROLE-LEGACY] politique=per_control controle=" + str(control_col) +
                      " cible_utilisee=" + repr(target_col) +
                      " | Mode legacy, voir avertissement de non-comparabilite.")
        _control_info["target_policy"] = _target_policy
        _control_info["target_requested"] = _target_requested
        _control_info["target_used"] = target_col
        _control_info["target_fallback_used"] = bool(_target_fallback_used)
        _control_info["target_fallback_reason"] = _target_fallback_reason
        if target_resolution is not None:
            _control_info["target_resolution"] = dict(target_resolution)
        
        print(f"Target Observable: {target_col} | Control Parameter: {control_col}")
        print(f"Execution Route: MODE '{mode.upper()}'")
    
        _MODE_TO_PIPE = {'fast': 'fast', 'analyze': 'analyze', 'predict': 'predict',
                         'robust': 'robust', 'stable': 'stable', 'full': 'full'}
        pipe_mode = _MODE_TO_PIPE[mode]
        # v4.2.3 R8 : le maitre ne force plus w_size/test. Le mode de PARAMETERS
        # decide, y compris auto_optimize_threshold (fast=False, robust/stable=True).
        opt_cfg = {
            'random_seed': seed,
            'harmonic_prob': HARMONIC_PROB,
        }
        if max_workers is not None:
            opt_cfg['max_workers'] = max_workers
    
        results, df_feat, fluxes, fluxes_ui = run_pipeline(
            data_source='custom',
            custom_file_path=csv_path,
            mapping={'control_col': control_col, 'flux_mapping': {}},
            mode=pipe_mode,
            opt_cfg=opt_cfg
        )
    
        c_series = df[control_col].values.astype(float)
        t_series = df[target_col].values.astype(float)
        # v4.2.3 R9 : cascade sur l'axe MC du run, pas sur un axe temps-aligne
        # recalcule. Si la longueur differe (NaN de controle supprimes dans le
        # run), repli documente sur le temps-aligne.
        _mc = results.get('mc_axis') or {}
        _mc_pct = _mc.get('progress_pct') if isinstance(_mc, dict) else None
        if _mc_pct is not None and len(_mc_pct) == len(t_series):
            progress = np.asarray(_mc_pct, dtype=float)
            was_inverted = False
        else:
            progress, was_inverted = compute_time_aligned_progress(c_series)
        if _mc.get('status') != 'ok':
            cascade = {"status": "insufficient_data",
                       "reason": _mc.get('reason') or 'mc_axis_unavailable',
                       "T_-2_F2_pre_onset": float('nan'), "T_-1_F1_pre_inflection": float('nan'),
                       "T_0_Monte_Carlo_Central": float('nan'), "T_+1_F1_post_deceleration": float('nan'),
                       "T_+2_F2_post_attractor": float('nan'), "zones": [float('nan')]*5,
                       "max_F1_velocity": 0.0, "max_F2_curvature": 0.0}
        else:
            cascade = compute_5_threshold_cascade(progress, t_series, smooth_sigma=3.0)
            cascade['control_is_constant'] = bool(_mc.get('control_is_constant', False))
            cascade['interpretation'] = ('exploratory_non_empirical_chronological_order'
                                         if _mc.get('control_is_constant', False)
                                         else 'empirical_control_rank')
        # v5.4 — Monotonie du controle (generique, calculee sur les donnees fournies)
        # + conversion de chaque seuil en valeur brute du controle, a cote du %.
        # Jamais silencieux si non monotone : _assess_control_monotonicity affiche
        # le bloc [AVERTISSEMENT-CONTROLE-NON-MONOTONE] et enregistre le diagnostic.
        _control_monotonicity = _assess_control_monotonicity(c_series, control_col)
        _thresholds_in_control_units = _map_thresholds_to_control_values(cascade, c_series, progress)
        cascade['control_monotonicity'] = _control_monotonicity
        cascade['thresholds_in_control_units'] = _thresholds_in_control_units
        cascade['thresholds_unit_note'] = ("Chaque seuil est donne en % de progression ET en valeur brute / reelle du controle. "
                                           "La valeur brute s'ajoute au %, elle ne le remplace pas. "
                                           "Si control_monotonicity.is_non_monotone=True, la conversion est exploratoire : voir min / max / spread.")
        _t0_ctrl = _thresholds_in_control_units.get("T_0_Monte_Carlo_Central", {}) or {}
        _t0_ctrl_raw = _t0_ctrl.get("control_value_raw")
        if _t0_ctrl_raw is not None and np.isfinite(float(_t0_ctrl_raw)):
            print(f"[T0-VALEUR-BRUTE] controle={control_col} T0={float(cascade.get('T_0_Monte_Carlo_Central', float('nan'))):.2f}% -> valeur brute controle={float(_t0_ctrl_raw):.6g} (median_near={_t0_ctrl.get('control_value_raw_median_near')}, min_near={_t0_ctrl.get('control_value_raw_min_near')}, max_near={_t0_ctrl.get('control_value_raw_max_near')}, spread={_t0_ctrl.get('control_value_raw_spread_near')}, ambiguous={_t0_ctrl.get('ambiguous')})")
        if _control_monotonicity.get("warning_issued"):
            print(f"[AVERTISSEMENT-CONTROLE-NON-MONOTONE-RAPPEL] controle={control_col} : T0 en % ne correspond pas a une valeur unique du controle. Voir cascade.thresholds_in_control_units pour min / max / spread.")
        tool_footprint = detect_instrumental_tool_footprint(t_series)
        holographic_tension = compute_holographic_tension_state(df_feat, results.get("scores"), n_samples=len(df), control_col=control_col, triangulation_estimators=triangulation_estimators)
    
        pipeline_data = {
            "threshold": float(cascade["T_0_Monte_Carlo_Central"]),
            "threshold_source": "5_threshold_cascade_F1_F2",
            "scores": results.get("scores", {}),
            "target_col": target_col,
            "control_col": control_col,
            "source_csv": csv_path,
            "landscape": df_feat,
            "noise_diag": results.get("noise_diagnostic", {}),
            "csd_ranking": results.get("csd_ranking", []),
        }
    
        risk_prof = RISK_PROFILES.get(risk, RISK_PROFILES["moderate"])
        domain_weights_base = DOMAIN_LEVEL_WEIGHTS.get(domain, DOMAIN_LEVEL_WEIGHTS["generic"])
        domain_weights, _regime_w_info = apply_regime_consensus_weights(domain_weights_base, holographic_tension)
    
        # v5.8 : L1, L3, L5, L6 multi-horizons (même grille). T0 reste hors multi-horizons prédictifs.
        _hs = _resolve_horizons(horizon=horizon, horizons=horizons)
        _h_max = max(_hs) if _hs else HORIZON_SINGLE_LEGACY
        L1 = level_target_universal(df, target_col, control_col, pipeline_data, horizon=None, horizons=_hs, n_scenarios=n_scenarios, risk_prof=risk_prof, seed=seed, progress_axis=progress)
        L3 = level_regime_universal(pipeline_data, horizon=None, horizons=_hs, risk_prof=risk_prof, n_scenarios=n_scenarios, seed=seed)
        L5 = level_complexity_universal(pipeline_data, horizon=None, horizons=_hs, n_sc=n_scenarios, risk_prof=risk_prof, seed=seed)
        L4 = level_risk(pipeline_data, risk_prof, L5.get("alerts", []))
        if ADAPTIVE_WALK_FORWARD_ENABLED:
            try:
                adaptive_wf = adaptive_walk_forward_validation(
                    c_series, t_series, horizon=max(2, min(int(_h_max), 15)), n_splits=5,
                )
            except Exception as _awf_exc:
                _log_failure('adaptive_walk_forward', _awf_exc)
                adaptive_wf = {'status': 'error', 'error': f'{type(_awf_exc).__name__}: {_awf_exc}'}
        else:
            adaptive_wf = {'status': 'disabled', 'replaces_expanding_walk_forward': False}
        if isinstance(L1, dict):
            L1['adaptive_walk_forward'] = {
                'status': adaptive_wf.get('status'),
                'method': adaptive_wf.get('method'),
                'n_folds': adaptive_wf.get('n_folds'),
                'window': adaptive_wf.get('window'),
                'mean_rmse': adaptive_wf.get('mean_rmse'),
                'directional_accuracy_pct': adaptive_wf.get('directional_accuracy_pct'),
                't0_std': adaptive_wf.get('t0_std'),
                't0_span': adaptive_wf.get('t0_span'),
                't0_stable': adaptive_wf.get('t0_stable'),
                'note': 'Diagnostic glissant, une fois par run. Le walk_forward expansif de chaque horizon L1 est inchange. T0 hors multi-horizons L1.',
            }
    
        cur_p = float(progress[-1])
        f1_max = abs(cascade.get("max_F1_velocity", 0.0))
        l6_conf = float(np.clip(0.40 + 0.25 * np.tanh(f1_max), 0.30, 0.90))
        # Enrichir pipeline_data pour L6 (scan + progress)
        pipeline_data["scan_curve"] = results.get("scan_curve", [])
        l6_next = level_next_threshold(pipeline_data, horizon=None, horizons=_hs, current_progress=cur_p)
        l6_cascade = {
            "current_progress": round(cur_p, 2),
            "cascade_thresholds": {
                "T_-2_F2_pre_onset": round(cascade["T_-2_F2_pre_onset"], 2),
                "T_-1_F1_pre_inflection": round(cascade["T_-1_F1_pre_inflection"], 2),
                "T_0_Monte_Carlo_Central": round(cascade["T_0_Monte_Carlo_Central"], 2),
                "T_+1_F1_post_deceleration": round(cascade["T_+1_F1_post_deceleration"], 2),
                "T_+2_F2_post_attractor": round(cascade["T_+2_F2_post_attractor"], 2)
            },
            "max_F1_velocity": round(cascade["max_F1_velocity"], 4),
            "max_F2_curvature": round(cascade["max_F2_curvature"], 4),
            "confidence": l6_conf,
            "next_threshold": l6_next,
            "multi_horizon": l6_next.get("multi_horizon"),
            "horizons": l6_next.get("horizons"),
        }
    
        L7 = level_coherence_universal(L1, L3, L4, L5, l6_cascade, domain_weights, risk_prof, domain, target_col)
        if isinstance(L7, dict):
            L7['regime_weighted_consensus'] = _regime_w_info
            L7['domain_weights_base'] = domain_weights_base
            L7['domain_weights_used'] = domain_weights
        # v5.9.0 L7a / L7b : L7a = L7 existant, inchange. L7b = audit, calcule ici en light, remplace en full plus bas si demande.
        # L7b ne modifie jamais L7a, ne vote jamais UP/DOWN.
        if _l7b_mode == "off":
            _l7b = {"version": "L7b-ROBUSTESSE", "mode": "off", "status": "disabled", "verdict": "INDETERMINE",
                    "lecture": "L7b desactive (--no-l7b). Ne pas interpreter L7a seul.",
                    "ne_pas_confondre": "L7a-COHERENCE = vote interne UP/DOWN/FLAT. L7b-ROBUSTESSE = audit ROBUSTE/FRAGILE/INDETERMINE.",
                    "checks": {}}
        else:
            try:
                _l7b = level_robustness_L7b_light(L1, L3, L5, L7, adaptive_wf, cascade, holographic_tension)
            except Exception as _e_l7b:
                _l7b = {"version": "L7b-ROBUSTESSE", "mode": "light", "status": "error", "verdict": "INDETERMINE",
                        "lecture": "L7b-light en erreur, ne pas interpreter L7a seul.", "detail": str(_e_l7b), "checks": {}}
        _telemetry_emit(
            'l7_consensus',
            regime=(_regime_w_info or {}).get('regime'),
            weights_applied=bool((_regime_w_info or {}).get('applied')),
            consensus=L7.get('consensus_direction') if isinstance(L7, dict) else None,
            confidence=L7.get('global_confidence') if isinstance(L7, dict) else None,
            adaptive_walk_forward_status=adaptive_wf.get('status'),
            adaptive_t0_std=adaptive_wf.get('t0_std'),
            holographic_regime=holographic_tension.get('dominant_regime') if isinstance(holographic_tension, dict) else None,
        )

        # v4.2.1 : validation harmonique integree. Active par l'en-tete
        # (HARMONIC_VALIDATION_ENABLED) ou par le CLI ; elle fonctionne avec
        # TOUS les modes car elle s'execute APRES le pipeline, pas dans le
        # choix fast/robust/stable. Son echec ne bloque jamais le run.
        _harmonic_enabled = HARMONIC_VALIDATION_ENABLED if harmonic_validation is None else bool(harmonic_validation)
        _h_params = dict(harmonic_params) if harmonic_params else {}
        _harmonic_result = None
        if _harmonic_enabled:
            _harmonic_result = _run_harmonic_validation(
                c_series, t_series, control_col, seed=seed, horizon=horizon,
                n_paths=_h_params.get("n_paths", HARMONIC_VALIDATION_N_PATHS),
                n_bootstrap=_h_params.get("n_bootstrap", HARMONIC_VALIDATION_N_BOOTSTRAP),
                n_permutations=_h_params.get("n_permutations", HARMONIC_VALIDATION_N_PERMUTATIONS),
                n_splits=_h_params.get("n_splits", HARMONIC_VALIDATION_N_SPLITS),
                progress_axis=(np.asarray(progress, dtype=float) / 100.0 if len(progress) == len(c_series) else None),
                mc_info=_mc,
            )
            if _harmonic_result.get("status") == "ok":
                _pt = _harmonic_result.get("permutation_test", {}) or {}
                _wf = _harmonic_result.get("walk_forward", {}) or {}
                _wf_f1 = _wf.get('mean_f1')
                _wf_label = (f"walk_forward_F1={_wf_f1}"
                             if _wf_f1 is not None and np.isfinite(_wf_f1)
                             else "walk_forward_F1=non_calculable (labels independants absents)")
                print(f"[VALIDATION HARMONIQUE] controle={control_col} "
                      f"p_permutation={_pt.get('p_value')} "
                      f"{_wf_label}")
            else:
                _harmonic_status = _harmonic_result.get('status')
                _harmonic_prefix = ("[VALIDATION HARMONIQUE - NON APPLICABLE]"
                                    if _harmonic_status == "not_applicable" else
                                    "[VALIDATION HARMONIQUE]")
                print(f"{_harmonic_prefix} controle={control_col} "
                      f"status={_harmonic_status} "
                      f"detail={_harmonic_result.get('detail', _harmonic_result.get('reason', ''))}")
    
        t_0 = cascade.get("T_0_Monte_Carlo_Central", np.nan)
        t_m2 = cascade.get("T_-2_F2_pre_onset", np.nan)
        thresholds_valid = (
            np.isfinite(t_m2) and np.isfinite(t_0) and float(t_m2) <= float(t_0)
        )
        is_precursor = bool(thresholds_valid and cur_p >= float(t_m2) and cur_p < float(t_0))
        lead_time_pct = float(max(0.0, float(t_0) - cur_p)) if thresholds_valid else None
        early_warning_status = (
            "PRECURSOR_ALERT" if is_precursor
            else ("NORMAL" if thresholds_valid else "INDETERMINATE")
        )
    
        final_output = {
            "version": VERSION_MASTER,
            "metadata": {
                "csv_path": str(csv_path),
                "target": target_col,
                "target_requested": _target_requested,
                "target_used": target_col,
                "target_policy": _target_policy,
                "target_fallback_used": bool(_target_fallback_used),
                "target_fallback_reason": _target_fallback_reason,
                "target_resolution": (dict(target_resolution) if target_resolution is not None else None),
                "control": control_col,
                "control_monotonicity": _control_monotonicity,
                "thresholds_in_control_units": _thresholds_in_control_units,
                "domain": domain,
                "horizon": horizon,
                "n_samples": len(df),
                "control_selection": _control_info,
                "harmonic_validation_enabled": bool(_harmonic_enabled),
                "parameters": PARAMETERS,
                "mc_axis": _mc,
                "missing_rates": results.get('missing_rates', {}),
                "monotone_flags": results.get('monotone_flags', {}),
                "global_flux_stats": results.get('global_flux_stats', {}),
                "q_params": results.get('q_params', {}),
                "parameter_overrides": results.get('parameter_overrides', {}),
                "estimator_classes": results.get('estimator_classes', ESTIMATOR_CLASSES),
                "landscape_by_class": results.get('landscape_by_class', {}),
            },
            "run_pipeline": {
                "scores": results.get("scores", {}),
                "top_signatures": results.get("top_signatures", {}),
                "scan_curve": results.get("scan_curve", []),
                "transition_analysis": results.get("transition_analysis", {}),
                "noise_diagnostic": results.get("noise_diagnostic", {}),
                "csd_ranking": results.get("csd_ranking", []),
                "threshold_metadata": results.get("metadata", {}),
            },
            "harmonic_validation": _harmonic_result,
            "five_threshold_cascade": cascade,
            "instrumental_tool_footprint": tool_footprint,
            "holographic_tension_state": holographic_tension,
            "reading_synthesis": holographic_tension,
            "prediction_levels": {
                "L1_L2_target": L1,
                "L3_regime": L3,
                "L4_risk": L4,
                "L5_complexity": L5,
                "L6_cascade": l6_cascade,
                "L7_consensus": L7,
                "L7a_coherence": L7,
                "L7b_robustesse": _l7b
            },
            "early_warning_alert": {
                "in_precursor_zone": is_precursor,
                "lead_time_to_tipping_pct": round(lead_time_pct, 2) if lead_time_pct is not None else None,
                "status": early_warning_status,
                "thresholds_valid": bool(thresholds_valid),
                "control_is_constant": bool(_mc.get('control_is_constant', False)),
                "threshold_status": (('exploratory_non_empirical' if thresholds_valid else 'unavailable_non_empirical')
                                     if _mc.get('control_is_constant', False)
                                     else ('available' if thresholds_valid else 'unavailable')),
                "threshold_reason": (_mc.get('reason') if _mc.get('control_is_constant', False) else (None if thresholds_valid else 'thresholds_not_valid')),
                "threshold_interpretation": ('exploratory_non_empirical_chronological_order'
                                              if _mc.get('control_is_constant', False)
                                              else 'empirical_control_rank')
            },
            "adaptive_walk_forward": adaptive_wf,
            "runtime": {
                "worker_budget": dict(_LAST_WORKER_BUDGET) if _LAST_WORKER_BUDGET else None,
                "numba_heavy": numba_heavy_status(),
                "regime_weighted_consensus": _regime_w_info,
                "telemetry": "telemetry.jsonl",
                "dashboard": "dashboard.html",
            },
        }
    
        # v5.9.0 L7b-FULL : 4 re-runs en mode off, AVANT plots / rapport / console, pour que JSON + rapport + console voient le meme L7b.
        if _l7b_mode == "full":
            try:
                print("\n[L7b-FULL] Audit complet : graine + fenetre 80%% + melange + log. Cela prend ~3-4x un run.")
                _ref_summary = _l7b_extract_summary(final_output)
                _extra = _run_l7b_full_checks(
                    csv_path=str(csv_path), target_col=target_col, control_col=control_col,
                    domain=domain, risk=risk, horizon=horizon, horizons=horizons,
                    seed=seed, mode=mode, base_out_path=out_path,
                    target_policy=_target_policy, target_resolution=target_resolution,
                    control_selection_info=_control_info, max_workers=max_workers,
                )
                if isinstance(_extra, dict) and "seed_alt" in _extra:
                    _l7b_full = level_robustness_L7b_from_summaries(
                        _ref_summary, _extra.get("seed_alt"), _extra.get("window_80"), _extra.get("shuffled"), _extra.get("log_run"))
                    _l7b = _l7b_full
                    final_output["prediction_levels"]["L7b_robustesse"] = _l7b
                    print(f"[L7b-FULL] Verdict : {_l7b.get('verdict')} | graine={(_l7b.get('checks') or {}).get('graine', {}).get('statut')} fenetre={(_l7b.get('checks') or {}).get('fenetre', {}).get('statut')} melange={(_l7b.get('checks') or {}).get('melange', {}).get('statut')} echelle={(_l7b.get('checks') or {}).get('echelle', {}).get('sensibilite')}")
                else:
                    print("[L7b-FULL] Re-runs indisponibles, on garde L7b-light.")
            except Exception as _e_full:
                print(f"[L7b-FULL] Echec, on garde L7b-light : {_e_full}")
        plot_complexity_landscape(df_feat, fluxes, cascade["T_0_Monte_Carlo_Central"], out_path / 'landscape_complexity.png')
        try:
            plot_complexity_landscape_improved(df_feat, fluxes, cascade["T_0_Monte_Carlo_Central"], out_path / 'landscape_complexity_improved.png')
        except Exception as _e:
            _log_failure('landscape_improved', _e)
        try:
            plot_separation_heatmap_clustermap(results.get('scores', {}), out_path / 'separation_clustermap.png')
        except Exception as _e:
            _log_failure('clustermap', _e)
        try:
            if holographic_tension.get("status") == "ok":
                plot_holographic_tension(holographic_tension, out_path / 'holographic_tension.png')
            else:
                print("Tension holographique non tracee : regime indeterminate, aucune barre inventee.")
        except Exception as _e:
            _log_failure('holo_tension', _e)
        try:
            _redundancy = compute_estimator_redundancy(df_feat, fluxes)
            plot_estimator_redundancy(_redundancy, out_path / 'estimator_redundancy.png')
            with open(out_path / 'estimator_redundancy.json', 'w', encoding='utf-8') as _rf:
                json.dump(_v25_p62_strict(_redundancy), _rf, indent=2, default=str, allow_nan=False)
            pd.DataFrame(_redundancy['spearman_median_by_flux'], index=ESTIMATOR_NAMES, columns=ESTIMATOR_NAMES).to_csv(out_path / 'estimator_redundancy.csv')
        except Exception as _re:
            _log_failure('estimator_redundancy', _re)
        plot_threshold_scan(results['scan_curve'], cascade["T_0_Monte_Carlo_Central"], out_path / 'threshold_scan.png')
        plot_noise_diagnostic(results['noise_diagnostic'], out_path / 'noise_diagnostic.png')
        try:
            _csd_consensus = results.get('noise_diagnostic', {}).get('csd_consensus')
            if _csd_consensus:
                plot_csd_consensus_diagnostics(_csd_consensus, out_path / 'csd_consensus.png')
                with open(out_path / 'csd_consensus.json', 'w', encoding='utf-8') as _cf:
                    json.dump(_v25_p62_strict(_csd_consensus), _cf, indent=2, default=str, allow_nan=False)
                _csd_rows = []
                for _row in _csd_consensus.get('flux_results', []):
                    _item = {
                        'flux_name': _row.get('flux_name'), 'status': _row.get('status'),
                        'csd_detected': _row.get('csd_detected'),
                        'classification': _row.get('classification'),
                        'available_indicator_count': _row.get('available_indicator_count'),
                        'positive_indicator_count': _row.get('positive_indicator_count'),
                        'required_majority': _row.get('required_majority'),
                        'synthetic_positive_control_power': _row.get('synthetic_positive_control_power'),
                    }
                    for _metric, _ind in _row.get('indicators', {}).items():
                        _item[f'{_metric}_rho'] = _ind.get('rho')
                        _item[f'{_metric}_null_q95'] = _ind.get('null_threshold_q95_pooled')
                        _item[f'{_metric}_signal'] = _ind.get('signal_detected')
                    _csd_rows.append(_item)
                pd.DataFrame(_csd_rows).to_csv(out_path / 'csd_consensus.csv', index=False)
            _csd_est = results.get('noise_diagnostic', {}).get('csd_estimator_consensus')
            if _csd_est:
                plot_csd_estimator_consensus(_csd_est, out_path / 'csd_fractal_estimators.png')
                with open(out_path / 'csd_fractal_estimators.json', 'w', encoding='utf-8') as _cef:
                    json.dump(_v25_p62_strict(_csd_est), _cef, indent=2, default=str, allow_nan=False)
                _est_rows = []
                for _row in _csd_est.get('estimator_results', []):
                    _item = {
                        'flux_name': _row.get('flux_name'), 'estimator': _row.get('estimator'),
                        'estimator_class': _row.get('estimator_class'), 'status': _row.get('status'),
                        'csd_signature_candidate': _row.get('csd_signature_candidate'),
                        'calibration_status': _row.get('calibration_status'),
                        'available_indicator_count': _row.get('available_indicator_count'),
                        'positive_indicator_count': _row.get('positive_indicator_count'),
                        'required_majority': _row.get('required_majority'),
                    }
                    for _metric, _ind in _row.get('indicators', {}).items():
                        _item[f'{_metric}_rho'] = _ind.get('rho')
                        _item[f'{_metric}_positive_trend'] = _ind.get('positive_trend')
                    _est_rows.append(_item)
                pd.DataFrame(_est_rows).to_csv(out_path / 'csd_fractal_estimators.csv', index=False)
        except Exception as _csd_exc:
            _log_failure('csd_consensus_export', _csd_exc)
        # v4.2.3 R7 : exports complets, pas seulement 3 graphiques.
        try:
            plot_raw_fluxes(results.get('distribution_samples', []), fluxes_ui, cascade["T_0_Monte_Carlo_Central"], out_path / 'raw_fluxes.png')
        except Exception as _e:
            _log_failure('plot_raw_fluxes', _e)
        try:
            plot_separation_heatmap(results.get('scores', {}), out_path / 'separation_heatmap.png')
        except Exception as _e:
            _log_failure('plot_separation_heatmap', _e)
        try:
            if results.get('metadata', {}).get('stability_report'):
                plot_stability_analysis(results['metadata']['stability_report'], out_path / 'stability.png')
        except Exception as _e:
            _log_failure('plot_stability', _e)
        try:
            plot_post_threshold_analysis(results.get('transition_analysis', {}), out_path / 'post_threshold.png')
        except Exception as _e:
            _log_failure('plot_post_threshold', _e)
        try:
            _csd_analysis = compute_csd_correlation_analysis(results.get('noise_diagnostic', {}), df_feat, fluxes)
            plot_csd_correlation_analysis(_csd_analysis, out_path / 'csd_correlation.png')
            with open(out_path / 'csd_correlation.json', 'w', encoding='utf-8') as _f:
                json.dump(_v25_p62_strict(_csd_analysis), _f, indent=2, default=str, allow_nan=False)
        except Exception as _e:
            _log_failure('plot_csd_correlation', _e)
        # Fichiers de donnees complets
        try:
            df_feat.to_csv(out_path / 'df_feat.csv', index=False)
        except Exception as _e:
            _log_failure('df_feat_csv', _e)
        try:
            with open(out_path / 'scan_curve.json', 'w', encoding='utf-8') as _f:
                json.dump(_v25_p62_strict(results.get('scan_curve', [])), _f, indent=2, default=str, allow_nan=False)
            with open(out_path / 'scores.json', 'w', encoding='utf-8') as _f:
                json.dump(_v25_p62_strict(results.get('scores', {})), _f, indent=2, default=str, allow_nan=False)
            with open(out_path / 'transition_analysis.json', 'w', encoding='utf-8') as _f:
                json.dump(_v25_p62_strict(results.get('transition_analysis', {})), _f, indent=2, default=str, allow_nan=False)
            _l1_prediction = (final_output.get('prediction_levels') or {}).get('L1_L2_target') or {}
            with open(out_path / 'predictive_mc_complexity.json', 'w', encoding='utf-8') as _f:
                json.dump(_v25_p62_strict(_l1_prediction.get('predictive_mc_complexity', {})), _f, indent=2, default=str, allow_nan=False)
            with open(out_path / 'noise_diagnostic.json', 'w', encoding='utf-8') as _f:
                json.dump(_v25_p62_strict(results.get('noise_diagnostic', {})), _f, indent=2, default=str, allow_nan=False)
            _four_tests = results.get('estimator_four_tests', {})
            with open(out_path / 'estimator_four_tests.json', 'w', encoding='utf-8') as _f:
                json.dump(_v25_p62_strict(_four_tests), _f, indent=2, default=str, allow_nan=False)
            _four_rows = []
            for _flux, _estimators in (_four_tests.get('by_flux') or {}).items():
                for _estimator, _entry in _estimators.items():
                    for _trajectory, _suite in (_entry.get('trajectories') or {}).items():
                        _row = {'flux': _flux, 'estimator': _estimator,
                                'estimator_class': _entry.get('estimator_class'),
                                'trajectory': _trajectory, 'status': _suite.get('status'),
                                'n_valid': _suite.get('n_valid')}
                        for _step, _step_data in (_suite.get('steps') or {}).items():
                            _row[f'{_step}_status'] = _step_data.get('status')
                            for _key, _value in _step_data.items():
                                if isinstance(_value, (int, float, str, bool)) or _value is None:
                                    _row[f'{_step}_{_key}'] = _value
                        _four_rows.append(_row)
            pd.DataFrame(_four_rows).to_csv(out_path / 'estimator_four_tests.csv', index=False)
            with open(out_path / 'logs.json', 'w', encoding='utf-8') as _f:
                json.dump({'failure_log': list(FAILURE_LOG), 'scan_fast_fallback_log': list(SCAN_FAST_FALLBACK_LOG),
                           'threshold_warnings': (results.get('metadata', {}) or {}).get('threshold_warnings', [])}, _f, indent=2, default=str)
            df.to_csv(out_path / 'fluxes_raw.csv', index=False)
        except Exception as _e:
            _log_failure('master_data_exports', _e)
    
        with open(out_path / "master_results.json", "w", encoding="utf-8") as f:
            json.dump(_v25_p62_strict(final_output), f, indent=2, default=str, allow_nan=False)
        with open(out_path / "reading_synthesis.json", "w", encoding="utf-8") as f:
            json.dump(_v25_p62_strict(holographic_tension), f, indent=2, default=str, allow_nan=False)
        try:
            _dash = None
            if DASHBOARD_ENABLED:
                _dash = write_interactive_dashboard(
                    df_feat, cascade, holographic_tension, out_path / 'dashboard.html',
                )
                final_output['runtime']['dashboard_status'] = _dash
            _tel = flush_telemetry_jsonl(out_path / 'telemetry.jsonl')
            if _tel:
                final_output['runtime']['telemetry_path'] = _tel
            with open(out_path / "master_results.json", "w", encoding="utf-8") as f:
                json.dump(_v25_p62_strict(final_output), f, indent=2, default=str, allow_nan=False)
        except Exception as _rt_exc:
            _log_failure('runtime_exports_v57', _rt_exc)

        def _fmt_opt(value, digits=3):
            try:
                value = float(value)
            except (TypeError, ValueError):
                return "n/a"
            return f"{value:.{digits}f}" if np.isfinite(value) else "n/a"

        _fals = holographic_tension.get("falsification_vs_null") or {}
        _sig = _fals.get("is_significant_nonlinearity")
        if _sig is True:
            _sig_txt = "ECART AU-DESSUS DE 0.5 (geometrique vs SpectralDimension)"
        elif _sig is False:
            _sig_txt = "ECART SOUS 0.5 (geometrique vs SpectralDimension)"
        else:
            _sig_txt = "INDISPONIBLE (pas de verdict de bruit lineaire par defaut)"
        _rel = holographic_tension.get("relative_layer") or {}
        _geo = holographic_tension.get("geometric_layer") or {}

        txt_report = out_path / "universal_master_report.txt"
        with open(txt_report, "w", encoding="utf-8") as f:
            f.write("=" * 80 + "\n")
            f.write(f"UNIVERSAL_LOG {VERSION_MASTER} — MASTER SYNTHESIS REPORT\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"File: {csv_path} | Domain: {domain}\n")
            f.write(f"Target: {target_col} | Control: {control_col}\n")
            f.write(f"Cible demandee (target_requested): {_target_requested} | Cible utilisee (target_used): {target_col} | Politique cible: {_target_policy} | Repli diagonal: {_target_fallback_used} | Raison repli: {_target_fallback_reason}\n")
            f.write(f"Control selection: mode={_control_info.get('mode')} "
                    f"fallback_used={_control_info.get('fallback_used')} "
                    f"missing={_control_info.get('missing_controls')} "
                    f"reason={_control_info.get('fallback_reason')}\n")
            # v5.4 : avertissement monotonie + valeurs brutes, explicites dans le .txt
            try:
                _cm = _control_monotonicity or {}
                if _cm.get("warning_issued"):
                    f.write(f"[AVERTISSEMENT-CONTROLE-NON-MONOTONE] controle={control_col} direction={_cm.get('direction')} monotone={_cm.get('monotone')} spearman_r={_cm.get('spearman_order_vs_value_r')} | {_cm.get('interpretation')}\n")
                else:
                    f.write(f"Controle monotonie: direction={_cm.get('direction')} monotone={_cm.get('monotone')} spearman_r={_cm.get('spearman_order_vs_value_r')}\n")
                f.write("Seuils en valeur brute du controle (a cote du %, ne remplacent pas le %) :\n")
                for _k, _v in (_thresholds_in_control_units or {}).items():
                    f.write(f"  {_k}: {_v.get('threshold_pct')}% -> valeur brute={_v.get('control_value_raw')} (interp={_v.get('control_value_raw_interp')}, median_near={_v.get('control_value_raw_median_near')}, min_near={_v.get('control_value_raw_min_near')}, max_near={_v.get('control_value_raw_max_near')}, spread={_v.get('control_value_raw_spread_near')}, ambiguous={_v.get('ambiguous')})\n")
            except Exception:
                pass
            f.write(f"Harmonic validation enabled: {_harmonic_enabled} "
                    f"status={(_harmonic_result or {}).get('status')}\n")
            try:
                _wb = (_LAST_WORKER_BUDGET or {})
                f.write(f"Worker budget v5.7: chosen={_wb.get('chosen')} safe_cap={_wb.get('safe_cap')} "
                        f"explicit={_wb.get('explicit')} warning={_wb.get('warning')}\n")
                f.write(f"Numba heavy: {numba_heavy_status()}\n")
                f.write(f"Regime-weighted L7 applied={(_regime_w_info or {}).get('applied')} "
                        f"regime={(_regime_w_info or {}).get('regime')}\n")
                f.write(f"Adaptive walk-forward: status={adaptive_wf.get('status')} "
                        f"window={adaptive_wf.get('window')} n_folds={adaptive_wf.get('n_folds')} "
                        f"t0_std={adaptive_wf.get('t0_std')} dir_acc={adaptive_wf.get('directional_accuracy_pct')}\n")
            except Exception:
                pass
            if final_output['early_warning_alert'].get('control_is_constant'):
                f.write("Controle constant — axe MC base sur l'ordre chronologique ; "
                        "analyses conservees, seuils exploratoires non empiriques.\n")
            f.write("\n")
            f.write(f"Direction Consensus: {L7['consensus_direction'].upper()} (Confidence: {L7['global_confidence']:.2%})\n")
            # v5.9.0 : L7a / L7b separes dans le rapport. Ne jamais fusionner.
            try:
                _lb = _l7b if isinstance(_l7b, dict) else {}
                f.write(f"L7a-COHERENCE : vote interne {L7['consensus_direction'].upper()} ({L7['global_confidence']:.2%}) | cible={(L7.get('semantic_split') or {}).get('target_direction')} regime={(L7.get('semantic_split') or {}).get('regime_structural_direction')} disagreement={(L7.get('semantic_split') or {}).get('disagreement')} | L7a ne prouve rien, ne teste pas la stabilite.\n")
                f.write(f"L7b-ROBUSTESSE : audit {_lb.get('verdict')} (mode={_lb.get('mode')}) | {_lb.get('lecture')}\n")
                for _ck, _cv in (_lb.get('checks') or {}).items():
                    if isinstance(_cv, dict):
                        f.write(f"  L7b check {_ck} : {_cv.get('statut')} | {_cv.get('detail')}\n")
            except Exception:
                pass
            f.write(f"Expected Horizon Value: {L1['expected_value']:.4f}\n")
            # v5.6/v5.8 : multi-horizons L1/L3/L5/L6 + semantic_split L7 dans le rapport
            try:
                _mh = L1.get('multi_horizon') or {}
                if _mh.get('horizons_tested'):
                    f.write(f"L1 multi-horizons : testes={_mh.get('horizons_tested')} consensus={_mh.get('consensus_direction')} prob={(_mh.get('consensus_probability') or 0):.2f} stabilite={(_mh.get('stability') or 0):.2f} sensibilite={_mh.get('horizon_sensitivity')} flips={_mh.get('direction_flips')}\n")
                    for _hh in sorted((_mh.get('per_horizon') or {}).keys()):
                        _ph = _mh['per_horizon'][_hh] or {}
                        f.write(f"  horizon {_hh:2d} : direction={_ph.get('direction')} rel_change={(_ph.get('relative_change') or 0):+.4f} conf={(_ph.get('confidence') or 0):.2f}\n")
                    f.write(f"  L1 note : {_mh.get('note')}\n")
                    f.write(f"  L7 ponderation L1 par stabilite : stabilite={L7.get('l1_horizon_stability')} sensibilite={L7.get('l1_horizon_sensitivity')}\n")
            except Exception:
                pass
            try:
                _mh3 = (L3 or {}).get('multi_horizon') or {}
                if _mh3.get('horizons_tested'):
                    f.write(f"L3 multi-horizons : testes={_mh3.get('horizons_tested')} consensus_state={_mh3.get('consensus_state')} cross_med={_mh3.get('consensus_crossing_prob')} stabilite={(_mh3.get('stability') or 0):.2f} flips={_mh3.get('state_flips')}\n")
                    for _hh in sorted((_mh3.get('per_horizon') or {}).keys()):
                        _ph = _mh3['per_horizon'][_hh] or {}
                        f.write(f"  horizon {_hh:2d} : state={_ph.get('state')} cross={_ph.get('crossing_prob')} proj_p={_ph.get('projected_progress')} conf={_ph.get('confidence')}\n")
            except Exception:
                pass
            try:
                _mh5 = (L5 or {}).get('multi_horizon') or {}
                if _mh5.get('horizons_tested'):
                    f.write(f"L5 multi-horizons : testes={_mh5.get('horizons_tested')} top={_mh5.get('consensus_top_metric')} stabilite={(_mh5.get('stability') or 0):.2f} n_alerts_med={_mh5.get('median_n_alerts')} flips={_mh5.get('top_metric_flips')}\n")
            except Exception:
                pass
            try:
                _mh6 = (l6_cascade or {}).get('multi_horizon') or {}
                if _mh6.get('horizons_tested'):
                    f.write(f"L6 multi-horizons : testes={_mh6.get('horizons_tested')} any_reaches_T0={_mh6.get('any_reaches_T0')} any_reaches_next={_mh6.get('any_reaches_next_zone')}\n")
            except Exception:
                pass
            try:
                _ss = (L7 or {}).get('semantic_split') or {}
                if _ss:
                    f.write(f"L7 semantic_split : target={_ss.get('target_direction')} regime={_ss.get('regime_state')} struct={_ss.get('regime_structural_direction')} disagreement={_ss.get('disagreement')}\n")
                    f.write(f"  note: {_ss.get('interpretation')}\n")
                    f.write(f"  stab L1={_ss.get('l1_horizon_stability')} L3={_ss.get('l3_horizon_stability')} L5={_ss.get('l5_horizon_stability')}\n")
            except Exception:
                pass
            f.write("\n")
            f.write("Canonical 5-Threshold Devil's Staircase Cascade:\n")
            for k, v in l6_cascade["cascade_thresholds"].items():
                _raw = (_thresholds_in_control_units or {}).get(k, {}) or {}
                f.write(f"  {k:28s}: {v:6.2f}%  -> valeur brute controle={_raw.get('control_value_raw')} (min_near={_raw.get('control_value_raw_min_near')}, max_near={_raw.get('control_value_raw_max_near')}, spread={_raw.get('control_value_raw_spread_near')}, ambiguous={_raw.get('ambiguous')})\n")
            lt_str = (f"{lead_time_pct:.1f}%"
                      if lead_time_pct is not None and np.isfinite(lead_time_pct)
                      else "N/A (seuil invalide)")
            f.write(f"\nEarly Warning Alert: {final_output['early_warning_alert']['status']} (Lead Time: {lt_str})\n")
            if final_output['early_warning_alert'].get('control_is_constant'):
                f.write("Threshold interpretation: exploratory_non_empirical (constant control; chronological-order MC axis)\n")
            f.write(f"Tool Footprint Audit: {tool_footprint['diagnostics']}\n")
            _Dv = holographic_tension.get("D_vector") or {}
            f.write("Lecture holographique v5.2 (Q1-Q6 et score de seuil inchanges):\n")
            f.write("  [Couche geometrique — T_log]\n")
            f.write(f"  d_sat  : {_fmt_opt(_Dv.get('d_sat'))}\n")
            f.write(f"  d_crit : {_fmt_opt(_Dv.get('d_crit'))}\n")
            f.write(f"  d_div  : {_fmt_opt(_Dv.get('d_div'))}\n")
            f.write(f"  d_null (SpectralDimension) : {_fmt_opt(_Dv.get('d_null'))}\n")
            f.write(f"  Delta (d_div - d_sat) : {_fmt_opt(holographic_tension.get('spectral_width_delta'))}\n")
            _gap = holographic_tension.get('tension_gap_diagnostics') or {}
            f.write(f"  Ecart E (prioritaire sur signe seul) : {_fmt_opt(_gap.get('tension_gap_E'))} | T_gap : {_fmt_opt(_gap.get('tension_gap_T_log'))}\n")
            _trio = (_gap.get('triangulation') or {})
            f.write(f"  Trio triangulation (choisissable) : {_trio.get('trio')} preset={_trio.get('preset')} defaut={_trio.get('is_default')} | Trio gap E : {_fmt_opt(_trio.get('trio_gap_E'))} | T_gap trio : {_fmt_opt(_trio.get('trio_gap_T_log'))} mode={_trio.get('trio_gap_mode')}\n")
            f.write(f"  Trio valeurs : sat {_trio.get('trio_sat_estimator')}={_fmt_opt(_trio.get('trio_sat_value'))} crit {_trio.get('trio_crit_estimator')}={_fmt_opt(_trio.get('trio_crit_value'))} div {_trio.get('trio_div_estimator')}={_fmt_opt(_trio.get('trio_div_value'))}\n")
            f.write(f"  Trio vs mediane desaccord gap>3 ? {_trio.get('trio_vs_median_gap_disagreement_gap_gt_3')} | Choisir : --triangulation \"Higuchi,InformationD1,LevinaBickel\" ou robust / noise_robust / fast\n")
            f.write(f"  Voie1 Higuchi : {_fmt_opt(_gap.get('voie1_higuchi'))} | Voie1 aveugle ? {_gap.get('voie1_blind_risk')} | Desaccord signe sat/div ? {_gap.get('sign_vs_gap_disagreement')}\n")
            for _w in (_gap.get('warnings') or []):
                f.write(f"  [AVERTISSEMENT-ECART] {_w}\n")
            f.write(f"  Seuils = conventions, pas preuves : {_gap.get('thresholds_provenance', {}).get('note')}\n")
            f.write(f"  Preuve : {_gap.get('proof_status')}\n")
            f.write(f"  Regime : {str(holographic_tension.get('dominant_regime', 'indeterminate')).upper()}\n")
            f.write(f"  Regime relatif : {holographic_tension.get('dominant_regime_relative')}\n")
            f.write(f"  Null role : {holographic_tension.get('null_role')}\n")
            f.write(f"  Appel physique : {holographic_tension.get('regime_is_physical_call')}\n")
            f.write(f"  Evidence : {holographic_tension.get('regime_evidence')}\n")
            f.write(f"  T_log class median : {_geo.get('T_log_class_median')}\n")
            f.write(f"  Falsification : {_sig_txt}\n")
            f.write("  [Couche relative — z croise des 29, hors T_log]\n")
            f.write(f"  class_z_median : {_rel.get('class_z_median')}\n")
            f.write(f"  cohen_between_classes : {_rel.get('cohen_between_classes')}\n")
            f.write(f"  Q3 recopie Q1 : {holographic_tension.get('q3_identical_to_q1')}\n")
            f.write("Ce que mesurent les questions (scores numeriques inchanges):\n")
            for _qk, _qt in (holographic_tension.get("q_glossary") or {}).items():
                f.write(f"  {_qk}: {_qt}\n")
            f.write("=" * 80 + "\n")

        print(f"\n✓ Pipeline Master completed successfully!")
        print(f"✓ L7a-COHERENCE: {L7['consensus_direction'].upper()} ({L7['global_confidence']:.2%}) | cible={(L7.get('semantic_split') or {}).get('target_direction')} regime={(L7.get('semantic_split') or {}).get('regime_structural_direction')} disagreement={(L7.get('semantic_split') or {}).get('disagreement')} | L7a = vote interne, ne prouve rien.")
        try:
            _lb2 = _l7b if isinstance(_l7b, dict) else {}
            print(f"✓ L7b-ROBUSTESSE: {_lb2.get('verdict')} (mode={_lb2.get('mode')}) | {_lb2.get('lecture')}")
            for _ck2, _cv2 in (_lb2.get('checks') or {}).items():
                if isinstance(_cv2, dict):
                    print(f"    L7b check {_ck2}: {_cv2.get('statut')} | {_cv2.get('detail')}")
        except Exception:
            pass
        print(f"✓ 5-Threshold T_0: {cascade['T_0_Monte_Carlo_Central']:.2f}%")
        try:
            _t0r = (_thresholds_in_control_units or {}).get("T_0_Monte_Carlo_Central", {}) or {}
            print(f"✓ T_0 en valeur brute du controle '{control_col}': {_t0r.get('control_value_raw')} (median_near={_t0r.get('control_value_raw_median_near')}, min_near={_t0r.get('control_value_raw_min_near')}, max_near={_t0r.get('control_value_raw_max_near')}, spread={_t0r.get('control_value_raw_spread_near')}, ambiguous={_t0r.get('ambiguous')})")
            print(f"✓ Cible: demandee={_target_requested} | utilisee={target_col} | politique={_target_policy} | repli_diagonal={_target_fallback_used}")
            if _control_monotonicity.get("warning_issued"):
                print(f"✓ [AVERTISSEMENT] Controle '{control_col}' NON MONOTONE (direction={_control_monotonicity.get('direction')}) : T0 en % n'est pas une valeur unique du controle, voir spread.")
        except Exception:
            pass
        print(f"✓ Tool Footprint: {tool_footprint['diagnostics'][0]}")
        print(f"✓ Holographic Tension: {holographic_tension.get('dominant_regime_relative', holographic_tension.get('dominant_regime', 'indeterminate'))} "
              f"(Delta={_fmt_opt(holographic_tension.get('spectral_width_delta'), 2)}, "
              f"D_vec={list((holographic_tension.get('D_vector') or {}).values())})")
        print(f"✓ Results exported to: {out_path}")
    
        return final_output



    def run_full_unified_pipeline(
        csv_path: str,
        target_col: Optional[str] = None,
        control_col: Optional[str] = None,
        domain: str = "generic",
        risk: str = "moderate",
        horizon: int = None,
        horizons: Any = None,
        n_scenarios: int = 48,
        seed: int = 42,
        output_dir: Optional[str] = None,
        mode: str = "full",
        control_columns: Optional[List[str]] = None,
        control_mode: Optional[str] = None,
        harmonic_validation: Optional[bool] = None,
        harmonic_params: Optional[Dict[str, Any]] = None,
        max_workers: Optional[int] = None,
        target_policy: Optional[str] = None,
        target_mode: Optional[str] = None,
        triangulation_estimators=None,
        l7b_mode: Optional[str] = "light",
    ) -> Dict[str, Any]:
        """Point d'entree public v4.2.1 (signature v4.2.0 conservee + kwargs).

    - single (defaut) : exactement le comportement v4.2.0, un seul controle,
      meme forme de sortie (final_output du run unique).
    - multi / all : boucle sur chaque controle retenu, chaque run ecrit dans
      son propre sous-dossier, et un resume global est ecrit a la racine.
      Un run en echec est enregistre (status='error') sans arreter les autres.
    v5.4 — Politique de cible :
      * 'fixed' (DEFAUT) : une seule cible globale pour tous les controles.
        Resolue UNE fois avant la boucle via _resolve_fixed_target, puis
        reutilisee partout. Le cas diagonal (cible == controle) est signale
        explicitement dans le run concerne, avec target_requested ET target_used.
      * 'per_control' (legacy v5.3, --target-mode per_control) : chaque controle
        reprend la premiere colonne != controle. Affiche explicitement comme
        NON COMPARABLE entre controles.
    Le CLI (--control, --controls, --control-mode, --target-mode,
    --harmonic-validation / --no-harmonic-validation) ecrase les reglages
    d'en-tete quand il est fourni.
    """
        _mode = control_mode if control_mode is not None else _legacy_globals().get("CONTROL_MODE", "single")
        _requested_single = control_col if control_col is not None else _legacy_globals().get("CONTROL_COLUMN", None)
        _requested_list = control_columns if control_columns is not None else _legacy_globals().get("CONTROL_COLUMNS", None)
        # v5.4 : politique de cible, 'fixed' par defaut. Les deux politiques existent,
        # la correction est le defaut, et le choix est toujours affiche + enregistre.
        _raw_policy = target_policy if target_policy is not None else (target_mode if target_mode is not None else None)
        _target_policy = _normalize_target_policy(_raw_policy)
        df_probe = pd.read_csv(csv_path)
        df_probe.columns = df_probe.columns.str.strip().str.replace('"', '').str.replace("'", "")
        controls, info = resolve_control_columns(
            df_probe, requested_single=_requested_single, requested_list=_requested_list,
            control_mode=_mode, default_column=DEFAULT_CONTROL_COLUMN,
        )
        _signal_control_selection(info, where="master : ")
        if not controls:
            raise ValueError("Aucun controle resolu : CSV vide ou sans colonne utilisable.")
        # v5.4 : resolution globale UNE fois pour 'fixed', avant toute boucle.
        _target_resolution = None
        _global_target = None
        if _target_policy == "fixed":
            _global_target, _target_resolution = _resolve_fixed_target(df_probe, controls, requested_target=target_col)
            print("\n[CIBLE-FIXE-GLOBALE] politique=fixed mode=" + str(_mode) +
                  " cible_demandee=" + repr(target_col) +
                  " -> cible_globale=" + repr(_global_target) +
                  " methode=" + str(_target_resolution.get("method")) +
                  " controles=" + repr(controls) +
                  " | Cette cible unique sera reutilisee pour TOUS les controles. " +
                  "Le run ou controle == cible sera signale explicitement comme diagonal, avec cible_demandee ET cible_utilisee.")
        else:
            _target_resolution = {"policy": "per_control", "requested": (str(target_col) if target_col is not None else None),
                                  "resolved": None, "method": "per_control_legacy_first_col_not_control",
                                  "fallback_used": False,
                                  "reason": "Mode legacy v5.3 : chaque controle reprend la premiere colonne != controle. T0 non comparables a cible constante."}
            print("\n[CIBLE-PAR-CONTROLE-LEGACY] politique=per_control mode=" + str(_mode) +
                  " controles=" + repr(controls) +
                  " | ATTENTION : chaque controle utilisera une cible potentiellement differente (premiere colonne != controle). " +
                  "Les T0 entre controles ne sont PAS comparables a cible constante. Utiliser --target-mode fixed (defaut) pour comparer.")
        if str(_mode).lower() == "single":
            return _run_full_unified_pipeline_single(
                csv_path=csv_path, target_col=(_global_target if _target_policy == "fixed" else target_col), control_col=controls[0],
                domain=domain, risk=risk, horizon=horizon, horizons=horizons, n_scenarios=n_scenarios,
                seed=seed, output_dir=output_dir, mode=mode,
                harmonic_validation=harmonic_validation, harmonic_params=harmonic_params,
                control_selection_info=info, max_workers=max_workers,
                target_policy=_target_policy, target_resolution=_target_resolution,
                triangulation_estimators=triangulation_estimators,
                l7b_mode=l7b_mode,
            )
        base_out = Path(output_dir) if output_dir else Path(DEFAULT_OUTPUT_DIR)
        base_out.mkdir(parents=True, exist_ok=True)
        per_control = {}
        summary = []
        for ctrl in controls:
            sub_out = base_out / _sanitize_control_name(ctrl)
            # v5.4 : en 'fixed', on passe la cible globale TELLE QUELLE, meme si elle
            # egale le controle. Le run single emettra le bloc [CIBLE-FIXE-DIAGONALE]
            # explicite, avec les deux valeurs. On ne bascule JAMAIS silencieusement a None ici.
            # En 'per_control', on passe None pour garder le comportement legacy, mais
            # le run single l'affichera explicitement comme legacy.
            effective_target = _global_target if _target_policy == "fixed" else None
            try:
                result = _run_full_unified_pipeline_single(
                    csv_path=csv_path, target_col=effective_target, control_col=ctrl,
                    domain=domain, risk=risk, horizon=horizon, horizons=horizons, n_scenarios=n_scenarios,
                    seed=seed, output_dir=sub_out, mode=mode,
                    harmonic_validation=harmonic_validation, harmonic_params=harmonic_params,
                    control_selection_info={**info, "controls": [ctrl]}, max_workers=max_workers,
                    target_policy=_target_policy, target_resolution=_target_resolution,
                    triangulation_estimators=triangulation_estimators,
                    l7b_mode=l7b_mode,
                )
                casc = (result.get("five_threshold_cascade") or {})
                cons = ((result.get("prediction_levels") or {}).get("L7_consensus") or {})
                harm = result.get("harmonic_validation") or {}
                _meta = result.get("metadata", {}) or {}
                _thr_units = (casc.get("thresholds_in_control_units") or {}) if isinstance(casc, dict) else {}
                _t0_units = _thr_units.get("T_0_Monte_Carlo_Central", {}) or {}
                _mono = (casc.get("control_monotonicity") or {}) if isinstance(casc, dict) else {}
                entry = {"control": ctrl, "status": "ok", "output_dir": str(sub_out),
                         "target": _meta.get("target"),
                         "target_requested": _meta.get("target_requested"),
                         "target_used": _meta.get("target_used"),
                         "target_policy": _meta.get("target_policy", _target_policy),
                         "target_fallback_used": _meta.get("target_fallback_used", False),
                         "target_fallback_reason": _meta.get("target_fallback_reason"),
                         "target_resolution": _target_resolution,
                         "t0_pct": casc.get("T_0_Monte_Carlo_Central"),
                         "t0_control_value_raw": _t0_units.get("control_value_raw"),
                         "t0_control_value_median_near": _t0_units.get("control_value_raw_median_near"),
                         "t0_control_value_min_near": _t0_units.get("control_value_raw_min_near"),
                         "t0_control_value_max_near": _t0_units.get("control_value_raw_max_near"),
                         "t0_control_value_spread_near": _t0_units.get("control_value_raw_spread_near"),
                         "t0_control_value_ambiguous": _t0_units.get("ambiguous"),
                         "thresholds_in_control_units": _thr_units,
                         "control_monotonicity": _mono,
                         "control_monotone": _mono.get("monotone"),
                         "control_monotonicity_warning": bool(_mono.get("warning_issued")),
                         "consensus": cons.get("consensus_direction"),
                         "harmonic_validation_status": harm.get("status")}
            except Exception as exc:
                entry = {"control": ctrl, "status": "error", "output_dir": str(sub_out),
                         "target": effective_target, "target_requested": effective_target, "target_used": effective_target,
                         "target_policy": _target_policy, "target_fallback_used": False,
                         "target_fallback_reason": None, "target_resolution": _target_resolution,
                         "t0_pct": None, "t0_control_value_raw": None, "error": str(exc)}
                print(f"[CONTROLE] run en echec pour le controle {ctrl!r} : {exc} (les autres continuent)")
            per_control[ctrl] = entry
            summary.append(entry)
        aggregated = {
            "version": VERSION_MASTER,
            "control_mode": str(_mode).lower(),
            "control_selection": info,
            "target_policy": _target_policy,
            "target_requested_global": (str(target_col) if target_col is not None else None),
            "target_global_resolved": _global_target,
            "target_resolution": _target_resolution,
            "target_policy_note": ("fixed (defaut v5.4) : une seule cible globale pour tous les controles, cas diagonal signale explicitement avec target_requested ET target_used." if _target_policy == "fixed" else "per_control (legacy v5.3) : chaque controle reprend la premiere colonne != controle, T0 non comparables a cible constante."),
            "csv_path": str(csv_path),
            "mode": mode,
            "domain": domain,
            "controls": per_control,
            "controls_summary": summary,
            "output_dir": str(base_out),
        }
        with open(base_out / "controls_summary.json", "w", encoding="utf-8") as f:
            json.dump(_v25_p62_strict(aggregated), f, indent=2, default=str, allow_nan=False)
        with open(base_out / "controls_summary.txt", "w", encoding="utf-8") as f:
            f.write("=" * 80 + "\n")
            f.write(f"UNIVERSAL_LOG {VERSION_MASTER} — CONTROLES SUMMARY ({str(_mode).lower()})\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"File: {csv_path} | Mode: {mode} | Domain: {domain}\n")
            f.write(f"Control selection: fallback_used={info.get('fallback_used')} "
                    f"missing={info.get('missing_controls')} reason={info.get('fallback_reason')}\n")
            f.write(f"Politique cible: {_target_policy} | Cible demandee globale: {target_col} | Cible globale resolue: {_global_target} | Resolution: {_target_resolution}\n")
            if _target_policy == "fixed":
                f.write("Cible FIXE (defaut v5.4) : une seule cible pour tous les controles. Cas diagonal signale explicitement avec cible_demandee ET cible_utilisee.\n")
            else:
                f.write("[AVERTISSEMENT] Politique per_control (legacy v5.3) : chaque controle a pu utiliser une cible differente. T0 NON comparables a cible constante.\n")
            f.write("\n")
            for e in summary:
                f.write(f"- {e['control']} : {e['status']} | target_demandee={e.get('target_requested')} | target_utilisee={e.get('target')} "
                        f"| politique={e.get('target_policy')} | repli_diagonal={e.get('target_fallback_used')} "
                        f"| T0={e.get('t0_pct')}% -> valeur brute controle={e.get('t0_control_value_raw')} (min_near={e.get('t0_control_value_min_near')}, max_near={e.get('t0_control_value_max_near')}, spread={e.get('t0_control_value_spread_near')}, ambiguous={e.get('t0_control_value_ambiguous')}) "
                        f"| monotone_controle={e.get('control_monotone')} | avertissement_non_monotone={e.get('control_monotonicity_warning')} "
                        f"| consensus={e.get('consensus')} "
                        f"| harmonic={e.get('harmonic_validation_status')}")
                if e["status"] == "error":
                    f.write(f" | error={e.get('error')}")
                f.write("\n")
        print(f"\n[CONTROLE] Mode {str(_mode).lower()} termine : {len(summary)} controle(s), "
              f"{sum(1 for e in summary if e['status'] == 'ok')} OK, "
              f"resume dans {base_out / 'controls_summary.json'}")
        return aggregated



    # =============================================================================
    # v5.4 — EXEMPLE ISING REEL (Metropolis) — EXEMPLE UNIQUEMENT, HORS COEUR
    # -----------------------------------------------------------------------------
    # Cette section est un EXEMPLE, pas le pipeline. Elle ne modifie ni le coeur,
    # ni le comportement par defaut, ni les resultats sur d'autres domaines.
    # Le pipeline UNIVERSAL_LOG accepte n'importe quel CSV / domaine / question.
    # Ne pas lire ce generateur comme une specialisation du pipeline sur Ising :
    # il sert uniquement a produire un CSV d'exemple pour tester le pipeline.
    # Utilisation : python <ce_fichier> --generate-example-ising --example-ising-output ising_exemple.csv
    # puis : python <ce_fichier> --input ising_exemple.csv --mode fast --control-mode single --control Temperature --target Magnetization --domain physics
    # =============================================================================

    def generate_example_ising_csv(output_path="ising_exemple.csv", L=32, temperatures=None, seed=42, n_equil=1000, n_measure=2000, n_sweeps_per_measure=1):
        """Genere un CSV d'EXEMPLE avec un vrai Ising 2D classique (Metropolis, damier).

    EXEMPLE UNIQUEMENT. N'est JAMAIS appele par le pipeline lui-meme.
    Colonnes generees : Step, Temperature, Magnetization, Energy, Susceptibility, HeatCapacity, Binder.
    - L : taille du reseau (L x L, conditions periodiques).
    - temperatures : liste de temperatures a balayer (defaut : 1.6 a 3.4 par pas de 0.02).
    - Magnetization : |M| moyen, Energy : E / spin moyen, Susceptibility et
      HeatCapacity : estimateurs par fluctuations, Binder : cumulant U4.
    Retour : chemin du CSV ecrit.
    """
        rng = np.random.default_rng(int(seed))
        if temperatures is None:
            temperatures = [round(1.6 + 0.02 * i, 4) for i in range(91)]
        # Masques damier pour mise a jour vectorisee
        yy, xx = np.mgrid[0:L, 0:L]
        mask_even = ((xx + yy) % 2 == 0)
        mask_odd = ~mask_even
        def _sweep(spins_arr, beta_val):
            # 1 sweep = 2 demi-sweeps (pair puis impair), vectorise
            for mask in (mask_even, mask_odd):
                nb = (np.roll(spins_arr, 1, axis=0) + np.roll(spins_arr, -1, axis=0) + np.roll(spins_arr, 1, axis=1) + np.roll(spins_arr, -1, axis=1))
                dE = 2 * spins_arr * nb
                # Probabilite de flip : 1 si dE <= 0, sinon exp(-beta*dE)
                prob = np.where(dE <= 0, 1.0, np.exp(-beta_val * np.maximum(dE, 0)))
                flip = (rng.random((L, L)) < prob) & mask
                spins_arr[flip] *= -1
            return spins_arr
        spins = np.ones((L, L), dtype=np.int8)
        rows = []
        step = 0
        for T in temperatures:
            T_f = float(T)
            beta = 1.0 / T_f if T_f != 0 else 1.0
            for _ in range(int(n_equil)):
                spins = _sweep(spins, beta)
            mags = []; energies = []; mags2 = []; mags4 = []; en2 = []
            for _m in range(int(n_measure)):
                for _s in range(max(1, int(n_sweeps_per_measure))):
                    spins = _sweep(spins, beta)
                m_val = float(np.mean(spins))
                e_val = float(-np.sum(spins * (np.roll(spins, 1, axis=0) + np.roll(spins, 1, axis=1))) / float(L * L))
                mags.append(abs(m_val)); energies.append(e_val); mags2.append(m_val * m_val); mags4.append(m_val ** 4); en2.append(e_val * e_val)
            mag_mean = float(np.mean(mags)); en_mean = float(np.mean(energies))
            m2_mean = float(np.mean(mags2)); m4_mean = float(np.mean(mags4))
            chi = float((L * L) * (m2_mean - mag_mean ** 2) / T_f) if T_f != 0 else 0.0
            cv = float((L * L) * (float(np.mean(en2)) - en_mean ** 2) / (T_f ** 2)) if T_f != 0 else 0.0
            binder = float(1.0 - m4_mean / (3.0 * m2_mean ** 2)) if m2_mean != 0 else 0.0
            rows.append({"Step": int(step), "Temperature": float(T_f), "Magnetization": float(mag_mean),
                         "Energy": float(en_mean), "Susceptibility": float(chi),
                         "HeatCapacity": float(cv), "Binder": float(binder)})
            step += 1
        df_out = pd.DataFrame(rows)
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        df_out.to_csv(output_path, index=False)
        print(f"[EXEMPLE-ISING] CSV reel (Metropolis) genere : {output_path} | L={L} | {len(df_out)} temperatures | EXEMPLE UNIQUEMENT, hors coeur du pipeline.")
        return str(output_path)


    def generate_example_lorenz_csv(output_path="lorenz_exemple.csv", n=2000, dt=0.02, seed=42, warmup=500):
        """EXEMPLE UNIQUEMENT : attracteur de Lorenz (RK4). Hors coeur."""
        rng = np.random.default_rng(int(seed))
        sigma, rho, beta = 10.0, 28.0, 8.0 / 3.0
        state = rng.normal(size=3)

        def f(st):
            x, y, z = st
            return np.array([sigma * (y - x), x * (rho - z) - y, x * y - beta * z], dtype=float)

        rows = []
        step = 0
        for i in range(int(warmup) + int(n)):
            k1 = f(state)
            k2 = f(state + 0.5 * dt * k1)
            k3 = f(state + 0.5 * dt * k2)
            k4 = f(state + dt * k3)
            state = state + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
            if i >= int(warmup):
                x, y, z = [float(v) for v in state]
                rows.append({
                    "Step": int(step), "Time": float(step * dt),
                    "X": x, "Y": y, "Z": z,
                    "Speed": float(np.sqrt(x * x + y * y + z * z)),
                })
                step += 1
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(rows).to_csv(output_path, index=False)
        print(f"[EXEMPLE-LORENZ] {output_path} | n={n} | controle=Time cible=X | EXEMPLE hors coeur.")
        return str(output_path)


    def generate_example_kuramoto_csv(output_path="kuramoto_exemple.csv", n_osc=48, n_k=41, steps_per_k=250, seed=42):
        """EXEMPLE UNIQUEMENT : Kuramoto, balayage du couplage K. Hors coeur."""
        rng = np.random.default_rng(int(seed))
        omega = rng.standard_cauchy(int(n_osc))
        theta = rng.uniform(0.0, 2.0 * np.pi, size=int(n_osc))
        ks = np.linspace(0.0, 3.0, int(n_k))
        dt = 0.05
        rows = []
        for step, K in enumerate(ks):
            for _ in range(int(steps_per_k)):
                order = np.mean(np.exp(1j * theta))
                r = float(np.abs(order))
                psi = float(np.angle(order))
                theta = theta + dt * (omega + float(K) * r * np.sin(psi - theta))
            order = np.mean(np.exp(1j * theta))
            r = float(np.abs(order))
            rows.append({
                "Step": int(step), "Coupling": float(K),
                "OrderParameter": r,
                "MeanFrequency": float(np.mean(omega)),
                "Coherence": float(r ** 2),
            })
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(rows).to_csv(output_path, index=False)
        # CSD descriptif : ordre moyen bas vs haut K (transition de sync connue).
        pre = [row["OrderParameter"] for row in rows if row["Coupling"] < 1.0]
        post = [row["OrderParameter"] for row in rows if row["Coupling"] > 2.0]
        if pre and post:
            print(f"[EXEMPLE-KURAMOTO] ordre moyen K<1={float(np.mean(pre)):.3f} | K>2={float(np.mean(post)):.3f} "
                  f"(attendu : hausse apres la transition de synchronisation).")
        print(f"[EXEMPLE-KURAMOTO] {output_path} | controle=Coupling cible=OrderParameter | EXEMPLE hors coeur.")
        return str(output_path)


    def generate_example_logistic_csv(output_path="logistic_exemple.csv", n_r=80, transient=200, measure=300, seed=42):
        """EXEMPLE UNIQUEMENT : carte logistique stochastique, balayage de r. Hors coeur."""
        rng = np.random.default_rng(int(seed))
        rs = np.linspace(2.5, 4.0, int(n_r))
        sigma = 0.002
        rows = []
        for step, r in enumerate(rs):
            x = float(rng.uniform(0.1, 0.9))
            for _ in range(int(transient)):
                x = float(r) * x * (1.0 - x) + sigma * float(rng.normal())
                x = min(1.0, max(0.0, x))
            xs = []
            for _ in range(int(measure)):
                x = float(r) * x * (1.0 - x) + sigma * float(rng.normal())
                x = min(1.0, max(0.0, x))
                xs.append(x)
            arr = np.asarray(xs, dtype=float)
            rows.append({
                "Step": int(step), "R": float(r), "X": float(arr[-1]),
                "WindowMean": float(np.mean(arr)),
                "WindowVar": float(np.var(arr)),
            })
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(rows).to_csv(output_path, index=False)
        pre = [row["WindowVar"] for row in rows if row["R"] < 3.2]
        post = [row["WindowVar"] for row in rows if 3.5 < row["R"] < 3.8]
        if pre and post:
            print(f"[EXEMPLE-LOGISTIC] var moyenne r<3.2={float(np.mean(pre)):.5f} | 3.5<r<3.8={float(np.mean(post)):.5f} "
                  f"(CSD descriptif autour du cascade de periodes / chaos).")
        print(f"[EXEMPLE-LOGISTIC] {output_path} | controle=R cible=WindowVar | EXEMPLE hors coeur.")
        return str(output_path)


    def main():
        nonlocal NUMBA_HEAVY_ESTIMATORS_ENABLED, ADAPTIVE_WALK_FORWARD_ENABLED
        nonlocal REGIME_WEIGHTED_CONSENSUS_ENABLED, TELEMETRY_JSONL_ENABLED, DASHBOARD_ENABLED
        parser = argparse.ArgumentParser(description=f"UNIVERSAL_LOG {VERSION_MASTER}")
        parser.add_argument("--input", "-i", default=None, help="Input CSV path")
        parser.add_argument("--target", "-t", default=None, help="Target observable")
        parser.add_argument("--control", "-c", default=None, help="Control column (mode single)")
        parser.add_argument("--controls", default=None,
                            help="Control columns, comma-separated (mode multi, ex. 'A,B')")
        parser.add_argument("--control-mode", default=None, choices=["single", "multi", "all"],
                            help="Mode de controle (defaut : CONTROL_MODE en tete, 'single')")
        parser.add_argument("--target-mode", default=None, choices=["fixed", "per_control"],
                            help="Politique de cible en multi/all : 'fixed' (defaut v5.4) ou 'per_control' (legacy).")
        parser.add_argument("--generate-example", default=None,
                            choices=["ising", "lorenz", "kuramoto", "logistic", "all"],
                            help="EXEMPLE UNIQUEMENT : genere un CSV de reference et quitte (hors coeur).")
        parser.add_argument("--generate-example-ising", action="store_true",
                            help="Alias de --generate-example ising (compatibilite v5.4).")
        parser.add_argument("--example-ising-output", default="ising_exemple.csv",
                            help="Chemin de sortie pour l'exemple Ising")
        parser.add_argument("--example-ising-L", type=int, default=32,
                            help="Taille L du reseau pour l'exemple Ising")
        parser.add_argument("--example-output-dir", default=".",
                            help="Dossier pour --generate-example all / lorenz / kuramoto / logistic")
        parser.add_argument("--harmonic-validation", dest="harmonic_validation",
                            action="store_true", default=None,
                            help="Active la validation harmonique (tous modes)")
        parser.add_argument("--no-harmonic-validation", dest="harmonic_validation",
                            action="store_false",
                            help="Desactive la validation harmonique")
        parser.add_argument("--numba-heavy", action="store_true", default=False,
                            help="Active Katz/DFA/GP Numba seulement si le controle d'ecart passe.")
        parser.add_argument("--no-adaptive-walk-forward", action="store_true", default=False,
                            help="Desactive le walk-forward glissant v5.7.")
        parser.add_argument("--no-regime-weights", action="store_true", default=False,
                            help="Vote L7 strictement poids de domaine (comportement v5.6).")
        parser.add_argument("--no-telemetry", action="store_true", default=False,
                            help="Desactive telemetry.jsonl.")
        parser.add_argument("--no-dashboard", action="store_true", default=False,
                            help="Desactive dashboard.html.")
        parser.add_argument("--domain", "-d", default="generic", help="Scientific or industrial domain")
        parser.add_argument("--mode", "-m", default="full", choices=["full", "analyze", "predict", "fast", "robust", "stable"])
        parser.add_argument("--horizon", type=int, default=None,
                            help="Un seul horizon L1 (ex. 7). Si --horizon et --horizons sont absents, v5.6 teste 1..12.")
        parser.add_argument("--horizons", type=str, default=None,
                            help="Multi-horizons L1/L3/L5/L6 : '1-12' (defaut), '1,3,6,12', ou '7'. Ecrase --horizon. T0 non concerné.")
        parser.add_argument("--output", "-o", default=None)
        parser.add_argument("--triangulation", default=None,
                            help="Trio triangulation : 'default', 'robust', 'noise_robust', 'fast', ou 3 noms separes par des virgules.")
        parser.add_argument("--seed", type=int, default=42)
        parser.add_argument("--l7b", dest="l7b_mode", action="store_const", const="full",
                            help="L7b-ROBUSTESSE FULL : audit complet graine + fenetre 80%% + melange + log (~3-4x un run). Sans ce flag, L7b-LIGHT sans re-run.")
        parser.add_argument("--l7b-full", dest="l7b_mode", action="store_const", const="full",
                            help="Alias de --l7b (L7b-FULL).")
        parser.add_argument("--l7b-light", dest="l7b_mode", action="store_const", const="light",
                            help="L7b-ROBUSTESSE LIGHT : sans re-run, horizon + walk-forward + coherence interne (defaut).")
        parser.add_argument("--no-l7b", dest="l7b_mode", action="store_const", const="off",
                            help="Desactive L7b-ROBUSTESSE. L7a-COHERENCE seul, comme v5.8.0.")
        parser.set_defaults(l7b_mode="light")
        parser.add_argument("--max-workers", type=int, default=None,
                            help="Plafond workers MC. Defaut : cpu-1 borne par la RAM (Windows: 1).")
        args = parser.parse_args()

        if args.numba_heavy:
            NUMBA_HEAVY_ESTIMATORS_ENABLED = True
        if args.no_adaptive_walk_forward:
            ADAPTIVE_WALK_FORWARD_ENABLED = False
        if args.no_regime_weights:
            REGIME_WEIGHTED_CONSENSUS_ENABLED = False
        if args.no_telemetry:
            TELEMETRY_JSONL_ENABLED = False
        if args.no_dashboard:
            DASHBOARD_ENABLED = False

        # Générateurs hors cœur : avant la résolution du CSV d'entrée.
        gen = args.generate_example
        if getattr(args, "generate_example_ising", False) and not gen:
            gen = "ising"
        if gen:
            out_dir = Path(args.example_output_dir)
            out_dir.mkdir(parents=True, exist_ok=True)
            if gen in ("ising", "all"):
                ising_out = args.example_ising_output if gen == "ising" else str(out_dir / "ising_exemple.csv")
                L = int(args.example_ising_L)
                if gen == "all":
                    # version allégée pour un batch rapide
                    generate_example_ising_csv(output_path=ising_out, L=min(L, 12), seed=int(args.seed),
                                               n_equil=80, n_measure=120,
                                               temperatures=[round(1.8 + 0.05 * i, 4) for i in range(33)])
                else:
                    generate_example_ising_csv(output_path=ising_out, L=L, seed=int(args.seed))
            if gen in ("lorenz", "all"):
                generate_example_lorenz_csv(output_path=str(out_dir / "lorenz_exemple.csv"), seed=int(args.seed))
            if gen in ("kuramoto", "all"):
                generate_example_kuramoto_csv(output_path=str(out_dir / "kuramoto_exemple.csv"), seed=int(args.seed))
            if gen in ("logistic", "all"):
                generate_example_logistic_csv(output_path=str(out_dir / "logistic_exemple.csv"), seed=int(args.seed))
            print("[EXEMPLE] Generation terminee. Lance le pipeline avec --input sur le CSV choisi.")
            return

        csv_file = args.input
        if not csv_file:
            csvs = glob.glob("data/**/*.csv", recursive=True)
            if csvs:
                csv_file = csvs[0]
            else:
                print("Veuillez spécifier un fichier avec --input")
                sys.exit(1)

        _cli_horizons = _parse_horizons_arg(getattr(args, 'horizons', None))
        run_full_unified_pipeline(
            csv_path=csv_file,
            target_col=args.target,
            control_col=args.control,
            domain=args.domain,
            horizon=args.horizon,
            horizons=_cli_horizons,
            seed=args.seed,
            output_dir=args.output,
            mode=args.mode,
            control_columns=[c.strip() for c in args.controls.split(",") if c.strip()] if args.controls else None,
            control_mode=args.control_mode,
            harmonic_validation=args.harmonic_validation,
            max_workers=args.max_workers,
            target_policy=args.target_mode,
            triangulation_estimators=getattr(args, 'triangulation', None),
            l7b_mode=getattr(args, 'l7b_mode', 'light'),
        )



    def run_harmonic_analysis_pipeline(
        csv_path: str,
        target_col: Optional[str] = None,
        control_col: Optional[str] = None,
        domain: str = 'generic',
        horizon: int = 15,
        seed: int = 42,
        output_dir: Optional[str] = None,
        n_paths: int = 200,
        n_bootstrap: int = 500,
        n_permutations: int = 1000,
        n_splits: int = 5,
    ) -> Dict[str, Any]:
        """Pipeline d'analyse complet avec axe de progression Monte Carlo Harmonique
    (remplace l'axe linéaire [0, 100] arbitraire par un axe stochastique optimisé)."""
        import glob
        from pathlib import Path as _Path

        if not HARMONIC_PROGRESS_AVAILABLE:
            raise ImportError(
                "harmonic_progress.py est requis pour run_harmonic_analysis_pipeline."
            )

        csv_file = csv_path
        if not csv_file or not _Path(csv_file).exists():
            csvs = glob.glob("data/**/*.csv", recursive=True)
            if csvs:
                csv_file = csvs[0]
            else:
                print("Veuillez spécifier un fichier CSV valide avec --input")
                return {'status': 'error', 'error': 'no_csv_file'}

        df = pd.read_csv(csv_file)
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if control_col is None:
            control_candidates = [c for c in numeric_cols if any(
                k in c.lower() for k in ['time', 'step', 'cycle', 'index', 'energy', 'diff', 'progress', 'control']
            )]
            control_col = control_candidates[0] if control_candidates else numeric_cols[0]
        if target_col is None:
            target_candidates = [c for c in numeric_cols if c != control_col]
            target_col = target_candidates[0] if target_candidates else (numeric_cols[1] if len(numeric_cols) > 1 else numeric_cols[0])

        control_series = df[control_col].values.astype(float)
        y_series = df[target_col].values.astype(float)

        print(f"[HARMONIC PIPELINE] Fichier : {csv_file}")
        print(f"[HARMONIC PIPELINE] Contrôle : {control_col} | Cible : {target_col}")
        print(f"[HARMONIC PIPELINE] N points : {len(control_series)}")
        # --- 1. Axe de progression Monte Carlo Harmonique (remplace [0, 100] linéaire) ---
        progress_result = compute_harmonic_mc_progress_axis(
            control_series, y_series,
            n_paths=n_paths,
            harmonic_prob=HARMONIC_PROB,
            seed=seed,
            salience_metric='max_f1_velocity',
        )

        if progress_result['status'] != 'ok':
            print("[HARMONIC PIPELINE] Données insuffisantes pour l'axe harmonique.")
            return {'status': 'insufficient_data'}

        p_axis = progress_result['progress_axis']
        p_axis_pct = progress_result['progress_pct']
        ci_low = progress_result['ci_low']
        ci_high = progress_result['ci_high']

        print(f"[HARMONIC PIPELINE] Axe harmonique (path #{progress_result['selected_path_id']}/{n_paths})")
        _salience = progress_result.get('salience_score')
        print(f"[HARMONIC PIPELINE] Saillance : {float(_salience):.4f}" if _salience is not None
              else "[HARMONIC PIPELINE] Saillance : non définie (axe sans sélection de chemin)")

        # --- 2. Cascade des 5 seuils sur l'axe harmonique (seuils relatifs) ---
        cascade = compute_5_threshold_cascade_harmonic(
            p_axis, y_series,
            smooth_sigma=3.0,
            min_dist_rel=0.05,
            f2_threshold_rel=0.15,
            f1_stability_rel=0.05,
        )

        if cascade['status'] != 'ok':
            print("[HARMONIC PIPELINE] Échec du calcul de la cascade des seuils.")
            return {'status': 'cascade_failed'}

        print(f"[HARMONIC PIPELINE] Seuils (axe [0,1]):")
        print(f"  T-2  = {cascade['T_-2_F2_pre_onset']:.4f}")
        print(f"  T-1  = {cascade['T_-1_F1_pre_inflection']:.4f}")
        print(f"  T0   = {cascade['T_0_Monte_Carlo_Central']:.4f}")
        print(f"  T+1  = {cascade['T_+1_F1_post_deceleration']:.4f}")
        print(f"  T+2  = {cascade['T_+2_F2_post_attractor']:.4f}")
        # --- 3. Validation statistique rigoureuse ---
        print("\n[HARMONIC PIPELINE] Validation statistique en cours...")

        bootstrap_ci = bootstrap_threshold_ci(
            p_axis, y_series,
            n_bootstrap=n_bootstrap,
            alpha=0.05,
            seed=seed,
            min_dist_rel=0.05,
        )

        perm_test = permutation_test_threshold_significance(
            p_axis, y_series,
            n_permutations=n_permutations,
            seed=seed,
            min_dist_rel=0.05,
        )

        wf_val = walk_forward_threshold_validation(
            p_axis, y_series,
            n_splits=n_splits,
            horizon=horizon,
            min_dist_rel=0.05,
            seed=seed,
        )

        # --- 4. Assemblage du rapport ---
        report = {
            'status': 'ok',
            'csv_file': csv_file,
            'target_col': target_col,
            'control_col': control_col,
            'domain': domain,
            'seed': seed,
            'n_points': int(len(control_series)),
            'progress_mode': 'harmonic_monte_carlo',
            'n_paths': n_paths,
            'selected_path_id': int(progress_result['selected_path_id']),
            'salience_score': (float(progress_result['salience_score'])
                               if progress_result.get('salience_score') is not None
                               and np.isfinite(progress_result['salience_score']) else None),
            'cascade': cascade,
            'bootstrap_ci': bootstrap_ci,
            'permutation_test': perm_test,
            'walk_forward': wf_val,
            'progress_axis': p_axis.tolist(),
            'progress_axis_pct': p_axis_pct.tolist(),
            'ci_low': ci_low.tolist(),
            'ci_high': ci_high.tolist(),
        }

        # --- 5. Export JSON ---
        if output_dir:
            _Path(output_dir).mkdir(parents=True, exist_ok=True)
            out_path = _Path(output_dir) / f'harmonic_validation_{_Path(csv_file).stem}.json'
        else:
            out_path = _Path('harmonic_validation_report.json')

        try:
            import json as _json
            with open(out_path, 'w', encoding='utf-8') as f:
                _json.dump(report, f, indent=2, ensure_ascii=False, default=float)
            print(f"\n[HARMONIC PIPELINE] Rapport exporté : {out_path}")
        except Exception as exc:
            print(f"[HARMONIC PIPELINE] Erreur export JSON : {exc}")
            report['export_error'] = str(exc)

        # Résumé final
        print("\n" + "=" * 70)
        print("RÉSUMÉ VALIDATION STATISTIQUE (Axe Harmonique Monte Carlo)")
        print("=" * 70)
        if perm_test['status'] == 'ok':
            print(f"Test de permutation T0 : p-valeur = {perm_test['p_value']:.4f} | "
                  f"Significatif : {'OUI' if perm_test['significant'] else 'NON'}")
        if wf_val['status'] == 'ok':
            print(f"Walk-forward : Précision={wf_val['mean_precision']:.3f} | "
                  f"Rappel={wf_val['mean_recall']:.3f} | F1={wf_val['mean_f1']:.3f} | "
                  f"Erreur T0 moyenne={wf_val['mean_t0_error_pct']:.2f}%")
        print("=" * 70)

        return report


    def _v25_p62_strict(value):
        """JSON strict: non-finis indisponibles, sans interpolation ou zéro."""
        if isinstance(value,dict):return {str(k):_v25_p62_strict(v) for k,v in value.items()}
        if isinstance(value,(list,tuple,np.ndarray)):return [_v25_p62_strict(v) for v in value]
        if isinstance(value,(bool,np.bool_)):return bool(value)
        if isinstance(value,(int,np.integer)):return int(value)
        if isinstance(value,(float,np.floating)):
            return float(value) if np.isfinite(value) else None
        return value


    def _legacy_capture():
        return (
            ADAPTIVE_WALK_FORWARD_ENABLED,
            ALL_METRICS,
            ANALYSIS_MODE,
            ANTROPY_MAX_LEN,
            Any,
            CONTROL_COLUMN,
            CONTROL_COLUMNS,
            CONTROL_MODE,
            CORE_METRICS,
            DASHBOARD_ENABLED,
            DEFAULT_CONTROL_COLUMN,
            DEFAULT_INPUT_CSV,
            DEFAULT_OUTPUT_DIR,
            DEFAULT_TRIANGULATION,
            DIMENSION_FOR_TLOG,
            DOMAIN_LEVEL_WEIGHTS,
            DOMAIN_LEXICON,
            Dict,
            E,
            ENABLE_BOOTSTRAP,
            ESTIMATOR_CLASSES,
            ESTIMATOR_NAMES,
            EXTRA_ESTIMATOR_NAMES,
            EXTRA_METRICS,
            FAILURE_LOG,
            FULL_TRIANGULATION,
            HARMONIC_CONSTANTS,
            HARMONIC_PROB,
            HARMONIC_PROGRESS_AVAILABLE,
            HARMONIC_VALIDATION_ENABLED,
            HARMONIC_VALIDATION_N_BOOTSTRAP,
            HARMONIC_VALIDATION_N_PATHS,
            HARMONIC_VALIDATION_N_PERMUTATIONS,
            HARMONIC_VALIDATION_N_SPLITS,
            HORIZONS_DEFAULT,
            HORIZON_SINGLE_LEGACY,
            KMEANS_ITERS,
            KNN_K_DEFAULT,
            LOUPE_MAX_CANDIDATES,
            LOUPE_MAX_LO,
            LOUPE_MIN_CANDIDATES,
            LOUPE_MIN_LO,
            LOUPE_RATIO,
            List,
            MAX_LAG_TAU,
            MC_COMPLEXITY_ENABLED,
            MC_COMPLEXITY_MAX_SCENARIOS,
            MIN_GROUP_SIZE,
            MIN_SERIES_LENGTH,
            NON_DIMENSION_REASON,
            NUMBA_AVAILABLE,
            NUMBA_HEAVY_ESTIMATORS_ENABLED,
            N_BOOTSTRAP_RESAMPLES,
            N_ESTIMATORS,
            Optional,
            PARAMETERS,
            PHI,
            PI,
            Path,
            Q_SCORE_MEANING,
            RANDOM_SEED,
            REGIME_WEIGHTED_CONSENSUS_ENABLED,
            RISK_PROFILES,
            SCAN_FAST_FALLBACK_LOG,
            SQRT2,
            SQRT3,
            STATISTICAL_TEST,
            TARGET_MODE,
            TARGET_POLICY,
            TELEMETRY_EVENTS,
            TELEMETRY_JSONL_ENABLED,
            THEILER_DRAW_SEED,
            THEILER_FACTOR_DEFAULT,
            THEILER_FACTOR_MAX,
            THEILER_FACTOR_MIN,
            THEILER_MODE_DEFAULT,
            THEILER_SOURCE_DEFAULT,
            TRIANGULATION_PRESETS,
            Tuple,
            VERSION,
            VERSION_MASTER,
            WINDOW_SIZE,
            WORKER_BLAS_THREADS,
            WORKER_RAM_FRACTION,
            WORKER_RESERVE_CORES,
            ZScoreScaler,
            _CSD_CALIBRATION_CACHE,
            _CSD_CALIBRATION_REPS,
            _CSD_CALIBRATION_SEED,
            _CSD_MIN_INDICATORS_FOR_DECLARATION,
            _CSD_N_WINDOWS,
            _LAST_WORKER_BUDGET,
            _NUMBA_HEAVY_STATE,
            _REGIME_LEVEL_MULTIPLIERS,
            _WN_REF_CACHE,
            _WN_REF_REPS,
            _WN_REF_SEED,
            _WhiteNoiseRefCache,
            _adaptive_chunksize,
            _aggregate_multi_horizon,
            _aggregate_multi_horizon_complexity,
            _aggregate_multi_horizon_regime,
            _assess_control_monotonicity,
            _available_memory_bytes,
            _build_dual_zscore_comparison,
            _build_mc_progress_axis,
            _check_dimension_for_tlog_partition,
            _check_estimator_partition,
            _cloud_theiler,
            _column_finite,
            _compute_extra_estimators,
            _compute_four_original_tests_on_trajectory,
            _count_matches_numba,
            _csd_calibration,
            _csd_estimator_window_statistics,
            _csd_generate_noise,
            _csd_window_statistics,
            _default_max_workers,
            _default_worker_cap,
            _delay_embed,
            _dfa_exponent_numba,
            _dfa_exponent_numpy,
            _embed_cloud,
            _embedding_tau,
            _empty_holographic,
            _estimator_mean_columns,
            _evaluate_mc_complexity_scenarios,
            _evaluate_predictive_mc_complexity_paths,
            _fast_group_sample,
            _finite_or_nan,
            _fit_poly,
            _flux_dicts_exactly_equal,
            _gradient_preserve_gaps,
            _harmonic_path_stability_diagnostics,
            _harmonic_sample,
            _json_number,
            _katz_fd_numba,
            _katz_fd_numpy,
            _knn_distances,
            _l7b_extract_summary,
            _l7b_safe_float,
            _level_target_single_horizon,
            _log_failure,
            _map_thresholds_to_control_values,
            _mc_unique_cohort_samples,
            _median_finite,
            _monotone_axis_flag,
            _monte_carlo_worker,
            _nanmean_if_finite,
            _normalize_target_policy,
            _pair_distances,
            _parse_horizons_arg,
            _payload_nbytes,
            _pool_worker_init,
            _pred_poly,
            _q6_scores,
            _resolve_fixed_target,
            _resolve_horizons,
            _resolve_triangulation,
            _run_full_unified_pipeline_single,
            _run_harmonic_validation,
            _run_l7b_full_checks,
            _run_numba_heavy_gate,
            _safe_call,
            _safe_divide,
            _safe_log,
            _safe_spearman_pair,
            _safe_standardize,
            _sample_harmonic_guided,
            _sample_q_params,
            _sanitize_control_name,
            _scaling_slope,
            _scan_critical_threshold_fast,
            _scan_critical_threshold_legacy,
            _scores_are_identical,
            _sf,
            _signal_control_selection,
            _summarize_horizon,
            _telemetry_emit,
            _tension_gap_diagnostics,
            _theiler_b_score,
            _to_float_or_nan,
            _upper_distances_numba,
            _upper_triangle_distances,
            _use_numba_heavy,
            _v25_p62_strict,
            _white_noise_reference,
            _white_noise_series_reference,
            _zscore_series,
            adaptive_walk_forward_validation,
            antropy,
            apply_complexity,
            apply_regime_consensus_weights,
            argparse,
            bootstrap_threshold_ci,
            box_count_fd,
            cohen_d,
            compare_monte_carlo_regimes,
            complexity_guided_mc_paths,
            compute_5_threshold_cascade,
            compute_5_threshold_cascade_harmonic,
            compute_csd_consensus_diagnostics,
            compute_csd_correlation_analysis,
            compute_csd_estimator_consensus,
            compute_csd_estimator_correlations,
            compute_estimator_four_test_control,
            compute_estimator_redundancy,
            compute_harmonic_mc_progress_axis,
            compute_holographic_tension_state,
            compute_noise_diagnostic,
            compute_single_flux_noise_diagnostic,
            compute_threshold_stability,
            compute_time_aligned_progress,
            correlation_dimension_d2,
            danco_dimension,
            datetime,
            detect_instrumental_tool_footprint,
            detect_order_saliency,
            dfa_exponent,
            estimator_class,
            evaluate_scan_quality,
            ews_series,
            exc,
            export_csv_results,
            export_json_results,
            export_text_report,
            export_validation_report,
            extract_metric,
            finite_size_scaling_ising,
            fisher_dimension,
            fit_regime_attractor,
            flush_telemetry_jsonl,
            gaussian_filter1d,
            generate_example_ising_csv,
            generate_example_kuramoto_csv,
            generate_example_logistic_csv,
            generate_example_lorenz_csv,
            get_domain_target_semantic_direction,
            get_katz_fd,
            glob,
            graph_cluster_dimension,
            grassberger_procaccia,
            hashlib,
            higuchi_fd,
            hurst_rs,
            information_dimension_d1,
            jit,
            json,
            kolmogorov_lz_dimension,
            level_coherence_universal,
            level_complexity,
            level_complexity_universal,
            level_next_threshold,
            level_regime,
            level_regime_universal,
            level_risk,
            level_robustness_L7b_from_summaries,
            level_robustness_L7b_light,
            level_target_universal,
            levina_bickel,
            load_pipeline,
            load_source,
            local_pca_dimension,
            logging,
            loupe_candidate_bounds,
            lru_cache,
            lyapunov_rosenstein,
            main,
            matplotlib,
            mc_paths,
            mfa_dimension,
            mfdfa_spectrum,
            mp,
            multi_resolution_salient_decimation,
            nolds,
            np,
            numba_heavy_status,
            optimize_threshold_scan_parameters_monte_carlo,
            os,
            partial,
            pca_participation,
            pd,
            permutation_entropy,
            permutation_test_threshold_significance,
            persistent_homology_dimension,
            petrosian_fd,
            plot_complexity_landscape,
            plot_complexity_landscape_improved,
            plot_csd_consensus_diagnostics,
            plot_csd_correlation_analysis,
            plot_csd_estimator_consensus,
            plot_estimator_redundancy,
            plot_holographic_tension,
            plot_noise_diagnostic,
            plot_post_threshold_analysis,
            plot_raw_fluxes,
            plot_separation_heatmap,
            plot_separation_heatmap_clustermap,
            plot_stability_analysis,
            plot_threshold_scan,
            plt,
            prange,
            predict_regime_attractor,
            resolve_control_columns,
            resolve_worker_budget,
            run_full_unified_pipeline,
            run_harmonic_analysis_pipeline,
            run_pipeline,
            sample_entropy_individual,
            scan_critical_threshold,
            separation_score,
            sevcik_fd,
            sns,
            spectral_beta,
            stats,
            sys,
            two_nn_dimension,
            visibility_graph_dimension,
            walk_forward_threshold_validation,
            walk_forward_validation,
            warnings,
            write_interactive_dashboard,
        )
    _legacy_cells.update(zip(_legacy_capture.__code__.co_freevars, _legacy_capture.__closure__))
    assert len(_legacy_cells)==322
    return _LegacyNamespace(_legacy_cells)

def v25_pipeline_module():
    """Initialize historical runtime once, lazily. No dynamic source loading."""
    global _legacy_namespace
    if _legacy_namespace is None:
        with _legacy_lock:
            if _legacy_namespace is None:
                _legacy_namespace=_build_legacy_namespace()
    return _legacy_namespace

# === END TLOG 07B COMPATIBILITE_V6_2_GELEE ===

# === BEGIN TLOG 08 TESTS_LOGICIELS_ET_INTERFACE ===
def v25_manifest():
    here=pathlib.Path(__file__).read_bytes()
    texts={"theorie.txt":THEORY_ORIGINAL.encode("utf-8"),"theorie24.txt":THEORY_V24.encode("utf-8")}
    wanted={"theorie.txt":THEORY_SHA256_V14_REF,"theorie24.txt":THEORY_SHA256_PROVIDED}
    checks={k:{"bytes":len(v),"sha256":hashlib.sha256(v).hexdigest(),"verified":hashlib.sha256(v).hexdigest()==wanted[k]} for k,v in texts.items()}
    section_checks={}
    pos=0
    for label,want in _TLOG_SECTION_SHA256.items():
        start=("# === BEGIN TLOG "+label+" ===\n").encode()
        end=("# === END TLOG "+label+" ===\n").encode()
        if here.count(start)!=1 or here.count(end)!=1:
            section_checks[label]={"verified":False,"reason":"missing_or_repeated_marker"}
            continue
        a=here.index(start);b=here.index(end)
        ordered=a>=pos and b>a
        blob=here[a+len(start):b] if ordered else b""
        pos=b+len(end)
        got=hashlib.sha256(blob).hexdigest()
        section_checks[label]={"bytes":len(blob),"sha256":got,"verified":ordered and got==want}
    section_pass=(len(section_checks)==10 and all(x["verified"] for x in section_checks.values()))
    extensions=section_checks.get("07A EXTENSIONS_EXPERIMENTALES",{})
    compat=section_checks.get("07B COMPATIBILITE_V6_2_GELEE",{})
    legacy_frozen=bool(compat.get("verified") and compat.get("sha256")==_TLOG_LEGACY_FROZEN_SHA256)
    registry_digest=hashlib.sha256(json.dumps(V25_BATTERY_CLASSES,ensure_ascii=False,separators=(",",":")).encode("utf-8")).hexdigest()
    registry_verified=(registry_digest==_TLOG_REGISTRY_SHA256 and len(V25_BATTERY_NAMES)==len(set(V25_BATTERY_NAMES))==29 and V25_BATTERY_NAMES==tuple(name for names in V25_BATTERY_CLASSES.values() for name in names))
    return {"version":VERSION,"distribution":"universal_static_S28_observation","experimental":True,
            "monolith_sha256":hashlib.sha256(here).hexdigest(),"theory_verified":all(x["verified"] for x in checks.values()),
            "theory_texts":checks,"sections":section_checks,"sections_verified":section_pass,
            "extensions_static_sha256":extensions.get("sha256"),"extensions_static_verified":bool(extensions.get("verified")),
            "legacy_static_sha256":compat.get("sha256"),"legacy_static_verified":legacy_frozen,
            "legacy_parent_slice_sha256":_TLOG_LEGACY_FROZEN_SHA256,"legacy_freeze_verified":legacy_frozen,
            "registry":{"class_fields":V25_BATTERY_CLASSES,"field_count":len(V25_BATTERY_NAMES),"categorical_fields":["SpectralRegime"],"sha256":registry_digest,"verified":registry_verified},
            "registry_verified":registry_verified,
            "parent_sha256":"fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2",
            "observation_qualification":"Strict native CLI default; programmatic legacy loaders unchanged; metadata and support separate",
            "boundary":"One readable source; 07A experimental tools independently sealed, 07B compatibility exact parent slice frozen, native numerical core unchanged, cumulative research separate."}

def _make_lorenz(n: int = 500, seed: int = 5, burn: int = 2000, dt: float = 0.01) -> np.ndarray:
    r = np.random.default_rng(seed)
    y = np.array([r.uniform(-10, 10), r.uniform(-10, 10), r.uniform(0, 40)])

    def f(state: np.ndarray) -> np.ndarray:
        return np.array([
            10.0 * (state[1] - state[0]),
            state[0] * (28.0 - state[2]) - state[1],
            state[0] * state[1] - (8.0 / 3.0) * state[2],
        ])

    xs: List[float] = []
    for i in range(n + burn):
        k1 = f(y)
        k2 = f(y + dt * 0.5 * k1)
        k3 = f(y + dt * 0.5 * k2)
        k4 = f(y + dt * k3)
        y = y + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        if i >= burn:
            xs.append(float(y[0]))
    return np.asarray(xs, dtype=float)


def build_benchmark_signals(n: int = 500) -> Dict[str, np.ndarray]:
    rng = np.random.default_rng(42)
    t = np.arange(n, dtype=float)
    wn = rng.normal(0.0, 1.0, size=n)
    ar1 = np.zeros(n)
    eps = rng.normal(0.0, 1.0, size=n)
    for i in range(1, n):
        ar1[i] = 0.85 * ar1[i - 1] + eps[i]
    sinus = np.sin(2.0 * np.pi * t / 50.0 + 0.7)
    lorenz = _make_lorenz(n=n, seed=5)
    jump = rng.normal(0.0, 1.0, size=n)
    jump[n // 2 :] += 3.0
    gaps = sinus.copy()
    gaps[[50, 51, 52, 120, 200, 201, 310, 400, 450, 451]] = np.nan
    return {
        "bruit_blanc": wn,
        "ar1_fort": ar1,
        "sinusoide": sinus,
        "lorenz": lorenz,
        "saut_injecte": jump,
        "serie_trous_nan": gaps,
    }


def self_test() -> Dict[str, Any]:
    """Suite d'auto-tests complète V2.0.0 (sans aucune écriture disque)."""
    t0 = time.perf_counter()
    tests: List[Dict[str, Any]] = []

    def check(name: str, ok: bool, detail: Any = "") -> None:
        tests.append({"test": name, "ok": bool(ok), "detail": str(detail)})
        print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail != "" else ""))

    rng = np.random.default_rng(12345)

    # 1. Formule T_log et scale_tension
    _t_ref4 = tension_formula(4.0, 100.0)
    check("formule_tlog_ref4", _t_ref4 is not None and math.isclose(_t_ref4, 0.0))
    check("formule_tlog_neg", math.isclose(tension_formula(3.0, 100.0) or 0.0, -math.log(100.0)))
    r = np.array([1.0, 2.0, 4.0, 8.0])
    st = scale_tension(r, r**3, r**4)
    check("scale_tension_power_law", math.isclose(st["cumulative"], -math.log(8.0)))

    # 2. Continuité / NaN sans compaction
    gap = np.sin(np.arange(60) * 0.2)
    gap[[10, 11, 30]] = np.nan
    v1_gap = voie1(gap)
    check("nan_refus_sans_compaction", v1_gap["status"] == "non_estimable_gap" and v1_gap["missing_indices"] == [10, 11, 30])

    # 3. Clause (b) sinus graine 2005 (réparation A2 + témoin D)
    r2005 = np.random.default_rng(2005)
    s2005 = np.sin(2.0 * np.pi * np.arange(2000) / 50.0 + r2005.uniform(0, 2 * np.pi))
    c2005, t2005 = d2_curve(s2005, method="A2")
    w2005, _ = find_plateau(c2005)
    check("clause_b_sinus_2005_A2", w2005 is not None and 0.5 <= w2005[1] <= 1.5, (t2005, w2005))
    check("clause_b_m3_sans_repli", c2005[3] is not None and c2005[3] < 1.4, c2005[3])
    cD, _ = d2_curve(s2005, method="D")
    wD, _ = find_plateau(cD)
    check("clause_b_temoin_D", wD is not None and 0.5 <= wD[1] <= 1.5, wD)

    # 4. Bruit blanc sans plateau
    wn = rng.normal(size=2000)
    cw, _ = d2_curve(wn, method="A2")
    ww, _ = find_plateau(cw)
    check("bruit_blanc_sans_plateau", ww is None, ww)

    # 5. Lorenz RK4 plateau dans [1.3, 2.8]
    lx = _make_lorenz(2000, seed=5)
    cl, _ = d2_curve(lx, method="A2")
    wl, _ = find_plateau(cl)
    check("lorenz_plateau_A2", wl is not None and 1.3 <= wl[1] <= 2.8, wl)

    # 6. Nuages 3D / 4D : TwoNN débiaisé & Levina-Bickel
    for D in (3, 4):
        P = rng.random((1500, D))
        dt = two_nn_points(P)
        dl = levina_bickel_cloud(P, k=10)
        check(
            f"cube_{D}D_debiaise",
            dt is not None and abs(dt - D) <= 0.5 and dl is not None and abs(dl - D) <= 0.5,
            (round(dt, 3) if dt else None, round(dl, 3) if dl else None),
        )

    # 7. IAAFT préserve spectre et marginales
    xs = iaaft(lx, rng)
    corr = float(np.corrcoef(np.abs(np.fft.rfft(lx)), np.abs(np.fft.rfft(xs)))[0, 1])
    check("iaaft_spectre", corr > 0.98, round(corr, 4))
    check("iaaft_marginales", bool(np.allclose(np.sort(xs), np.sort(lx))))

    # 8. Résultante != moyenne & contradiction nommée
    ex = {"C2": {"d": 1.2, "w": 0.99}, "C3": {"d": 8.4, "w": 0.20}}
    check("resultante_non_moyenne", resultant(ex, 4.0)["regime"] == "saturation")
    ex2 = {"C2": {"d": 1.2, "w": 0.99}, "C3": {"d": 8.4, "w": 0.98}}
    check("contradiction_nommee", resultant(ex2, 4.0)["regime"] == "tension contradictoire")

    # 9. Porte C4 V2.1.0 : non power-law explicite et non bloquant pour D2
    gate_wn = c4_gate(rng.normal(size=400), np.random.default_rng(7), n_noise_seeds=5)
    check(
        "c4_gate_bruit_blanc_non_powerlaw",
        gate_wn["statut"] == "NON_APPLICABLE_NON_POWERLAW"
        and gate_wn["bloquant_pour_d2"] is False
        and gate_wn["coherence_detail"]["statut"] == "NON_APPLICABLE_NON_POWERLAW"
        and gate_wn["d_null_spectral"] is None,
        gate_wn["statut"],
    )

    # 10. Voie 1 avertissement aveuglement & exclusions nommées
    sinus500 = np.sin(2.0 * np.pi * np.arange(500) / 50.0 + 0.7)
    v1 = voie1(sinus500)
    check("voie1_aveuglement", "LIMITE VOIE 1" in v1["limite_aveuglement"] and v1["regime"] == "saturation")
    check("exclusions_nommees", set(NAMED_EXCLUSIONS.keys()) == {"KolmogorovExact", "DANCo", "HomologiePersistante"})

    # 11. p_c3 bilatéral
    check("p_c3_bilateral_sym", math.isclose(_p_emp_bilateral(0.0, [-1.0, 0.0, 1.0]) or 0.0, 1.0))
    check("p_c3_bilateral_extreme", (_p_emp_bilateral(10.0, [-1.0, 0.0, 1.0]) or 1.0) <= 0.25)

    # 12. Axe externe en mémoire (zéro écriture disque) + ablation harmonique
    n_ax = 218
    ctrl = np.linspace(0.0, 1.0, n_ax)
    step = (ctrl >= 0.5).astype(float)
    r2 = np.random.default_rng(9)
    header = ["ctrl"] + [f"F{j}" for j in range(6)]
    mat = np.column_stack([ctrl] + [r2.normal(step * (1.5 if j < 3 else 0.0), 0.4) for j in range(6)])
    ax = axe_externe((header, mat), "ctrl", seed=4000, n_nulls=40, scan_mode="uniform", null_mode="permute", compare_harmonic=True)
    v_step = ax["resultats"]["ctrl"]["verdict"]
    check(
        "axe_externe_memoire_pas_injecte",
        v_step == "SOLIDE" and ax["ecritures_disque_temporaires"] == 0,
        f"{v_step} ({ax['duree_s']}s)",
    )

    # 13. Déterminisme bit à bit Voie 2 (jobs=1 vs jobs=2) + non-blocage sinus/lorenz
    o1 = voie2_series(sinus500, seed=11, B_boot=20, B_iaaft=15, B_perm=15, with_stress=False, jobs=1)
    o2 = voie2_series(sinus500, seed=11, B_boot=20, B_iaaft=15, B_perm=15, with_stress=False, jobs=1)
    h1 = hashlib.sha256(json.dumps(clean_json(o1), sort_keys=True).encode()).hexdigest()
    h2 = hashlib.sha256(json.dumps(clean_json(o2), sort_keys=True).encode()).hexdigest()
    check("determinisme_voie2", h1 == h2, h1[:12])
    check(
        "sinusoide_non_bloquee_par_c4",
        o1["porte_C4"]["bloquant_pour_d2"] is False
        and o1["verdict_ref_hypothese"] != "indéterminé (porte C4)"
        and o1["d2"]["plateau"] is not None,
        (o1["porte_C4"]["statut"], o1["verdict_ref_hypothese"]),
    )
    ol = voie2_series(_make_lorenz(500, seed=5), seed=11, B_boot=20, B_iaaft=15, B_perm=15, with_stress=False)
    check(
        "lorenz_non_bloque_par_c4",
        ol["porte_C4"]["bloquant_pour_d2"] is False
        and ol["verdict_ref_hypothese"] != "indéterminé (porte C4)"
        and ol["d2"]["plateau"] is not None,
        (ol["porte_C4"]["statut"], ol["verdict_ref_hypothese"]),
    )

    # 14. Hurst DFA-1 sur mouvement brownien (H ~ 0.50) + SpectralDimension non négative
    bm = np.cumsum(np.random.default_rng(77).normal(size=1000))
    h_bm = hurst_exponent(bm)
    check("hurst_bm_dfa_corrige", h_bm is not None and 0.35 <= h_bm <= 0.65, round(h_bm, 3) if h_bm else None)
    check("spectral_dim_sinus_none_info_preserved", o1["porte_C4"]["d_null_spectral"] is None and o1["porte_C4"]["d_null_spectral_brute_info"] is not None)

    # 15. Axe externe block_permute + rotations Benjamini-Hochberg
    ax_rot = axe_externe((header, mat), "ctrl", seed=4000, n_nulls=20, null_mode="block_permute", rotations=True)
    check("axe_externe_block_permute_bh", "q_bh" in ax_rot["resultats"]["ctrl"], ax_rot["resultats"]["ctrl"].get("q_bh"))

    # 15b. V2.2.0 : exhaustif == force brute, d signé, top-k sparse
    rng_ax = np.random.default_rng(123)
    fm_ax = rng_ax.normal(size=(160, 12))
    fm_ax[80:, 0] += 2.0   # flux croissant au seuil
    fm_ax[80:, 1] -= 2.0   # flux décroissant au seuil
    ctrl_ax = np.linspace(0.0, 1.0, 160)
    exh = scan_threshold_maxsep(fm_ax, ctrl_ax, exhaustive=True, detail_top=5)
    brute = max(_cohen_d_maxsep_at_split(fm_ax, idx) for idx in range(max(6, int(0.08 * 160)), 160 - max(6, int(0.08 * 160)) + 1))
    check("axe_v22_exhaustif_eq_bruteforce", math.isclose(exh["max_separation"], brute, rel_tol=1e-9, abs_tol=1e-9),
          (round(exh["max_separation"], 6), round(brute, 6), exh["split_idx"]))
    dmap = {d["flux_index"]: d["d_signed"] for d in exh["d_signed_top"]}
    check("axe_v22_d_signe_direction", dmap.get(0, 0.0) > 0 and dmap.get(1, 0.0) < 0,
          (round(dmap.get(0, 0.0), 3), round(dmap.get(1, 0.0), 3)))
    fm_sparse = rng_ax.normal(size=(200, 60))
    fm_sparse[100:, :2] += 2.5
    ctrl_sp = np.linspace(0.0, 1.0, 200)
    sc_mean = scan_threshold_maxsep(fm_sparse, ctrl_sp, exhaustive=True, aggregation="mean", detail_top=0)
    sc_topk = scan_threshold_maxsep(fm_sparse, ctrl_sp, exhaustive=True, aggregation="topk", topk=2, detail_top=0)
    check("axe_v22_topk_sparse", sc_topk["max_separation"] > 3.0 * sc_mean["max_separation"],
          (round(sc_mean["max_separation"], 3), round(sc_topk["max_separation"], 3)))
    ax22 = axe_externe((["ctrl", "up", "down"] + [f"N{j}" for j in range(10)],
                        np.column_stack([ctrl_ax, fm_ax])),
                       "ctrl", seed=1, n_nulls=20, exhaustive=True, aggregation="topk", topk=2)
    tf22 = ax22["resultats"]["ctrl"]["top_fluxes"]
    check("axe_v22_top_fluxes_nommes", len(tf22) > 0 and tf22[0]["flux"] in ("up", "down")
          and ax22["resultats"]["ctrl"]["exhaustive"] is True,
          [(d["flux"], round(d["d_signed"], 2)) for d in tf22[:2]])

    # 15c. V2.3.0 : tie-safe, densité, bord, plateau, local, surrogate, hygiène
    # tie-safe : contrôle discret poolé, aucun seuil dans un tie
    rng_tie = np.random.default_rng(31)
    ctrl_tie = np.repeat([0.25, 0.5, 1.0, 2.0, 4.0], 60)
    fm_tie = rng_tie.normal(size=(300, 8))
    fm_tie[ctrl_tie >= 1.0, :3] += 2.0
    sc_tie = scan_threshold_maxsep(fm_tie, ctrl_tie, exhaustive=True, aggregation="topk", topk=3, detail_top=0)
    check("axe_v23_tie_safe",
          sc_tie["pre_control_max"] < sc_tie["post_control_min"]
          and sc_tie["boundary_control"] == 0.75,
          (sc_tie["pre_control_max"], sc_tie["boundary_control"], sc_tie["post_control_min"]))
    # densité : grille sur-échantillonnée près de 0.5, correction récupère t0
    x_dense = np.concatenate([np.linspace(0.0, 0.4, 40), np.linspace(0.41, 0.59, 160),
                              np.linspace(0.6, 1.0, 40)])
    fm_dense = np.column_stack([1.0 / (1.0 + np.exp(-(x_dense - 0.5) / 0.05)) + rng_tie.normal(0, 0.02, len(x_dense))
                                for _ in range(6)])
    sc_raw = scan_threshold_maxsep(fm_dense, x_dense, exhaustive=True, aggregation="topk", topk=3,
                                   detail_top=0, density_correction="none")
    sc_cor = scan_threshold_maxsep(fm_dense, x_dense, exhaustive=True, aggregation="topk", topk=3,
                                   detail_top=0, density_correction="inverse_density")
    sc_uni = scan_threshold_maxsep(fm_dense, x_dense, exhaustive=True, aggregation="topk", topk=3,
                                   detail_top=0, density_correction="uniformize")
    check("axe_v23_densite_flag_et_correction",
          sc_cor["grid_diagnostics"]["density_flag"] is True
          and abs(sc_cor["boundary_control"] - 0.5) <= abs(sc_raw["boundary_control"] - 0.5)
          and abs(sc_uni["boundary_control"] - 0.5) < 0.05,
          (round(sc_raw["boundary_control"], 3), round(sc_cor["boundary_control"], 3),
           round(sc_uni["boundary_control"], 3), round(sc_cor["grid_diagnostics"]["density_ratio"], 2)))
    # bord : rupture injectée au bord min_group_frac
    ctrl_edge = np.linspace(0.0, 1.0, 250)
    fm_edge = rng_tie.normal(size=(250, 6)); fm_edge[20:, :3] += 3.0
    sc_edge = scan_threshold_maxsep(fm_edge, ctrl_edge, exhaustive=True, aggregation="topk", topk=3, detail_top=0)
    check("axe_v23_edge_flag", sc_edge["edge_flag"] is True and sc_edge["edge_side"] == "bas",
          (round(sc_edge["t0_pct"], 2), sc_edge["edge_flag"], sc_edge["candidate_edge_flag"]))
    # plateau : métriques présentes et cohérentes
    check("axe_v23_plateau_metrics",
          sc_cor["width95"] is not None and sc_cor["width90"] >= sc_cor["width95"]
          and sc_cor["drop_pm_0p05"] is not None,
          (round(sc_cor["width90"], 3), round(sc_cor["width95"], 3), round(sc_cor["drop_pm_0p05"], 3)))
    # local : rupture sparse locale diluée en global, vue en local
    ctrl_loc = np.linspace(0.0, 1.0, 300)
    fm_loc = rng_tie.normal(size=(300, 40))
    fm_loc[ctrl_loc >= 0.7, :2] += 2.5
    loc = scan_threshold_local(fm_loc, ctrl_loc, aggregation="topk", topk=2)
    check("axe_v23_scan_local_sparse",
          loc["best_overall"] is not None and abs(loc["boundary_control"] - 0.7) < 0.06
          and len(loc["scales"]) == 4,
          (round(loc["boundary_control"], 3), round(loc["max_separation"], 3),
           loc["best_overall"]["window_frac"]))
    # surrogate lisse : tendance conservée, pas de rupture alignée injectée
    x_surr = np.linspace(0.0, 1.0, 240)
    fm_surr = np.column_stack([np.sin(2 * np.pi * x_surr + j) + rng_tie.normal(0, 0.05, 240) for j in range(5)])
    surr = smooth_surrogate_matrix(fm_surr, x_surr, np.random.default_rng(4), method="block")
    surr_ph = smooth_surrogate_matrix(fm_surr, x_surr, np.random.default_rng(4), method="phase")
    check("axe_v23_surrogate_lisse",
          surr.shape == fm_surr.shape and np.all(np.isfinite(surr)) and np.all(np.isfinite(surr_ph))
          and float(np.corrcoef(np.mean(fm_surr, axis=1), np.mean(surr, axis=1))[0, 1]) > 0.8,
          round(float(np.corrcoef(np.mean(fm_surr, axis=1), np.mean(surr, axis=1))[0, 1]), 3))
    # hygiène : saut gap + spike fidelity flagués, flux lisse non flagué
    x_hyg = np.linspace(0.0, 2.0, 201)
    gap_like = 0.01 + 0.001 * np.sin(x_hyg); gap_like[x_hyg >= 0.7] += 1.4
    chif_like = 0.2 + 0.1 * np.exp(-((x_hyg - 1.0) ** 2) / 0.02); chif_like[30] = 45000.0
    smooth_like = np.tanh((x_hyg - 1.0) / 0.08)
    hyg = flux_hygiene(np.column_stack([gap_like, chif_like, smooth_like]), x_hyg,
                       ["gap", "chiF_per_site", "smooth_flux"])
    flagged_names = {e["flux"] for e in hyg["flagged"]}
    check("axe_v23_hygiene_flux",
          "gap" in flagged_names and "chiF_per_site" in flagged_names
          and "smooth_flux" not in flagged_names,
          sorted(flagged_names))
    # axe_externe V2.3 complet : surrogate + local + hygiène dans la sortie
    ax23 = axe_externe((["ctrl"] + [f"F{j}" for j in range(6)], mat), "ctrl", seed=2, n_nulls=20,
                       exhaustive=True, aggregation="topk", topk=3, null_mode="smooth_surrogate")
    r23 = ax23["resultats"]["ctrl"]
    check("axe_v23_axe_externe_complet",
          "local_scan" in r23 and "edge_flag" in r23 and "profile_metrics" in r23
          and ax23["hygiene_principal"] is not None and ax23["version"] == VERSION,
          (r23["verdict"], r23["local_scan"]["verdict"], r23["boundary_control"]))
    # cas limites V2.3 : non évaluable, flux constant, grille très dense, bord haut
    ctrl_const = np.concatenate([np.zeros(285), np.linspace(0.1, 1.0, 15)])
    fm_const_ctrl = rng_tie.normal(size=(300, 4))
    sc_none = scan_threshold_maxsep(fm_const_ctrl, ctrl_const, exhaustive=True, detail_top=0)
    loc_none = scan_threshold_local(fm_const_ctrl, ctrl_const, aggregation="topk", topk=2)
    ax_none = axe_externe((["ctrl", "F0", "F1", "F2", "F3"],
                           np.column_stack([ctrl_const, fm_const_ctrl])),
                          "ctrl", seed=3, n_nulls=5, exhaustive=True,
                          aggregation="topk", topk=2, hygiene=False)
    r_none = ax_none["resultats"]["ctrl"]
    check("axe_v23_non_evaluable",
          sc_none["evaluable"] is False and sc_none["max_separation"] is None
          and sc_none["non_evaluable_reason"] == "aucun_seuil_admissible"
          and loc_none["evaluable"] is False and loc_none["max_separation"] is None
          and r_none["verdict"] == "NON_EVALUABLE" and r_none["p_empirique_sup"] is None
          and r_none["local_scan"]["verdict"] == "NON_EVALUABLE",
          (sc_none["n_admissible"], r_none["verdict"], r_none["local_scan"]["verdict"]))
    fm_const_flux = np.column_stack([np.full(250, 3.14), fm_edge[:, 0], fm_edge[:, 3]])
    sc_cf = scan_threshold_maxsep(fm_const_flux, ctrl_edge, exhaustive=True,
                                  aggregation="topk", topk=2, detail_top=3)
    d_cf = {d["flux_index"]: d["d_signed"] for d in sc_cf["d_signed_top"]}
    check("axe_v23_flux_constant",
          sc_cf["evaluable"] is True and math.isfinite(sc_cf["max_separation"])
          and d_cf.get(0, None) == 0.0,
          (round(sc_cf["max_separation"], 3), d_cf.get(0)))
    x_vdense = np.concatenate([np.linspace(0.0, 0.489, 50), np.linspace(0.49, 0.51, 200),
                               np.linspace(0.511, 1.0, 50)])
    fm_vdense = np.column_stack([
        1.0 / (1.0 + np.exp(-(x_vdense - 0.5) / 0.04)) + rng_tie.normal(0, 0.02, len(x_vdense))
        for _ in range(6)])
    sc_vd = scan_threshold_maxsep(fm_vdense, x_vdense, exhaustive=True, aggregation="topk",
                                  topk=3, detail_top=0, density_correction="inverse_density")
    check("axe_v23_grille_tres_dense",
          sc_vd["grid_diagnostics"]["density_flag"] is True
          and math.isfinite(sc_vd["max_separation"])
          and abs(sc_vd["boundary_control"] - 0.5) < 0.05,
          (round(sc_vd["boundary_control"], 3),
           round(sc_vd["grid_diagnostics"]["density_ratio"], 2),
           round(sc_vd["weight_info"]["weight_cap_frac"], 3)))
    fm_edge_hi = rng_tie.normal(size=(250, 6)); fm_edge_hi[-20:, :3] += 3.0
    sc_edge_hi = scan_threshold_maxsep(fm_edge_hi, ctrl_edge, exhaustive=True,
                                       aggregation="topk", topk=3, detail_top=0)
    check("axe_v23_edge_flag_haut",
          sc_edge_hi["edge_flag"] is True and sc_edge_hi["edge_side"] == "haut",
          (round(sc_edge_hi["t0_pct"], 2), sc_edge_hi["edge_side"]))

    # 16. Voie 2 nuage : double analyse brute + standardisée & détection dominance d'échelle
    P_scaled = rng.random((200, 4))
    P_scaled[:, 0] *= 1000.0
    vc = voie2_cloud(P_scaled, seed=3, B_boot=25, B_null=19)
    check(
        "voie2_cloud_double_analyse_echelle",
        "analyse_standardisee" in vc
        and "comparaison_echelles" in vc
        and vc["comparaison_echelles"]["alerte_dominance_echelle"] is True
        and vc["d_hat"] is not None
        and vc["analyse_standardisee"]["d_hat"] is not None
        and vc["analyse_standardisee"]["d_hat"] > vc["d_hat"] + 1.0,
        (round(vc["d_hat"], 2), round(vc["analyse_standardisee"]["d_hat"], 2)),
    )
    sub_std = vc["analyse_standardisee"]["sous_echantillonnage_sans_remise"]
    check(
        "voie2_cloud_sous_echantillonnage_parallele",
        sub_std["ic95"] is not None
        and sub_std["m_points"] == 160
        and sub_std["d_hat_dans_ic95"] is True,
        (sub_std["ic95"], sub_std["d_hat_dans_ic95"]),
    )

    # 17. V2.4.0 : logistique/hénon courts (tau=1 + borne Eckmann-Ruelle) & smooth_surrogate par défaut
    x_log = np.empty(600); x_log[0] = 0.21
    for i in range(1, 600):
        x_log[i] = 4.0 * x_log[i - 1] * (1.0 - x_log[i - 1])
    x_log = x_log[100:]
    cl_log, tl_log = d2_curve(x_log, method="A2")
    wl_log, _ = find_plateau(cl_log, n_obs=len(x_log))
    check(
        "v24_logistique_500_plateau_corrige",
        tl_log == 1 and wl_log is not None and 0.7 <= wl_log[1] <= 1.3,
        (tl_log, wl_log),
    )

    hx = np.zeros(600); hy = np.zeros(600); hx[0], hy[0] = 0.1, 0.3
    for i in range(1, 600):
        hx[i] = 1.0 - 1.4 * hx[i - 1] ** 2 + hy[i - 1]
        hy[i] = 0.3 * hx[i - 1]
    x_hen = hx[100:]
    cl_hen, tl_hen = d2_curve(x_hen, method="A2")
    wl_hen, _ = find_plateau(cl_hen, n_obs=len(x_hen))
    check(
        "v24_henon_500_plateau_corrige",
        tl_hen == 1 and wl_hen is not None and 0.9 <= wl_hen[1] <= 1.6,
        (tl_hen, wl_hen),
    )

    fake_curve = {m: 0.9 * m if m < 12 else 10.68 for m in range(2, 15)}
    w_fake, _ = find_plateau(fake_curve, n_obs=500)
    check("v24_eckmann_ruelle_filtre_faux_plateau", w_fake is None, w_fake)

    ctrl_sm = np.linspace(0.0, 1.0, 200)
    fp_sm = 0
    for sd in range(3):
        rs = np.random.default_rng(100 + sd)
        fm_sm = np.column_stack([np.sin(np.pi * ctrl_sm + j * 0.3) + rs.normal(0, 0.25, 200) for j in range(6)])
        r_def = axe_externe((["ctrl"] + [f"F{j}" for j in range(6)], np.column_stack([ctrl_sm, fm_sm])),
                            "ctrl", seed=sd, n_nulls=20, exhaustive=True, local_scan=False, hygiene=False)
        if r_def["null_mode"] != "smooth_surrogate" or r_def["resultats"]["ctrl"]["verdict"] == "SOLIDE":
            fp_sm += 1
    check("v24_axe_default_smooth_surrogate_no_fp", fp_sm == 0, fp_sm)

    n_fail = sum(1 for t in tests if not t["ok"])
    dt = time.perf_counter() - t0
    print(f"\n{len(tests) - n_fail}/{len(tests)} auto-tests verts en {dt:.2f}s")
    return {
        "version": VERSION,
        "tests": tests,
        "passed": len(tests) - n_fail,
        "total": len(tests),
        "n_fail": n_fail,
        "duree_s": round(dt, 3),
        "all_passed": n_fail == 0,
    }


def v25_main_core(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=f"TLog V{VERSION} — Monolithe Python unifié")
    ap.add_argument("--version", action="store_true")
    ap.add_argument("--selftest", "--self-test", dest="selftest", action="store_true")
    ap.add_argument("--mode", choices=["voie1", "voie2", "axe", "nuage"], default="voie2")
    ap.add_argument("--input", default=None, help="Série (.npy/.csv/.json/.txt) ou CSV axe")
    ap.add_argument("--column", default=None)
    ap.add_argument("--input-policy",choices=("strict","legacy"),default="strict",help="strict: contrat sans compaction (défaut); legacy: ancienne ingestion")
    ap.add_argument("--qualify",action="store_true",help="Qualifier l'observation sans lancer l'analyse")
    ap.add_argument("--audit-output",help="Rapport provenance/qualification JSON séparé")
    ap.add_argument("--support-output",help="Métadonnées support des 29 champs JSON (série 1D; batterie calculée séparément si nécessaire)")
    ap.add_argument("--csv-header",choices=("auto","yes","no"),default="auto")
    ap.add_argument("--axis-kind",choices=("time","index","external_control","point_cloud"),default=None)
    ap.add_argument("--axis-column",default=None)
    ap.add_argument("--axis-format",choices=("numeric","iso8601"),default="numeric")
    ap.add_argument("--axis-unit",default=None)
    ap.add_argument("--clock-provenance",default=None)
    ap.add_argument("--axis-tolerance",type=float,default=1e-6,help="Tolérance relative de régularité temporelle")
    ap.add_argument("--gap-limit",type=float,default=None,help="Écart temporel maximal déclaré, unité axe")
    ap.add_argument("--expected-step",type=float,default=None,help="Pas temporel attendu déclaré")
    ap.add_argument("--column-units",default=None,help="Objet JSON de déclarations unité par colonne")

    ap.add_argument("--control", default=None)
    ap.add_argument("--scan-mode", choices=["uniform", "harmonic"], default="uniform")
    ap.add_argument("--null-mode", choices=["permute", "circular_shift", "block_permute",
                                            "smooth_surrogate", "smooth_surrogate_phase"], default="smooth_surrogate")
    ap.add_argument("--compare-harmonic", action="store_true")
    ap.add_argument("--aggregation", choices=["mean", "topk"], default="mean",
                    help="Agrégation axe externe : mean (historique) ou topk")
    ap.add_argument("--topk", type=int, default=AXE_TOPK_DEFAULT)
    ap.add_argument("--exhaustive", action="store_true",
                    help="Scan exhaustif de tous les seuils admissibles (exact)")
    ap.add_argument("--detail-top", type=int, default=AXE_DETAIL_TOP_DEFAULT)
    ap.add_argument("--min-group-frac", type=float, default=AXE_MIN_GROUP_FRAC_DEFAULT)
    ap.add_argument("--density-correction", choices=list(AXE_DENSITY_CORRECTIONS),
                    default=AXE_DENSITY_CORRECTION_DEFAULT,
                    help="Garde densité de grille du contrôle (V2.3)")
    ap.add_argument("--no-tie-safe", dest="tie_safe", action="store_false",
                    help="Autoriser les seuils au milieu d'un tie de contrôle (historique)")
    ap.add_argument("--no-local-scan", dest="local_scan", action="store_false",
                    help="Désactiver le scan local adjacent multi-échelle (V2.3)")
    ap.add_argument("--surrogate-residualize", action="store_true",
                    help="Re-résidualiser les surrogates lisses avant scan")
    ap.add_argument("--rotations", action="store_true")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--bootstrap", type=int, default=120)
    ap.add_argument("--iaaft", type=int, default=99)
    ap.add_argument("--nulls", type=int, default=200)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--strict", action="store_true", help="Force B_iaaft >= 99 et B_boot >= 120")
    ap.add_argument("--d2-method", choices=["A2", "D"], default="A2")
    ap.add_argument("--no-stress", action="store_true")
    ap.add_argument("--resolution", type=float,default=None, help="Résolution instrumentale en unités du flux")
    ap.add_argument("--bandwidth-frac",type=float,default=0.18)
    ap.add_argument("--block-frac",type=float,default=0.15)
    ap.add_argument("--output", default=None)
    args = ap.parse_args(argv)

    if args.version:
        print(VERSION)
        return 0
    if args.selftest:
        res = self_test()
        if args.output:
            pathlib.Path(args.output).write_text(json.dumps(clean_json(res), indent=2, ensure_ascii=False), encoding="utf-8")
        return 0 if res["all_passed"] else 1
    if not args.input:
        ap.error("--input requis (ou --selftest)")

    qualified=None
    if args.input_policy=="legacy":
        if any((args.qualify,args.audit_output,args.support_output,args.axis_kind,args.axis_column,args.axis_unit,args.clock_provenance,args.gap_limit,args.expected_step,args.column_units)) or args.csv_header!="auto" or args.axis_format!="numeric" or args.axis_tolerance!=1e-6:
            ap.error("Les options de qualification exigent --input-policy strict")
    else:
        targets=[pathlib.Path(v).resolve() for v in (args.output,args.audit_output,args.support_output) if v]
        if pathlib.Path(args.input).resolve() in targets or len(set(targets))!=len(targets):
            ap.error("Fichiers de sortie distincts, jamais le fichier d'entrée")
        try:units=json.loads(args.column_units) if args.column_units is not None else None
        except ValueError:ap.error("--column-units doit être un objet JSON")
        qualified=qualify_observation(args.input,mode=args.mode,column=args.column,control=args.control,
                    axis_kind=args.axis_kind,axis_column=args.axis_column,axis_format=args.axis_format,axis_unit=args.axis_unit,
                    clock_provenance=args.clock_provenance,axis_tolerance=args.axis_tolerance,gap_limit=args.gap_limit,
                    expected_step=args.expected_step,resolution=args.resolution,csv_header=args.csv_header,column_units=units)
        report=qualified["report"]
        if args.audit_output:_v25_emit(report,args.audit_output)
        if args.qualify or not report["numeric_ready"]:
            if args.support_output:
                vv=qualified["values"]
                if vv is not None and vv.ndim==1:
                    sr=observation_support_metadata(vv,resolution=args.resolution,d2_method=args.d2_method,
                         preflight_allowed=report["numeric_ready"],cadence_metadata=report["axis_contract"])
                else:sr={"status":"NOT_APPLICABLE_OR_PARSE_REFUSED","fields":{},"n_eff_independent":None}
                _v25_emit(sr,args.support_output)
            _v25_emit(report,args.output)
            return 0 if report["numeric_ready"] else 2

    if args.mode == "axe":
        if not args.control:
            ap.error("--control requis en mode axe")
        out = axe_externe(
            (qualified["labels"],qualified["values"]) if qualified is not None else args.input,
            args.control,
            seed=args.seed,
            n_nulls=args.nulls,
            scan_mode=args.scan_mode,
            null_mode=args.null_mode,
            compare_harmonic=args.compare_harmonic,
            rotations=args.rotations,
            aggregation=args.aggregation,
            topk=args.topk,
            exhaustive=args.exhaustive,
            detail_top=args.detail_top,
            min_group_frac=args.min_group_frac,
            tie_safe=args.tie_safe,
            density_correction=args.density_correction,
            local_scan=args.local_scan,
            surrogate_residualize=args.surrogate_residualize,
            bandwidth_frac=args.bandwidth_frac,block_frac=args.block_frac,jobs=args.jobs,
        )
    elif args.mode == "nuage":
        P = qualified["values"] if qualified is not None else (np.load(args.input) if args.input.endswith(".npy") else np.loadtxt(args.input, delimiter=","))
        out = voie2_cloud(P, seed=args.seed, B_boot=args.bootstrap, B_null=args.iaaft)
    else:
        x = qualified["values"] if qualified is not None else load_series(args.input, column=args.column)
        if args.mode == "voie1":
            out = voie1(x, seed=args.seed, resolution=args.resolution)
        else:
            b_boot = max(120, args.bootstrap) if args.strict else args.bootstrap
            b_iaaft = max(99, args.iaaft) if args.strict else args.iaaft
            out = voie2_series(
                x,
                seed=args.seed,
                B_boot=b_boot,
                B_iaaft=b_iaaft,
                B_perm=b_iaaft,
                with_stress=not args.no_stress,
                d2_method=args.d2_method,
                jobs=args.jobs, resolution=args.resolution,
            )

    if qualified is not None:
        if args.mode=="axe":out["source"]=str(args.input)
        if args.support_output:
            if args.mode in ("voie1","voie2"):
                sr=observation_support_metadata(qualified["values"],resolution=args.resolution,d2_method=args.d2_method,
                        battery=out.get("spectre_complet"),cadence_metadata=qualified["report"]["axis_contract"])
            else:sr={"status":"NOT_APPLICABLE_29_FIELDS_FOR_MULTIVARIATE_MODE","fields":{},"n_eff_independent":None}
            _v25_emit(sr,args.support_output)

    txt = json.dumps(clean_json(out), indent=2, ensure_ascii=False, allow_nan=False)
    if args.output:
        pathlib.Path(args.output).write_text(txt + "\n", encoding="utf-8")
    else:
        print(txt)
    return 0


def v25_doctor():
    req=["numpy","scipy","pandas","matplotlib","seaborn","numba","plotly","threadpoolctl"]
    installed={}
    for n in req:
        try:installed[n]=_v25_metadata.version(n)
        except _v25_metadata.PackageNotFoundError:installed[n]=None
    return {"python":sys.version,"modules":installed,
            "core_required":["numpy","scipy"],"pipeline_optional":["pandas","matplotlib","seaborn","numba","plotly","threadpoolctl"],
            "note":"Aucune installation automatique; le pipeline historique possède des dépendances supplémentaires."}


def _v25_emit(o,output=None):
    if isinstance(o,(bytes,bytearray)):
        if output:pathlib.Path(output).write_bytes(o)
        else:sys.stdout.buffer.write(o)
    else:
        t=json.dumps(clean_json(o),ensure_ascii=False,indent=2,allow_nan=False)+"\n"
        if output:pathlib.Path(output).write_text(t,encoding="utf-8")
        else:print(t,end="")


def s17_joint_cli(argv):
    ap=argparse.ArgumentParser(description="Évaluation expérimentale hiérarchique de quatre variables catégorielles sur comptes train/test disjoints.")
    ap.add_argument("--input",required=True);ap.add_argument("--output")
    ns=ap.parse_args(argv)
    data=json.loads(pathlib.Path(ns.input).read_text())
    result=s17_joint_table(**data)
    if ns.output:pathlib.Path(ns.output).write_text(json.dumps(result,sort_keys=True,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    else:_v25_emit(result)
    return 0


def s18_exact4_cli(argv):
    ap=argparse.ArgumentParser(description="Test exact de quadruplet binaire, hypothèse IID/alignement requis; pas d'inférence physique.")
    ap.add_argument("--input",required=True);ap.add_argument("--output")
    ns=ap.parse_args(argv);d=json.loads(pathlib.Path(ns.input).read_text());result=s18_exact4(**d)
    if ns.output:pathlib.Path(ns.output).write_text(json.dumps(result,sort_keys=True,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    else:_v25_emit(result)
    return 0


def s19_contract_cli(argv,axis=False):
    ap=argparse.ArgumentParser(description="Qualification déclarative; pas une preuve d'indépendance ou de causalité.")
    ap.add_argument("--input",required=True);ap.add_argument("--output")
    ns=ap.parse_args(argv);d=json.loads(pathlib.Path(ns.input).read_text())
    if axis:result=s19_axis_contract(**d)
    else:
        result=s19_contract(**d)
        result["exact4"]=s18_exact4(result["counts"]) if result["counts"] is not None else None
    if ns.output:pathlib.Path(ns.output).write_text(json.dumps(result,sort_keys=True,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    else:_v25_emit(result)
    return 0


def v25_selftest_fast():
    # Petites fixtures synthétiques logicielles uniquement; aucune donnée scientifique intégrée.
    tests={}
    def ck(k,v):tests[k]=bool(v)
    a=v25_manifest();ck("integrity",a["theory_verified"] and a["sections_verified"] and a["legacy_static_verified"] and a["registry_verified"])
    r=np.random.default_rng(97812);u=np.linspace(0,1,128)
    signal=np.sin(np.arange(128)*.3)
    ck("battery_registry",set(estimator_battery(signal))==set(V25_BATTERY_NAMES))
    ck("stationary_resolution",all(voie1(np.full(128,v)+1e-14*signal,resolution=1e-13)["status"]=="unresolved_resolution" for v in (0.,1.,-3.)))
    ck("weak_resolvable",voie1(1e-14*signal,resolution=1e-16)["status"]=="ok")
    gap=signal.copy();gap[40]=np.nan
    ck("gap_rejected",voie1(gap)["status"]=="non_estimable_gap")
    f=np.c_[(u>.3)+r.normal(0,.15,128),(u>.7)+r.normal(0,.15,128)]
    g=np.c_[f,f[:,1]]
    for fun in (scan_threshold_maxsep,scan_threshold_local):
        x=fun(f,u);y=fun(g,u)
        ck(fun.__name__+"_copy_invariance",x["max_separation"]==y["max_separation"] and x["t0_control"]==y["t0_control"])
    ra=v25_iaaft_audit(signal,B=3)
    ck("iaaft_marginal",all(z["marginal_exact"] for z in ra["surrogates"]))
    err=None
    try:
        pip=v25_pipeline_module()
        ctrl=np.arange(128,dtype=float)
        q=pip.walk_forward_validation(ctrl,signal,horizon=1)
        ck("pipeline_no_empty_success",q["status"]=="INSUFFICIENT_FOLDS" and q["mean_rmse"] is None and not q["zero_leakage_verified"])
        ck("pipeline_gap_no_compaction",pip.walk_forward_validation(ctrl,gap,horizon=3)["status"]=="invalid_or_gapped_input")
        a=pip.walk_forward_validation(ctrl,signal,horizon=3);i=a["folds"][0]["origin"]
        cc=ctrl.copy();yy=signal.copy();cc[i:]+=1000;yy[i:]+=20
        b=pip.walk_forward_validation(cc,yy,horizon=3)
        ck("pipeline_prefix_fixture",a["folds"][0]["predicted_values"]==b["folds"][0]["predicted_values"] and a["folds"][0]["train_threshold"]==b["folds"][0]["train_threshold"])
    except Exception as e:
        err=f"{type(e).__name__}: {e}"
        ck("pipeline_available",False)
    return {"version":VERSION,"tests":tests,"all_passed":all(tests.values()),"passed":sum(tests.values()),"total":len(tests),"pipeline_error":err}


def main(argv=None):
    args=list(sys.argv[1:] if argv is None else argv)
    if args and args[0]=="--pipeline":
        import inspect
        mod=v25_pipeline_module();rest=args[1:];old=sys.argv[:]
        try:
            sys.argv=[__file__]+rest
            val=mod.main(rest) if len(inspect.signature(mod.main).parameters) else mod.main()
            return int(val) if isinstance(val,int) else 0
        finally:sys.argv=old
    optional={"--joint4":s17_joint_cli,"--exact4":s18_exact4_cli,"--observation-contract":s19_contract_cli,"--axis-contract":lambda a:s19_contract_cli(a,axis=True)}
    optional.update({"--s17-joint":s17_joint_cli,"--s18-exact4":s18_exact4_cli,"--s19-contract":s19_contract_cli,"--s19-axis":lambda a:s19_contract_cli(a,axis=True),"--s8-discrete":s8_discrete,"--s10-ablation":s10_ablation,"--s11-guard":s11_guard})
    if args and args[0] in optional:return optional[args[0]](args[1:])
    modes=("--verify","--theory","--theory-original","--doctor","--selftest-fast","--selftest-all","--help-all")
    if not any(k in args for k in modes):
        if args and args[0].startswith(("--benchmark","--legacy-run","--history","--results","--audit","--s","--replay")) and args[0] not in ("--selftest","--self-test","--seed","--strict","--scan-mode","--surrogate-residualize","--support-output"):
            raise SystemExit("Commande de recherche/historique déplacée dans le dossier scientifique cumulatif.")
        return v25_main_core(args)
    ap=argparse.ArgumentParser(description=f"TLog V{VERSION} — outil universel autonome, sans campagnes")
    grp=ap.add_mutually_exclusive_group(required=True)
    for k in modes:grp.add_argument(k,action="store_true")
    ap.add_argument("--output")
    n=ap.parse_args(args);rc=0
    if n.verify:o=v25_manifest();rc=int(not (o["theory_verified"] and o["sections_verified"] and o["legacy_static_verified"] and o["registry_verified"]))
    elif n.theory:o=THEORY_V24.encode("utf-8")
    elif n.theory_original:o=THEORY_ORIGINAL.encode("utf-8")
    elif n.doctor:o=v25_doctor()
    elif n.selftest_fast:o=v25_selftest_fast();rc=int(not o["all_passed"])
    elif n.selftest_all:
        native=self_test();fast=v25_selftest_fast();o={"native":native,"fast":fast};rc=int(not native["all_passed"] or not fast["all_passed"])
    else:o=(f"TLog V{VERSION}: --help (Voie 1/2, nuage, axe externe), --pipeline --help (branche historique v6.2 corrigée), "
            "--verify, --theory, --theory-original, --doctor, --selftest-fast, --selftest-all; native CLI --input-policy strict|legacy, --qualify, --audit-output, --support-output; "
            "--joint4 / --exact4 / --observation-contract / --axis-contract --input JSON; --s8-discrete, --s10-ablation, --s11-guard (outils expérimentaux facultatifs; --help).").encode()
    _v25_emit(o,n.output);return rc


if __name__=="__main__":
    raise SystemExit(main())
# === END TLOG 08 TESTS_LOGICIELS_ET_INTERFACE ===

