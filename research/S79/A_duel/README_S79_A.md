# S79-A — Duel équitable des représentations et du plan d'acquisition

**Statut : simulation contrôlée, non validation physique.** Réplication indépendante du résultat local S78-B : stabilité à partir des réponses impulsionnelles, et comparaison des 29 champs à une représentation temporelle enrichie sur les mêmes données. Aucune modification du monolithe V3.2.5 ni de H8, aucune calibration de la référence 4 inférée.

Archive source auditée avant conception : S78-B, SHA-256 `89cd851ad297c86eedc4206da96f1327c5e77724b23615e68cd2514b7922bcb8`, [ZIP public](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s78-active-experimental-design-evidence/S78_B_Adaptive_Design_Public.zip). Les valeurs numériques et prédictions S78 ne sont pas réutilisées pour l'apprentissage S79. Les groupes, paramètres, matrices et graines S79 sont nouveaux.

## Protocole pré-DEV

Vérité indépendante : rayon spectral de matrice réelle discrète 2×2. ρ(A)<1 stable asymptotique, ρ(A)>1 instable asymptotique linéaire. Ce n'est ni une mesure du chaos ni de la criticité thermodynamique, et aucune trajectoire n'est déclarée chaotique d'après un exposant fini. Trois familles de développement (pôles négatifs réels, pôles de signes mélangés rotés, matrice triangulaire rotée que le générateur nomme `jordan`) ; trois familles nouvelles en réserve (rotation proche de π, base propre oblique quasi dégénérée et cisaillement à pôles opposés). Les intervalles de rayon spectral réservés sont plus proches du seuil 1. Composition équilibrée stable/instable : 60 REF, 96 DEV, 48 CAL et 144 HELD indépendants.

Pour chaque groupe, quatre expériences coûtent chacune une impulsion unitaire et une lecture scalaire de 96 points, même cadence et durée (384 lectures, quatre impulsions). Les politiques ont toutes la même première expérience 00. Les autres suivent soit la répétition, soit un factoriel fixe complet, soit l'ordre aléatoire équilibré des trois couples restants, soit une politique CLASSICAL nominale avec modèles analytiques génériques, soit une politique JOINT avec banque empirique REF. Les deux dernières utilisent le même critère de sélection séquentielle de séparation entre classes, posterior borné et normalisé, bonus de nouveauté et règle de quasi-égalité déterministe. CLASSICAL n'est pas l'oracle du vrai système ; une configuration de nominale n'est pas donnée par la réserve. L'ensemble des potentiels est interne à l'instrument synthétique ; une politique reçoit uniquement l'historique causal.

Contrairement à S78, le bruit potentiel est indexé par couple et **nombre de fois déjà acquis**, pas par position de l'expérience. À ensemble de couples et répétitions identique, les traces sont donc les mêmes quel que soit l'ordre. Cela impose un témoin structurel exact : si deux politiques recueillent tout le factoriel, leurs représentations d'ordre invariant et prédictions doivent être identiques. Cette construction ne prétend pas reproduire une dérive temporelle du bruit réel. On ne moyenne pas les ancres ; les répétitions sont rangées dans des emplacements canoniques par couple, avec tri déterministe des traces et masques de présence.

Quatre représentations primaires :

- BASIC : 8 moyennes par blocs de 12 points et 8 RMS de ces mêmes observations scalaires (16 descripteurs).
- RICH : BASIC + les 96 lectures brutes, 8 bandes de puissance spectrale, maximum d'amplitude logarithmique, deux coefficients AR(2) ajustés sur la même trace, RMS du résidu. Ce n'est pas un test optimal de stabilité, mais un comparateur temporel substantiellement plus riche, sans fuite de données.
- BASIC29 : BASIC + les **mêmes 29 champs F3 individuels** sur chaque trace obtenue.
- RICH29 : RICH + les mêmes 29 champs.

