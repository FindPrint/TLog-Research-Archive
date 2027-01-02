# S121 — Mesure spectrale indépendante, atlas spatio-temporel et acquisition par question

**Auteur de la théorie : TagPrint / FindPrint.** La formule historique TLog(n,d)=(d−4)ln(n), la V3.6.1 autonome et les 29 champs sont conservés sans modification. Cette campagne porte sur la portée des diagnostics, non sur la promotion d'une loi universelle.

## A — Changer de géométrie plutôt que forcer 4

Les graphes de Sierpinski et leurs produits cartésiens permettent de modifier la dimension spectrale sans prétendre que la projection sur une série scalaire représente la dimension physique. Les retours de noyau, calculés indépendamment des paires de marches, constituent une voie de mesure distincte ; les dimensions de volume et d'observation restent séparées.

Le protocole initial m4/m6 ne qualifie aucune des huit configurations : elles atteignent trop vite la zone du plateau fini. L'extension m7/m8 a été préfixée à partir de ce refus de support (nouveaux tirages, tailles supplémentaires, aucun seuil modifié). Les huit configurations nouvelles passent la garde de mélange fini. Les estimations de préfixe spectral des produits k=1…4 sont environ 1,450 ; 2,900 ; 4,350 ; 5,800, contre les valeurs limites théoriques 1,365 ; 2,730 ; 4,096 ; 5,461. Les écarts de taille finie restent visibles.

| Observable (extension qualifiée) | MAE log réservée, référence conditionnelle utilisant d_s fini | Comparateur |
|---|---:|---:|
| Rencontre synchrone R=2 | 0,04249 | R=4 : 0,43227 |
| Intersection asynchrone R=4 | 0,10852 | R=3 : 0,53686 ; R=5 : 0,46815 |

La dimension théorique améliore encore les deux scores (0,03418 et 0,06399). Le calcul direct du noyau de retour est un comparateur plus fort (0,02786 et 0,03247). Les dimensions de volume ou d'ambiance ne remplacent pas d_s : pour la lecture asynchrone, les meilleurs résultats naïfs de volume et d'ambiance restent moins précis. Les 304 batteries séparées fournissent 8 816 slots typés (8 228 numériques, 304 catégoriels, 284 non estimables), et 232 champs appariés de la projection X1 coïncident à l’octet près. Le départ commun uniformisé peut changer la pente de retour et les intersections sur le même graphe ; le départ stationnaire indépendant a même refusé certains scores logarithmiques à cause de zéros. **Seules 2/8 conditions permettent d'estimer d_s à partir des trajectoires indépendantes sous la garde empirique.** Ce résultat démontre une utilité conditionnelle dans un autre modèle de transport ; il ne valide pas la valeur 4 dans l'ensemble des observations ni l'identification par les 29 champs.

[Rapport A](A/README_S121_A.md).

## B — Le spatial est une question transversale

L'atlas contient 220 mondes, 20 groupes (10 DEV/10 HELD), 1 000 batteries uniques, 70 180 slots descriptifs de l'atlas et 3 480 slots de nuisance. Les champs de temps appliqués à des axes non temporels ne sont pas qualifiés comme estimateurs dynamiques. Les signatures et valeurs de chaque champ sont conservées, sans moyenne inter-ancres. Des classes peuvent coexister et les références/nulls/calibrations ne sont pas des mécanismes physiques.

Soixante alias exacts sur l'ensemble des axes illustrent des mécanismes différents : topologie différente et mêmes valeurs observées (C3/N), récupération réelle ou modification de capteur (C4/I4), et chaos simulé ou rotation dont la mesure crée un alias (C6/I6). Dans C3, le graphe change de degré 2 à 4 et de 192 à 384 arêtes ; le gap spectral passe de 0,001071 à 0,053317, alors que toutes les observations disponibles et tous les profils restent identiques. L'acquisition de la connectivité est donc une véritable information indépendante, pas un nouvel estimateur calculé sur le même tableau.

