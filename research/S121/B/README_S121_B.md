# S121-B — Atlas spatio-temporel et fréquentiel : C1 à C10 et axes distincts

Ce banc est une **expérience synthétique**, pas une validation physique universelle. Nous n'imposons pas de partition exclusive des classes : une même réalité peut présenter plusieurs propriétés. Nous distinguons les axes de mesure (temps, coordonnée spatiale, fréquence), les rôles de témoins et les mécanismes simulés.

## Contrat de l'observation

20 groupes indépendants (10 DEV, dont 3 réservés au choix CAL, et 10 HELD) ; chaque groupe porte 11 mondes appariés. Deux flux temporels X/Y (192 points au pas de simulation 1), un flux spatial V (192 positions sur une ligne métrique au pas 1), un graphe physique indépendant de ces positions, et un flux fréquentiel de 97 bins (FFT de X déjà observé, en cycles/pas). Les trois axes ne sont jamais concaténés et les bins ne sont pas considérés comme de nouvelles acquisitions indépendantes.

Les mesures courtes, intermédiaires, longues s=48,96,192 sont évaluées en temps et espace. En fréquence, 48/96 sont admissibles mais la fenêtre 192 n'existe pas : refus sans remplissage. Les 29 estimateurs F3 du moteur V3.6.1 sont calculés sur les deux séries temporelles avec axe déclaré. Sur les vecteurs spatial et fréquentiel, les mêmes 29 calculs sont demandés **uniquement comme témoins de dépendance à la représentation**, avec order=unordered et qualification temporelle refusée; la comparaison se fait à ordre de coordonnée connu. Le code n'introduit pas ces champs non temporels dans le modèle de 29 champs temporels. Le BASE multi-axes utilise des descripteurs simples de signal, géométrie de coordonnée et propriétés fréquentielles ; lag et pente temporelle sont réservés à l'axe temporel. Il ne suppose pas que l'espace ou la fréquence soit un temps. Le calcul FFT utilise le flux complet : il s'agit d'un diagnostic, jamais d'un pronostic anticipé.

Les mécanismes contrôlés :

- C1 : marche avec dérive non confinée du générateur contre trajectoire de rotation bornée; pas d'inférence de confinement asymptotique à partir d'une trace finie.
- C2 : processus rugueux alternatif borné (AR transformé), équivalence de dimension non supposée. Les distributions et le spectre peuvent changer conjointement.
- C3 : graphe cycle + arêtes de pas 7, distinct du cycle, même coordonnée et mêmes valeurs des trois axes. Sa topologie est différente, invisiblement pour les observations brutes seules.
- C4 : réponse exponentielle lente (.025) ou rapide (.12) après impulsion connue; cette relaxation n'est pas une preuve de ralentissement critique près d'une bifurcation.
- C5 : couplage quadratique X²Z, contrôle Z de signe opposé, même bruit de réponse. Le monde MIX combine C2,C4,C5.
- C6 : carte logistique r=4 à exposant théorique ln2 presque sûrement et rotation non chaotique qui ont le même marginal invariant arcsine sous phase initiale uniforme. La propriété « chaotique » est connue **du simulateur**, non certifiée par F3; une trajectoire finie ne réalise pas nécessairement exactement le marginal invariant.
- C7 nul stationnaire de référence et permutation en tant que témoin d'ordre (non un modèle nul physique universel), C8 alias, C9 étalon affine connu, C10 acquisition complémentaire indépendante (graphe et références latentes simulées). Les deux derniers sont des rôles candidats et pas des nouvelles classes historiques validées.

