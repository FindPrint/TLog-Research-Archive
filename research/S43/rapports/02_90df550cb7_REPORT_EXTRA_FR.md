# Annexe S43 : audit indépendant des deux nouvelles sources communiquées pendant la campagne

## Portée et traçabilité

Ce n'est **pas** une reprise des banques de validation S43 déjà gelées : celles-ci restent basées sur les sources identifiées dans leurs propres protocoles. La présente annexe compare des comportements logiciels des deux nouvelles sources, avec quelques essais exploratoires fixés avant exécution. Aucune fusion ni modification de source ; les fichiers utilisateurs restent privés. Le nom de version n'est pas une empreinte d'intégrité.

| Fichier | Version effective | SHA-256 |
|---|---|---|
| Universel ajouté | 2.5.4-experimental | faa7a0012c7c1accfbc22ada979888ac1f7d43a514abacc064c7a4a21cc46f52 |
| Blackbox ajouté | 6.1.0-agnostic-pregate | 08a5b59b295fd615ec616beb605e19cd91681d045b0ae94fcdf71add86da3cb7 |
| Universel précédent de référence S43 | 2.5.4-experimental | 631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67 |
| Blackbox précédent V6 | 6.0.0-calibrated-matrix | 083d7e329cb5dac6f09e6be0151a9f608e7d814f2eb861023cf3522ff3ae9203 |

Les différences sont constatées par empreintes de sections, AST, comparaisons de sorties et témoins de falsification. Le test de la bibliothèque historique ne signifie pas que les pondérations ou les sens sélectionnés ont été scientifiquement validés.

## 1. Universel : la différence porte exclusivement sur le legacy 07B

L'auto-vérification native `--verify` confirme les deux textes théoriques, dix sections, registre, et SHA legacy **de cette version**. Neuf sections sur dix ont les mêmes empreintes que V2.5.4 de référence, la dixième (07B) est modifiée et rescéllée : ancienne empreinte 9ebde60a… contre nouvelle 657a2df8… ; 137 fonctions de premier niveau identiques en AST, seule la fabrique de namespace legacy est modifiée. Le mot « gelée » du manifeste ne signifie donc pas l'identité avec le parent historique. Réduire les présupposés par domaine est cohérent avec l'objectif universel, mais cette branche **n'est plus strictement compatible** avec l'ancien 07B à labels identiques. Il est important d'incrémenter la version et de conserver le parent exact.

- Neuf entrées de poids (finance, physique, climat, etc.) convergent vers une seule générique, somme exactement 1.0. La pondération reste un choix fixe, non une mesure adaptative; son universalité n'est pas démontrée.
- La direction de salience ne dépend plus des noms de domaines ou de cibles. Exemple finance/close avec salience empirique +1 : ancien −1, nouveau +1. Physique/magnetization avec -1 : ancien +1, nouveau -1. Le fallback en cas de zéro reste +1, donc une absence de signal empirique ne conduit pas à une véritable abstention.
- Le registre natif contient toujours 29 champs. Parité native exacte sur cinq familles distinctes (blanc, AR, marche, Hénon, sinus), 29 valeurs par batterie, n=256, mêmes graines.
- Témoin S42 conservé : LB et C3 exactement 999 911 107 320,7699 (64 points).
- TwoNN : grille intrinsèquement 1D, jitter 1e−7 : 4 671 560,1264 (LB 1,380496). Le problème de densité/ratio quasi unitaire reste inchangé.
- Extrêmes alternant ±1e308 : préparation annonce ok, batterie/F1/F2 lèvent `ValueError` (« Etendue non finie »). Aucun statut qualifié n'est introduit.
- Lacune explicite : la préparation native refuse la continuité, les champs ne sont pas calculés ; distinguer cette bonne propriété de la compaction de la Blackbox.

