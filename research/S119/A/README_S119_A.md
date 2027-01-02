# S119-A — Fast/Robust certifié hors du noyau spectral S118

**Deux généralisation mathématiques conditionnelles, pas deux lois physiques.** Des enveloppes Fast différentes suivies de Robust reproduisent exactement le catalogue cumulé dans 192/192 nouveaux mondes HELD, au plafond 50 % du coût déclaré. Mais le coût abstrait et le temps CPU ne coïncident pas toujours : dans le banc de convolution, Fast/Robust est légèrement plus lent que les Robust partiels au budget 50 %, malgré beaucoup moins d'unités théoriques et davantage de réponses complètes. Rien n'autorise un détecteur universel de régime ou une référence physique 4. V3.6.0 demeure intacte.

## 1. Deux enveloppes de nature différente

### G1 — Interpolation temporelle signée avec contrôle de dérivée (1 152 hypothèses)

Douze modes amortis pondérés, deux capteurs. Taux, fréquence, phase, amplitude, gain et dérives déclarés. Réponse avant dérive :

    x(t)=g A Σ_j w_j exp(−r_j t) cos(ν_j t+φ),   t=0,…,31.

Pour chaque mode, la dérivée seconde est la partie réelle de (−r_j+iν_j)² exp((−r_j+iν_j)t+iφ). Donc sur [a,b],

    |x''(t)| ≤ g A exp(−λ a) Σ_j w_j(r_j²+ν_j²) = M(a).

Pour l'interpolation linéaire L(t) entre x(a) et x(b), le reste satisfait |x(t)−L(t)|≤M(a)(t−a)(b−t)/2. C'est le reste classique de l'interpolation linéaire à deux nœuds : deux annulations, puis application répétée de Rolle à la différence moins un multiple de (t−a)(t−b). Une dérive affine du capteur a dérivée seconde nulle. L'enveloppe est recoupée avec la borne indépendante de l'amplitude |x(t)|≤gA e^(−λt). Les valeurs signées ne sont ni moyennées ni tronquées pour obtenir des exclusions. Une borne haute fréquence peut être large; ce n'est pas un changement de régime. Contrairement à S118, aucune troncature de modes spectraux: l'économie vient de l'évaluation de quelques nœuds temporels.

Alias exact de fréquence ω et ω+2π aux temps entiers : cos((ω+2π+.03j)t+φ)=cos((ω+.03j)t+φ). Une permutation amplitude/gain (.8×1.2 vs 1.2×.8) préserve aussi le signal. Écart maximal vérifié 8,89×10⁻¹⁶, les étiquettes instrumentales demeurent distinctes.

### G2 — Convolution spatiale signée, extrema de blocs (5 184 hypothèses)

Source gaussienne positive ou bipolaire signée sur grille finie, détecteur noyau Laplace, gain et dérives. Mesure x(q)=g A Σ_j w_j exp(−|q−z_j|/s), sur 32 positions. Il n'y a aucune pseudo-chronologie spatiale. Dans un bloc de sources [zmin,zmax], pour tout z_j du bloc,

    low(q)=exp(−max(|q−zmin|,|q−zmax|)/s),
    high(q)=exp(−distance(q,[zmin,zmax])/s).

P=Σ max(w_j,0), N=Σ max(−w_j,0). La contribution signée est enfermée dans [P low−N high, P high−N low]. Preuve par positivité du noyau et multiplication par poids signés, puis addition de bornes (orientation inversée pour les poids négatifs). Les signes ne sont jamais remplacés par une moyenne des poids. Même alias amplitude↔gain ici exactement égal à l'octet près des prédictions générées. Ces extrema donnent une enveloppe conditionnelle sans approximation de dimension.

Les deux enveloppes sont contrôlées exhaustivement sur toutes les coordonnées et tous les K pré-déclarés, tolérance flottante 10⁻¹⁰. La disjonction qualifiée entre prédiction enveloppante et intervalle observé élimine une hypothèse **seulement conditionnellement au générateur, catalogue et aux bornes**. Une intersection n'établit pas la faisabilité du modèle et de toutes contraintes conjointes; elle maintient l'hypothèse à vérifier. Le catalogue exhaustif Robust est oracle de calcul, pas de vérité physique hors catalogue.

