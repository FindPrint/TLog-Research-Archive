# S76-A — Géométrie observée, chaos du générateur et expansion future

## Contrat et mécanismes de vérité

Banc entièrement synthétique, V3.2.5 inchangée. L'objet n'est pas de
confirmer une définition universelle du chaos, mais de confronter les
témoins C6 du monolithe à des mécanismes dont la dynamique tangentielle
est connue indépendamment du signal observé. Le registre historique de
29 champs (C1–C4 dans le code) est conservé. La carte H8 littérale associe
les quatre familles aux rubriques C2, C3, C5 et C6, respectivement.
Aucune moyenne des ancres ne produit une dimension. C1 confinement et
C4 réponse ont besoin de mesures physiques distinctes. C7 et C8 sont
des qualifications transversales, non des phases.

- DEV : 48 groupes (8 par famille), skew tent à p<.5, transformation
  beta à pente constante >1, rotation, dynamique linéaire stable
  non normale, AR(1), filtre stochastique non linéaire.
- REF : 16 groupes distincts, AR(1) stationnaire p=.7 et sinus stationnaire.
- HELD : 48 groupes (8 par famille), Chebyshev T3, skew tent à p>.5,
  rotation à deux composantes, matrice non normale stable différente,
  AR(1) à coefficient négatif et filtre stochastique non linéaire nouveau.
- Deux capteurs appariés : signal avec bruit faible, et même phénomène
  observé avec contamination AR et quantification à .25. Même support
  physique, horodatages et nombre de points par comparaison. Les capteurs
  sont synthétiques ; aucune nouvelle mesure physique indépendante
  n'est ajoutée aux caractéristiques H8. C8 dispose de métadonnées
  instrumentales déclarées.
- Trois fenêtres de 64/128/256 points terminant toutes à t=256,
  horizons futurs 32/96/256. Une mesure de champ ne lit pas le suffixe.
  Les cibles de chaos intrinsèque sont des propriétés connues du
  générateur, pas des prévisions du futur. Les cibles d'expansion sont
  calculées sur le Jacobien du générateur dans les futurs horizons.

Les cartes skew tent uniformes ont un exposant asymptotique
lambda=-p ln(p)-(1-p)ln(1-p)>0. La transformation beta a une pente
beta>1 en dehors des discontinuités, donc lambda=ln(beta). La carte
T3(x)=4x³-3x, conjuguée à un triplement de phase avec mesure invariante
adéquate, a lambda=ln(3) presque partout. Les trajectoires numériques
finies ne reproduisent pas indéfiniment l'arithmétique réelle et
l'exposant positif n'est pas à lui seul une définition universelle de
toutes les propriétés ergodiques/chaotiques.

Pour la rotation régulière, la dérivée dans la coordonnée de phase
vaut 1 et lambda=0. Une matrice M triangulaire de diagonale a,b<1
possède un exposant asymptotique maximal ln(max(a,b))<0, mais la
norme spectrale de M^h peut dépasser 1 à horizon fini. Ce cas distingue
explicitement expansion transitoire et chaos asymptotique.
Le taux futur est ln(||M^h||₂)/h pour le cas non normal ; pour les
cartes scalaires, la somme des logarithmes absolus des dérivées
par horizon. Pour les systèmes stochastiques, une vérité
d'exposant déterministe n'est pas définie ; le label de chaos
déterministe est négatif par construction et les cibles d'expansion
demeurent non estimables. Aucun estimateur MaxLyapunov ne sert de
vérité de référence.

Le modèle fixe Ridge utilise les mêmes observations et un plancher
de dispersion appris sur DEV, les masques de disponibilité et
un clip ±12 des colonnes actives. Pas de choix après HELD.
Le comparateur SIMPLE contient des caractéristiques usuelles
de niveau, dispersion, incréments, autocorrélation, etc. +29,
ablations de chaque famille, chacune des 29 mesures, 16 pseudo-C6
de taille égale, C7, C8 et H8 utilisent les champs individuels
avec le même type de régularisation. Les rangs C7 sont des rangs
empiriques à résolution faible (8 groupes par famille de référence),
propres au support et au capteur, aucun test p à 5% n'est revendiqué.
Les deux REF ne couvrent pas tous les nuls possibles.

Le duel H8 de qualification à couverture égale utilise les mêmes
probabilités, le nombre de vues retenues par C8 et la confiance du
modèle, sans étiquettes HELD dans la sélection. Ce protocole sélectionne
un lot réservé à couverture identique, pas un seuil de confiance
déployable prospectivement. Les masques sélectionnés sont fixes
dans le bootstrap. L'information de qualité capteur est connue
dans C8 ; l'enrichissement C8 ou H8 ne constitue donc pas un duel à
nombre de colonnes ou information strictement identiques. L'ablation
C6 et les pseudo-classes testent des représentations, pas l'acquisition
de mesures supplémentaires.

