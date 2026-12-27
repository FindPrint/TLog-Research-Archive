# S74-C — Sept axes : séparer le nom du regroupement, la nouvelle mesure et l'information
## Verdict
Les deux contrastes d'acquisition complémentaire passent (2/4 critères primaires) dans ce banc synthétique construit. **Les sept noms ne créent pas sept états physiques, ni une septième source d'information.** À champs et poids identiques, H4, H5 harmonisée et H7 cœur sont rigoureusement équivalentes. Avec les quatre nouvelles caractéristiques de deux mesures directes, H7extra améliore le score face au cœur sans ces mesures et face aux répétitions redondantes de même coût de lecture. Mais elle ne gagne pas les deux duels permettant d'attribuer la supériorité à la partition H7 plutôt qu'aux nouvelles mesures. Aucun changement scientifique du monolithe.

## 1. Protocole et nature de la vérité
Gel source V3.2.5 SHA e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc. Le protocole et le calcul de développement sont verrouillés avant la réserve. Le checkpoint contenant réellement le fit JSON, SHA 51850aadc0f666c6dea19d244f57be9da350799db418184ea09d58289f90d7e6, a été sauvegardé et relu à l'identique hors de l'espace de calcul avant autorisation interne de HELD. 
64 groupes DEV et 64 HELD, 2^6 combinaisons équilibrées à chaque phase, graines distinctes par groupe (SeedSequence 7403001, phase, indice), changements de mécanismes DEV→HELD. Six cibles définies indépendamment des estimateurs :
- **C1 confinement** : module de mouvement borné (sinus/lissage saturant) vs extrapolation de dérive polynomiale non bornée. Ne pas en déduire stabilité globale : bruit gaussien et autres modules peuvent eux-mêmes être non bornés en support.
- **C2 saturation** : transfert tanh vs réponse linéaire d'une composante; ce n'est pas à lui seul une preuve de régime de rugosité.
- **C3 transition** : changement imposé de fréquence/forme d'une composante au temps128, non transition thermodynamique critique.
- **C4 ralentissement** : pôle AR(.25/.92 DEV, .50/.97 HELD) ; réponse à relaxation lente qualifiée par construction, non preuve de criticalité.
- **C5 complexité** : une vs trois composantes oscillatoires avec phases indépendantes, pas une dimension ni un taux d'information universel.
- **C6 chaos** : expansion de carte continue de cercle ×2 DEV ou ×3 HELD (exposant continu ln2/ln3), vs rotation irrationnelle; représentation finie modulo entier en simulation, pas chaos asymptotique certifié de la grille finie.
- **C7 Null** transversal : prévol de données et statuts des témoins; diagnostics séparés, jamais septième label matériel. Ce test ne calibre pas les fausses alertes des modèles nuls dans toute leur généralité.

Toutes les combinaisons des six cibles sont volontairement possibles : aucune chaîne ordonnée imposée. Une mesure mélange les six composantes et du bruit (256 indices, pas de seconde physique). Les modèles n'accèdent qu'à cette mesure et, suivant les bras, à deux mesures supplémentaires. Aucune propriété latente ou bit de vérité fourni en caractéristique. L'acquisition directe de L et R est construite pour fournir deux informations sur les modules de confinement/relaxation. Deux lectures redondantes bruitées du mélange ont le même budget de 128+128 lectures et indices, bruit apparié. Cette expérimentation idéale d'accès à deux modules est une démonstration conditionnelle, non une simulation calibrée d'un appareil réel ni une preuve causale. 

## 2. Représentations sans changement de la théorie
H4 : partition officielle du monolithe 7/5/6/11. H5 harmonisée : même partition numérique et champs, Null transversal. H7 cœur : C2 = ancienne C1; C3 = ancienne C2; C5 = ancienne C3; C6 = ancienne C4 (témoins descriptifs, pas preuves de chaos). Les deux rôles C1 et C4 demandent des mesures nouvelles; C7 Null transversal. Sous seules valeurs du monolithe, aucune colonne supplémentaire. Les poids, coefficients et prédictions H4/H5/H7core sont exactement identiques en DEV et HELD. Les noms ne changent rien mathématiquement.
H7extra ajoute les deux groupes de caractéristiques distinctes L (pente et écart de moyennes) et R (autocorrélation à lag1, variation quadratique normalisée). H7red mêmes quatre caractéristiques mais capteurs redondants du mélange. UniformExtra et UniformRed retrouvent exactement les mêmes 33 champs caractéristiques (les 29 historiques et 4 supplémentaires), répartis uniformément pour contrôler l'effet du regroupement. Simple seul et Simple+extra/red sont aussi évalués. Toutes les pondérations conservent la somme des carrés égale à 1 pour les champs ajoutés et 1 pour le bloc simple; scaling appris sur DEV, statut manquant/catégorie distinct. Le Ridge multi-sortie a le même nombre effectif de degrés de liberté 8 (hors intercept) sur les 94 fits, vérifié à 1e−12. Cela limite la confusion de capacité nominale; la direction de régularisation et les valeurs standardisées ne sont pas égales entre groupes et ces choix font partie de la représentation testée.

