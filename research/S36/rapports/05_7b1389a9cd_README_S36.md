# TLog V2.5.4 — S36 : cartographie des hypothèses compatibles
**Projet théorique : TagPrint / Zackary Drasse-Ménard.** Études computationnelles exploratoires non revues par les pairs. Les classes C1 (saturation), C2 (criticité), C3 (divergence), C4 (null/référence), les deux textes théoriques, la formule historique T_log=(d−4)ln(n) et le monolithe V2.5.4 sont conservés.

## Question scientifique
Une contradiction observée ne suffit pas à identifier son origine. L'ensemble des hypothèses compatibles peut contenir une hypothèse, plusieurs, ou être vide sous le modèle. L'absence d'une explication dans un ensemble appris n'est pas une preuve de son impossibilité réelle. Séparer absence de pouvoir discriminant, insuffisance d'observations, contradiction informative, et incompatibilité avec les modèles. Ces catégories ne sont pas les quatre classes physiques TLog. Un verdict unique nécessite des hypothèses de mesure fiables.

## A — Bancs analytiques exacts
Dans A1, quatre états P/I équiprobables et quatre contextes de mesure. Le seuil nominal peut afficher une exclusion moyenne de 2,44% en nominal, avec 25% de singletons et 9,75% de risque parmi ceux-ci. Sous double inversion réservée, le risque parmi singletons devient 99,75%. L'union d'ensembles crédibles sur nominal et dégradé couvre toutes les hypothèses dans les contextes supportés, mais ne donne aucune décision unique. Un symbole inédit, représentant 10% des cas hors modèle, produit un ensemble vide; d'autres observations mal spécifiées demeurent dans le support. Un groupe rare proportion 5% peut subir 100% d'exclusion pour une erreur globale de 5%. 94 assertions de masse et ambiguïté.
 
A2, complément déclaré après A1 : avec deux capteurs complémentaires indépendants dont les probabilités d'erreur sont correctement bornées entre .01 et .02, le contexte concerné donne 100% de singletons avec 1,99 à 3,96% d'exclusions; à .03, 5,91%; en inversion d'un capteur non prévue, 99,01%. Les autres contextes gardent l'ensemble complet, soit couverture singleton globale 25%.
 
A3, compatibilité logique sous bornes : sans bruit, le capteur complémentaire donne 100% de singletons, la copie 50%. Bruit entier réel b=1 et contrat B=1 : complément 55,56% de singletons, copie 44,44%, zéro exclusion. Majoration B=2 fait tomber couverture complémentaire à 22,22%, toujours sans exclusion. Si b=2 mais B=1, exclusions 64%, vides 38%, risque singleton 52,38%. Sous inversion non modélisée b=B=1, exclusions 66,67%, vides 22,22%, risque singleton 75%. 1 628 vérifications. Tous ces calculs sont rejoués à l'identique, sans prétention de validation de TLog en A.
 
## B — Séries synthétiques natives
22 groupes de trajectoires (6 développement, 8 calibration, 8 réserve); cinq mondes par groupe N/I/P/B et un cas invalide hors modèle, exclu de l'apprentissage/calibration. Fenêtres avant/autour/après, 512 lectures pré/post pour le budget principal; 372 batteries natives, 444 axes uniques et 660 références, F2 9 uniques/15 références en panneau. Les quatre mondes mécanistiques ne sont pas les quatre classes de TLog. P/I exact dans certains groupes. Le plan principal couple certaines variations de durée, résolution et cadence; ne pas attribuer un effet isolé sur cette base. Group-max split conformal à alpha .2 avec huit groupes de calibration, sans promesse de couverture sous changement de famille.
 
| Test sur 32 cas valides | Simple | TLog enrichi |
|---|---:|---:|
| Taille moyenne brute de l'ensemble | 3,59375 | 3,0625 |
| Exclusions erronées | 0 | 2 |
| Singletons non OOD | 0 | 1 |
| Erreurs parmi singletons | NA | 0 |
| Faux flags invalidité | 1 | 6 |
| Brier | 0,11301 | 0,13284 |
 
Sur huit mondes invalides, six flags simple vs cinq natif, aucun faux singleton. Les quatre paires P/I exactement indiscernables sont couvertes par les deux hypothèses, zéro singleton et zéro exclusion. Aucun ensemble vide. Le gain de taille 0,53125 (IC [0,21875;0,90625]) est réel sur le banc, mais deux portes sur six seulement passent (taille, risque numérique sur un seul singleton). Ce risque nul n'est pas une garantie; le bootstrap dégénéré ne renseigne pas la généralisation. 153 modèles/variantes, audit des probabilités et statuts exact. Les ajouts, retraits et remplacements sont exploratoires, pas une sélection après réserve. 
 
### B2 — contrôle apparié supplémentaire, indépendant et descriptif
Deux nouveaux latents et perturbations physiques conservés; base 128 points sur durée 256, modification de la durée à cadence constante (192 points), cadence plus dense à durée constante (256 points), résolution .035, bruit .09. Le nombre de lectures varie mécaniquement entre durée et cadence : ce panneau n'est pas une compétition à budget égal. 40 nouvelles batteries, 40 axes, 32 comparaisons à la base. Médianes |ΔC1,C2,C3| sur huit lignes dépendantes par variante : durée (.02204,.18553,.38368), cadence (.05465,.119995,.63877), résolution (.001221,.04878,.28121), bruit (.02514,.34444,.37237). Médiane |ΔTlog| : durée 1,19034; cadence .91657; résolution .32396; bruit .209996. C4 non comparable sur chaque paire (2/40 calculables). Les changements des signatures à latent identique illustrent une dépendance à l'observation; aucune attribution universelle, pas de réajustement.
 