Les mondes I4/I6 reproduisent les observations C4/C6, mais le mécanisme latent est le même que N pour la réponse ou la rotation. C3/N partagent exactement les mêmes valeurs observées (la topologie n'est accessible que par une acquisition de graphe). CAL représente un changement d'unité/gain+offset sans changement de mécanisme. Un seuil de classification appliqué uniquement aux observations ne distingue jamais ces couples.

Le BASE et les 15 combinaisons des familles C2/C3/C5/C6, ainsi que chacun des 29 champs historiques, sont comparés en CAL avant toute sélection HELD, avec les mêmes observations. Chaque classe C1–C6 est une étiquette binaire séparée. C10 apporte un coût supplémentaire : 576 mesures de référence simulées indépendamment de l'instrument principal et un relevé de 192/384 arêtes. C10 n'est jamais sélectionné dans le duel à budget égal. Il faut distinguer ce type d'acquisition d'un descripteur FFT, déterministe de X et d'un coût de calcul seulement.



## Bilan métrologique : les axes ont des réponses propres

220 mondes, 70 180 slots atlas, 3 480 slots de permutation, 1 000 batteries distinctes. Les 60 tests des couples alias sur toutes les coordonnées passent : aucune mesure numérique des 29 champs, ni statistique du BASE, ne permet de distinguer N/C3, C4/I4 et C6/I6 à partir des observations seules. Les deux préconditions de coordination spatiale/fréquentielle sont vérifiées dans les 20 groupes : réordonner les lignes par leur coordonnée déclarée restitue exactement la forme initiale, ce qui serait impossible sans ces métadonnées. 20 interventions C5 appariées donnent la différence .8 Z connue ; ce n'est pas une preuve causale sur un jeu inconnu.

Le graphe cycle a 192 arêtes, degré 2 et gap spectral 0,001070825 ; C3 ajoute les arêtes de pas 7, 384 arêtes, degré 4 et gap 0,053316866. La coordonnée et les mesures V restent exactement identiques. C'est une démonstration précise de non-identifiabilité de la connectivité à partir d'un champ de valeurs sans l'information d'arête, et elle ne dépend pas de la puissance de calcul.

C6/N : la réversion temporelle conserve le multiensemble et le module DFT à un résidu maximal 1,42×10⁻¹⁴. Sur 10 groupes HELD par mécanisme et 29 champs par flux inversé, 120 slots numériques résolus changent pour N et 99 pour C6 malgré cette invariance du spectre d'amplitude. La permutation arbitraire donne respectivement 253 et 247 variations résolues. Ces différences disent quelque chose sur le rôle de l'ordre dans la mesure, mais pas directement sur le chaos. En fréquence, une magnitude seule perd la phase ; symétrie et inversion sont des alias possibles.

C9 : l'étalon affine connu (gain 2, offset 3) est inversé avec un écart maximal 2,22×10⁻¹⁶. Pourtant, pour X observé avant correction et normalisation F3, 88 slots numériques changent au-dessus du plancher 32 ULP (43 baisses/45 hausses) alors que le mécanisme physique ne change pas. Y/V restent invariants sur les slots disponibles ; les différences de X et FFT peuvent provenir de l'arrondi/conditionnement ou de la sensibilité algorithmique, et nécessitent une qualification métrologique stricte. Le seuil 32 ULP ne certifie pas une résolution d'instrument. Ne pas corriger les valeurs brutes silencieusement, ni convertir les changements en régime physique.

Identités F3 historiques : en temps, Hurst=2−DFA_Dim 679/679 conjointement disponibles (1 refus), SpectralBruteInfo=(5−SpectralBeta)/2 680/680, SpectralDimension=BruteInfo 70/70 conjointement disponibles (610 refus) : résidu 0. Toutes les identités vérifiées sur les autres axes restent exactes numériquement, mais ne deviennent pas pour autant des relations dynamiques physiques. Les masques restent essentiels.

### Réponses par axe, exemples appariés au témoin N

| Monde | X temporel hausses/baisses | Y temporel hausses/baisses | V spatial hausses/baisses | F fréquentiel hausses/baisses |
|---|---:|---:|---:|---:|
| C1 | 417/336 | 0/0 | 0/0 | 346/144 |
| C2 | 455/313 | 0/0 | 0/0 | 355/135 |
| C3 | 0/0 | 0/0 | 0/0 | 0/0 |
| C4 | 0/0 | 285/416 | 0/0 | 0/0 |
| C5 | 0/0 | 398/326 | 0/0 | 0/0 |
| C6 | 422/329 | 0/0 | 0/0 | 357/133 |
| MIX | 455/313 | 405/328 | 0/0 | 355/135 |
| I4 | 0/0 | 285/416 | 0/0 | 0/0 |
| I6 | 422/329 | 0/0 | 0/0 | 357/133 |
| CAL | 45/43 | 0/0 | 0/0 | 70/72 |


Toutes les 29 entrées, par famille/axe/budget et statut, sont dans le JSON. Les refus, identités et changements catégoriels restent séparés. Ce ne sont que des comptages descriptifs, non des tests indépendants ni des preuves de complémentarité. La concentration des changements dépend du flux réellement modifié, et les alias I4/I6 reproduisent exactement les mêmes comptages que les mécanismes C4/C6. Les autres axes n'ont pas à reproduire la même réaction : la topologie C3 est invisible aux valeurs, seule l'acquisition d'arêtes expose la différence. La fréquence F change quand elle dérive d'un X changé, sans fournir pour autant de nouvelle information indépendante du signal source.

## Comparaison prédictive multi-étiquettes

Brier HELD, moins est meilleur. La variante des 15 sous-ensembles familiaux ou 29 ajouts individuels est choisie uniquement sur CAL (à l'intérieur DEV), puis réapprise sur DEV entier. Le comparateur C10_EXTRA est hors budget égal. Les valeurs extrêmes de Brier proches de zéro indiquent seulement que le monde est rendu facile par le contraste choisi dans ce générateur.

| Label | Modèle | BASE | +29 temporels | C10_EXTRA | Variante sélectionnée CAL : Brier HELD |
|---|---|---:|---:|---:|---:|
| C1 | ET | 0.000102 | 0.000124 | 0.000026 | C3 : 0.000038 |
| C1 | LR | 0.000146 | 0.000059 | 0.000072 | C2+C3+C5 : 0.000054 |
| C2 | ET | 0.007040 | 0.002821 | 0.007436 | IND_MFA_Dim : 0.011713 |
| C2 | LR | 0.005442 | 0.000806 | 0.004175 | C2+C3+C5 : 0.001110 |
| C3 | ET | 0.045539 | 0.045635 | 0.045545 | IND_Higuchi : 0.045522 |
| C3 | LR | 0.052535 | 0.049063 | 0.051101 | C2+C3 : 0.049509 |
| C4 | ET | 0.045841 | 0.046767 | 0.000344 | IND_MaxLyapunov : 0.045908 |
| C4 | LR | 0.056639 | 0.050689 | 0.000369 | IND_Katz : 0.053466 |
| C5 | ET | 0.000063 | 0.000290 | 0.000037 | BASE : 0.000063 |
| C5 | LR | 0.000075 | 0.000094 | 0.000012 | IND_Sevcik : 0.000075 |
| C6 | ET | 0.046283 | 0.045523 | 0.005140 | IND_PCAIntrinsic95 : 0.046493 |
| C6 | LR | 0.059332 | 0.049260 | 0.028535 | C2+C6 : 0.048089 |


Sur une paire d'alias physique/instrument, le Brier d'une observation ne peut être inférieur à 1/22≈0,04545 sur les 11 mondes si tous les autres sont parfaitement classés. Le modèle BASE ET C3 atteint cette borne, et l'ajout des 29 ne résout rien. Pour C4 et C6, l'ajout du témoin de référence latente idéal à coût supérieur réduit fortement le Brier ET (C4 0,0458→0,0003; C6 0,0463→0,0051), mais cela ne démontre ni un gain terrain ni un meilleur capteur sous coût total égal.

**Contre-exemple métrologique supplémentaire, post-résultat, sans retuning :** C10_EXTRA n'améliore pas C3 avec ExtraTrees malgré la mesure d'arêtes parfaitement discriminante. Pourquoi ? Dans DEV, les cinq variables numériques du graphe (degré min/max, arêtes, gap spectral et longueur totale des arêtes) prennent deux niveaux, dont le niveau alternatif est présent 10 fois sur 110 seulement. L'IQR vaut exactement zéro sous cette distribution rare ; la garde de dispersion IQR sur DEV écarte l'ensemble de ces colonnes informatives. Le diagnostic séparé vérifie le fait sur les données effectivement utilisées. La règle connue par construction « degré=4 » rend 110/110 labels C3 HELD corrects, mais n'est pas un modèle sélectionné ou un résultat confirmatoire : elle illustre la perte due à cette garde, pas une nouvelle recette universelle. Une future expérience devrait traiter la disponibilité discrète et les niveaux rares séparément des plateaux numériques sans modifier silencieusement la garde actuelle.

Le C5 simple est déjà très bien distingué par le contrôle déclaré X²Z et le générateur où il constitue l'effet injecté; aucun gain général de la batterie n'est démontré. MIX possède simultanément C2, C4 et C5, ce qui montre que la chaîne de classes non exclusive est nécessaire ici. C6 est chaotique uniquement par la connaissance du modèle générateur; la bonne reconnaissance du signal logistique observé ne permet toujours pas de séparer I6, ni de conclure que d=4 est un seuil.

## Rejeu et audit

Les scripts prennent le monolithe V3.6.1 figé et le helper S116-D, identifiés dans le JSON. Aucun fichier tiers n'est intégré. Le NPZ synthétique conserve les signaux X,Y,V,Z et références latentes par monde, avec empreinte dans l'audit. Exemple :

```sh
python run.py --core TLog_V3_6_1_Universel_Candidate.py --s116-code /chemin/S116/D/run.py --output result_replay.json --private-output derived.json --raw-output raw.npz
python audit.py --result result_replay.json --derived derived.json --raw raw.npz --core TLog_V3_6_1_Universel_Candidate.py --output audit_replay.json
python diagnostic.py --derived derived.json --output diagnostic_replay.json
```

L'audit externe au calcul réévalue à partir du NPZ les alias exacts, la correction d'étalon, la récurrence logistique, le couplage et les métriques du graphe (spectre du Laplacien calculé indépendamment), 3 190 agrégats de réactions et 696 champs F3 via l'entrée réelle, dont 348 refus de qualification temporelle sur axes spatial/fréquentiel. Le diagnostic IQR est un contrôle post-résultat, les prédictions originales ne sont pas modifiées. Ni certification d'une nouvelle classe universelle, ni modification du moteur ou validation de la référence4.

Deux exécutions intégrales produisent exactement les mêmes octets pour le rapport JSON, les dérivés et le NPZ brut synthétique. L'audit et le diagnostic sont également rejoués à l'octet près. Le premier lancement du diagnostic post-résultat a refusé de sérialiser un booléen NumPy ; conversion booléenne native uniquement, sans modification des valeurs ou du résultat prédictif.
