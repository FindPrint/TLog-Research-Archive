# S85 — Linéarité, non-linéarité et régimes mixtes : structure des estimateurs

**Recherche exploratoire, aucune validation physique universelle.** 29 décembre 2026. Auteur du projet : FindPrint (TagPrint). [V3.3.0 candidate autonome](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s83-controlled-detrending-v33-evidence/TLog_V3_3_0_Universel_Candidate.py) gelée, SHA-256 `84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3`. V3.2.5 historique active et textes H4/H8 originaux préservés.

Distinguer la structure dynamique, la réponse à l'intervention et la transduction du capteur. C1–C6 peuvent coexister; C7 et C8 qualifient les nuls et l'observabilité. La [carte de lecture](../../docs/s85/CARTE_LECTURE_C1_C8.md) explicite les variantes linéaires, non linéaires et mixtes sans imposer une séquence ou modifier la théorie.

Les quatre protocoles A–D, leurs ajustements DEV/CAL et engagements source ont été enregistrés dans une sauvegarde privée, relus et comparés à l'octet près avant GO le 29 décembre à 13:52 UTC. Aucune modification des critères après les réserves.

## Bilan

| Volet | Critères | Conclusion |
|---|---:|---|
| A — dynamique, intervention et capteur | 15/33 | Gain local pour identifier un capteur non linéaire, non la dynamique universelle ou la réponse. |
| B — organisation des estimateurs sans labels | 2/6 | Regroupement agrégé stable mais dépendant du support; pas de gain de prédiction. |
| C — trajectoires, transitions et coexistences | 1/7 | Seul l'alias opposé exact réussit; pas de gain général H8/29. |
| D — réponse réelle en bassin | 2/3 | Lois puissance et quadratique meilleures localement, logarithme perdant; D non estimable. |
| E — témoins analytiques | Identités rationnelles exactes | Un changement de coordonnées ou un capteur peut modifier l'apparence de la linéarité et du confinement. |

## A. Trois non-linéarités, trois questions distinctes

96 DEV, 128 CAL, 128 groupes réservés de nouvelles familles; factoriel 2×2×2. Deux capteurs redondants ou complémentaires, même coût de 128/256/384 valeurs. F3 réel sur les 29 champs, H4/H8 et 23 familles typées; pas de backend natif dans ce banc. Les neuf directions du banc A transfèrent un diagnostic statique entre préfixes, pas une transition future.

| Cible | Brier simple redondant → +29/C8 | Brier simple complémentaire → +29/C8 |
|---|---|---|
| Dynamique | .20765 → .23567 | .20369 → .24078 |
| Réponse à l'intervention | .31125 → .33313 | .28273 → .30658 |
| Capteur | .06751 → .06853 | .05690 → .02942 |

Sur capteur complémentaire, réduction 48,29 % et 7→3 erreurs; à +29, complémentaire par rapport à redondant réduit le Brier 57,06 %. Cela qualifie le capteur dans ce banc, pas la classe physique. Aucun gain comparable sur dynamique ou intervention. 15/33 critères (dont des conditions d'erreur et d'abstention), aucun résultat général. Même observation exacte sous transformation y=x+x³ dans deux mondes; redondants et 29 champs identiques sur les trois supports, mais accès direct à un état physiquement défini différent (RMS 0,05926). L'alias peut concerner plusieurs facteurs à la fois. Les 7 020 scores et 2 340 seuils sont audités, 54 666 assertions et 8 groupes régénérés exactement.

## B. Organisation réellement apprise sans étiquettes

110 groupes DEV, trois supports et trois vues (990 batteries), puis réserve indépendante. Les distances de rang définissent la partition des 28 champs numériques; le champ catégoriel n'est pas fusionné dans une distance dimensionnelle. Huit groupes numériques plus un singleton catégoriel, donc neuf groupes au total. La silhouette choisit k=8 à la borne supérieure de la grille 3–8 : cela ne justifie pas numériquement huit classes théoriques. Similarité ARI médiane DEV bootstrap 0,727 et HELD 0,857, contre 0,064 au 95e centile du placebo. Cette organisation agrégée n'est pas un invariant : cadence modifiée ARI 0,262 DEV / 0,236 HELD; brut HELD 0,353. La dimension spectrale conditionnelle est disponible sur 63/990 DEV et 20/990 HELD; les distances codées 1 faute de 30 paires ne démontrent pas une indépendance. Les deux redondances Hurst=2−DFA_Dim et SpectralDimensionBruteInfo=(5−β)/2 réapparaissent exactement 990/990 DEV et HELD. Il est donc essentiel de distinguer la parenté algébrique des similitudes informatives.