## 2. Protocoles, vraie réserve et coût

Deux cohortes synthétiques séparées. Pour chaque générateur, 32 mondes DEV et 96 HELD disjoints (64 nominaux, 16 hors grille, 16 biais commun), tirés sans remise sur états latents, bruit borné ±.03, un monde = un groupe. Les trois niveaux micro/méso/macro sont temporels en G1, spatiaux en G2 ; vues locales et cumulées séparées. Aucun regroupement artificiel entre familles. Les candidats non-exclus et non testés restent incomplets.
Budget : opération abstraite par évaluation payée, 64 comparaisons plus exponentielles/cos, contrôle arithmétique des bornes spécifié dans protocole. Robust intégral coûte 958 464 unités G1, 12 718 080 G2. Plafonds identiques à 25 %, 50 %, 75 %. Fast paie son appel et le raffinement Robust entier, sans prétendre réutiliser gratuitement l'appel. Exact complet hors budget. Comparateurs Robust fixes stratifié et coût croissant, MC uniforme sans remise puis Robust. Monte-Carlo naïf réduit à ses visités compatibles est audité séparément et jamais traité comme certification. 
DEV sélectionne K et ordre avant HELD (excès d'étiquettes vs oracle, puis états puis coût), configuration et empreintes scellées avant première réserve. G1 K8 stratifié et G2 K16 stratifié aux trois plafonds. Ces choix concernent nos générateurs; ils ne valident pas la même troncature pour un autre modèle. Raffinement selon vue cumulée; vues locales relues rétrospectivement : ne pas les interpréter comme performances en temps causal.

## 3. Résultats signés et par question

Nombre total d'hypothèses excédentaires dans les ensembles conservateurs des 64 mondes nominaux de chaque famille, vue cumulée. Moins est mieux.

|Groupe|Budget|Fast/Robust|Robust coût fixe|Robust stratifié|MC conservateur|
|---|---:|---:|---:|---:|---:|
|G1|25 %|12 926|54 942|54 942|54 942|
|G1|50 %|0|36 620|36 620|36 622|
|G1|75 %|0|18 307|18 307|18 319|
|G2|25 %|2 166|181 695|248 666|248 629|
|G2|50 %|0|97 774|165 782|165 653|
|G2|75 %|0|48 922|82 894|82 681|

À budget 50 % et 75 %, Fast/Robust donne le même ensemble que l'oracle sur **tous les 192 mondes HELD**, et tous les non-exclus sont alors entièrement testés (pas seulement les étiquettes). Coût moyen nominal G1 298 130 (31,10 % complet), G2 2 920 473 (22,96 % complet). Une stratégie fixe ou MC respectant le même contrat conservateur s'abstient 64/64 à chacun des budgets : l'ensemble contient des non-examinés. À 25 % Fast G1 64/64 incomplets; G2 19/64 incomplets, 45 complètement résolus comme ensemble. Les comparateurs n'ont pas été contraints de consommer les unités restantes artificiellement; même plafond ne veut pas dire même coût consommé.

L'égalité à l'oracle ne signifie jamais l'identification de toutes les questions inverses :

|Question singleton exacte (sur 64)|G1|G2|
|---|---:|---:|
|Mécanisme M|64|64|
|λ / largeur source W|64|64|
|ω / largeur détecteur s|0|64|
|Phase / demi-support L|32|37|
|Gain g|29|31|
|Amplitude A|29|31|
|Nb de sources N|non applicable|32|
|Dérives c,d|64,64|64,64|
|Signe λ−.09 / W−s (descriptif)|64|64|

Le zéro pour l'identification de fréquence G1 résulte notamment de l'alias d'échantillonnage aux temps entiers; aucune optimisation de calcul ne rend cette fréquence identifiable. Les orientations ci-dessus sont des questions du modèle, non des diagnostics de stabilité ni un remplacement de TLog.

Gains signés appariés de cardinalité de projection (réduction/égalité/élargissement) G2 25 % Fast vs MC conservateur : mécanisme 62/2/0, largeur W 48/16/0, largeur détecteur s 48/16/0, signe W−s 45/19/0, gain 24/40/0, centre z0 53/11/0. Pour G1 25 %, les dix projections individuelles font toutes 0/64/0, malgré la réduction du volume des états : ensemble plus petit ne garantit pas une étiquette mieux résolue. Tous résultats signés et question par question dans les JSON.

### Témoins inférieurs/supérieurs pour chaque question

La projection supérieure porte sur les non-exclus; la projection inférieure sur les compatibles effectivement testés. Si une projection supérieure est singleton et a un témoin exact non vide, l'étiquette est logiquement identifiée dans le catalogue, **conditionnellement au contrat**, même si d'autres états restent non examinés. À budget 25 % G2 : 14 cas de mécanisme, 2 de N, 4 de dérive c, 4 de signe du changement de réponse, 8 de centre z0 satisfont cette condition malgré support incomplet. Ces cas sont journalisés séparément et ne changent pas le statut conservateur du logiciel : celui-ci s'abstient. G1 n'en produit aucun à ce budget.

À 50 % Fast, vues locales restent incomplètes malgré le succès du cumulé : G1 micro 64, méso60, macro27, micro+méso57/64 ; G2 chacune des quatre vues locales/intermédiaires 64/64. Ce n'est pas une amélioration prouvée en temps réel. Les coordonnées micro/méso/macro ne sont pas interchangeable sans qualification.

MC naïf à 50 % : G1 5/64 faux ensembles vides, singleton ω abusif 14 dont 9 faux, singleton gain abusif 9 dont 6 faux. G2 11/64 faux vides, singleton N abusif 11 dont 6 faux et gain abusif 15 dont 7 faux. Les méthodes conservatrices ne produisent aucune de ces exclusions. Ne jamais interpréter le sous-échantillon vide comme une réfutation du catalogue.

## 4. Misspécification et gain caché (A2)

Sur les 32 hors contrat par générateur, hors-grille λ=.06 / s=.35 et biais commun nominal déclaré dans protocole, les deux oracles rejettent 16/16 par type. Fast à50 % reproduit ces sorties. Ceci n'établit aucune capacité générale à rejeter toute misspécification. Un contre-exemple adversarial additionnel a été construit *après* le banc, nouveau protocole gelé avant tirage : 24 états nouveaux par générateur, A=g=.8, multiplicateur instrumental caché 2.25 appliqué au signal seul (affines conservés), même signal qu'A=g=1.2 et produit 1.44. L'alias est exact à 4,45×10⁻¹⁶ près. 
Sur les 48 cas, oracle et Fast compatible non vide 48/48; vrai état exclu 48/48; singlet amplitude faux ET gain faux 48/48. Un gain indépendant correctement mesuré, ±.03 autour de .8, rend le catalogue vide 48/48. Ni exactitude mathématique ni accélération ne sauvent une métrologie invalide. Ce sont des contre-exemples construits, pas une fréquence d'erreur physique réelle.

## 5. Vitesse mesurée séparément : coût déclaré ≠ CPU réel

8 premiers mondes nominaux HELD par famille, deux budgets (50/75 %), 3 répétitions, ordre aléatoire indépendant des méthodes/budgets/mondes, même calcul d'hypothèses payé, 1 thread BLAS. 480 exécutions LIVE : chaque prédiction payée est recalculée par le générateur (pas un accès à une table d'oracle); égalité des ensembles/états complets/coûts avec la référence de tables déterministe vérifiée (1 824 contrôles). Ordinateur x86_64 Linux, contexte cloud partagé, performance locale descriptive.