## Reproduction

Le monolithe officiel séparé est récupérable au commit
20c6d3056b95e08a12bcb8b653e07e8222ee0ea8 :
https://raw.githubusercontent.com/FindPrint/TLog-Research-Archive/20c6d3056b95e08a12bcb8b653e07e8222ee0ea8/TLog_V3_2_5_Universel_Candidate.py

Copier le fichier sous le nom `monolith.py`, contrôler son SHA-256
e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc
et les fichiers `PRE_DEV.sha256`, `FIT_FROZEN.sha256`. Refaire DEV
dans un dossier neuf :
`OPENBLAS_NUM_THREADS=1 python s76a.py dev --workers 3`.
Comparer `fit.json` au SHA annoncé avant de lancer HELD. Le code
vérifie le jeton fit : `python s76a.py held --workers 3 --token SHA`.
Rejeu ciblé `python s76a.py replay --workers 2 --token SHA`.
Re-fit DEV/REF seul : `python s76a.py refit`. Audit sérialisé
`python audit_s76a.py`, sans réentraînement HELD. L'égalité binaire
locale n'est pas une garantie universelle de portabilité flottante.

Gel effectif du fit JSON, SHA-256
`3ebcdeec77e44fda2e7932323b11be3e8612f994e2f5c679e39338430ac6736d`.
Le checkpoint pré-HELD (code, protocole, fit numérique, hashes DEV/REF,
re-fit DEV identique) a été sauvegardé dans le dépôt privé et relu
intégralement avant ouverture de HELD. SHA du ZIP lean :
`27a5be7d565a61ecfdb077b983db98df6efd38775d172b32a2ec92184cdd9caa`.
Le checkpoint full avec les banques DEV et REF est conservé
séparément (SHA `4905dfe61129fe1889783958af1bbe946491ff96a2ed88cc894fffa66e9a97df`).
Aucun accès à HELD pendant l'ajustement de DEV ou la production du
checkpoint. Toutes les données synthétiques utilisées sont incluses
dans le ZIP public final ; aucun pickle ni code monolithe incorporé.

## Résultats réservés

48 groupes indépendants, 96 vues appariées/par fenêtre ; 288 batteries
HELD et 672 batteries totales DEV/REF/HELD (19 488 champs).
183 modèles de représentations par fenêtre agrégés sur trois fenêtres
(61×3), chacun avec deux têtes distinctes : 366 fits et 70 272
probabilités réservées (96×4×183). Les probabilités ne sont pas des
échantillons indépendants. Les champs manquants restent explicitement
non estimables ou refusés.

### Quatre portes préétablies à w=128

| Duel (gain = réduction Brier) | Gain | IC95% apparié | p Holm | Résultat |
|---|---:|---:|---:|---|
| SIMPLE → RAW29 | −.000868 | [−.035628,+.034922] | 1 | échec |
| DROP_C6 → RAW29 | −.000344 | [−.016165,+.014855] | 1 | échec |
| C6 → C6 + rangs C7 de ses témoins | +.010630 | [−.002519,+.024945] | .2764 | échec |
| Confiance → C8 qualité connue à couverture égale | −.101179 | [−.152950,−.051818] | 1 | échec |

**0/4 portes.** La troisième porte atteint la marge numérique de .01,
mais son intervalle inclut zéro et la correction de multiplicité n'est
pas satisfaite. Sur 16 pseudo-familles de 11 champs, une égale ou
dépasse la famille C6 littérale. À couverture égale 48/96 (50%),
la sélection par confiance commet 1/48 erreur (2.08%), la C8 par
qualité instrumentale connue 11/48 erreurs (22.92%). Les deux
politiques exploitent les mêmes probabilités H8 et les masques
retenus sur ce lot ; il ne s'agit pas d'un seuil de confiance
prospectivement calibré ni d'une invalidation générale de C8.

### Chaos intrinsèque : atlas descriptif par fenêtre

Brier moyen des deux capteurs par groupe :

| Fenêtre | SIMPLE | RAW29 | C6 | C6+rangs | C7 enrichie | H8 |
|---:|---:|---:|---:|---:|---:|---:|
| 64 | .20862 | .17949 | .18623 | .17083 | .14843 | .14891 |
| 128 (primaire) | .17883 | .17969 | .17113 | .16050 | .13515 | .13616 |
| 256 | .16964 | .12560 | .13077 | .12581 | .10799 | .10528 |

Des gains locaux sont visibles avec davantage de points ou de rangs.
Les autres fenêtres et l'enrichissement global C7/H8 sont des
comparaisons descriptives, non des critères confirmatoires. À w128,
C6+rangs améliore la moyenne de Brier sans améliorer le nombre
d'erreurs au seuil .5 (C6: 20/96 ; C6+rangs: 22/96). Les données
ne démontrent pas un avantage spécifique de la classe C6. Le meilleur
champ individuel exploratoire est MaxLyapunov (modèle SIMPLE +
champ, Brier .16745) ; ceci ne rend pas le signe du champ valide comme
diagnostic de chaos. Le comportement défavorable des AR négatifs
HELD persiste (C6+rangs : 14/16 erreurs malgré le vrai générateur
stochastique), signe d'un transfert difficile des représentations.

