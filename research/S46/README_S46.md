# TLog / UNIVERSAL_LOG — V3.0 candidate et campagne S46
## Synthèse
S46 construit **un seul monolithe opérationnel lisible** pour la théorie de TLog, préserve les versions originales à des fins de traçabilité, et laisse tout résultat scientifique ou donnée hors de l'outil. La théorie originale, la référence V2.4 et le registre 29 champs / quatre classes restent intacts. La distribution est candidate logicielle, non validée comme détecteur universel, et aucune nouvelle classe physique n'est démontrée.
La nouvelle analyse multi-axes repose sur une étude de flux orientés, sur les supports propres et sur la qualification de contextes. Le résultat central est qu'un contexte peut faire disparaître **ou fabriquer** une contradiction. Un gain prédictif conditionnel n'est donc pas une preuve de causalité. La calibration de modèles nuls périodiques et la robustesse numérique des estimateurs constituent des problèmes distincts.
## A. Unification
- Base V2.6.1, F3 V7.1 et legacy v6.2 isolé statiquement; pas de script compagnon ni de code dynamique. Registre commun, théorie et formule partagés ; méthodes numériques logiquement distinctes lorsqu'elles n'ont pas la même définition. Les anciennes fonctions non portées sont explicitement nommées et justifiées dans les capacités. L'absence de fonction n'est pas masquée par un placeholder.
- SHA de la base assemblée avant extensions : 128f9701909ca6ac23c2fa5647883e152f9832760b3afe0e9ddf60292bbb7662. 49/49 natif, 26/26 rapide, 9/9 F3 sur la base. 55/55 contrôles de parité scientifique sur la révision congelée précédant les protections d'options/sorties; protection d'entrée 5/5 (identique, lien symbolique et dur inclus), refus d'options inactives 4/4. Le rapport de compatibilité contient une première différence d'axe strictement liée aux temps d'exécution/version, conservée; la parité des sorties numériques est exacte.
- Dans un environnement minimal NumPy+SciPy seulement, vérification et exécution des voies 1/2/3 réussissent sur base. Les dépendances supplémentaires de la branche legacy sont déclarées.
- Monolithe final intègre deux réparations PCA différentes, contrôlées séparément. Ne pas les confondre : entier sur variance brute natif, fractionnaire standardisé par coordonnée et participation ratio Blackbox. Les parties intégrées restent accessibles par leurs routes; le monolithe ne transforme pas ces grandeurs en vérité physique.
Voir `S46/unification/RAPPORT_UNIFICATION_FR.md`, `CAPACITES_F3_V6_1_V7_1_FR.md`, guide d'utilisation et rapports de vérification finale.
## B. Multi-axes, contrôles et cibles
La dépendance V6.2 axis du nouveau fichier original n'était pas disponible et sa CLI ne s'exécutait pas. Trois défauts ont été reproduits sur ses fonctions : R² artificiellement égal à 1 sur cible constante, séparation dépendante de l'ordre dans ex æquo (0,122→1,627), profil entièrement manquant converti en zéros. Réécriture indépendante des mécanismes : ordre des ex æquo sans séparation artificielle, absence conservée, contrôle de groupes, crossfit sans fuite, axes PCA/rayon descriptifs, tests de location/dispersion sous échangeabilité explicitement déclarée, Holm global, pas de p-valeur extrapolée.
**35/35 tests adversariaux**, test supplémentaire de sérialisation; 576 groupes + 96 comparaisons appariées, rejeu exhaustif à l'octet. Les gates globales ne passent pas toutes :

| Strate sous nul | Rejets | Borne haute 95 % |
|---|---:|---:|
| i.i.d. normale | 6/96 | 11,96 % |
| ex æquo discrets | 4/96 | 9,28 % |
| nul conditionnel | 1/96 | 4,85 % |

Localisation 96/96, dispersion 69/96 (71,9 %, inférieur au seuil préfixé 80 %). Le contexte caché produit 96/96 associations marginales contre 4/96 avec contexte déclaré; le test ne démontre pas une causalité ni un nouveau régime.
### Addendum contextuel préenregistré distinct
256 groupes, 768 analyses appariées (64 par mécanisme, 3 lectures), 4/4 rejeux et oracle exact. Les DAG de confondeur et médiateur étudiés ont exactement la même distribution jointe à huit états; aucun critère tiré du nuage seul ne peut choisir entre eux dans ce modèle.
| Mécanisme | Rejets marginal natif | Conditionné natif | Fisher stratifié | Gain OOS conditionnel médian de A |
|---|---:|---:|---:|---:|
| Confondeur | 64/64 | 2/64 | 1/64 | −0,000625 |
| Médiateur | 64/64 | 0/64 | 1/64 | −0,002646 |
| Collider | 0/64 | 0/64 | 64/64 | +0,60750 |
| Direct | 64/64 | 64/64 | 64/64 | +0,38011 |

