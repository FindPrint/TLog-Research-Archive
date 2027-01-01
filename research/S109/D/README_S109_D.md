# S109-D — Illusion de la référence universelle : preuve d'alias et qualification physique

**Date : 1 janvier 2027.** Résultat scientifique séparé du moteur universel. La V3.4.6 originale reste intacte (SHA-256 `1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb`). Le protocole est gelé avant calcul et téléchargement des fichiers expérimentaux; son annexe numérique précise les témoins. Les résultats des articles étaient déjà connus : aucun résultat de cette réanalyse n'est un test aveugle prospectif.

## 1. Décision

- **Une vraie expérience à D=4 est accessible** : des atomes ultrafroids réalisent un Hamiltonien avec une dimension physique mesurée et trois dimensions synthétiques. À D fixé, le contrôle de couplage fait passer de la localisation à la criticité puis à la diffusion. Dans ce sens particulier de D, le zéro de TLog est identique pour ces trois régimes. Le papier rapporte aussi un comportement critique incompatible avec un seuil critique supérieur de 4 dans cette classe d'Anderson.
- **Pas de validation universelle de référence 4 et aucune sélection empirique de référence** : les jeux physiques accessibles ne traversent pas 4 avec l'observable et les conditions indépendantes requises. Les mesures publiées ne sont pas un essai prospectif TLog. La qualification conserve les refus plutôt que fabriquer des scores.
- **Résultat exact** : dès que la pente en log-échelle est libre, les références sont mathématiquement interchangeables. Un ajustement hors échantillon, même parfait, ne permet pas de sélectionner R dans cette paramétrisation.
- **Contrat conditionnel C8** : un canal étalon véritablement distinct, une incertitude déclarée et une règle d'abstention fournissent un signe certifiable. Si l'étalon est biaisé sans que ce biais soit inclus dans l'incertitude, ce certificat peut devenir faux. Aucun seuil ni moteur n'est adopté.

## 2. Source majeure : Anderson 4D (expérimental)