### Contre-exemple majeur : le signe MaxLyapunov

Sur les 48 groupes réservés à w128, le champ natif est disponible
dans les deux capteurs. Le signe positif dans chaque famille :

| Famille HELD | Vrai générateur | Propre | Contaminé |
|---|---|---:|---:|
| Chebyshev T3 | chaos (exposant >0) | 8/8 | 8/8 |
| Skew tent | chaos (exposant >0) | 8/8 | 8/8 |
| Rotation | exposant 0 | 4/8 | 8/8 |
| Non normale stable | exposant <0 | 7/8 | 8/8 |
| AR négatif | stochastique | 8/8 | 8/8 |
| Filtre stochastique | stochastique | 8/8 | 8/8 |

Le signe positif apparaît **27/32 fois sur les groupes non chaotiques
ou stochastiques dans le capteur propre et 32/32 dans le capteur
contaminé**. Les 16 groupes chaotiques sont également positifs dans
les deux capteurs. Cela réfute ici l'interprétation du signe brut
estimé comme preuve de chaos du générateur. Ce seuil zéro est un
diagnostic descriptif, non un test classificateur calibré. Le témoin
MaxLyapunov estime une quantité dépendante de l'observation, du
plongement, du bruit et de sa méthode à support fini ; aucun de ces
exemples n'invalide mathématiquement l'exposant asymptotique exact.

La disponibilité ne signifie pas validation dynamique. À w128,
CorrelationD2 est disponible 14/48 sur capteur propre et 2/48 sur
capteur contaminé. SpectralDimension est non estimable 48/48 sur
capteur propre et disponible 7/48 sur contaminé ; ces qualifications
ne doivent pas être interprétées comme un changement de vérité.
Le registre conserve tous les champs et états individuellement.

### Expansion tangentielle future ≠ chaos

Les huit matrices non normales HELD ont chacune un exposant maximal
asymptotique négatif (entre −.01166 et −.00675 par pas). Pourtant
les huit ont un taux d'expansion futur positif à h32 et h96 ; quatre
encore positifs à h256. Les huit rotations sont exactement neutres.
Les 16 cartes chaotiques ont un taux futur positif dans ces
réalisations. Les vérités déterministes comptent ainsi 24/32
expansions à h32 et h96 mais seulement 20/32 à h256.

À la fenêtre w128, Brier de la prévision de l'expansion (32 groupes
déterministes, stochasticités exclues parce que cette vérité n'y
est pas définie) :

| Modèle | propre h32 / h96 / h256 | contaminé h32 / h96 / h256 |
|---|---|---|
| SIMPLE | .0620 / .0620 / .1563 | .0836 / .0836 / .1627 |
| RAW29 | .0700 / .0700 / .1552 | .0671 / .0671 / .1343 |
| C6 | .0384 / .0384 / .1380 | .0817 / .0817 / .1587 |
| C6+rangs | .0665 / .0665 / .1448 | .0728 / .0728 / .1600 |
| H8 | .1382 / .1382 / .1796 | .1086 / .1086 / .1487 |

h32 et h96 ont les mêmes étiquettes dans DEV et HELD pour ce banc ;
ils ne constituent pas deux confirmations indépendantes. La qualité
du descripteur dépend de la cible elle-même : identifier un générateur
chaotique et prédire une expansion locale sont des tâches distinctes.
Les neuf orientations et tous les modèles sont archivés, sans seuil
ajusté d'après ces observations.

## Conclusion

Le transfert mécanistique du gain local C6 de S75 n'est pas confirmé
par les portes de S76-A. Les rangs de témoins montrent une piste
descriptive mais pas une preuve supplémentaire indépendante. L'important
nouveau contre-exemple est l'écart entre le signe du témoin natif
MaxLyapunov et les vérités dynamiques : un changement de capteur peut
produire un positif systématique, et une dynamique à exposant
asymptotique négatif peut réellement amplifier les perturbations
sur des horizons finis. Il faut conserver les états C1/C4/C6 et
qualification C7/C8 distincts, sans transformer ce résultat en loi
universelle ni intégrer un nouveau détecteur à V3.2.5.

Audit de la sortie sérialisée sans réentraînement HELD : 366 têtes,
70 272 probabilités comparées exactement (écart max 0), gradient
KKT maximal 1.75e−13 ; recalcul indépendant des quatre gains
primaires et de 96 vérités de générateur / taux futurs. Les portes
sont toutes conservées avec leurs incertitudes. Les rejeux de
batteries et de prédictions sont documentés dans replay.json.
