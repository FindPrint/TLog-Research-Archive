# S132-A — Atlas des références critiques : quel 4, pour quelle interaction ?

**Résultat** : TLog possède une interprétation exacte comme opposé d'une dimension canonique de couplage pour une famille de modèles gaussiens. Le 4 est une valeur particulière de cette famille; il ne peut être universalisé hors de l'interaction, du transport et du changement d'échelle déclarés.

## 1. Dérivation, orientation, poids

Soit l'action quadratique homogène, en D dimensions, de la forme ∫d^D x φ(-Δ)^(a/2)φ, avec a>0. Sous x=b x', b>1, l'échelle du champ φ=b^{-Δφ}φ' est fixée par l'invariance du terme quadratique : D−a−2Δφ=0, donc Δφ=(D−a)/2. Pour un opérateur monomial local g_p∫φ^p, son facteur d'échelle canonique est b^{y_p} avec

y_p=D−pΔφ=pa/2−(p−2)D/2,
w=(p−2)/2,
**R_RG=pa/(p−2)**,
**T_RG=w(D−R_RG)ln b=−y_p ln b**.

Convention IR : y>0 pertinent, y<0 non pertinent, y=0 marginal au **point fixe gaussien**. Cette pertinence d'un opérateur ne signifie ni divergence d'un système, ni chaos, ni confinement au sens de trajectoire. Le terme quadratique p=2 a y=a>0, pas de R obtenu par division par p−2. Le coefficient w est ici déduit du degré de l'opérateur, pas ajusté aux données. Si une interaction comporte un degré de dérivée homogène h, y devient y−h et R devient (pa−2h)/(p−2). Un h effectif peut ne pas être un simple entier sous anisotropie. Pour p impair, la dimension canonique est formelle: le monomial isolé ne définit pas nécessairement une mesure statistique bornée et positive.

| Interactions, a=2 | R canonique |
|---|---:|
| φ³ | 6 |
| φ⁴ | 4 |
| φ⁵ | 10/3 |
| φ⁶ | 3 |
| φ⁸ | 8/3 |
| φ¹⁰ | 5/2 |

Pour φ⁴, a=1.5 donne R=3, a=4 donne R=8 si le terme quartique cinétique est effectivement dominant. Une somme de couplages donne un **vecteur d'exposants**, non une moyenne : à D=3,a=2, y₂=2, y₄=1, y₆=0, y₈=−1, y₁₀=−2. Une tricriticité φ⁶ suppose notamment accorder le terme φ⁴, pas le qualifier marginal par moyenne. Les symétries peuvent interdire certains termes; des perturbations se mélangent. Les dimensions canoniques ne garantissent pas des points fixes stables, leur existence, un bassin ou l'ordre d'une transition.

## 2. Anisotropie et géométrie

Pour K(k)=Σ_i |k_i|^{a_i}, un choix d'échelle a*>0 donne x_i→b^{a*/a_i}x_i, K→b^{−a*}K et mesure transformée par b^{D_eff}, avec D_eff=Σ_i a*/a_i. Ainsi Δφ=(D_eff−a*)/2 et y_p=p a*/2−w D_eff. Modifier a* multiplie les exposants par un facteur positif, mais il faut transformer la définition de b pour représenter la même dilatation physique : si a* double, ln b doit être divisé par deux pour préserver chaque coordonnée. Il n'y a pas ici d'identité entre D_eff homogène, une dimension fractale estimée ou un espace de Takens.

Avec m directions de dérivée quartique et D−m directions quadratiques, a*=2 donne D_eff=D−m/2. Pour p=4, la frontière spatiale est D=4+m/2 : m=1 donne 4.5, et m=D donne D=8. La pertinence d'une petite composante cinétique quadratique peut imposer un crossover; le régime quartique requiert une qualification et des paramètres accordés. Pour la variance gaussienne IR, ∫d^D k/K(k) diverge si D_eff≤a*. C'est une limite de fluctuations du modèle gaussien; ce n'est pas à elle seule la dimension critique **inférieure** d'un ordre physique. Par exemple l'absence d'ordre isotrope Heisenberg en D≤2 à température positive et portée finie est un théorème sous hypothèses distinctes, non le simple signe canonique.