Médianes murales en ms (24 mesures par cellule) :

|Générateur|Plafond|Fast/Robust|Robust coût fixe|Robust stratifié|MC|Exact intégral|
|---|---:|---:|---:|---:|---:|---:|
|G1|50 %|4.242|6.025|6.189|6.303|11.102|
|G1|75 %|4.310|8.720|8.804|9.126|11.842|
|G2|50 %|57.453|54.410|54.245|55.483|118.828|
|G2|75 %|53.239|84.280|93.755|94.214|117.112|

G2 Fast sous budget 50 % est donc légèrement plus lent que les Robust partiels, contrairement à la seule comptabilité des opérations; il fournit pourtant un ensemble complet. Coût de planification/priorité mesuré séparément : Fast médiane .132/.134 ms G1, .606/.730 ms G2 aux deux budgets; les Robust fixes environ .022–.060 ms. Temps d'évaluation/priorité/filtrage/projection, temps CPU et muraux min/max, ordre d'exécution et setup bruts dans timing_raw.json. Les tables nécessaires à la vérification/oracle et à l'ordre des candidats sont pré-construites et chronométrées séparément, non incluses dans le hot path décrit ci-dessus ; leur setup varie 31.96–38.75ms G1 et 381.58–627.14ms G2, construction des paramètres/poids 1.31–2.07ms et 140.10–243.39ms. Il s'agit donc d'un test local **préparé**, non d'une promesse de coût end-to-end d'un simulateur nouveau. 
I4 planification = coût informatique de sélectionner le raffinement; aucune réalisation ou acquisition physique, aucun prix comparé. Les timings ne sont pas rejoués à l'octet (temps non déterministes); toutes décisions et bandes scientifiques le sont.