Le conditionnement sur un collider crée ici une association prédictive dans les strates malgré l'indépendance marginale. Le scan conditionnel poolé est aveugle à des signes opposés; même asymétrie et gain prédictif ne prouvent pas causalité. Prochaine étape: statistique par strate sans annulation et correction globale gelée, réserve indépendante, conditions d'identification. Tous résultats négatifs conservés.
## C. Loupe, 29 champs et contradictions
La loupe préserve avant/centre/après, supports égaux, durée physique déclarée, mesures brutes et normalisation apprise uniquement avant, d/référence/ n/poids distincts, 29 champs, ancres, diagnostics natifs, ablations ajout/retrait et classe, interactions alignées. Les voies F1/F2 complètes peuvent être demandées explicitement dans chaque vue; le coût Monte Carlo est compté séparément.
- 6/6 rejeux par défaut exacts, 96 nulls descriptifs sur sinusoïde stationnaire, 246/348 champs calibrables, 76 indisponibles,14 dispersion nulle,12 catégoriels; C4 NON_APPLICABLE_NON_POWERLAW 12/12. Moyenne pondérée |z| 4,23–7,96 sans rupture avec nul de permutation inadapté; 7 992 tests non inférentiels. On ne transforme pas un désaccord en détecteur.
- Lacune : 7/12 vues observées, cinq refus, pas de compaction ni normalisation sur référence absente. 87 opérations individuelles d'ajout/retrait, 16 masques et 64 transitions de classes. Contrôles d'ordres supérieurs : XOR4 p=.001, Holm=.015; contexte caché r=.1296 p_adj=.007 contre r≈0 p_adj=1 après déclaration; famille de rangs 7 993 hypothèses, aucune réjection.
- Option F1/F2 : 7 vues valides/5 refus, budget documenté, 21 tirages IAAFT et 21 permutations, 35/7 nuls C4, 133/7 nuls internes du diagnostic bruit, pas de bootstrap lorsque plateau absent. Les petites valeurs de B ne produisent pas des certitudes globales.
- Précision : 64 timestamps espacés de 1 ns à l'époque 1,7×10^18, durées 19 ns exactes sur les 3 fenêtres; catégories entières 2^53 et 2^53+1 conservées séparément. Des durées non représentables restent indisponibles; aucun horodatage ne détermine implicitement une taille effective.
Voir `S46/loupe/RAPPORT_S46_LOUPE_FR.md`.
## D. Géométrie et sécurité numérique
2 496 cas géométriques réservés, 144 nuages ordinaires, audit 8 352 cellules des 29 champs sur changements d'unités, lacunes, constantes. 2 088/2 088 invariances représentables par moteur; disponibilité diffère selon les contrats (C2/C4).
- Levina–Bickel parents : 24/24 dimensions >4m sur quasi-simplexes perturbés. Alternative locale refuse ces cas et conserve davantage de support face à un point extrême, mais dégrade LB ordinaire (erreur relative 6,51→15,09 %) et ne franchit pas toutes les gates TwoNN non plus. Aucun changement de règle LB/TwoNN.
- PCA95 natif : 432/432 accords ordinaires (396 valeurs numériques, 36 abstentions attendues pour 1 axe); 3 456/3 456 conversions extrêmes (3 168 valeurs), 3 888/3 888 accords oracle (3 564 valeurs disponibles), 16 stress, 6 appels voie2_cloud et autres champs inchangés.
- PCA Blackbox séparé : 432 ordinaires, 3 456 conversions, 3 888 oracle numériques concordants, 20/20 stress, convention standardisée et participation ratio préservées. Une forte quantification change naturellement l'information disponible, la correction ne restaure pas les coordonnées perdues.
- 696/696 champs sur batteries ordinaires indépendantes pour chaque patch, 10/10 rejeux, 1 480 lignes exactes, 63/63 SHA. La correction est numérique, pas une théorie de dimension effective ou de stabilité.
Voir `S46/geometry/RAPPORT_S46_GEOMETRIE_FR.md`.