Prédiction : Brier cluster 0,31087 vs simple 0,27370; gain apparié conservatif IC [−0,07119;−0,00285], négatif. 29 champs .31328, H4 .30579, H8 projection .32069. 40/99 partitions placebos sont aussi bonnes ou meilleures. G1 (structure agrégée) et G6 (masques/comparaison instrument descriptive) réussissent; aucun avantage prédictif ni classe physique nouvelle. Une partition de **mesures** peut refléter les instruments, et n'est pas une taxonomie des systèmes.

## C. Passages non linéaires, coexistences et horizons

96 groupes HELD et 64 nuls. 24/96 chaos confinés au macro, 48/96 combinaisons de canaux linéaires/non linéaires. Les trajectoires et leurs transitions directes, contournements et retours sont conservées. La prédiction utilise seulement les observations autorisées aux origines, sans vérité future. Brier simple → 29 au méso pour dynamique non linéaire .142448→.202035; transition micro→macro .199628→.228698→.247568 avec produits H8; chaos meso→macro .076931→.096997. Les cinq portes d'efficacité échouent; nuls 4/64, borne Wilson supérieure .14997, échoue. L'alias exact de douze paires aux futurs opposés confirme une limite d'identifiabilité. 57 072 champs, 26 688 probabilités comparées à une recalcule indépendante (écart maximal 5,55e−16), 278 scores et 64 rangs nuls. H4 et +29 sont numériquement équivalents dans cette représentation; C1 H8 reste une proxy protégée dans la baseline, donc son retrait complet n’est pas testé. Les relations observées ne certifient ni un ordre H8 ni une causalité.

## D. Réponse non linéaire réelle sous contrôle de Froude

Yacht Hydrodynamics, données expérimentales [UCI DOI 10.24432/C5XG7R](https://doi.org/10.24432/C5XG7R), 22 carènes ×14 niveaux Froude. 14 DEV/8 carènes entières HELD, 112 mesures réservées; réponse de résistance résiduaire adimensionnelle. Modèles gelés avec même budget d'observation. Sur réserve MAE linéaire 7,28864; log 8,62659 (−18,36 %); puissance p=5 2,34565 (+67,82 %); quadratique 3,39364 (+53,44 %). Les deux dernières améliorent 8/8 géométries, p ajustées .0234375. Le p=5 se situe à la frontière de la grille DEV; ne pas le transformer en constante physique ni déplacer la grille après test. L'ancrage à 4 niveaux bas laisse 10 autres niveaux au test, erreurs linéaire 11,0414, logarithme 12,1312, puissance 3,22768, quadratique 3,82998. Les sous-plages désignent le contrôle Froude, non une échelle spatiale ou une chronologie.

**Cette source démontre une utilité locale d'une représentation de réponse non linéaire, pas une dynamique chaotique, ni une dimension D.** Froude est un contrôle adimensionnel, pas le rapport de longueur du flot de calibration TLog. Les mesures indépendantes de D et de couplage positif brut nécessaires manquent. Les 29 champs des deux moteurs sont refusés à 14 niveaux, sans fabriquer de points ou mélanger les géométries. Données brutes non redistribuées, CC BY 4.0, source exacte et recettes disponibles. 40/40 assertions, quatre rejeux à l'octet près.

## E. Limites mathématiques

Un état physique linéaire x(t+1)=x(t)/2 observé via h(x)=x+x³ donne une récurrence non affine en y. La même observation correspond exactement à une dynamique non affine en y avec capteur identité. Deux capteurs inconnus n'identifient toujours pas nécessairement la coordonnée physique. Une perturbation additive dont la seconde différence est zéro en x a seconde différence 15/4 en y. Une dynamique x²+u peut répondre affinement à l'entrée u. Le système x(t+1)=2x(t) diverge, mais y=x/(1+x) est confiné vers 1. Le facteur de dérivée du capteur modifie aussi l'expansion finie; les calculs sont exacts. Une dimension/structure estimée est donc conditionnée par le contrat d'observation, indépendamment du nom de la classe.

## Décision

S85 apporte une distinction instrument/dynamique/interaction, un regroupement agrégé des estimateurs qui demande réplication métrologique, et une réponse non linéaire locale sur données expérimentales nouvelles. Les gains de ce dernier volet ne démontrent pas TLog ou la référence 4. Aucun ordre linéaire entre classes ni nouveau moteur validé. Conserver V3.3.0 et les hypothèses d'origine; ne pas automatiser une partition issue du seul banc. Priorité : qualification instrumentale indépendante, stabilité des familles sur transformations admissibles, comparaison non supervisée aux placebos et validation de la structure sur des données de groupes indépendants. 

[Archives et contrôles](ASSETS.md) · [Carte C1–C8](../../docs/s85/CARTE_LECTURE_C1_C8.md) · [A](A_factorial/README_S85_A.md) · [B](B_unsupervised/REPORT.md) · [C](C_pathways/REPORT.md) · [D](D_physical/REPORT.md) · [E](E_analytic/REPORT.md).
