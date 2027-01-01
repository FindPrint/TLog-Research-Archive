# S108 — Fondements mathématiques, dimension observable et synthèse

1er janvier 2027 · TagPrint / FindPrint · Campagne distincte du moteur.

**V3.4.6 gelée, source autonome intacte**, SHA-256 `1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb` ([fichier .py](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s104-physical-identifiability-evidence/TLog_V3_4_6_Universel_Candidate.py)). Les 29 estimateurs et la théorie originale, y compris $T_{\log}(n,d)=(d-4)\ln n$, restent préservés. Les résultats mathématiques ci-dessous sont conditionnels; aucune loi physique universelle, aucune validation clinique et aucune nouvelle version logicielle. Protocole et calculs des bancs synthétiques gelés localement, non un préenregistrement tiers. Les études de provenance et la proposition d'expérience prospective ne sont pas des expériences physiques exécutées.

## A — Dimension mesurée à résolution finie et masse observable

180 mondes de base (60 DEV/120 HELD), deux budgets imbriqués 128 et 512 : 360 vues. Les supports latents uniformes, produit de Cantor et anisotropes en D1–10 sont couplés à un réseau discret ayant exactement la même loi des cellules à la résolution q. Le générateur numérique à profondeur finie est un proxy du support idéal continu/fractal. Les 360 alias sont exacts; sous le capteur, le réseau et le support positif produisent les mêmes observations. Toute statistique des seules observations a même loi, donc aucun classificateur ne peut les dissocier mieux que le hasard dans le témoin équilibré. Sous q, l'exposant observé devient nul par plateau; pas de confinement physique prouvé.

La masse empirique par collision de deux indices distincts est un estimand spécifique. Le nombre de boîtes occupées, la masse moyenne d'un voisinage et le rang de la matrice ne sont pas des estimands interchangeables; la dimension de boîte utilise un signe inverse par rapport à la taille de boîte. À n=512, niveau de grille 2→3, seulement 21/40 pentes résolues uniformes, 21/40 Cantor, 40/40 anisotropes. Au niveau latent 6→7, seulement 9/40, 8/40, 11/40. Après quantification, LB natif 192/240 et TwoNN 168/240 disponibles, contre 240/240 sur le proxy non quantifié; répéter exactement les lignes invalide respectivement 26/30 et 22/30 nouvelles vues. L'invariance d'ordre est conservée. Les copies ne créent pas de nouveaux tirages indépendants.

**Borne de résolution déduite par inégalité triangulaire :** pour des masses empiriques de boules ouvertes, un déplacement borné des points et du centre par erreur cumulée δ donne M_obs(r−δ) ≤ M_vrai(r) ≤ M_obs(r+δ). Pour une quantification par plancher au pas déclaré q et norme sup des différences de paires, δ=q suffit. Ce contrat produit un intervalle pour le log-ratio sur deux échelles positives; si la masse interne peut être nulle, pas de borne haute finie, et si elle est certifiée nulle le log-ratio est indéfini. Cela ne couvre pas l'incertitude d'échantillonnage ni un biais instrumental caché. 120 nouveaux groupes, 600 pentes : 291 certifient la positivité interne, 225 potentiellement nulles, 84 certifiées nulles, 1 305 assertions indépendantes du moteur, aucune violation dans les conditions stipulées. 57 724 assertions sur le banc principal; rejeux exacts. Pas de dimension universelle automatiquement reconstruite.

[Rapport A](A/README_FR.md) · [Figure métrologique](A/metrologie.svg).

## B — Théorème conditionnel de tension relative

Déclarer une échelle positive b, un point de référence b₀, et deux mesures positives M(b) et R(b) respectivement observée et calibrée indépendamment. Avec t=ln(b/b₀), m(t)=ln[M(b)/M(b₀)], q(t)=ln[R(b)/R(b₀)], si m,q sont absolument continues :

$$
T(a,c)=\int_a^c\big(m'(t)-q'(t)\big)\,dt
=\ln\left(\frac{M(b_c)/M(b_a)}{R(b_c)/R(b_a)}\right).
$$

Le signe décrit une **croissance relative**, non une classification de régime. La forme historique $(d-4)\ln n$ est le cas où $m'=d$ et $q'=4$ constantes, avec n un rapport d'échelles, pas automatiquement le nombre de lectures. Additivité par subdivisions, inversion sous changement d'orientation, invariance des unités multiplicatives. L'égalité est une conséquence du théorème fondamental de l'analyse; une validation indépendante doit prédire une autre mesure et ses incertitudes, et non vérifier tautologiquement la même dérivée.