## E. Nuls périodiques — candidat exploratoire non adopté
960 groupes réservés (640 témoins,320 ruptures) et 22 panneaux indépendants
avec V7.1 intégral. Le modèle ajusté améliore la détection des ruptures
255/320 (79,69 %) contre 133/320 (41,56 %) pour l'oscillateur simple, différence
appariée +38,125 points [35,31 ; 41,25]. Mais 84/448 rejets (18,75 %,
borne supérieure 22,05 %) sur nuisances périodiques, dont 384 qualifiées
(risque conditionnel 21,875 %), 95/640 témoins dans la famille élargie.
AM lisse 27/64, chirp continu 42/64 faux rejets malgré un R² ajustement élevé.
Pur sinus : 0/64 rejets mais 0/64 qualifiés, abstention, pas succès de détection.
Sur les vraies ruptures : niveau 57/64, amplitude 63/64, phase 64/64,
fréquence 63/64, bruit 8/64; 5/8 gates d'adoption seulement. Le rejet d'un nul
harmonique approché ne démontre pas une transition. Aucun seuil retouché.
Le fragment protégé reste une route « periodic-exploratory » facultative,
sans changement des nuls historiques. 14/14 contrats logiciels, 30/30
parités de sortie complète et 18/18 rejeux exacts, 1 009 empreintes.
Voir `S46/periodic/RAPPORT_S46_PERIODIC_FR.md`.
## F. Intégration Ising exacte
Quatre tables distinctes de simulation/énumération, 516 lignes et six
colonnes par table, 3×3 et 3×4 classique, L4/L6 quantique. Le paramètre de
contrôle n'est pas un temps; aucune permutation i.i.d. revendiquée. Quatre
cartes multi-axes totalisent 360 relations orientées, 120 entre coordonnées
mesurées et 240 dérivées; zéro p-valeur inférentielle. Trois fenêtres par
largeur, deux vues (brut et normalisé) et cinq observables : 180 batteries,
273 960 contrastes orientés planifiés; deux largeurs supportées en quantique,
64 points avant indisponibles en classique et non inventés.
- Pics C_v en classique : T≈2,4703 et 2,4344, différents du T_c=2,2692
thermodynamique. Pics susceptibilité |M| : T≈2,9555 et 2,8117.
- Maxima de dérivée de M_x en quantique : g≈0,6852 et 0,8375; le minimum du
gap non résolu en parité est au bord de la grille (0,35); g=1 est la
référence thermodynamique, pas un diagnostic universel.
- Réorganisation de lignes du même nuage classique : 120/120 contrôles
location/dispersion et position des scans sur les arêtes mesurées concordants.
Le banc est descriptif et d'intégration logicielle, il ne teste pas
une précision de classification universelle et ne découvre pas une phase.

## G. Banc inertiel réel indépendant
PhysioNet Sokas et al. (2022), DOI 10.13026/mp8k-7p27, Wearable-based signals
during physical exercises from patients with frailty after open-heart surgery.
Source nouvelle, 80 participants, 67 éligibles structurellement, partition
figée 33 DEV / 34 HELD, tous qualifiés. 268 batteries, 160 modèles gelés,
12,8 s d'accélération thoracique ; vitesse moyenne de parcours 6MWT estimée
à partir de distance documentée / 360 s, référence externe au capteur.
Ce n'est pas une réplication directe de cadence et aucune conclusion clinique.
La première source Monash a été inaccessible avant toute réserve (503).
Les acquisitions ont vérifié 201/201 empreintes, 1,81 Go de fichiers sources
externes explicitement exclus de l'archive; données tierces identifiantes et
brutes non redistribuées. Reconstruction par les scripts et manifestes, licence
de la source CC BY-NC-SA 4.0 distincte de MIT pour les scripts originaux.
| Modèle | Contraste | MAE référence, m/s | MAE enrichi, m/s | Gain |
|---|---|---:|---:|---:|
| Ridge | simple → simple+C4 | .154969 | .170415 | −9,97 % |
| Ridge | C1–3+masques C4 → complet | .146380 | .159245 | −8,79 % |
| Ridge | placebo C4 → complet | .144533 | .159245 | −10,18 % |
| ExtraTrees | simple → simple+C4 | .141447 | .137493 | +2,80 % |
| ExtraTrees | C1–3+masques C4 → complet | .139258 | .137063 | +1,58 % |
| ExtraTrees | placebo C4 → complet | .139045 | .137063 | +1,43 % |