**Avis universel :** garder cette simplification agnostique comme proposition distincte sur 07B ; ne pas substituer automatiquement ce fichier à la candidate V2.5.5 de S43 qui corrige précisément les deux défaillances LB et plage numérique (et préserve le legacy antérieur). Tester l'effet des poids/directions sur un protocole à références de sens déclarées par domaine, consulter l'utilisateur avant une rupture de compatibilité. Un nom scientifique ne doit pas imposer le sens d'une variable, mais une valeur empirique nulle ne doit pas non plus être transformée en direction positive.

## 2. Blackbox : préqualification adaptative V6.1

La nouvelle source contient réellement v6.1 (en-tête encore v6.0, CLI v4.0, aide nombre de tests obsolète).
Elle complète V6.0 par deux fonctions : préqualification spectrale/autocorrélation/dérive et génération de surrogates adaptés (décalage cyclique, IAAFT sur incréments réintégrés, alternance AR1 dans cisaillement). Le cisaillement utilise maintenant le même calcul **scalaire** de nuage pour réel et nuls et le même signe de contraste, ce qui est une réparation utile. Cependant, pour une entrée multivariée, le nuage observé et les nuls scalaires ne correspondent toujours pas. Le seuil des empiriques et les 14 substituts ne justifient pas une p-valeur de 5 %. Le régime périodique exclut arbitrairement la matrice et la carte entière, et peut forcer STABLE. Dans la matrice et la carte, la branche AR1 locale ne s'exécute pas (option désactivée par défaut dans les appels) : leurs nuls restent IAAFT pour le gate mémoire, contrairement au cisaillement. L'étiquette p_iaaft n'est d'ailleurs plus toujours le nom correct si le modèle nul utilisé est différent.

Les défauts V6.0 encore présents à l'inspection :
- matrice des 29, diagnostic m/tau/w et carte non appelés par l'analyse principale ni exposés en CLI ;
- les trois fonctions compactent silencieusement les NaN/Inf ; distinction nécessaire entre API principale qualifiant la continuité et API de diagnostic ;
- inversion des sorties DFA (dimension et alpha), redondance spectrale exacte, et relation Hurst=2−DFA_Dim fausse telle qu'exposée ;
- valeurs p extrapolées par queue gaussienne lorsque le rang empirique est au minimum (avec B=20, minimum empirique 1/21≈0,04762) ; aucun contrôle global sur toutes voies et moteurs ;
- pour les médianes par classe, listes de substituts non appariées quand une valeur manque, et synthèses par contraste interclasse sans correction des six tests. En particulier, une différence de médianes |Z| peut annuler un désaccord de signes et ne mesure pas les interactions de chaque estimateur avec chaque autre ;
- la fonction causale conserve le bug tuple d'embedding qui empêche la vraie dimension LB univariée et calcule sa référence avec 30 % du nombre total de fenêtres, donc dépend du futur. Les fonctions d'alerte ne gagnent pas un sens causal par leur nom.

### Témoin préqualification et garde de voisinage indépendant

Sur 32 points orthogonaux dont toutes les distances mutuelles sont exactement égales, LB renvoie 50, égal au plafond 1.5×32+2, au lieu de qualifier la géométrie non estimable. La valeur fabriquée par écrêtage des logarithmes est masquée par le plafond. Sur grille 1D légèrement bruitée à 1e−7, TwoNN atteint 3,5, exactement son plafond, LB=1,3441 : même problème d'hypothèse de densité que V2.5.4, réprimé numériquement plutôt qu'exposé. Les plafonds ne constituent pas une preuve de robustesse.

Le petit témoin distinct de 12 réalisations/famille donne 12/12 sinus sans rupture **et 12/12 sinus avec saut réel d'amplitude ×2** dans la même porte OSCILLATION_QUASI_PURE. Une détection périodique ne prouve pas la stabilité. C'est un statut instrumental ; le verdict de stabilité forcée est inadmissible en toute généralité. Une fréquence pure et une série périodique à changement d'amplitude sont deux hypothèses distinctes.

