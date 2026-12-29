# S90-B — Vraie transition latente ou changement d'observation ?

**Verdict préspécifié : 2/9 portes (deux contrôles d'identifiabilité).** Aucun gain prédictif général ni validation physique ou promotion à partir de ce banc. Le monolithe V3.3.1 candidat et le protocole restent inchangés.

## 1. Contrat expérimental

Six mécanismes cinématiques simulés : perte de confinement (croissance au lieu de rappel), rugosité (modification de mémoire à dispersion contrôlée), changement de projection géométrique périodique, ralentissement AR, changement de vitesse de rotation, passage d'une rotation non expansive à une carte dilatante (tent ou modulo 3), avec petite perturbation numérique anti-cycle de précision finie. Ils servent de témoins pour C1–C6, pas de définitions exclusives de six régimes physiques. C2/C4 partagent la famille des modèles AR; C3/C5 partagent des oscillations. Aucun D spatial ou dimension intrinsèque physique démontré. Les paramétrages/géométries, transformation de mesure, commande et graines de HELD diffèrent de DEV. Les vérités et dates d'événements proviennent du générateur, jamais du score TLog.

Chaque groupe possède les quatre scénarios appariés :
- aucun changement latent ni instrument ;
- vraie transition latente ;
- système sans transition latente, mais un instrument adversarial imite exactement le changement observé ;
- vraie transition latente masquée exactement par l'instrument.

Ce sont des constructions explicites pour une preuve d'impossibilité, pas une estimation de la fréquence réelle de défauts de capteurs. Le modèle n'observe que les canaux mesurés x, u (contrôle exogène bruité oscillant, non injectif) et un troisième canal ; répétition bruitée red ou observation complémentaire ind du latent, sans supposer que deux canaux mesurant le même phénomène sont statistiquement indépendants. Le bruit du capteur complémentaire est distinct de celui du premier; un défaut commun n'est pas couvert. L'horloge déclarée est une métadonnée; tri par contrôle u = pseudo-ordre, qui ne représente pas le temps. Les cibles de transition sont exclues de la construction des caractéristiques. L'événement est daté aléatoirement près du milieu ; les descripteurs de deux demi-fenêtres et le scan ignorent la date vraie. Le détecteur batch n'est pas une prévision de rupture en temps réel.

| Support | Points | Horizon physique synthétique | Coût scalaire par bras |
|---|---:|---:|---:|
| Micro |96|95|288|
| Méso |128|127|384|
| Macro |192|191|576|

Même coût de mesure entre les bras (3n), pas de n fictif. Trois supports partagent une réalisation parent; le coût et la durée changent ensemble. 36 groupes DEV, 36 CAL, 60 HELD ; 432, 432 et 720 lignes. Chaque groupe contient quatre scénarios appariés par trois horizons. 720 batteries F3 *uniques* (4 par groupe-horizon : deux x0/x1 × deux demi-fenêtres), 1 440 occurrences conservées car scénarios alias; 41 760 champs typés au total. Les supports réels des demi-fenêtres sont 48,64,96 points, sans présumer que tous les champs sont estimables. Les statuts et catégories sont conservés, aucune moyenne inter-ancres. C7 sert à contrôler les fausses alertes sous modèles nuls déclarés; C8 formalise l'impossibilité de distinguer un alias sans information supplémentaire.

Les comparateurs simples sont volontairement forts : statistiques natives et corrélations simultanées x/u/r; pour les séries ordonnées, différences signées, autocorrélations, variations et scan de ruptures. Représentations transversale, longitudinale, latent (tri u) et hybride sur mêmes mesures. Régression logistique C=.25 entraînée sur DEV ; médiane/IQR de chaque champ calibrés seulement sur DEV avec gardes de résolution et masques. 80 modèles (22 principaux/secondaires par famille et 58 ablations individuelles). La validité de leur classification est une question distincte de celle des mesures natives. Les seuils d'alerte utilisent CAL indépendant : maximum des probabilités sous les deux chemins sans changement latent sur trois horizons par groupe; quantile ordre ceil((36+1)×.95)=36, donc maximum sur 36 groupes. L'alerte est p>seuil. Le taux FPR global est testé sur 60 groupes réservés, et non calculé en traitant 720 lignes corrélées comme indépendantes. Intervalles 99% bootstrap 3 000 tirages des groupes parents. Aucune correction des multiples comparaisons exploratoires de familles/champs, aucun critère réajusté après réserve.

## 2. Impossibilité exacte sous observation redondante

360/360 paires auditables (60 groupes × 3 horizons × deux alias opposés) ont exactement les mêmes mesures x, u et red, les mêmes descripteurs et les mêmes 29 champs pré/post. Les six modèles red produisent 2 160 comparaisons de probabilités exactement identiques. Une probabilité p commune aux vérités opposées impose une perte moyenne .25+(p−.5)²≥.25. Tous les modèles red ont Brier .25 sur chacun des horizons, sans possibilité d'orienter la décision. Le modèle red simple ne déclenche aucune alerte, et ne détecte aucune vraie transition ; ce n'est donc pas un succès de détection. Un capteur complémentaire rompt cette égalité par construction dans ce banc, mais ce n'est pas automatiquement un avantage prédictif qui se généralise.

C7 ne doit pas assimiler un événement dans une observation à un changement latent réel ; C8 doit déclarer l'état physique non identifiable sous ces alias. Les modèles numériques restent affichés comme comparateurs exploratoires, pas décisions certifiées.

## 3. Résultats de transfert HELD

| Modèle | Brier micro | Brier méso | Brier macro | FPR global groupes | Puissance macro |
|---|---:|---:|---:|---:|---:|
| Red longitudinal simple |.25000|.25000|.25000|0/60|0/120|
| Ind transversal simple |.26205|.25378|.25495|0/60|1/120|
| Ind longitudinal simple |.24318|.29249|.24883|5/60|15/120|
| Ind latent simple |.32407|.30647|.29352|0/60|2/120|
| Ind hybride simple |.25171|.26952|.26099|0/60|2/120|
| Ind longitudinal +29 |.29395|.32877|.27373|16/60|19/120|
| Ind longitudinal +29 +contrastes |.32874|.35944|.30126|22/60|23/120|

Le capteur complémentaire longitudinal macro ne gagne que .00117 de Brier face à red, IC99% [-.03932;.03898]. Améliorations locales sur confinement (+.12976), rugosité (+.07140) et expansion (+.02193), dégradation sur géométrie (−.12345), ralentissement (−.08431) et rotation (−.00831). Le contrôle indépendant peut rompre une ambiguïté sans permettre au modèle appris de généraliser sous nouvelle dynamique ou transfert de capteur.

Longitudinal vs transversal macro sur même acquisition : gain +.00612 IC [-.03109;.04484], pas de preuve générale. Le pseudo-ordre par commande non injective est moins informatif ici (Brier .29352). L'hybride ne gagne pas face au longitudinal et son seuil CAL très élevé (.99668) réduit les alertes, mais ne donne que 2/120 détections macro. Il ne faut pas conclure que la fusion des modes crée de l'information.

Le longitudinal ind simple utilise un seuil .90742, FPR global 5/60=8,33%, instrument-only 4/60=6,67%, puissance macro 12,5%, puissance « au moins un horizon » 36/120. Les cinq fausses alertes du modèle simple ont toutes lieu en méso (5/120 scénarios négatifs) ; l'analyse macro isolée donnerait donc un faux sentiment de sécurité (0/120 faux positifs macro). La détection+localisation vraie macro atteint 14/120, méso 31/120, micro 8/120 avec tolérance ±n/10. Un changement de métrique temporelle reste nécessaire pour une localisation prospective.

## 4. Les 29 champs, regroupements, retraits et contrastes sans moyenne dimensionnelle

En macro longitudinal ind, +29 augmente Brier .24883→.27373 (gain −.02490 IC99% [−.03634;−.01468]) et FPR global 5→16/60. Les contrastes pré/post de **même estimateur**, ajoutés aux valeurs d'origine, augmentent encore Brier .27373→.30126 (gain −.02753 IC99% [−.03413;−.02074]) avec dégradation dans les six mécanismes et FPR 22/60. Ces données ne montrent pas de bénéfice général des contrastes. La puissance augmente modestement 15→19→23/120 mais à un coût de fausses alertes inacceptable selon la porte gelée. Les masques/catégories ne sont pas traités comme des dimensions.

Projections H8 C2–C6 et poids du classifieur n'impliquent ni équivalence des estimands ni preuve de leurs classes physiques. C1 reste observé par dynamique d'étendue/rappel dans le générateur et statistiques simples, C7/C8 par contrôles/qualification, pas de pseudo-estimateur imposé. Chaque groupe ci-dessous signifie « ajouter seulement cette famille » ou « ajouter les 29 sauf cette famille », par rapport au même comparateur simple, sans moyenne inter-ancres.

| Famille | Gain ajout seul | Gain +29 sauf famille | Gain additionnel observé par rapport à +29 (retrait) |
|---|---:|---:|---:|
| C2 |+.00447|−.01133|+.01357|
| C3 |−.00617|−.02618|−.00128|
| C4 |−.00384|−.00598|+.01892|
| C5 |−.00633|−.02328|+.00162|
| C6 |−.00267|−.02308|+.00182|

Seul C2 ajouté isolément présente un gain global positif, mais son IC99% [−.00647;+.01630] inclut 0. En retirant C4 tout en gardant les autres, le Brier se rapproche du simple, sans démontrer un gain (+29 sauf C4 vs simple gain −.00598, IC [−.01495;+.00375]). Les rôles physiques des classes ne se déduisent pas de ces ablations.

Les 29 champs sont aussi testés séparément et en retrait un par un : 10/29 additions individuelles ont gain Brier positif en micro, 9/29 en méso et 10/29 en macro. 13/29 retraits macro améliorent +29. Chiffres exploratoires sans IC individuel, non ajustés de multiplicité. Exemples des résultats observés (non nouvelles sélections) : GraphDimension seul +.01428, MultifractalDeltaAlpha +.00992 et Hurst +.00898 ; les plus défavorables sont MFA_Dim (−.01257), PermutationEntropy (−.01293), Petrosian (−.01388). Le retrait de PermutationEntropy améliore +29 de .01051, de LocalPCA .00713 et de MFA_Dim .00513 ; retrait de GraphDimension dégrade de .00926. Ces dépendances illustrent pourquoi « tout en même temps » ou « uniquement un champ » sont deux choix trop restrictifs. Elles ne permettent pas de sélectionner une configuration pour la promotion après consultation du HELD. Tous les 58 résultats individuels, à trois horizons, par famille et FPR global sont disponibles dans result.json ; les valeurs natives et les statuts pré/post dans HELD.json.gz. Le tableau séparé signed_profiles.json, **descriptif** sans nouveaux critères, expose les variations signées de chaque champ par mécanisme/cas/horizon, médianes et quantiles intra-estimateur, nombres des signes, statuts et transitions catégorielles; ne jamais agréger ces variations entre dimensions et unités différentes. L'absence de valeurs numériques comparables donne None, pas zéro.

## 5. Portes scientifiques gelées

| Porte | Décision | Résultat principal |
|---|---|---|
| G1 égalité des paires red | PASS | 360 paires exactes, 0 prédiction différente |
| G2 Brier red ≥ .25 | PASS | .25 aux 3 horizons et 6 modèles |
| G3 FPR global ≤5%, puissance macro ≥65% | FAIL | 8,33%, 12,5% |
| G4 ind vs red macro gain ≥.05, IC >0, ≥4 familles | FAIL | .00117, IC inclut zéro, 3 familles |
| G5 longitudinal vs transverse gain ≥.02 | FAIL | .00612, 3 familles positives |
| G6 +29 vs simple gain ≥.01 | FAIL | −.02490, 1 famille positive |
| G7 +contrastes vs +29 gain ≥.005 | FAIL | −.02753, 0 famille positive |
| G8 vrai événement détecté/localisé ≥50% | FAIL | 14/120, 11,67% |
| G9 instrument-only FPR global ≤5% | FAIL | 4/60, 6,67% |

Les deux réussites sont des vérifications d'identifiabilité, aucune preuve de supériorité. Dans ce test, les observations ne soutiennent pas une détection unifiée de la transition physique sans qualification : même un capteur distinct, bien qu'il rompe l'équivalence, ne suffit pas à obtenir un transfert fiable avec le prédicteur gelé. Garder des lectures transversale/pseudolatente/chronologique distinctes, les contrôles mesurés et la dissociation mesure–mécanisme ; préserver C7/C8 et le refus de conclure. Aucun déplacement de référence 4 ni modification du monolithe. Pour explorer des combinaisons d'estimateurs, réserver un autre jeu indépendant au lieu d'optimiser après examen de cette réserve.

## 6. Reproductibilité

Les 9 empreintes PREHELD ont été vérifiées, et le ZIP a été relu à l'identique depuis le dépôt privé avant HELD. Audit principal : DEV/CAL 28 296 contrôles chacun, HELD 47 160 (720 budgets, 4 320 supports, 41 760 présences de champs, 360 alias). Toutes les observations sont synthétiques, vérités explicites. Les scripts audit_visual et profile_signed conservent des contrôles supplémentaires et des figures (voir fichiers). Ces contrôles attestent la cohérence d'implémentation et de simulation, pas les assertions scientifiques universelles. Le fichier REPLAY.txt documente le rejeu effectif, REPRODUCTION.md donne l'environnement et les commandes.

Audit supplémentaire HELD : 360 différences latentes démontrées avec observation red alias, 1 440 invariances exactes des représentations sans horloge et 4 320 inversions signées des différences de demi-fenêtres (comparaison LONG aller/retour). Statuts des 41 760 occurrences F3 : 36 010 valeurs numériques disponibles, 1 440 catégories, 4 310 non estimables. Aucun statut NON_ESTIMABLE accompagné d'une valeur numérique n'a été constaté dans l'audit. Le tableau de profils contient 2 088 cellules par estimateur × horizon × famille × cas, dont 264 sans paires numériques comparables (catégories ou non-estimabilité). Il ne s'agit pas de 2 088 observations physiques indépendantes.

Rejeu complet à partir d'un dossier vierge : **14/14 fichiers identiques à l'octet près** (DEV, CAL, HELD régénérés, 80 modèles réentraînés, seuils recalculés, résultats/portes, profils signés, audits principaux et supplémentaires, figure). Les comparaisons sont détaillées dans REPLAY.txt.