Madani, Denis, Szriftgiser, Garreau, Rançon et Chicireanu, *Nature Communications* 16, 2519 (2025), [article](https://doi.org/10.1038/s41467-025-57396-3), [texte intégral](https://pmc.ncbi.nlm.nih.gov/articles/PMC11906895/), [jeu de données Zenodo](https://doi.org/10.5281/zenodo.14278774). Article et dépôt de données sous [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). La source exacte de données est `all_data.zip` (12 098 156 octets ; MD5 fournisseur `c8b95177d175a0cfc9a5986c1a640357` conforme ; SHA-256 `7ee290cd67c0be625ad49a7cbde902512fda33dd15aac7e2c3220fcbf82a5a04`). Deux ZIP emboîtés, CRC vérifiés. Les fichiers tiers ne sont pas redistribués ici; voir le script de téléchargement et les empreintes.

### 2.1 Nature indépendante du contrôle et de l'observable

Dans l'expérience, trois fréquences incommensurables de modulation des impulsions de lumière ajoutent des coordonnées synthétiques à la dynamique du rotor. La dimension **hamiltonienne** est donc déclarée D=4, mais une seule coordonnée d'impulsion est observée directement. Le contrôle K et le nombre t d'impulsions sont des variables expérimentales en amont de la distribution d'impulsion obtenue par temps de vol. Le moment quadratique et un paramètre de forme de type Binder sont issus de cette même distribution ; ce ne sont pas deux instruments indépendants.

Les auteurs rapportent (section *Determination of the critical point*) Kc ≃ 5,62 ± 0,15 (un écart type) via le paramètre de forme et, section *Critical exponents*, ν=1,07 ±0,16 et s=2,22 ±0,38 (IC95%). Ils discutent l'incompatibilité de ces observations avec les valeurs de champ moyen ν=1/2, s=1 et concluent que la dimension critique supérieure n'est pas 4 pour cette classe. Ces valeurs sont **rapportées par les auteurs**, pas de nouvelles estimations TLog. Le comportement de la variance de l'impulsion dans les trois régimes est respectivement de type plateau, croissance à exposant 1/2 au point critique, croissance linéaire dans le régime diffusif dans le modèle asymptotique étudié. L'exposant cinétique n'est pas la dimension géométrique d'un attracteur et ne peut être substitué à D sans une autre justification.

### 2.2 Audit de structure du dépôt

| Élément vérifié dans le MAT | Valeur |
|---|---:|
| Enregistrements `res` | 21 |
| Couples distincts K, ε | 20 (un couple dupliqué, pas deux validations indépendantes) |
| Nombre de temps déclarés par enregistrement | 37 |
| Nombre total de profils | 777 |
| Profils après le seuil transitoire publié t>30 | 609 |
| Rapports b=t/33>1 après t>30 | 28 par enregistrement |
| Contrastes structurels T4 nuls | 588/588 |
| Contrastes structurels à couples de contrôle distincts | 560 |

La liste des champs de chaque bande est `K,Eps,t,pIndexN,psi2N`: les matrices d'impulsion et d'amplitude ont 856–894 lignes selon la bande et 37 colonnes. Aucun tableau d'identifiants de répétitions, d'incertitude par profil ou de calibration séparée du capteur n'est fourni dans cette structure MAT. Les CSV complémentaires sont des données de figures, pas de nouvelles acquisitions indépendantes. L'article décrit des mesures répétées et des barres d'erreur pour certaines figures; cela ne suffit pas à reconstruire les correspondances individuelles/calibrations manquantes. Aucun résultat de prédiction ou test de physique supplémentaire n'a été ajusté sur ces données.

Pour chacun des 588 rapports d'échelle issus du plan réel et D=4 :

\[
T_R=(4-R)\ln(t/33).
\]

Les signes sont exactement +,+,0,−,− pour R=2,3,4,5,6, indépendamment de K. Ce **certificat structurel** se fonde exclusivement sur l'axe de temps du plan réel et la dimension déclarée, pas sur les résultats de mesure. Il n'exclut pas qu'un d_eff estimé, distinct de D, varie avec K ; c'est une autre hypothèse. Il exclut qu'un signe de TLog avec ce D fixe puisse, à lui seul, séparer les régimes du plan à échelle commune. L'expérience ne traverse pas D=4 : elle ne permet donc pas de déterminer un seuil sur différents D.

Le protocole D1 donne : Q1 vérifiée (licence/empreinte) ; Q2 non qualifiée (pas d'ID de répétition et acquisitions indépendantes non résolues dans la source) ; Q3 vérifiée pour le plan (plusieurs conditions/scales) ; Q4 non qualifiée (pas de mesure étalon appariée ni d'incertitude par profil) ; Q5 non qualifiée (D synthétique fixe 4). **NO GO** pour une sélection empirique de R. Aucun score, pas de relance sur une réserve choisie a posteriori.

## 3. Autres supports

| Source | Qualification | Raison de non-admission au duel 2–6 |
|---|---|---|
| Guo et al. [Nature Physics 2024](https://doi.org/10.1038/s41567-024-02459-3), données [finales](https://doi.org/10.5281/zenodo.10557145) et [prépublication](https://doi.org/10.5281/zenodo.8167239) | Deux textes de données effectivement téléchargés, MD5 et SHA vérifiés, CC BY 4.0. | Crossover 1D–2D seulement ; corrélations spatiales dérivées de distributions d'impulsion et pas deux mesures indépendantes ; pas de répétitions appariées source. |
| Maczewsky et al. [Nature Photonics 2020](https://doi.org/10.1038/s41566-019-0562-8), [notice universitaire](https://researchportalplus.anu.edu.au/en/publications/synthesizing-multi-dimensional-excitation-dynamics-and-localizati/) | Réalisation expérimentale de réseaux synthétiques jusqu'en 7D, avec transition de localisation du défaut associée à D≥4. | Données des figures disponibles sur demande raisonnable selon déclaration du papier; pas de dépôt brut public confirmé. Aucune demande externe faite. |
| Zhou et al. [Dryad 2025](https://doi.org/10.5061/dryad.s7h44j1n3) | Inventaire de graphes optiques synthétiques jusqu'à 4D, métadonnées des traces d'homodyne et d'échelle. | Aucun D>4; dates, fréquences et amplitudes de commande changent avec dimension; 2,11 Go non téléchargés inutilement. Mesure d'intrication, pas croissance universelle. |

**Résultat de provenance Guo :** 29 occurrences d'assignations numériques dans la version finale, 28 dans celle antérieure. Les 28 occurrences communes ont toutes des valeurs exactement égales. Ne pas utiliser ces deux versions comme cohortes indépendantes. Le contrôle Figshare complémentaire a renvoyé HTTP 403; les deux sources Zenodo suffisent pour ce diagnostic de provenance, sans contourner un refus. Aucun score physique effectué sur ces données, même si elles sont intéressantes pour une future étude exploratoire spatiale. Les sources 4D et 1D–2D sont licenciées CC BY 4.0; l'archive présente les empreintes et les références, pas les données brutes.

## 4. Théorème de non-identifiabilité de R avec échelle libre

Soit \(\ell=\ln b\), \(T_R=(D-R)\ell\). Si un modèle utilise \((T_R,\ell)\), pour toute référence \(R'\in\mathbb R\),

\[
T_{R'}=T_R-(R'-R)\ell,\quad aT_R+c\ell=aT_{R'}+\big[c+a(R'-R)\big]\ell.
\]

La transformation est inversible ; les mêmes familles de prédictions possibles sont obtenues. Dans un modèle linéaire, les colonnes \([D\ell,\ell,T_R]\) ont rang au plus 2 et rang exactement 2 si deux D différents et \(\ell\ne0\) sont représentés. Un intercept libre rend R également inidentifiable à échelle fixe. Ce n'est **pas** une approximation ni un argument basé sur un échantillon particulier. Des pénalités non invariantes (Ridge avec poids fixes, par exemple) peuvent créer des différences entre paramétrisations ; cela renseigne sur l'apprentissage, non sur la spécificité physique de R. Hors de cette hypothèse (coefficient fixé et canal indépendant, contraintes physiques véritables), le résultat n'interdit pas une identification.

### Contrôle exact

28 lignes DEV, 21 lignes HELD ; références 2,3,4,5,6 et 17/4 (valeur externe illustrative). La réponse arbitraire Y ne dépend pas du choix de R, et comporte un terme non linéaire de D volontairement absent du modèle. Les six ajustements, en arithmétique rationnelle, ont la même MAE HELD (voir JSON) et les 21 prédictions exactement identiques, avec coefficients reparamétrés. Leur performance ne justifie aucun R. L'exemple est déterministe, aucun p-value.

## 5. Mesure et étalon distincts : contrat conditionnel de signe

Deux acquisitions **analytiques séparées**, et non deux vrais capteurs : le premier log-observable a pour pente D, le second a pour pente R. Le premier est observé à ℓ=2,7 et le second à ℓ=3,5 ; aucun paramètre n'est ajusté sur la réponse réservée. Les erreurs déclarées bornées ε et leurs directions parcourent une grille cartésienne. Si D_obs et R_obs ont des incertitudes de pente respectives ε_D et ε_R, alors

\[
[D-R]_\mathrm{admissible}
=[D_\mathrm{obs}-R_\mathrm{obs}-(\epsilon_D+\epsilon_R),
D_\mathrm{obs}-R_\mathrm{obs}+(\epsilon_D+\epsilon_R)].
\]

Cette borne est exacte pour le produit cartésien d'intervalles (4 coins). Signer positivement si tout est >0, négativement si tout est <0, sinon **s'abstenir** (zéro seulement si intervalle exactement {0}). Pour une référence candidate fixe, l'incertitude sur R est artificiellement prise nulle afin de tester le risque d'imposer un chiffre erroné.

5 265 mondes déterministes (1 755 nominaux + 3 510 avec biais caché), chacun évalué par six méthodes ; **31 590 décisions d'intervalle**, 75 920 vérifications du moteur de calcul et 347 723 assertions d'un auditeur indépendant. Deux rejeux donnent exactement les mêmes fichiers. La grille n'est pas un échantillon statistique et ces nombres ne sont pas des performances épidémiologiques ou physiques.

| Référence | Nominal : vérité couverte/1 755 | Signes certifiés | Faux certificats de signe | MAE de pente ponctuelle |
|---|---:|---:|---:|---:|
| 2 | 429 | 1425 | 459 | 371/180 |
| 3 | 507 | 1410 | 300 | 263/180 |
| 4 | 507 | 1410 | 246 | 227/180 |
| 5 | 507 | 1410 | 300 | 263/180 |
| 6 | 429 | 1425 | 459 | 371/180 |
| Étalon indépendant (CAL) | 1755 | 1214 | **0** | 11/27 |

La référence 4 est favorisée parmi les cinq références fixes dans cette grille parce que les R vrais sont symétriquement dispersés de 2 à 6 : le milieu (médiane) minimise les écarts absolus d'un choix constant. Ce résultat est une propriété de la population **construite**, pas une preuve de l'universalité de 4. Le canal étalon indépendant contient le vrai entier dans les 1 755/1 755 cas nominaux et identifie un seul candidat, correct, dans 1 131/1 755 cas. Les 624 autres restent ambigus.

Si un biais non déclaré de −1 ou +1 est ajouté à l'étalon : la méthode CAL ne couvre la vérité que dans 1 560/3 510 cas ; elle certifie 2 486 signes dont 250 erronés. Sur 1 872 cas où le canal étalon indique un seul candidat entier, seulement 156 sont corrects. Le gain d'un étalon n'est donc valide que si la métrologie le qualifie effectivement. Ne pas confondre un intervalle conditionnel sous bornes honnêtes avec une couverture garantie indépendamment du capteur.

Le test exact est complété par trois courbes idéales \(M_2(t)=1,\sqrt{t},t\), à D=4 fixe et cinq temps carrés, illustrant la non-injectivité de T4 sur les régimes. Ces 15 témoins **analytiques** ne sont pas les observations réelles de Madani et al.

## 6. Implications pour le prochain monolithe (aucune modification maintenant)

- Champ de géométrie déclarée D, mesure dimensionnelle d_eff, exposant d'échelle mesuré et provenance de l'observable doivent rester explicitement séparés.
- Un ajustement libre en ℓ autour de TLog doit signaler `REFERENCE_NON_IDENTIFIABLE` si la référence est algébriquement absorbée (contrat proposé, pas statut nouveau du code).
- C7 traduit des nuls nommés et C8 le support/calibration : les modèles nuls ne créent pas une mesure indépendante. Aucun signe ne certifie à lui seul C1–C6 ou une phase physique.
- Pour départager R=2,3,4,5,6 physiquement, exiger une même famille de systèmes avec D contrôlé de part et d'autre de 4, une observable de croissance étalonnée indépendamment, des réplications par système, et une forme de modèle où R est identifiable. Les études publiées ci-dessus montrent que les classes physiques n'ont pas nécessairement le même seuil; cela justifie une précision des hypothèses, pas l'abandon de l'identité logarithmique.

## 7. Rejeu

Depuis le dossier extrait : `sha256sum -c SHA256SUMS.txt`; puis `python calcul_exact.py --out replay` (bibliothèque standard Python 3). Pour le plan expérimental, `python qualify_sources.py --download --source sources --out replay` (NumPy/SciPy, téléchargement public de 12,1 Mo, contrôle SHA avant toute lecture). Enfin `python audit_independant.py --results replay` ; comparer les deux CSV/JSON analytiques, `source_structure.json` et la sortie d'audit aux résultats archivés. L'archive contient la matrice complète déterministe, les scripts et les métadonnées de source, mais pas les signaux bruts importés ni de données humaines individuelles. Aucun élément historique n'est remplacé.
