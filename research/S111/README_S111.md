# S111 — Observabilité dynamique et complémentarité adaptative

**État : expériences séparées du monolithe.** V3.5.0 R1 est gelée à SHA-256 `8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be`. Les 29 champs historiques, C1–C8, la référence historique 4 et les textes théoriques sont conservés. Aucun moteur supplémentaire ni changement du code n'est effectué.

[**Bilan de maturité avant les réserves**](BILAN_MATURITE_FR.md) : progression réelle en ingénierie, mathématiques conditionnelles et qualification métrologique ; stagnation relative en prédiction incrémentale, transfert réel et référence dimensionnelle universelle. Ce document est rédigé avant les conclusions des quatre volets. La priorité nouvelle est de déterminer quand une observation complémentaire peut résoudre une ambiguïté, avec des comparateurs forts et des coûts identiques. Un gain synthétique conditionnel ne vaut pas validation physique.

[**Note mathématique sur la valeur d'une observation**](NOTE_VALEUR_OBSERVATION_FR.md) : pour une cible binaire et les vraies lois conditionnelles, le gain de Brier optimal d'une mesure supplémentaire Z_j est E[(E[Y|H,Z_j]−E[Y|H])²|H]. La meilleure acquisition conditionnelle à H à coût égal n'est pas moins utile en espérance que le meilleur flux fixe. Cette identité standard, ici appliquée au problème TLog, n'implique pas qu'une politique apprise puisse retrouver les gains véritables ni qu'un contexte déclaré soit fiable. Elle n'établit aucune valeur de R.

## A — Réplication prospective et contraste temporel/transversal

[Rapport A](A/README_FR.md). S109-C avait suggéré après ouverture des réserves un score simple de changement de valeur absolue de la corrélation transversale. S111-A gèle la formule et la règle de seuil sur DEV avant de générer une nouvelle réserve, sans utiliser d'étiquettes de famille comme variables. 96 mondes (24 DEV, 24 CAL, 48 HELD), quatre familles de MA(2) et innovations bivariées nouvelles, deux échelles et trois échéances. L'alias temporel P/I est stipulé exact ; la vue complémentaire échantillonne séparément des innovations latentes non ordonnées, et remplace une partie des scalaires temporels au coût conventionnel identique. Ce n'est pas une preuve de la possibilité de reconstruire une chronologie.

| Famille réservée | Décisions correctes | Rangs appariés P>I |
|---|---:|---:|
| Queue lourde, corrélation croissante | 24/24 | 12/12 |
| État binaire, corrélation croissante | 24/24 | 12/12 |
| Contexte à corrélation décroissante | 12/24 | 0/12 |
| Dépendance quadratique | 13/24 | 9/12 |

Le signal historique est confirmé **dans le mécanisme local de hausse de corrélation** : 48/48 décisions et 24/24 rangs. Le même seuil ne peut être prétendu général. L'inversion globale du signe de la relation conserve exactement le score d'intensité, distinct de l'orientation et insensible par construction à certains changements. Une dépendance non linéaire peut échapper à Pearson.

Résultats P/I réservés (48 mondes appariés, chaque monde contient deux décisions) :

| Représentation | Régression logistique | ExtraTrees |
|---|---:|---:|
| TIME BASE | .250000 | .250000 |
| TIME +29 | .250000 | .250000 |
| TIME +29 + SIGN | .250000 | .250000 |
| MIX BASE | .204205 | .151565 |
| MIX +29 | .212346 | .192370 |
| MIX +29 + SIGN | .239773 | .219748 |

MIX BASE surpasse la référence temporelle dans les deux modèles à nombre de scalaires identique, −18,32 % et −39,37 % ; intervalles simultanés de gain absolu [.01981,.07238] et [.08850,.10762]. Les 29 et les contrastes supplémentaires échouent face à cette base directe renforcée. Deux des six comparaisons passent, soit une seule amélioration conjointe (acquisition, pas ajout de transformations). 3 456 demandes / 1 920 batteries F3 uniques ; 29 champs historiques conservés individuellement. Audit sans import du moteur/générateur : 279 268 assertions. C7 : MIX 0/48 faux et 1/48 vrais, TIME 1/48 faux et 1/48 vrais ; pas de cascade qualifiée. Ce banc teste un cas construit de complémentarité et ses contre-exemples, pas la généralité de TLog.

## B — Choix conditionnel du flux, à charge identique

[Rapport B](B/README_S111_B.md). S111-B est un banc indépendant de A : deux familles (linéaire signée et magnitude non linéaire), 48 DEV, 48 CAL, 96 HELD chacune, 96 points par groupe. Menu de trois flux, dont un redondant ; les six blocs informatifs et deux blocs nuls sont introduits de manière explicite. Tous les modèles ont le même pilote étiqueté plus riche et le même coût au déploiement (une observation de contexte + un scalaire de signal, même si le système s'abstient). Pas de consultation de la cible/suffixe ni de flux non acquis à la décision ; sélection et seuils figés sur CAL. Les contextes nominaux partagent des étiquettes apprises, sans garantie d'un contexte toujours connu dans la pratique.

| Famille | Meilleur flux fixe (CAL) | Alternance fixe | Adaptatif |
|---|---:|---:|---:|
| Linéaire signé | .18379 | .18167 | .11499 |
| Magnitude non linéaire | .17188 | .17128 | .09312 |

Le banc totalise 384 groupes distincts ; 18 432 décisions par politique/vue sur les réserves (mêmes groupes réutilisés pour les stress), audit 18 982 assertions et quatre sorties rejouées exactes. Les quatre comparaisons principales et les deux portes de couverture/risque nominales passent sur 192 groupes indépendants réservés. Couverture proche de 76 %, risque retenu 10,39 % / 5,84 %. Mais contexte inversé : Brier .36092/.38688, risque retenu 49,77 % / 50,91 %. Contexte nul caché : près de 99 % de couverture dans le nul, contre 9,81 % / 4,99 % lorsque déclaré. Contexte inconnu : risque ~34 % /32 %. L'alias exact entre changement du canal physique et permutation instrumentale démontre que la structure d'observation seule ne permet pas d'attribuer une origine.

Ainsi, la sélection adaptative à budget égal est **utile sous le contrat de contexte connu et pilote supervisé** et échoue en robustesse au transfert de contexte. Ne pas intégrer une sélection automatique universelle ou présenter une équivalence à un coût monétaire matériel.

## C — Compatibilité conjointe C8, avec étalons communs déclarés

[Rapport C](C/README_S111_C.md). Le résultat marginal S110 est étendu à un ensemble de points et contraintes. Pour une grille d'échelles logarithmiques déclarées, les valeurs X_i, auxiliaires de variation v_i et une nuisance scalaire commune de calibration θ appartiennent à un polyèdre rationnel : v_i≥±(X_(i+1)−X_i), Σv_i≤V ; optionnellement |X_(i+1)−X_i|≤LΔt_i ; chaque lecture d'intervalle contraint X_i+a_iθ, avec bornes de nuisance et coefficients annoncés indépendamment. Toute solution de ce système se réalise par interpolation polygonale sur la grille ; réciproquement une trajectoire conforme satisfait les contraintes. Les extrema de contrastes linéaires et la faisabilité de vecteurs conjoints peuvent donc être étudiés exactement, sous les déclarations du contrat. L'implémentation expérimentale autonome utilise le simplexe rationnel avec certificats primal/dual (optimum) ou Farkas (infaisabilité) et refus en cas de ressources ou données incompatibles. La vérité physique des déclarations n'est pas vérifiée par cet algorithme.

Témoins exacts :

- Avec X(0)=X(3)=0 et V=2, X(1) et X(2) ont chacun [-1,1]. La paire (+1,−1) est infaisable ; X(2)−X(1) appartient à [-1,1], pas [-2,2]. Fixer X(1)=1 donne X(2)∈[0,1].
- Deux lectures 0 et 1 avec **même** offset borné à ±1 ont un contraste exact de 1. Avec deux offsets distincts, ou des erreurs locales supplémentaires dans les intervalles, le contraste peut être [-1,3]. Une fausse hypothèse de calibration commune exclut donc une valeur vraie possible de 3. Des coefficients d'étalonnage différents ne permettent pas l'annulation générale.

24 DEV, puis 128 HELD (96 ensembles compatibles dans trois familles, 32 incompatibles), 288 requêtes de contrastes linéaires étudiées dans les familles compatibles. 22 095 assertions, 141 accords de faisabilité et 318 accords d'extrema avec l'oracle LP indépendant en représentation de variation par tous les signes (ces comptes incluent les témoins et vérifications, pas seulement les groupes réservés). 751 certificats de dualité forte et 35 de Farkas contrôlés, 15 refus nommés, rejeu canonique exact. 68 signes positifs ou négatifs tranchés sur 288 requêtes nominales ; 220 ambigus. La grille S110 indépendante 1 261/1 681 états admissibles confirme que les marges ne sont pas un certificat conjoint.

Un prototype conditionnel externe plus précis que l'enveloppe ponctuelle est ainsi disponible. Les contrôles valident les solutions mathématiques et la logique de déclaration ; ils ne mesurent pas les incertitudes physiques. Aucun ajout au monolithe n'est décidé par cette campagne.

## D — Nouveau banc de mesures physiques NIST, qualification et limites

[Rapport D](D/README_S111_D.md). [Source primaire NIST, DOI 10.18434/mds2-4078](https://doi.org/10.18434/mds2-4078). La source décrit la comparaison du signal quantique calculable d'un synthétiseur RF-JAWS avec les mesures calibrées d'un analyseur de réseau (chaîne de traçabilité NIST et plan de référence sur puce). Trois fichiers source ont été récupérés, tailles et SHA-256 fournisseur concordants ; une incohérence de DOI dans le README historique est conservée. Les deux directions mesurées proviennent du même VNA, sans identifiants de répétitions indépendantes ni covariance publiée. Le calcul quantique est une référence distincte mais pas un second ensemble de mesures indépendant. La fréquence est une coordonnée instrumentale déclarée, pas la dimension D.

Le protocole spécifique descriptif est gelé avant lecture des valeurs. 295 fréquences (0,05–3 GHz), 590 intervalles directionnels et 494 contrastes entre fréquences f et 2f/4f/8f (paires exactes décimales). Sous l'hypothèse **conditionnelle** que les bandes d'incertitude élargie k=2 publiées contiennent chacune les valeurs correspondantes :

- 518/590 résidus compatibles avec zéro, 72 strictement négatifs.
- 474/494 contrastes d'échelle restent non résolus, 19 positifs et 1 négatif ; 106/106 contrastes franchissant la frontière de 2,37 GHz sont non résolus.
- Au changement documenté de longueur du motif de synthèse (facteur 100, 2,37 à 2,38 GHz), 11/13 différences de PSD entre colonnes de courant de polarisation sont négatives et deux positives ; de −13,565 à +0,315 dB. Cette limite instrumentale ne démontre pas un changement de régime physique.
- L'intersection de bandes pour un hypothétique offset commun constant est vide globalement, mais non vide au-dessus de 2,37 GHz. Cela ne prouve ni l'existence d'un offset ni la covariance des mesures.

11 587 contrôles du calcul et 5 700 assertions d’audit indépendant ; pas de couverture statistique simultanée garantie, pas de certificat exact physique construit à partir de ces incertitudes k=2, pas de score prédictif ou de comparaison des références dimensionnelles. L'étude apporte un exemple réel de résolution et d'incertitude, pas une validation physique de TLog. GRISI et Q-SCALE ont été recensés mais non consommés (accès HTTP 403), sans données de substitution.

## Vérification de coordination

Rejeux isolés des audits A et B, du solveur et oracle C sur la totalité de la réserve, puis cinq résultats D recalculés depuis les originaux NIST vérifiés ; huit fichiers identiques à l’octet près. [Empreintes des rejeux](AUDIT_COORDINATION.json). Ces contrôles ne sont pas des acquisitions physiques indépendantes.

## Décision scientifique et logicielle

**Le programme avance, mais pas au même rythme à tous les niveaux.** La qualification métrologique et le théorème conditionnel C8 progressent. Le résultat local de S109 est maintenant reproduit prospectivement dans deux mécanismes distincts, et une politique de flux dépendant d'un contexte valide apporte un gain à coût égal dans un deuxième banc indépendant. Cela ne valide ni la causalité ni la prédiction universelle.

Le gain spécifique des 29 estimateurs et des contrastes ne résiste toujours pas conjointement aux comparateurs simples renforcés. Une dérivation déterministe reste une représentation, pas une observation indépendante. Les profils signés, familles et statuts de C1–C8 demeurent essentiels pour lire les mesures et leurs limites ; ne pas les convertir en une dimension moyenne ou forcer une succession de classes.

Le modèle sélectionnant les flux se dégrade lorsque le contexte est absent ou erroné. Avant toute incorporation, il faudrait une qualification indépendante du contexte, puis une validation externe de la politique à budget identique et à erreurs de mesure connues. Les bornes exactes de C8 nécessitent des hypothèses d'acquisition cohérentes ; une mesure réelle présentant une incertitude k=2 n'est pas automatiquement un certificat de cet ensemble.

**V3.5.0 gelée, aucune nouvelle version et aucune validation universelle de 4.** Ne pas enchaîner des simulations quasiment équivalentes pour rechercher a posteriori des seuils favorables. La prochaine décision scientifique dépend d'une nouvelle acquisition réelle qualifiée avec contexte, métrologie et cible indépendante, ou d'un contrat mathématique dont on sait précisément justifier les hypothèses. Les résultats négatifs sont conservés.

[Archives et empreintes](ASSETS.md).