La préqualification est un axe intéressant à étudier, à condition de geler des critères de sélection, d'assigner un nul compatible, de rapporter couverture et abstention, et d'évaluer la procédure de sélection+test comme une famille statistique unique sur des séries indépendantes. Les variations de support, causalité, taux d'erreurs et observations sous nulls différents doivent rester dissociées. La nouvelle version reste un prototype, pas une voie opérationnelle validée.

Le Blackbox passe **23/23 auto-tests** avec code de sortie 0. Il s'agit des mêmes témoins intégrés que V6.0, sans test explicite de puissance sur un signal périodique modulé pour la nouvelle porte. L'auto-test causal reproduit une avance annoncée malgré la fuite démontrable par analyse préfixe. Un taux de succès logiciel ne valide donc ni la préqualification ni la causalité.

Autres limites de la carte : n_eff global est une estimation heuristique tronquée aux 40 premiers retards positifs (arrêt au premier r≤0,05) et recyclée pour les fenêtres, pas une mesure d'information indépendante propre à chaque estimateur. Dans la carte, seuls 4 champs et 3 tailles de fenêtre sont explorés, dont l'entropie qui doit rester distincte de la dimension. Le seuil critique 4 ne devient pas un paramètre validé par un nul adapté. Sur la branche dérive, l'IAAFT réintégré conserve les incréments et leur somme, ce qui conditionne le déplacement terminal ; ce choix peut être utile pour un modèle précis, mais doit être distingué d'une preuve de stabilité.

## 3. Résultats exécutables complémentaires

Les essais ci-dessous sont descriptifs, les graines sont indépendantes des grands bancs S43 et ont été fixées avant leur calcul. Aucun seuil modifié.

### Cisaillement : 132 nouvelles séries (11 familles × 12, n=512), appariées V6.0/V6.1

L'alerte vaut PRE_RUPTURE_SHEAR ou ACTIVE_TRANSITION, **sans présumer une cause physique**.

| Famille | Alertes V6.0 | Alertes V6.1 | Non estimables V6.1 |
|---|---:|---:|---:|
| Blanc sans changement | 0/12 | 0/12 | 0/12 |
| AR(1) sans changement | 3/12 | 0/12 | 0/12 |
| Marche aléatoire sans rupture ponctuelle | 8/12 | 1/12 | 0/12 |
| Sinus sans changement | 0/12 | 0/12 | 0/12 |
| Hénon stationnaire | 0/12 | 0/12 | 0/12 |
| Dérive lisse | 0/12 | 0/12 | 0/12 |
| Saut de niveau | 0/12 | 0/12 | 0/12 |
| Saut de variance | 0/12 | 0/12 | 0/12 |
| Rupture dynamique AR | 5/12 | 3/12 | 0/12 |
| Sinus saut d'amplitude ×2 | 0/12 | 0/12 | 11/12 |
| Sinus saut de fréquence | 0/12 | 0/12 | 12/12 |

La préqualification améliore les alertes de cisaillement sur AR et marches, mais également réduit la puissance sur la rupture dynamique simulée. Ce seul cisaillement n'est pas tout le Blackbox. Une fausse alerte et une incapacité à qualifier ne sont pas la même chose. Sur le saut sinus amplitude, 12/12 séries sont placées dans la porte périodique : 11 séries sont non estimables dans les deux versions, la dernière est stable dans les deux. Cette observation précise le témoin rapide précédent ; le verdict STABLE est forcé par la porte **seulement après** qualification des fenêtres. Dans la matrice et la carte, la porte exclut les tests quel que soit le changement. Avec 12 tirages, même zéro alerte ne garantit pas FPR ≤ 5 % (borne exacte unilatérale 95 % 22,1 %). Les données et le décompte complet sont conservés.

### API, préfixes, carte et sensibilité