Le seuil d'un moment de retour R_q=(q+1)a−β (S130/S131) est une autre question : seuil d'intégrabilité pour un poids spectral. En isotrope avec β=0, il coïncide avec R_RG seulement lorsque q=2/(p−2) (p3,q2 ; p4,q1). Pour β quelconque, q=2/(p−2)+β/a. Même égalité numérique n'identifie pas les deux mécanismes. Une bande finie positive dans le retour rend ses moments finis; elle n'établit pas la pertinence d'un opérateur RG.

## 3. Marginalité : le logarithme n'est pas garanti

L'égalité y=0 n'implique pas un terme logarithmique observable. Prenons la forme locale **déclarée** dg/dℓ=yg−c g², ℓ=ln b, g₀>0. En marginalité :

- c>0 : g=g₀/(1+c g₀ℓ), décroissance en 1/ln b;
- c=0 : g reste constant (pas de correction de ce mécanisme);
- c<0 : croissance puis pôle de cette approximation; elle ne décrit plus le régime au-delà.

Pour y≠0, l'inverse (1/g) suit une équation affine; la solution est (g_0 e^{yℓ}/[1+c g_0 (e^{yℓ}-1)/y]). Les coefficients de boucle, les opérateurs générés et les dimensions anomales ne sont pas inférés par ce calcul; exemple local, non calcul de beta-fonctions physiques de φ^p. Un logarithme de la formule T_RG n'est pas une mesure de la correction logarithmique réelle.

Les 108 points d'ODE simulés (y∈{−1,0,1}, c=−.4/0/.4, g₀=.1/.4, ℓ de 0 à 8) donnent 102 solutions finies/6 refus de pôle et erreur relative maximale <9.7×10⁻¹⁰ entre la solution fermée et l'intégration numérique indépendante. Pour y=0,g₀=.4, ℓ=8, g≈.17544 pour c=.4, g=.4 si c=0, pôle avant ℓ=8 pour c=−.4. Ces trois cas ont T_RG=0 et des dynamiques différentes.

## 4. Atlas exact

Dimensions D=1..10; 2070 cas opérateurs (incluant h=0,1,2), 900 isotropes et 1170 anisotropes. Facteurs rationnels exacts, vérifiés indépendamment. 955 références non entières (500 isotropes et 455 anisotropes); certaines frontières décalées par h sont non positives, résultats formels et non affirmations de dimension physique. Dans les 690 cas sans dérivées, 375 références R en D_eff sont non entières. 149 désaccords de signe avec la règle D_eff−4, dont 73 oppositions strictes. Avec h, 502 désaccords (264 oppositions strictes) sur 2070. Comptes structuraux d'un catalogue, pas prévalence empirique. Les 180 couples de seuils moment/interaction isotropes ont 12 coïncidences exactes. Les seuils en D spatial réel d'anisotropie s'obtiennent aussi par compensation m/2; ne pas mélanger avec les R de ce tableau en D_eff.

## 5. Banc prospectivement réservé de métrologie

1 734 groupes synthétiques indépendants, 55 488 lectures log; DEV120, HELD iso240 (a inédits 1,25/2,5/4 et degrés p inédits 3/5/8/10), HELD anisotrope174, cinq stress240 chacun. D1..10 en développement et réserve, graines disjointes. Pas d'acquisition indépendante réelle : le générateur impose la règle canonique ou une perturbation contrôlée. Un champ positif de 16 valeurs par groupe est transformé en amplitude et le Jacobien de volume est le produit des longueurs; la lecture Y est calculée par une somme d'opérateur sur ce champ, non un ajustement de R à Y. Pour h, le facteur b^{-h} est explicitement imposé comme opérateur homogène, pas une dérivée physique mesurée.