Toutes les politiques reçoivent chacun des quatre encodeurs. Le modèle est une logistique commune à chaque représentation et budget, indépendante du nom de la politique. Entraînement DEV poolé, poids total un par groupe (1/5 pour chaque histoire d'acquisition, sans considérer celles-ci comme cinq groupes indépendants), C=0,2, normalisations par coordonnée sur DEV, masques d'absence séparés, imputation médiane. Les sorties spectrales catégorielles sont encodées à part ; chaque valeur numérique reste séparée. Dispersion < seuil relatif 1e-10 refusée au modèle. Les 29 add/drop individuels et regroupements H8 source C2/C3/C5/C6 sont descriptifs ; l'absence d'un estimand C1 ou C4 indépendant est signalée, ne pas forcer une dimension moyenne. C7 (nul nommé de transfert croisé exactement absent pour les témoins diagonaux) et C8 (rang d'acquisition déclaré/réel) restent transversaux et ne sont pas des phases physiques. Le rang n'est pas une preuve de calibration.

Gates préfixées à 4 impulsions : BASIC→BASIC29 de JOINT, RICH→RICH29 sur JOINT, FACTORIAL et CLASSICAL, JOINT enrichi vs FACTORIAL/CLASSICAL également enrichis, et RICH→RICH29 de JOINT sur familles nouvelles. Chaque gain Brier ≥0,01 et IC apparié bootstrap 95% inférieur >0, test de signes randomisé unilatéral Holm ≤0,05 (hypothèse de symétrie des signes; IC empirique), rééchantillon indépendant par système, pas par trace. Aucune modification post-HELD, aucun réglage sur les réserves. CAL seuil de confiance fixé à quartile inférieur absolu de la marge, couverture 50% descriptive par tri sans étiquettes. La paire HELD propre/alias partage système et bruit ; l'alias déclare capteur 1 mais lit le capteur 0. Il ne constitue pas une seconde réplication indépendante.

Avant HELD : 74 ajustements effectifs ont été gelés (incluant budgets 2 et 4 pour les quatre représentations principales), toutes les probabilités CAL ont été recalculées à l'identique (17 760), gradient pénalisé maximal 4,15×10⁻⁶. SHA des coefficients effectivement entraînés `c6db5a5b30d424a7d8204b5ef1846a78595e781416ae27400b7bcf617a1e84ce`. La réserve attend la relecture distante exacte du checkpoint.

## Résultats indépendants — réserve complète

Checkpoint envoyé puis **relecture privée à l'octet près avant l'ouverture HELD**, commit `9e03ba88a8a2046dbd1fa1c3463b9d9e5263fa21`; archive pré-HELD 491 471 octets, SHA-256 `ef809b7e29201b367f836a4d6fb06eca15812093cb65133d49ac3f68fc6236f6`. Tous les fichiers DEV restent intacts. Total 144 systèmes propres et 144 copies alias appariées, 1 440 épisodes de politique, 5 760 enregistrements utilisés, 2 021 batteries effectivement distinctes (trajectoires réutilisées entre politiques), 4 320 contrôles de préfixe. 106 560 prédictions archivées (288 × 5 × 74), pas autant d'expériences indépendantes.

**Quatre portes sur sept réussissent.** Le gain prédictif des 29 champs se reproduit sur un comparateur riche, pour chacune des trois stratégies principales. Il ne faut pas le confondre avec un avantage face au meilleur comparateur : le simple couple moyennes de blocs + RMS reste meilleur.

| Comparaison (gain Brier apparié, Brier plus bas = meilleur) | Gain | IC 95% | Holm | Verdict |
|---|---:|---:|---:|---|
| G1 JOINT BASIC → BASIC29 | −0,02974 | [−0,04980 ; −0,01231] | 0,99975 | NON |
| G2 JOINT RICH → RICH29 | 0,02524 | [0,00703 ; 0,04562] | 0,0237 | OUI |
| G3 FACTORIAL RICH → RICH29 | 0,02493 | [0,00730 ; 0,04521] | 0,02825 | OUI |
| G4 CLASSICAL RICH → RICH29 | 0,02467 | [0,00667 ; 0,04402] | 0,02825 | OUI |
| G5 FACTORIAL RICH29 → JOINT RICH29 | 0,00146 | [−0,00027 ; 0,00451] | 0,4897 | NON |
| G6 CLASSICAL RICH29 → JOINT RICH29 | 0,00193 | [−0,00014 ; 0,00538] | 0,36795 | NON |
| G7 JOINT RICH → RICH29 (72 systèmes des familles non vues) | 0,05755 | [0,02233 ; 0,09563] | 0,00875 | OUI |

Ce sont des comparaisons appariées, fortement corrélées entre politiques parce qu'elles ont majoritairement les mêmes observations. Les trois portes positives G2-G4 ne constituent pas trois validations physiques indépendantes. G7 utilise un sous-ensemble des mêmes groupes HELD, pas une seconde campagne.

### Duel à quatre acquisitions, calibration propre

| Politique | BASIC Brier | BASIC29 | RICH | RICH29 |
|---|---:|---:|---:|---:|
| JOINT | 0,043062 | 0,072804 | 0,095366 | 0,070124 |
| FACTORIAL | 0,043573 | 0,073170 | 0,096510 | 0,071580 |
| CLASSICAL | 0,043495 | 0,073699 | 0,096730 | 0,072059 |
| RANDOM_BALANCED | 0,043573 | 0,073170 | 0,096510 | 0,071580 |
| REPEAT | 0,111125 | 0,150567 | 0,187342 | 0,178586 |

Les 29 champs diminuent l'erreur Brier RICH JOINT de 26,47 %, les erreurs de 19/144 à 17/144; sur OOD, 0,156367→0,098817 (16→13 erreurs, 72 groupes). Mais BASIC JOINT est à 5/144 erreurs, BASIC29 17/144. BASIC seul est donc un comparateur robuste qui bat RICH29 globalement et sur OOD (BASIC 0,044792, 2/72 erreurs). L'ajout des 29 champs peut atténuer les limites du modèle à haute dimension, et en modifier la régularisation ; il n'ajoute pas de nouvelles mesures et ne prouve pas une loi universelle. Le choix d'un apprentissage logistique commun à C fixe est gelé avant réserve ; une optimisation plus large des hyperparamètres pourrait modifier les résultats, mais aucune n'a été réalisée.

Toutes les politiques FACTORIAL et RANDOM_BALANCED ont un factoriel complet ; JOINT 140/144 et CLASSICAL 143/144. Pour les mêmes actions avec répétitions égales, chaque trajet est **identique**, par construction du témoin de bruit, de même que les prédictions. Le faible avantage restant de JOINT contre CLASSICAL ou FACTORIAL ne passe aucun seuil. À deux acquisitions, BASIC JOINT 0,031015, CLASSICAL 0,024866 et factoriel 0,109274 ; RICH29 JOINT 0,035759, CLASSICAL 0,018525, factoriel 0,135484. Ce sont des résultats descriptifs d'ordre précoce, la méthode classique fait mieux ici.

### Individuels et sous-familles, descriptif seulement

À partir de BASIC JOINT, le meilleur ajout individuel sur tous les systèmes propres est Sevcik (+0,00424), puis Katz (+0,00292), MultifractalDeltaAlpha (+0,00290), PermutationEntropy (+0,00235), MaxLyapunov (+0,00209). Ces gains après comparaison de 29 ablations sont descriptifs, aucun n'atteint même +0,01. Sur OOD, MaxLyapunov meilleur ajout (+0,00218). Retirer PermutationEntropy de RICH29 donne le meilleur gain descriptif d'ablation (+0,00196 global ; +0,00460 OOD). La performance n'est pas une preuve que cette mesure est un estimateur chaotique ou une classe physique.

Les groupes littéraux selon les sources anciennes regroupées H8 donnent BASIC+C2 0,049540, BASIC+C3 0,057390, BASIC+C5 0,063093, BASIC+C6 0,043716 versus BASIC 0,043062. Aucun des quatre regroupements ne bat BASIC. La suppression entière de C5 de RICH29 donne 0,086031, détérioration, versus 0,070124. Les cartes complètes de 29 ajouts/retraits individuels et 4 ajouts/retraits de groupes existent pour chaque stratégie et sous-population dans `results.json`. Ces regroupements ne certifient ni C1-C8 ni une mesure physique du confinement, du ralentissement ou du chaos. Pour toutes les réponses JOINT propres, on compte 576 emplacements de batterie ; les champs observés et absents sont explicitement enregistrés dans `availability` et les enregistrements, y compris les catégories spectrales et les champs indisponibles.

### Instrument alias : C7/C8 et confiance

Le capteur mal déclaré abaisse le rang réel à au plus deux en dépit d'un rang déclaré souvent quatre : JOINT déclare rang4 pour 143/144 copies alias, aucune n'a rang réel 4 ; toutes ses 144 copies alias ont un rang déclaré différent du rang réel. C7 : parmi les 24 témoins strictement diagonaux, JOINT rejette le nul de transfert croisé dans 0/24 propres et 3/24 alias. Le faible nombre de témoins ne permet pas de garantir un taux universel à 5 %. Les pôles négatifs rapides ont des oscillations dont certaines moyennes de blocs s'annulent ; ce nul nommé peut masquer l'alias, ce qui illustre précisément la nécessité d'une qualification instrumentale indépendante, plutôt que garantir une détection d'alias.

JOINT RICH29 : Brier 0,070124 propre→0,213234 alias, 17→37 erreurs. BASIC : 0,043062→0,138085 (5→21 erreurs). À couverture commune 50 %, JOINT RICH29 : 0 erreur sur 72 propres retenus mais 19 sur 72 alias retenus (26,39 %). Cela montre qu'un bon score de confiance sur calibration correcte ne règle pas la mauvaise calibration de l'instrument. La confiance n'est pas une preuve de validité du régime.

**Conclusion :** réplication locale d'une contribution de représentation des 29 champs sur RICH, et ce dans trois stratégies, en revanche réfutation de leur gain général face au meilleur comparateur simple dans ce banc. 4/7 gates seulement. Aucun avantage propre du choix adaptatif final n'est démontré. Ne pas modifier la formule ou le monolithe sur ces résultats.

Pour JOINT propre, `SpectralDimension` n'est disponible dans aucune des 576 batteries, DFA_Dim et Hurst sont disponibles chacun dans 555/576, les autres champs dans 576/576 (la catégorie spectrale est une étiquette). Ainsi on n'a pas prétendu disposer de 29 coordonnées de dimension, et des champs ne fournissent pas de valeur numérique. Alias : 553/576 DFA_Dim/Hurst, zéro SpectralDimension.

## Reproductibilité et intégrité

L'audit de gradient DEV et des 17 760 probabilités CAL est exact. Douze lignes de réserve, paramètres, sélection, valeurs des estimateurs, données et prédictions recalculés à l'identique, sans réentraînement. Audit indépendant des matrices (puissances directes), bruit, épisodes, descripteurs BASIC, rang réel/déclaré, C7, utilités, construction d'ordre invariant des représentations, prédictions et sept gates : **145 584 contrôles**. Écart maximal de puissance directe 9,77×10⁻¹⁴, utilité 7,56×10⁻¹³, probabilité 0. Aucune décision différente en quasi-égalité dans l'audit, aucune utilité négative. 1 144 épisodes avec factoriel complet ont exactement la prédiction enrichie du facteuriste; les nombres sont des contrôles numériques, pas des groupes physiques indépendants. Les valeurs F3 ne sont recalculées que dans le rejeu témoin (12 lignes), pas réimplémentées indépendamment.

Pour rejouer, extraire dans un nouveau dossier, respecter les empreintes et placer le monolithe exact à l'emplacement référencé par `TLOG_MONOLITH` (par défaut `../root/TLog_V3_2_5_Universel_Candidate.py`). [Monolithe autonome](https://raw.githubusercontent.com/FindPrint/TLog-Research-Archive/e20e1e182c28632ada540baddf0e2bb9239ef974/TLog_V3_2_5_Universel_Candidate.py), SHA-256 inscrit au protocole. Python 3, NumPy, SciPy, scikit-learn. Réexécuter sans réécrire les originaux :

```sh
sha256sum -c MANIFEST.sha256
sha256sum -c FIT_FROZEN.sha256
# audit indépendant des archives, sans monolithe
python audit_s79a.py .
# audit pré-HELD des coefficients et des probabilités CAL
python audit_preheld.py
# rejeu exact témoin (monolithe nécessaire)
TLOG_MONOLITH=/path/to/TLog_V3_2_5_Universel_Candidate.py python s79a.py replay
```

Pour le recalcul complet : copier le protocole et code dans un dossier neuf, pointer le monolithe strictement identique, `python s79a.py dev --workers 2` puis `python s79a.py held --workers 2` (cette reconstruction n'est pas une nouvelle confirmation indépendante et peut présenter des écarts numériques de portabilité). Les états des modèles sont conservés en JSON; ne pas remplacer un artefact original par ce nouveau calcul. Toutes les données S79-A sont synthétiques ; aucun signal de laboratoire tiers ni données individuelles publiés. L'archive S78-B d'origine n'est pas dupliquée.