## 6. Vérification du monolithe actuel

Route réelle --inverse-catalog de V3.6.0 sur deux petits catalogues de quatre états (hors réserve). SHA256 4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a avant et après. Deux copies logiques des mêmes observations (coarse et robust), pas de double information/statistique ni de scheduler intégré. Pour G1 et G2 : complet conserve h0,h1 alias, AMBIGUOUS_FINITE_COMPATIBILITY_SET; partiel conserve h0,h1,h3 et aucun entièrement testé, ABSTAIN_INCOMPLETE_SUPPORT. MC 1 manque h0,h1 dans chaque cas. Physical_qualification et causal_inference NOT_ESTABLISHED. Vraie compatibilité de représentation, aucun changement d'architecture.

## 7. Rejeu, contrôles, limites
- 167 297 assertions G1 et 196 097 G2, toutes les enveloppes sur catalogue complet (deux familles, tous K), sous-ensembles et projections conservateurs.
- Audit indépendant G1 1 361, G2 5 393 assertions : reconstruction alternative par somme scalaire/derivée et convolution par produit-matrice/borne, tout catalogue et coût du raffinement de tous survivants, 192 mondes HELD répliqués à plafond50 %. Concordance coûts et ensembles.
- Addendum 96 assertions ; live timing 1 824 ; CLI 26. Total explicite 372 094; certains invariants sont redondants, aucun de ces contrôles n'est une réplication physique.
- Configurations DEV, résultats G1/G2, gain_bias.json rejoués exactement à l'octet. Les timings bruts sont séparés. Modèles externes synthétiques seulement, pas de source tierce ou données personnelles.
Recommandation : les enveloppes mathématiquement certifiées sont spécifiques au générateur; un accélérateur générique de priorisation est utile mais ses sorties ne peuvent jamais exclure une hypothèse sans borne. Si les entrées réelles ne disposent pas de ces bornes, garder le statut non exclu/indéterminé. Conserver les 29 estimateurs, C1–C8, propositions métrologiques distinctes et signes; aucune assimilation d'un paramètre construit à la dimension d'origine.
Reproduction (Python 3.12.16, NumPy 2.3.5; TLOG_V360 peut pointer vers le fichier gelé) :

    python bench.py --mode dev
    sha256sum -c DEV_FROZEN.sha256
    python bench.py --mode held
    python gain_bias.py
    python audit.py
    python cli_witness.py
    python timing.py  # nouvelle mesure non déterministe, ne pas écraser la preuve publiée
    sha256sum -c SHA256SUMS

Le monolithe n'est pas un des générateurs; le moteur et la théorie originaux ne changent pas.
