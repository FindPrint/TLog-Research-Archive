# S74-A — falsification factorielle des rôles C1 à C7
**Campagne synthétique prospective, aucun changement de théorie ou monolithe.** Source publique V3.2.5 exacte e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc. Aucune reproduction ni redistribution du document privé. Protocole et code gelés AVANT DEV; mise au point DEV uniquement vérification, aucun ajustement des seuils. Fit/calibration/bibliothèque nulle scellés avant HELD : FIT.json SHA add06788de965a06a129a31fc706490dcdcdef51fd3226c38544f342eff66a0a, NULL_LIBRARY.json SHA197845f407d134b6acdf260015dfcfec6dcbf55db4436e952fc73cf932b1a51a, 370 entrées pré-HELD. Le checkpoint durable a été relu octet à octet et confirmé avant toute réserve. 

## 1. Séparer les grandeurs avant de classer
610 groupes indépendants (112 TRAIN,141 CAL,117 bibliothèque de référence,240 HELD), 1344 observations-branche/bruit et 4032 fiches de batterie (3660 calculs distincts; branches modulo partagent les mêmes mesures et batteries, pas preuve indépendante). 116928 objets champ archivés, 560 observations HELD sur 240 groupes. Neuf croisements fenêtres passées/futures 64/128/256. Les deux niveaux de bruit d'observation (.01/.25) et les q1/q3 sources sont factorizés; le bruit instrument ne définit pas un régime physique ni la complexité une dimension du scalaire.

Quatre lois de retour linéaires à innovations bornées : a=.55 ou .97, changement futur de l'offset absent ou présent (2×2). La même innovation sous perturbation donne exactement δ_k=δ0 a^k. Le retour lent est indépendant d'une modification de l'offset, qui ne change ni a ni son signe de stabilité. Le franchissement de frontière paramétrique est un mécanisme construit (offset exogène), pas preuve générale d'une bifurcation critique. Les lois sans changement et avec changement ont la même loi préfixe lorsque a est identique : le prochain changement prévu n'est pas universellement observable. IID uniforme borné et périodique alterné sont témoins de bruit/structure; marche symétrique unbounded support réservée hors ajustement. 
Le contre-exemple central : branche map bornée u→b u mod1 et lift non borné x→b x, même observable modulo exact (initiale rationnelle à chiffres indépendants; continuation mathématique, **aucune reconstruction du lift par le scalaire replié**). Les deux mécanismes ont taux tangent positif ln b dans le modèle (b2 TRAIN/CAL, b3 HELD). Seule la branche compacte possède chaos à branches uniformes selon définition déclarée. Donc exponent positif ≠ échappement et exponent positif ≠ chaos compact; rugosité observée ≠ bornage. Les sorties de deux branches (les deux niveaux de bruit) sont exactement identiques, mais leurs étiquettes bornage/chaos compact sont opposées. Toute classification de ces deux faits à préfixe égal est limitée à exactitude .5 et Brier≥.25 sur paires équilibrées. Un supplément d'observation du lift serait une expérience distincte, pas une information calculée à partir du modulo.

Sept labels multivalués : bornage, niveau de bruit, événement frontière dans futur, lenteur retour si applicable, nombre de sources q3, signe tangent déterministe si applicable, chaos compact. C7-nul n'est **pas** un huitième état. Dans HELD les 560 lignes par horizon ont 440 bornées, 280 bruit fort/q3, 14/28/80 événements selon horizon, 120 lentes parmi 240 applicables, 160 tangentes positives parmi 400 applicables, 80 chaos compact (40 groupes alias ×2 niveaux). Cibles non applicables demeurent absentes (pas zéro). Les étiquettes sont corrélées, Brier moyen préfixé n'est pas un nombre de dimensions indépendantes; scores par axe séparés.