- Axe m, mêmes 1024 points de bruit blanc : m=3 puis 12, LB 3,10996 puis 9,94634 et verdict SATURATION puis CONTRADICTORY_TENSION. AR passe également de saturation à tension ; la marche passe saturation→criticité→tension. Hénon reste saturation sur les 4 m testés. Le système latent ne change pas ; sensibilité instrumentale et non preuve de régime.
- DFA renvoie (dimension, alpha)=(1,8322565,1,1677435) ; la batterie publie DFA_Dim=1,1677435, Hurst=1,8322565. Le problème d'étiquetage existe toujours. Les 29 champs de la série gappée et de sa version compactée sont **identiques** pour cette API.
- 35 fenêtres univariées donnent zéro appel à LB quand 35 fenêtres multivariées donnent 35 appels. Le code de la fonction causale est resté identique entre V6.0 et V6.1. Sur 12 séries AR1 supplémentaires, avec fenêtre 80 et pas 8 fixés, l'ajout du suffixe 400→640 modifie toutes les dates d'alerte déjà éligibles avant l'indice392 : 8/8 profondes et 10/10 de surface, pour les deux versions. Ce n'est pas un mécanisme prospectif validé.
- La sortie réelle de analyze(fast=True) ne contient aucun des trois nouveaux résultats matrice, carte et diagnostic m/tau/w.
- Matrice et carte B=20 sur 7 témoins n=256 : sinus sans rupture et sinus à saut d'amplitude ont tous deux **0 estimateur testé, 0 cellule**. Sur l'AR et marche la matrice affiche compatibilité/mémoire linéaire ; sur Hénon elle affiche non-convergence ; sur le saut de fréquence elle affiche non-convergence. Avec B=20, le plancher empirique vaut 1/21=0,047619 ; pourtant 24 valeurs p de matrice IAAFT et 68 de permutation sont inférieures à ce plancher, de même que 11 p de la carte (rejeu exact des sept cas). Ces queues gaussiennes ne sont pas des rangs empiriques. Les décisions à FDR locale obtenues avec ces valeurs ne sont pas une preuve d'erreur contrôlée. Le contrôle utile de la matrice consiste à signaler une résolution insuffisante et à tester le pipeline entier sur des observations indépendantes.

**Bilan annexe :** ne pas remplacer les trois références gelées dans les grands bancs S43. Conserver les deux nouvelles sources privées identifiées par leurs empreintes. L'Universel agnostique propose une suppression pertinente de présupposés sur le domaine mais ne résout pas les défaillances natives ; sa compatibilité doit être testée séparément. Le Blackbox V6.1 apporte une intuition raisonnable sur la sélection du nul et une amélioration locale réelle du taux d'alerte, mais masque certaines non-qualifications, maintient les défauts de causalité, de compaction et de valeur p. Ne pas fusionner ni adopter en l'état ; une prochaine version doit d'abord rendre les sorties accessibles et correctement qualifiées.

## 4. Vérification de livraison logicielle

- Universel ajouté : --verify OK; suite native 49/49, suite rapide 11/11, aucune erreur pipeline, code retour 0. Le noyau natif n'ayant pas changé, le témoin de défaillance LB et le refus absent sur extrêmes demeurent malgré ces succès.
- Blackbox ajouté : 23/23 auto-tests, code retour 0.
- Banc tardif achevé : registre/parité 5 batteries, 132 comparaisons appariées, 132 préqualifications de l'annexe rapide distincte, 7 matrices et cartes B=20 (carte rejouée pour lire p_raw), 20 combinaisons m/famille, 12 comparaisons de préfixes, témoins ponctuels. Les deux sources n'ont jamais été modifiées.
- Le protocole initial a un raccourci de rédaction « 4 changements » : il s'agit des cinq familles distinctes listées (niveau, variance, dynamique AR, modulation amplitude, modulation fréquence). Les graines, familles et seuils n'ont pas changé. Le petit banc n'est pas une étude confirmatoire des nouveaux estimateurs et n'est pas intégré à l'ensemble HELD principal S43.
- Le manifeste couvre les fichiers d'annexe et la sélection publique est explicite. Les deux pièces originales restent sous leurs références privées distinctes ; aucune copie de code source utilisateur dans la sélection publique.