Les intervalles des comparaisons primaires incluent zéro, 0/8 après Holm,
meilleur p ajusté .5103 ; 0/96 exploratoires après BH. Sur les contrôles
conditionnels avec donneur déployable, pas d'apport C4 validé. Rejeux natifs
DEV+HELD 2/2 exacts, invariance du placebo aux changements de vérité et C4,
résumé et prédictions à l'octet près. Aucun modèle appris adopté.
Voir `S46/real/RAPPORT_S46_REEL_FR.md`, protocole, source et rapports d'audit.

## H. Monolithe final, audit indépendant et rejeux
**Fichier opérationnel unique de S46 :** `TLog_V3_0_Universel.py`, 1 230 817 octets.
SHA-256 : `c8f2169e5b5c3f1e3625e4b251e9def2dc8ec82387f9ee764641f2fc4716b9df`.
- 16 sections, registre 29 champs, deux textes théoriques, intégrité de la
  section 07B historique et empreintes des deux corrections PCA vérifiés.
- Assemblage lisible rejoué à l'octet, pas de double définition globale,
  exec/eval/rechargement dynamique; le legacy lexical conserve sa source.
- 90/90 auto-tests finaux : 49 natifs, 26 rapides, 9 F3, 6 extensions.
- 32/32 tests finaux d'exécution en copie isolée, dont chemins d'entrée/sortie,
  aliases physiques, options historiques abrégées, parseur F3, route périodique
  explicitement exploratoire. Deux réparations PCA : 21/21 conversions de
  nuages indépendants dans chaque moteur sur fichier intégré final.
- Revue indépendante 13/13 pièces manifestées, 20/20 tests précédents et
  nouveaux tests sur l'amendement final. Démonstration et correction du
  défaut d'écrasement de données sur alias d'entrée, conservées. La section
  legacy est intacte à l'octet. Le dernier diff AST n'affecte que les trois
  fonctions de protection d'entrée/sortie (277 définitions étudiées).
- 15/15 fichiers Ising rejoués à l'octet sur la révision gardée précédente;
  aucune fonction numérique n'a changé avec le dernier correctif d'interface.
  Pas de revendication de rejeu de toute l'expérience sur chaque intermédiaire.
  Les preuves antérieures et les échecs d'intégration (assertion de forme,
  erreur SystemExit en auto-test, variante de garde) sont conservés.
- Le code final déposé dans la bibliothèque a été relu et comparé à l'octet près.
  Les supports NumPy/SciPy requis/optionnels sont explicites; Python
  3.12 Linux testé. Pas de garantie de compatibilité de chaque environnement
  non exécuté, ni d'indépendance statistique automatique.
Le rapport d'audit, protocoles, scripts, preuves, anciennes versions,
résultats scientifiques et données externes demeurent séparés du monolithe.

## I. Conclusion scientifique et suite proposée
V3.0 améliore l'outil, sa robustesse et sa lisibilité, pas encore la validation
de la théorie comme loi universelle. Les résultats les plus solides de S46
sont (i) la dépendance instrumentale de certains estimateurs en présence
de géométrie ou d'amplitude extrême, (ii) la distinction entre des nuls
ajustés plus puissants et une calibration opérationnelle insuffisante,
(iii) la possibilité qu'un contexte fasse disparaître **ou produise** une
association et (iv) l'absence de gain conditionnel de C4 confirmé hors
échantillon sur la nouvelle marche réelle. Les quatre classes restent la
structure proposée, aucune C5/C6 physique démontrée.
S47 recommandé : conserver V3.0 gelée, tester les signes par strates et
les interactions conditionnelles (confondeur, médiateur, collider, contexte
absent et intervention), avec contrôles de fausses alertes préfixés; comparer
les 29 champs et C4 face aux niveaux de contexte, ablations addition/retrait
à budget égal et comparateurs simples. Clarifier l'estimabilité locale sans
plafond arbitraire, calibrer le risque de sélection de nuls d'oscillation
sur de nouvelles familles, et traiter les données réelles avec référence
indépendante et unités participant. Ne pas multiplier les seuils pour
sauver un résultat négatif. Seules des améliorations reproductibles et
indépendamment qualifiées pourront modifier l'outil par la suite.