## 2. H4, H5 et H7 : renommer ne change pas l'information
H4 historique : 7/5/6/11. H5 harmonisé : les **mêmes** champs et poids dans quatre blocs numériques, C4 appelé témoins dynamiques, C5 modèles nuls transversaux. H7 littéral : oldC1→C2 rugosité, oldC2→C3 géométrie/transition, oldC3→C5 complexité, oldC4→C6 témoins dynamiques; C1 bornage/extent et C4 lenteur/réponse demandent d'autres observables, C7 qualification transversale. Le nom d'un bloc n'établit pas sa vérité physique. **Exactement les mêmes prédictions H4=H5_LITERAL=H7_LITERAL, neuf grilles et tous groupes; H5_NULL=H7_NULL exactes.** Aucun changement de dimension/mesure. 
Expérience H7_GROUP_PROBE : vrais nouveaux descripteurs (extent mesuré min/max/échelle, réponse d'une perturbation) plus mêmes 25 numériques uniques, mêmes masques/catégorie. Comparateur PROBE_ALL_UNGROUPED exactement les mêmes valeurs et somme quadratique totale de poids1 sur 4+7+25 colonnes. H7_TYPED_PROBE est séparément une représentation exploratoire MaxLyapunov seul dans groupe chaos, autres témoins réorganisés : 5 courbe, géométrie oldC2+LB, complexité reste 25 uniques, chaos MaxLyapunov; C1 extent/C4 response maintenus. Ce n'est PAS H7 littéral ni validation d'une réassignation. Trois alias numériques Hurst et deux dimensions spectrales dérivées séparées; catégorie SpectralRegime et masks à part. Les 29 champs sont évalués individuellement en valeurs/statuts/rangs, les ajouts/retraits des groupes sont descriptifs.
21 variantes ×9=189 modèles multi-sorties, Ridge df6 par sortie qualifiée, standardisation TRAIN seule, écart type sous résolution refusé. Les 4 essais préfixés, mêmes entrées au sein des comparaisons de représentation; intervention de sonde au bras acquisition à même **nombre de valeurs** (coût réel d'une perturbation non modélisé). Pas de moyenne inter-unités ni ancre arbitrairement interprétée.

## 3. Réponse réelle, mais instrument de mesure limité
Sur les fenêtres passées, une perturbation +.04 d'une source est observée avec huit mesures additionnelles (mêmes innovations), ou huit mesures dupliquées sans perturbation. Delta connu par simulation, bruit identique en loi; calcul du slope log de différence seulement si ≥4 points |delta mesuré|>.02 et même signe. La pente est finie, n'est pas l'authentique λ si support inadéquat. 

| Retour | Taux théorique ln(a) | Vues HELD faible bruit : qualifiées | Médiane pente mesurée |
|---|---:|---:|---:|
| Rapide | −.597837 | 14/120 | −.077033 |
| Lent | −.030459 | 90/120 | −.014199 |
| Rapide + frontière | −.597837 | 5/60 | −.076170 |
| Lent + frontière | −.030459 | 49/60 | −.018912 |

Bruit fort : 1/120 rapide et 1/120 lent seulement; les deux familles avec frontière 0/60 chacune. Le retour rapide descend sous résolution, sélectionnant des points/bruits atypiques; le qualificatif ne certifie pas le taux physique. Le périodique exogène ne donne aucun slope qualifié, l'IID a un cas sur bruit fort, la marche transfert à bruit faible 39/60 avec pente médiane proche zéro, bien que le modèle ne soit pas confiné. Ces taux concernent des vues répétées, pas des échantillons indépendants. La sonde réduit localement Brier de lenteur .184126→.169521, mais dégrade la moyenne (notamment bruit et tangent); ce résultat secondaire n'a pas de porte d'adoption à lui seul. La mesure de réponse est bien différente de la rugosité ou d'une dimension; elle exige un stimulus réellement documenté et qualification.

## 4. Métriques préfixées : aucune adoption
Brier moyen par axes définis, puis bruit/branche, puis groupes et neuf grilles. Résultats représentatifs :
| Modèle | Brier |
|---|---:|
| SIMPLE_DUP | .110793 |
| SIMPLE_PROBE | .120711 |
| META (masques/catégorie) | .112073 |
| ALL25 | .113476 |
| H4/H5/H7 littéraux | .113610 |
| H5_NULL/H7_NULL | .144846 |
| PROBE_ALL_UNGROUPED | .136769 |
| H7_GROUP_PROBE | .136693 |
| H7_TYPED_PROBE | .135696 |

| Duel primaire | gain absolu | IC95 groupe | Holm | verdict score |
|---|---:|---|---:|---|
| sonde vs duplicate | −.009918 | [−.011203,−.008587] |1|échec|
| H7 pondéré vs mêmes entrées non groupées | +.0000756 | [−.0000163,.0001746] |1|échec|
| H5/H7 nul comme features vs littéral | −.031236 | [−.033220,−.029304] |1|échec|
| H7 typed chaos-only vs littéral pondéré | +.000997 | [.000677,.001312] |5.88e−8|échec|

0/4 : le dernier gain, même détectable, est sous .005 préenregistré. La méthode de poids est une représentation, pas information additionnelle. L'ajout de rangs nuls augmente ici l'erreur; le rôle d'un test de qualification reste distinct d'une caractéristique prédictive. Le gain passage sur 7 vérités ne valide pas une partition de classes physiques. Score des modèles H4/H5/H7 exactement identique lorsque seuls noms changent.

## 5. Qualification nulle et impossibilité du diagnostic compact
117 groupes nuls CAL (39 IID,39 rapide,39 lent), maximum score chaos compact sur grilles/bruits, p rang 1/118. HELD 40 par chacune de ces familles et 40 paires modulo. 
| Modèle | IID faux | rapide faux | lent faux | compact power = lift FPR |
|---|---:|---:|---:|---:|
| SIMPLE_DUP | 6/40 |0/40|0/40|14/40|
| SIMPLE_PROBE | 3/40 |0/40|0/40|22/40|
| H4/H5/H7 identiques |5/40|0/40|0/40|14/40|
| H5/H7_NULL |0/40|6/40|1/40|4/40|
| H7_GROUP_PROBE |1/40|1/40|0/40|5/40|
| H7_TYPED_PROBE |1/40|0/40|0/40|3/40|

La puissance ≥.5 pour le chaos compact et lift FPR≤.05 sont **incompatibles par identité des observations**, indépendamment de la statistique. Ne pas optimiser ce critère impossible comme si un estimateur miracle pouvait révéler le lift. Brier alias H4 sur bornage et chaos compact = .35049 (≥.25); signe tangent positif (même des deux côtés) .12451. Les rôles ne doivent pas être des états forcés. Les familles nulles ne sont pas toutes validées à 5%; aucun détecteur adopté.

Bibliothèque séparée de 117 groupes (39 chacune IID uniforme, linéaire rapide, périodique), deux bruits normés et 3 fenêtres même n/m/tau. Les 29 champs voient les six références en parallèle, chacun son propre rang (médiane leave-one-out absolue, rareté catégorie à part, disponibilité à part), p≥1/40. 1680 fiches HELD de rang ×6×29=292320 objets, y compris les paires et indisponibilités. Pas de sélection du nul par label caché, q alterné et données non appariées conditionnellement à toutes nuisances; p-values descriptives, pas loi universelle. Non-rejet n'est pas vérité et rejet n'est pas chaos. Les modèles rangs nuls échouent gain : garder la qualification séparée plutôt que la forcer dans une dimension ou un régime.

## 6. Intégrité / reproduction
Audit indépendant 48 464 assertions : 4642 hashes, 28224 contrôles de labels, 15024 vérifications de récurrence perturbée, 124 paires exactes bruit/alias sur tous rôles, 348 rangs nuls bruteforce, 189 scores. Réexécution **de tous les 189 fits** sur TRAIN/CAL par source listes fraîche vs paramètres JSON relus : colonnes, poids, mu/sd/masks et niveaux identiques; coefficients et probabilités CAL delta max 0, max scores CAL 21/21 exactement identiques. Cette vérification exclut ici une permutation silencieuse de colonnes JSON ordonnées. Aucun HELD n'est utilisé pour le fit de contrôle. Deux rejeux exacts sur mêmes graines. Warnings moyenne vide dus à labels non applicables, sorties null conservées. Toutes données et fits JSON, source publique séparée et intacte.
Reproduction : TLOG_SOURCE pointant la source exacte SHA; fixer OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1, MKL_NUM_THREADS=1. Générer avec python run.py group ROLE FAMILY GROUP dossier selon protocole train/cal/null puis python run.py fit; vérifier sceaux avant création HELD, python run.py evaluate; python audit.py et python order_audit.py. Les files JSON comprennent observations, identités, oracles de réponse, valeurs/status des 29 champs, nulls/rangs, fits et scores, environnement. Pas de nouvelle preuve de régime universel ou d'ordre C1…C7. Le plus utile est de qualifier séparément confinement/étendue/retour, rugosité, géométrie de transition, lenteur/response, complexité, mécanisme chaotique et hypothèses nulles, tout en conservant la théorie initiale et les limites d'observation explicites.