Le comparateur C10 avec acquisition idéale de la référence latente améliore C4/C6 à un coût supplémentaire, sans établir une supériorité à budget égal. C3 fournit de la géométrie discriminante que le modèle de prédiction n'utilise pas : les cinq descripteurs de graphe ont IQR nul dans le DEV à cause de la rareté du cas C3 ; le filtre robuste du comparateur les élimine. Une règle directe sur le graphe retrouve 110/110 mondes réservés, mais ce diagnostic post hoc lié à la définition du simulateur **n'est pas** une nouvelle validation indépendante. Il identifie une question métrologique importante : IQR=0 ne signifie pas nécessairement champ constant, et il faut distinguer la rareté d'un effet réel de sa non-résolution instrumentale. Ne pas corriger l'échelle après avoir vu HELD sans nouveau protocole.

La permutation temporelle peut conserver le spectre en magnitude tout en changeant certaines lectures signées. L'inversion de calibration affine restaure l'entrée à l'arrondi près (2,22×10⁻¹⁶), mais des champs restent sensibles au conditionnement numérique ; aucune invariance automatique ne doit être supposée.

[Rapport B](B/README_S121_B.md). Les 29 historiques restent inchangés.

## C — Le certificat conditionnel est utile, mais pas la politique Monte-Carlo universelle

Le moteur réellement utilisé est le catalogue inverse V3.6.1 optionnel. 100 groupes HELD et 25 DEV, 3 200 + 800 décisions appariées, 14 172 appels réels au moteur, 256 991 assertions d'audit et quatre fichiers exactement reproduits. Comparaison à budget plafond identique, coût déclaré complet de la planification, du calcul des bornes et de l'acquisition. Ces unités ne sont pas des mesures de temps CPU ou de coût financier réel.

Sur les 20 mondes nominaux du budget élevé avec intervention accessible :
- politique simple, arrêt par question : 20/20 correctes, coût moyen 3 111,2 ; arrêt global : 8 641,0 ;
- MC-plan, arrêt par question : 20/20, coût 3 212,6 ; arrêt global : 9 320,9 ;
- fixe : 15/20, coûts 5 780,4 et 9 572,3 ; aléatoire : 17/20.

Parmi 1 600 duels appariés arrêt question/global HELD, 753 réduisent le coût, économie cumulée 3 075 522 unités déclarées. En revanche, 364 labels précoces ne sont plus établis dans la vue finale : la qualification était spécifique à une sous-vue et ne constitue pas une preuve pour une acquisition plus large ou devenue invalide. Sous biais caché de capteur, quatre faux singletons sur vingt apparaissent dans les politiques simple et MC-plan. Une déclaration d'inégalité de résolution ne doit pas être confondue avec une calibration réelle. Ne pas adopter MC-plan comme meilleur choix universel et ne pas inférer de causalité hors des interventions déclarées par le simulateur.

[Rapport C](C/README_S121_C.md).

## Extension algébrique indépendante : sens du temps et mesure stationnaire

Pour un noyau P à mesure stationnaire positive π, le noyau renversé P* permet l'identité de rencontre pondérée : somme_y (π_x/π_y) P^s(x,y) P*^t(x,y) = P^{s+t}(x,x). Si la marche est réversible, on peut utiliser deux marches avant avec ce poids ; sous uniformité et symétrie, le poids vaut 1. Les rencontres brutes ne mesurent pas toujours le retour.

6 480 identités exactes, dont 5 184 réversibles pondérées. Les rencontres brutes contredisent le retour dans 4 023 cas sous les autres conditions. Deux marcheurs avant sur le cycle dirigé témoin se rencontrent avec probabilité 0,54, contre un retour 0,18 ; avant/renversé pondéré redonne précisément 0,18. Le poids w=π_x/π_y a ici une justification mesurable indépendante, non libre. Sa variance peut cependant être jusqu'à six fois celle d'un retour direct (ou inférieure).

Enfin, le retour P^t(x,x)=P*^t(x,x) est invariant par renversement, malgré le changement exact de signe des courants stationnaires. 1 360 égalités de diagonale et 450 inversions de courant, dont 32 non nuls ; il est impossible de déduire l'orientation de ces systèmes à partir de leur seule dimension spectrale. C'est une justification additionnelle du maintien de profils signés et non moyennés.

[Identités, preuves et témoins exacts](README_S121_ROOT_FR.md).

## D — Mesures physiques réelles, qualification avant interprétation