## C — Mesures thermométriques réelles
Dépôt de Janne E. Torvela, Université d'Oulu : [nested_chamber_calibrate](https://github.com/JTorvela/nested_chamber_calibrate), commit 5d4454c31f01f53b00e375eccb74f92336bc7df6. 135 capteurs DS18B20, référence Vaisala TMP1, 21 paliers réels. Les catégories préétablies P (écart référence/consigne ≥0,5°C) et I (écart capteur/référence ≥0,5°C) sont des écarts opérationnels, non des pannes causales vérifiées. Aucune faute injectée. L'instrument de référence ne sert pas de feature. 120 cas réservés : 20 dispositifs, 6 paliers; 61 normaux, 19 instrumentaux, 40 physiques, zéro combiné. Calibration 60 cas (40 normaux, 0 instrumentaux, 20 physiques, 0 combinés) : classes manquantes, faiblesse importante.
 
| Ensembles groupés alpha .2 | Simple | Enrichi TLog |
|---|---:|---:|
| Exclusions de la vérité | 0/120 | 4/120 |
| Taille moyenne | 2,083 | 2,367 |
| Singletons | 11 | 10 |
| Erreurs singleton | 0 | 2 |
 
La calibration naïve par cas est plus étroite mais exclut 23/120 simple et 22/120 enrichi; singletons 77 (22 erronés) et 71 (20 erronés). À alpha .1, six paliers de calibration imposent un quantile groupé infini et des ensembles complets partout. Pas de certitude artificielle. L'enveloppe métrologique empirique 0,421512°C ne garantit pas la calibration à des paliers hors plage d'apprentissage : intersection 19 exclusions, union 13, toutes sur 40 cas à -40/+40°C. L'accord apparent ambigu représente 26 cas; les ensembles groupés simple et enrichi n'excluent pas la vérité, les enveloppes en excluent sept. La garde nominale hors plage rend 40 cas complets, mais trois exclusions persistent avec l'enrichissement. 355 batteries uniques/720 références, 720 axes, 87 modèles/ablations et panneaux F1/F2. La vérité est relative au seuil et à la référence mesurée; ni indépendance des dispositifs du même bain ni transférabilité entre laboratoires n'est garantie.
 
## Conclusion et décision
La taille d'ensemble seule peut récompenser des exclusions fausses. L'absence de singleton peut être la conclusion scientifiquement appropriée. Le banc réel favorise le comparateur simple groupé plutôt que TLog enrichi, mais la taille limitée des groupes et l'absence de classes en calibration empêchent de revendiquer une garantie universelle. Les contradictions sont conservées descriptivement; aucune nouvelle classe, loi, règle de détection ou calibration n'est adoptée. La priorité future devrait porter sur la qualification externe des contrats d'observation, la validité par domaine et l'acquisition de références où toutes les hypothèses ont un support indépendant.
 
## Traçabilité
Le monolithe autonome V2.5.4 SHA-256 631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67 est inchangé. --verify valide textes, sections, registre, extensions, héritage; --selftest-all 49/49 natifs et 11/11 rapides. Les 6 670 empreintes du parent S35 ont toutes été vérifiées, CRC compris. Les branches séparées contiennent leurs protocoles, scripts, preuves et manifestes. Les réexécutions se limitent aux périmètres déclarés dans les rapports. Les campagnes antérieures sont préservées intégralement comme historique, non recalculées toutes.

### Détails d'audit de C
10 295 champs, 8 223 non-None, ancres [330,330,227,8], 1 604/4 260 contrastes valides, 4 421 LOO, quatre diagnostics qualifiés [330,355,330,355]. Six panneaux F1/F2 à B=3 : F1 cinq saturation et un constant, F2 un constant, trois indéterminés, deux sans plateau. Ce sont des fenêtres de régime établi, non une mesure probante d'un passage de seuil physique. 87 modèles et 124 ensembles; cinq fichiers extraction et trois fichiers lock/prédictions/résultats retrouvés à l'octet près; séparation des groupes et poison des références réservées vérifiés, 2 batteries/4 axes directement recalculés; trois exemples intervalle vide/complet/singleton. F2 non rejoué. Source brute non incluse, script de récupération épinglé et tranches archivées.

Totaux S36 par banc : 767 batteries distinctes (372 + 40 + 355), 1 420 orientations référencées (660 + 40 + 720). Les nombres de profils ne sont pas des nombres d'unités physiques indépendantes.

Détails d'audit B : 9 834/10 788 champs, ancres 356/356/356/109, F1 356 saturation +16 lacunes, F2 7 sans plateau/2 indéterminés, 412 axes évaluables. 7 920 contrastes d'ancres/4 782 valides, 18 480 interflux/16 382 valides, 21 120 rangs/18 530 valides, 10 788 ajouts et autant de retraits, 5 952 masques. 153 scores audités exacts, 2 fichiers génération et 5 scores identiques à l'octet, 8 batteries/supports/axes et 2 F2 directs. Panneau 1 088/1 160 champs, 2 fichiers génération exacts et 4 batteries/supports/2 axes directs. Aucun ensemble vide dans les 153 modèles principaux; l'état distinct est implémenté mais non observé sur ce banc. 52 empreintes natives conformes, 387 pour le banc réel.