G volume et K dispersion à b=1,2,4,8, deux lectures log par point, erreurs indépendantes bornées ±.02 et amplitudes nuisibles distinctes; F mesure séparément la dimension du champ; Y mesure indépendante de l'opérateur rescalé. Les axes anisotropes sont déclarés et le b est une dilatation anisotrope coordonnée; dans K, on sonde un facteur d'augmentation du nombre d'onde (puissance +a*) et non l'énergie de la configuration dilatée en x (puissance −a*). C'est la puissance commune a*, non une estimation indépendante de tous les a_i. Le budget de prédiction égal G+K=16 lectures pour canonique, R4 fixe et R libre. F (24 lectures au total) et Y (32 si les deux) ont coût supplémentaire; aucun coefficient de pondération n'est choisi à partir de la réserve. R libre DEV=3,79183 par moyenne normalisée des références impliquées par y/w+D_eff. Les intervalles sont des bornes déterministes conditionnelles aux erreurs absolues, pas des probabilités de causalité.

On ne doit pas imposer R=4 avec a et p variables. MAE de la pente face à Y indépendante :

| Modèle | HELD isotrope | HELD anisotrope |
|---|---:|---:|
| Canonique (G/K) | **.0150** | **.0147** |
| R4 fixe | 3.6030 | 2.0013 |
| R libre DEV | 3.5162 | 1.7217 |
| Champ mesuré F + G (+h déclaré) | .0272 | .0238 |

414/414 intervalles canoniques contiennent y vrai dans les deux ensembles tenus à l'écart et concordent avec Y; 400/414 signes certifiés justes, 14 indéterminés. Le score de la méthode canonique mesure une prédiction sur un générateur qui la satisfait, pas un effet physique confirmé. Les écarts importants face à R4 viennent de mécanismes canoniques explicitement variés, pas d'un apprentissage plus intelligent de la physique. G1,G2,G3 réussies suivant le gel analytique/synthétique.

### Perturbations

| Stress 240 groupes chacun | Canoniques compatibles avec F | y vrai couvert canonique | y vrai couvert F+h déclaré |
|---|---:|---:|---:|
| anomalie de champ cachée | 0 | 0 | 240 |
| anomalie de champ déclarée | 0 | 0 | 240 |
| dérivée h=1 cachée | 240 | 0 | 0 |
| dérivée h=1 déclarée | 0 | 0 | 240 |
| gain Y caché | 240 | 240 | 240 |

Anomalie cachée Δφ décalée de .2: ignorer F conduit à 16 faux signes/238 certificats canoniques bruts, le diagnostic F refuse les 240. F+h donne 238 signes certifiés sans erreur. Dérivée cachée : **22 faux signes/238** même avec F, l'information sur le type d'opérateur manque; Y indépendante décèle ici 240 contradictions après acquisition, pas une identification automatique du h. Déclarer h rétablit les intervalles et 232 signes certifiés sans erreur. Le gain instrumental Y b^.35 ne change pas y vrai mais produit 240 désaccords entre la pente physique et le signal reçu : les données Y reçues sont toutes dans leurs intervalles déclarés, qui ne sont pas pour autant des intervalles de la vérité physique. Un gain caché sur plusieurs voies pourrait aussi maintenir une fausse cohérence. Les diagnostics avec Y sont rétrospectifs, pas des prédictions ni une garantie universelle.

Ainsi C9 doit qualifier la mesure du champ et de l'opérateur, C8 distinguer ce qui est identifiable, C10 choisir la mesure indépendante supplémentaire. Aucune adoption générale des C, ni résultat sur les 29 estimateurs. Pour une physique à plusieurs couplages, il faudra mesurer séparément opérateurs et perturbations, distinguer les dimensions de champs anomales des dimensions géométriques et examiner la matrice de linéarisation du flot autour d'un point fixe qualifié.

## 6. Littérature primaire consultée