Deux sources instrumentales ont été séparées. Les trajectoires d'ellipses sur bain granulaire ([article DOI 10.1103/PhysRevE.102.022902](https://doi.org/10.1103/PhysRevE.102.022902), [source des données](https://faculty.college.emory.edu/sites/weeks/data/ellipse2020/)) sont accessibles (82 fichiers), mais 34/54 fichiers DEV échouent au contrôle géométrique : des excursions de coordonnées annoncées en millimètres excèdent le diamètre total de 132 mm. Aucune conversion indépendante ne permet actuellement de résoudre cette contradiction. **NO-GO métrologique**. Aucune prédiction HELD ni conversion implicite ; réserve préservée.

La seconde source réelle est la dynamique de particules colloïdales dans des gouttelettes confinées ([Hunter, Edmond et Weeks, DOI 10.1103/PhysRevLett.112.218302](https://doi.org/10.1103/PhysRevLett.112.218302), [données d'auteur](https://faculty.college.emory.edu/sites/weeks/data/hunter/index.html)). Sur 11 fichiers DEV et 8 réservés par groupe, deux fichiers DEV de la condition 46 % / basse viscosité ne satisfont pas les bornes géométriques déclarées. Une restriction à la condition 33 % a été figée sur le contrôle DEV avant lecture des quatre fichiers HELD sélectionnés. La réserve 46 % demeure non téléchargée et non analysée. Six gouttelettes DEV et quatre HELD 33 % passent les contrôles (coordonnées et unités déclarées, frames exactes, paires par demi-trajectoire).

Pour une fréquence de retour à un rayon donné, l'observable est le déplacement relatif d’un même suivi de particule entre deux instants, pas une première récurrence. Les deux moitiés de l'acquisition ne se recouvrent pas. La fréquence empirique au préfixe prédit le suffixe avec une MAE macro sur gouttelettes de 0,00368769, contre 0,0250693 pour une référence gaussienne isotrope calculée sur le transport de préfixe. Ce gain descriptif est observé sur chacune des quatre gouttelettes. À rayon de goutte comparable d'environ 7 µm, le MSD suffixe vers 30 s passe de 2,74249 (basse viscosité) à 2,06387 µm² (haute) tandis que la probabilité de revenir dans 0,8 µm est de 0,18339 à 0,23882. À environ 17 µm, cet effet n'est pas général ; les MSD sont proches (3,57183 et 3,59845 µm² respectivement). Ces données ont déjà subi une soustraction de translation/rotation par les auteurs.

Il s'agit de quatre gouttelettes réservées au sein d'une même étude, pas d'une cohorte externe provenant d'un autre laboratoire, ni d'une validation de la dimension spectrale ou de la référence 4. Pas de test de supériorité statistique à n=4. Une garde de paires clairsemées a été corrigée pour retrouver toutes les extrémités exactes selon le protocole, sans changer un seul octet des résultats ; la révision et les rejeux sont conservés. Les données réelles ne sont pas redistribuées dans l'archive ; seulement les recettes de téléchargement, les liens, les empreintes, métadonnées de qualification et les résultats agrégés. [Rapport D](D/README_S121_D_FR.md).

Un autre prospect, [micro-particules sur membrane lipidique](D/PROSPECT_MEMBRANE_FR.md), a été documenté sans obtenir les fichiers CSV annoncés (HTTP 429 de l'archive complémentaire). Aucune conclusion numérique.

## Conclusion et limites

La référence 4 se maintient sous une définition spectrale et un contrat de retour/intersection explicitement qualifiés, dans les nouvelles simulations de géométrie fractale. La dimension estimée à partir d'un simple flux ne remplace ni la mesure du noyau, ni la direction du courant. Des observations complémentaires peuvent résoudre des alias, mais leur qualité et leur coût conditionnent la conclusion. Les résultats réels prospectifs de ce dossier sont descriptifs et bornés à l'étude de gouttelettes ; ils n'établissent pas la formule universelle de TLog. Les principaux résultats négatifs (mélange fini, rareté de support, biais de capteur, unités contradictoires) sont conservés.

Le contre-audit croisé indépendant réalise 109 033 assertions, deux replays exacts. Les rapports A/B/C/D restent distincts de la V3.6.1 gelée. Voir [contrôles croisés](INDEPENDENT_REVIEW_FR.md), [rejeu](REPLAY_FR.md), [graphique](comparison.png) et [archives](ASSETS.md).