## 3. Résultats réservés
Moyenne des erreurs quadratiques des probabilités clip [0,1] sur les six labels, puis les 64 groupes. Une valeur faible est préférable. 
| Représentation | Brier HELD |
|---|---:|
| Simple A | 0,329036 |
| RAW29 uniforme | 0,241685 |
| H4 = H5 = H7core | 0,243439 |
| Simple + extra | 0,258313 |
| Simple + red | 0,316741 |
| UniformExtra | 0,233969 |
| UniformRed | 0,242974 |
| H7extra | 0,227781 |
| H7red | 0,251314 |
| Chaîne forcée (7 codes) | 0,291667 |

Contrastes primaires préfixés : gain ≥0,01 et borne basse IC95 apparié positive, Holm du test des signes ≤0,05.
| H7extra comparé à | Gain Brier | IC95 groupe | Holm | Verdict |
|---|---:|---|---:|---|
| H7core | +0,015658 | [0,011408 ; 0,020118] | 0,00000282 | Passe |
| H7red | +0,023533 | [0,016266 ; 0,031300] | 0,000000201 | Passe |
| UniformExtra | +0,006189 | [0,002941 ; 0,009483] | 0,008147 | Échec marge |
| Simple+Extra | +0,030533 | [0,010998 ; 0,051232] | 0,051711 | Échec Holm |

Ces incertitudes résument la grille factorielle et les tirages indépendants dans un modèle imposé; elles ne représentent pas des populations d'appareils réels. Les gains les plus clairs tiennent à l'acquisition. Un contrôle important : le ralentissement seul est beaucoup mieux estimé directement par la simple mesure supplémentaire (Brier 0,0549, une erreur/64) qu'avec H7extra (0,1322, 8/64) ou le cœur (0,2209, 18/64). L'ajout de tous les estimateurs n'est pas intrinsèquement bénéfique pour une composante spécifiquement observée.
C5 complexité H7extra 0,2439 vs H7core 0,2417 ; C6 chaos 0,2809 vs 0,2795 : aucune amélioration sur ces deux cibles avec les mesures additionnelles. 1/16 pseudo-partitions de mêmes tailles et mêmes 33 champs égalent ou surpassent H7extra. Ce contrôle est descriptif, résolution grossière et aucune optimisation de partition. H4 n'améliore pas RAW uniforme. 

### Tous les estimateurs et ablations
66 modèles d'addition/retrait (29 champs et 4 classes), 16 pseudo-partitions, 12 représentations/contrôles principaux, total 94 modèles. Les additions tirent leur score des six labels conjointement sans fusion des dimensions. Parmi les 33 additions, ancienne C4 a le meilleur Brier (0,246316), mais reste moins performante que RAW29; C2 0,269374, C3 0,281694, C1 0,285308. Plus bas score des retraits : enlever Petrosian 0,235498, classe C3 0,239313. Il ne s'agit que de rangs exploratoires et multiplicité, aucune sélection confirmatoire d'un champ. Les 29 champs et leurs statuts individuels sont archivés; les témoins ne sont pas réinterprétés en classes validées.

### Contre-exemple d'une chaîne forcée
Le code « plus haute des six composantes active » (0 si aucune) compresse 64 tuples en 7 codes d'effectifs 1,1,2,4,8,16,32. Même un oracle de ce code parfait ne peut restaurer exactement plus de 7/64 tuples sans autre information. 258/384 bits restent ambigus, erreur Hamming minimale 129/384 ≈0,336, Brier oracle 0,167969. Notre modèle apprenant le code puis utilisant le centroid DEV atteint 0,291667, moins bon que les axes libres. Cet argument vise la compression déterministe de cette grille volontairement factorielle, pas toutes les représentations probabilistes ni une preuve contre tout ordre dynamique dans un domaine.

## 4. Qualification et reproduction
128 groupes; 128 batteries principales et 16 batteries de stress C7 (total 144, 4 176 champs) ; 94 modèles ; 36 096 prédictions réservées. Par phase, gaps et constantes : 4/4 refusés au prévol, quantifiés et clean : 4/4 disponibles descriptivement. Ces petits témoins ne certifient pas la qualification universelle du nul. Les calculs de modèle et statut sont reproduits dans le même environnement, et inspectés indépendamment (4 399 assertions, budgets, labels, poids, df et scores). Le fichier source original reste intact. Les sources théoriques privées ayant inspiré les noms ne sont pas incluses. 