Si X=m−q est de variation bornée et continu à droite, sa mesure de Lebesgue–Stieltjes restitue les variations [X(c)−X(a)] sur (a,c]. Il faut retenir la partie absolument continue, les sauts atomiques et la partie singulière continue. Une marche a une dérivée nulle presque partout mais une variation de saut non nulle. La fonction de Cantor a aussi une dérivée nulle presque partout et une variation totale 1, ici singulière continue. La somme des pentes ordinaires ne représente alors pas la tension intégrale complète; les contributions doivent rester distinctes. Les approximants et vérifications numériques illustrent, mais ne remplacent pas, la preuve limite.

**Correction axiomatique** : l'additivité multiplicative de l'échelle et la continuité en b donnent une fonction h(D−R)·ln b, mais l'additivité en D−R seule ne donne pas h linéaire sans régularité supplémentaire en D (continuité en un point, monotonie ou mesurabilité). Avec cette condition et h(1)=s, la forme canonique unique s(D−R)ln b est démontrée sous les axiomes. Ces conditions ne sélectionnent toujours pas R=4.

128 DEV et 512 HELD synthétiques à log-échelle et erreurs rationnelles, 512/512 identité relative, additivité et orientation exactes; 512/512 courbes alternatives alias à trois mesures et 481/512 ayant au moins un signe local différent. Sous bornes déclarées, couverture 512/512, 87 signes stricts certifiés, zéro faux, mais le signe naïf est erroné dans 80 cas. Gain caché adversarial (construit) : couverture 0/512 et 511 faux signes certifiés. 7 722 assertions, rejeu JSON exact. Une bonne métrologie est une condition, pas une conséquence de la loi de TLog.

[Note mathématique B](B/README_S108_B.md).
## C — Les rôles C1–C8 à l'épreuve de mécanismes indépendamment définis

192 groupes, six mécanismes (8 DEV/24 HELD par mécanisme) avec deux bras appariés et deux répétitions nulles indépendantes; 768 batteries F3 demandées (736 calculs distincts, réutilisation C1), 22 272 entrées historiques. Pas de moyenne inter-ancres, pas d'ordre total entre rôles. Comparaisons signées par champ et famille; Holm sur une famille de 186 comparaisons (31 entrées incluant deux observables auxiliaires, catégories distinctes), un test exact de signe conditionnel à la symétrie des signes non ex aequo. Les simulations ne qualifient pas ces mécanismes comme régimes physiques réels.

| Rôle étudié | Mécanisme véritablement déclaré | Réponses Holm (31 possibilités) |
|---|---|---:|
| C1 confinement | Même préfixe prolongé par constante ou croissance non bornée | 0 ; 24/24 exacts |
| C2 rugosité | Signal lisse contre permutation même marginale | 25 |
| C3 géométrie de transition | Une rotation circulaire contre deux rotations de tore | 22 |
| C4 ralentissement/relaxation | AR(1) 0,2 contre 0,92 à même variance stationnaire | 18 |
| C5 complexité | Une contre trois fréquences indépendantes | 27 |
| C6 chaos | Rotation rigide contre doublement idéaux du cercle, projection cosinus | 24 |

Total 116/186 réponses après Holm et 0/186 sous nuls appariés. Ce dernier contrôle de famille de nuls n'est pas une estimation générale du taux de faux positifs et ne rend pas les rôles exclusifs : les mécanismes changent plusieurs propriétés légitimes. Les directions préfixées testées C2, C4 et C6 sont obtenues, mais le témoin MaxLyapunov augmente 24/24 non seulement pour C6 mais aussi C2, C3 et C5 (permutation et rotations quasi-périodiques; ce ne sont pas des preuves de chaos déterministe). C4 lag1 augmente 24/24 avec les coefficients AR, mais 17 autres champs répondent également; pas de criticité thermodynamique établie. C1 illustre une non-identifiabilité stricte d'un comportement futur à partir d'un préfixe identique. C8 : refus des 29 sur quatre cas invalides, et qualification temporelle REFUSED_UNORDERED sur un nuage non ordonné malgré la présence historique du scalaire MaxLyapunov ; ne pas consommer ce scalaire en dehors de son contrat.