- Ben Alì Zinati, Codello et Zanusso, *Multicritical hypercubic models* (2021), [arXiv:2104.03118](https://arxiv.org/abs/2104.03118). Ils étudient des interactions φ^{2n} autour de d=2n/(n−1), dont d=3 et 8/3, avec calculs de beta-fonctions. La formule canonique ci-dessus est compatible pour a=2; l'existence des points fixes et les propriétés des modèles viennent de leurs calculs distincts.
- Chen et Sakai, *Critical two-point functions for long-range statistical-mechanical models in high dimensions*, Ann. Probab. 43 (2015), [DOI 10.1214/13-AOP843](https://doi.org/10.1214/13-AOP843), [arXiv:1204.1180v4](https://arxiv.org/abs/1204.1180v4). Pour les modèles à interaction de longue portée qu'ils étudient, les dimensions critiques supérieures sont 2 min(α,2) pour Ising et marche auto-évitante, 3 min(α,2) pour percolation; leurs théorèmes de fonction à deux points au-dessus du seuil exigent des conditions de noyau et excluent α=2 dans cet énoncé. La concordance avec p4/p3 en puissance canonique est conditionnelle, ce n'est pas une preuve du modèle pour tout a.
- Diehl, Gerwinski et Rutkevich, *Boundary critical behavior at m-axial Lifshitz points for a boundary plane parallel to the modulation axes*, Phys. Rev. B 68,224428 (2003), [DOI 10.1103/PhysRevB.68.224428](https://doi.org/10.1103/PhysRevB.68.224428), [arXiv:cond-mat/0308483v2](https://arxiv.org/abs/cond-mat/0308483v2). Le seuil bulk d*(m)=4+m/2 est celui de leur modèle Lifshitz; l'article traite en particulier les corrections de surface. Ils distinguent l'exposant anisotrope renormalisé θ de la valeur canonique.
- Mermin et Wagner, *Absence of Ferromagnetism or Antiferromagnetism in One- or Two-Dimensional Isotropic Heisenberg Models*, Phys. Rev. Lett. 17,1133 (1966), [DOI 10.1103/PhysRevLett.17.1133](https://doi.org/10.1103/PhysRevLett.17.1133). Théorème pour isotropie, interaction finie et température positive; il illustre la différence entre dimension critique inférieure d'un ordre et dimension critique supérieure d'un couplage.
- Mukaida, *An asymptotic formula for marginal running coupling constants and universality of loglog corrections*, J. Phys. A (2004), [DOI 10.1088/0305-4470/37/45/007](https://doi.org/10.1088/0305-4470/37/45/007), [arXiv:cond-mat/0405466v2](https://arxiv.org/abs/cond-mat/0405466v2). L'étude part de beta-fonctions à deux boucles pour plusieurs couplages marginaux; elle illustre pourquoi y=0 seul ne détermine aucune correction.
- Behan, Rastelli, Rychkov et Zan, *A scaling theory for the long-range to short-range crossover and an infrared duality*, J. Phys. A 50,354002 (2017), [DOI 10.1088/1751-8121/aa8099](https://doi.org/10.1088/1751-8121/aa8099), [arXiv:1703.05325v5](https://arxiv.org/abs/1703.05325v5). Leur étude d'un crossover de modèles Ising longue portée montre l'importance de la description de point fixe effectivement applicable; une dispersion nue ne suffit pas toujours pour les exposants du régime observé.

Contrôle des références sur pages arXiv et APS primaires (titres, auteurs, énoncés résumés, DOI); aucune donnée tierce ou texte intégral redistribué. Les conclusions S132-A sont déduites et simulées dans ce volet, pas une nouvelle preuve de ces articles. Aucun calcul de diagrammes de Feynman propre à chaque modèle.

## 7. Contrôles et rejeu

55 420 assertions indépendantes; 2 070 dimensions/exposants rationnels revérifiés, 1 734 intégrales discrètes recalculées par logsumexp (erreur maximale 2,85×10⁻¹⁴), 1 032 programmes linéaires, 1 440 vérifications anti-fuite (empoisonnement de Y réservée ne change pas les prédictions/formules/qualification G/K/F), contrôles RNG, intervalles, coûts, scores, 6 refus pôle et 102 solutions. Quatre sorties evidence/results/summary/audit rejouées à l'octet près. Les scripts primaires et protocole ont été gelés avant génération. Rejeu :

    python run.py --output evidence_rejeu.json
    python analyze.py --evidence evidence_rejeu.json --output results_rejeu.json
    python summarize.py --results results_rejeu.json --summary summary_rejeu.csv
    python audit.py --evidence evidence_rejeu.json --results results_rejeu.json --output audit_rejeu.json

Archives exclusivement données synthétiques, atlas et scripts. Monolithe et théorie originale intacts; aucune publication faite dans ce volet.