R0/R1/R2 : code, gels et journaux conservés. R0 était une phase trop courte pour doublement ; R1 comporte état 1024 bits, mais débordement de conversion. Une partie de HELD R1 avait été calculée, sans sauvegarde ni consultation statistique; R2 ne modifie que l'ordre arithmétique de conversion et conserve graines, hypothèses et seuils. R0/DEV est archivé, pas d'effacement de défaut. Fini synthétique vs dynamique idéale explicitement distingués. Audit 7 599 assertions et deux fichiers DEV rejoués à l'octet près avec jobs1/jobs2; **pas de second rejeu intégral HELD**. Les contrôles de logiciel ne constituent pas une nouvelle expérience. Résultat : les 29 entrées sont sensibles, mais aucune spécificité exclusive des rôles C1–C6 ; conserver chevauchements, directions et conditions. C7/C8 ne sont pas des classes physiques.

[Rapport C](C/README_FR.md).

## D — Synthèse de S1 à S107, et protocole physique futur (non exécuté)

Audit documentaire du snapshot public S107 épinglé : 3 876 fichiers, 3 875 empreintes de manifeste conformes, 107/107 dossiers numérotés présents ; 69 pages historiques restaurées et 38 dossiers courants. L'existence d'un chemin ne signifie pas que l'intégralité des expériences d'origine ou privées est disponible. 294 chemins documentaires (rapports, plans, audits et techniques, non autant d'expériences), 331 références historiques à copies exactes relues, 62 références à membres externes non relus dans cet audit. Le CSV historique s'arrête S103 alors que le README courant monte à S107 : un nouveau catalogue CSV et JSON couvre les 107 campagnes, suffixes et sources, sans écraser les originaux. Rejeu complet d'index bit-identique.

Le rapport sépare identités démontrées, intégrité des fichiers, rejeux numériques, simulations réservées, observations qualifiées, résultats négatifs et refus de qualification, et réanalyses dépendantes. Il préserve l'historique de H4 et la nouvelle carte H8. Il ne s'agit pas d'un méta-score artificiel, ni d'une preuve de la totalité privée. Les hypothèses ayant échoué restent visibles.

**Protocole prospectif unique de référence 4 :** réseau diffusif physique passif RC, topologie indépendante D déclarée, mesure de retour calibrée P(t), observables intégrées d'ordre q=0 et q=1. Sous la loi de diffusion stipulée P(t)∝t^(−D/2), le seuil d'intégrabilité de l'observable pondérée est 2(q+1), donc 2 ou 4. Les deux lectures réutilisent le même signal et ne sont pas des réplications indépendantes. Tester la référence 4 commune contre des références concurrentes et la référence spécifiée par observable, après qualification en échelle, topologie, indépendance, métrologie, puissance, réserves et règle d'arrêt. L'expérience exigerait un laboratoire et de vrais dispositifs distincts, potentiellement beaucoup de nœuds. Aucun matériel, coût, laboratoire ou acquisition engagé. Si la faisabilité ou la puissance est insuffisante : arrêt documenté, pas remplacement silencieux par simulation. Le projet ne prétend pas démontrer par RC la dimension critique supérieure de φ⁴.

[Rapport historique D](D/RAPPORT_S108_D_FR.md) · [Index CSV](D/INDEX_S01_S107.csv) · [Index JSON](D/INDEX_S01_S107.json) · [Protocole prospectif R4](D/PROTOCOLE_REFERENCE4_FR.md).

## Décision scientifique

Une lecture robuste du projet sépare désormais : (i) définition de la tension relative, valable sous un contrat mathématique explicite, (ii) qualification instrumentale et dimension effectivement observable, (iii) vérité indépendante d'un mécanisme. Le signal des 29 ancres ne doit pas être forcé à définir une dimension unique ni un régime à partir d'un seuil numérique qui dépend du support. Les contributions de la variation absolument continue, des sauts et de la partie singulière permettent de distinguer des mécanismes invisibles à une dérivée seule; aucune équivalence universelle entre ces contributions et des classes physiques n'est postulée. L'information supplémentaire doit provenir d'une autre observation qualifiée, pas de la seule recombinaison du vecteur calculé.

**V3.4.6 demeure inchangée.** Les démonstrations et limites sont conservées comme propositions conditionnelles distinctes; la suite empirique décisive requiert une faisabilité physique, un protocole définitivement préenregistré et des mesures indépendantes. Une exception physique où R4 fonctionne ne démontre pas l'universalité numérique; des échecs conditionnels ne démontrent pas l'inutilité de TLog pour tous les systèmes. [Archives et empreintes](ASSETS.md).
