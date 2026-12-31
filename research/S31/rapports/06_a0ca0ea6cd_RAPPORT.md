# S31-C — Audit numérique des cinq échecs forced_jerk de S30

**Objet et statut.** Campagne indépendante de diagnostic numérique autorisée dans S31. Aucun changement du monolithe universel V2.5.4, de la théorie originale, des seuils de décision ou des données S30. Les cinq groupes invalides `held-2-0` à `held-2-4` restent invalides; cette campagne ne remplace aucune trajectoire, ne refait pas les comparaisons prédictives de S30 et ne teste pas les estimateurs TLog. Les résultats sont des contrôles de simulation, non une découverte physique.

## 1. Gel, provenance et unité

- Entrées : `S30/adaptive/run.py`, `protocol.json`, `held_invalid.json` du dossier cumulatif S30. Les trois SHA-256 exacts sont contrôlés avant tout calcul dans `audit_solver.py` et inscrits dans `protocol.json`.
- Les hypothèses, six configurations de l'intégrateur, événements, critères de robustesse, vingt nouvelles graines de l'alternative et son équation ont été fixés dans `protocol.json` puis scellés avec le code d'exécution dans `GEL.sha256` avant le premier calcul. `proof_check.py` et `replay.py` sont des vérifications indépendantes ajoutées ensuite, sans modification du gel.
- Contexte S30 : 30 groupes réservés planifiés, 25 admissibles, 5 invalides, tous de la famille forced_jerk. Quatre mondes étaient prévus par groupe, mais les cinq groupes ne donnaient **aucun échantillon après le temps de chauffe**; ils représentent 20 mondes non évaluables, pas 20 erreurs individuelles de politique. Les résultats S30 demeurent conditionnels à la couverture de 25/30 groupes.
- Unité indépendante pour la famille originale : une condition initiale/phase par graine, seulement cinq unités. Les six réglages du solveur sont des contrôles appariés, pas six réplications indépendantes. Pour le candidat borné : vingt conditions initiales/phase inédites, pas soixante unités indépendantes.
- Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0; voir `results.json`. Temps du modèle sans unité physique déclarée.

## 2. Rejeu exact de l'échec S30

L'ODE originale est :

\[
x'=v,\quad v'=a,\quad a'=-0,7a-v+x-x^3+0,35\sin(1,2t+\phi).
\]

Le générateur S30 tire `phi` uniformément dans [0,2π] puis les trois composantes de l'état initial dans [−0,2,+0,2], selon la graine 301200+i. Le solveur RK45 par défaut est appelé avec rtol=10⁻⁸, atol=10⁻¹⁰, max_step=0,075; intervalle [0,78,4]. Les 1537 points de la grille de sortie commencent à t=40, avec un pas de 0,025. Le temps t=40 est le premier instant demandé, non un instant que le solveur a nécessairement atteint.

Nous avons importé le code figé et exécuté sa fonction `latent` pour les cinq tâches originales. Une interception de l'objet retourné par `solve_ivp` collecte des métadonnées, sans toucher à la fonction, aux paramètres ou au générateur. Les cinq résultats échouent exactement comme auparavant : même statut, message, nombre d'appels RHS, forme de sortie, absence du dernier temps exporté, type et texte d'exception. **35/35 comparaisons conformes** (5 groupes × 7 champs y compris message d'exception), même si les tracebacks textuels contenant des chemins de fichiers ne sont pas comparés.

| Graine | nfev S30/rejeu | État | Forme exportée | Dernier temps exporté |
|---|---:|---|---|---|
|301200|13 706|échec|[0]|absent|
|301201|13 628|échec|[0]|absent|
|301202|13 616|échec|[0]|absent|
|301203|14 768|échec|[0]|absent|
|301204|14 744|échec|[0]|absent|

Message : `Required step size is less than spacing between numbers.` L'assertion de réussite de S30 s'arrête avant normalisation ou fabrication de ses quatre mondes. Le statut d'intégration n'est pas une qualification TLog C1–C4.

## 3. Temps effectivement atteint, sans la grille t_eval

La même intégration a été répétée sans `t_eval`, seulement pour révéler les pas internes acceptés. Cette opération n'introduit ni un point manquant ni une interpolation dans S30.

| Graine | Dernier temps interne | Dernier pas accepté | max abs(a), environ |
|---|---:|---:|---:|
|301200|13,700948|1,95×10⁻¹⁴|1,54×10⁴³|
|301201|12,754539|2,13×10⁻¹⁴|2,31×10⁴³|
|301202|12,951099|1,78×10⁻¹⁴|1,42×10⁴³|
|301203|27,887518|3,91×10⁻¹⁴|2,20×10⁴²|
|301204|28,297773|3,55×10⁻¹⁴|3,66×10⁴²|

Le premier point requis étant t=40, les cinq trajectoires cessent bien avant l'observation. La grandeur des états s'envole; le pas devient de l'ordre de dix espacements flottants à ces temps. Une résolution plus grossière du fichier CSV ou un remplacement arbitraire par 0 n'aurait pas corrigé l'ODE. Des instants antérieurs aux échecs peuvent exister mais ne sont pas le support prévu.

## 4. Test indépendant de la robustesse vis-à-vis du solveur

Le seuil événementiel est \(\max(|x|,|v|,|a|)\), non une unité physique ni un score TLog. Le premier franchissement ascendant des seuils 100, 10 000, 10⁶ et 10⁸ est localisé. Le dernier est un arrêt terminal volontaire : le drapeau SciPy `success=True` en cas d’événement terminal ne vaut **pas** succès pour l'horizon complet; l'éligibilité exige également `status=0` et t=78,4. Les préfixes disponibles à t=1,5,10,20,40 sont exportés, les absents restent N/A. La démonstration d'une singularité mathématique en temps fini n'est pas la finalité de ce test.

| Configuration | Tolérance relative | Tolérance absolue | pas maximum |
|---|---:|---:|---:|
| RK45 parent | 10⁻⁸ | 10⁻¹⁰ | 0,075 |
| RK45 stricte | 10⁻¹⁰ | 10⁻¹² | 0,0375 |
| RK45 lâche | 10⁻⁶ | 10⁻⁸ | 0,15 |
| DOP853 stricte | 10⁻¹⁰ | 10⁻¹² | 0,0375 |
| Radau stricte | 10⁻⁹ | 10⁻¹¹ | 0,075 |
| BDF stricte | 10⁻⁹ | 10⁻¹¹ | 0,075 |

Les méthodes explicites et implicites atteignent toutes les quatre limites avant la chauffe sur chacun des cinq cas : **30/30 calculs événementiels, 120/120 franchissements prévus**, 0/30 intégrations jusqu'au terme originel (elles sont volontairement interrompues au dernier seuil). Tous les groupes satisfont le critère fixé de robustesse de croissance : les temps à même seuil diffèrent au plus de 0,1 unité de temps entre configurations; le pire écart constaté est seulement 0,00085612 unité (graine 301204, seuil 10⁶). Les temps ci-dessous donnent les plages min–max entre les six configurations, arrondies :

| Graine | franchissement 100 | franchissement 10⁸ | écart max entre méthodes, tous seuils |
|---|---|---|---:|
|301200|12,269432–12,269445|13,679928–13,679935|0,00001302|
|301201|11,317467–11,317471|12,735319–12,735324|0,00000533|
|301202|12,000601–12,000606|12,929693–12,929700|0,00000660|
|301203|26,505923–26,505938|27,869562–27,869580|0,00001830|
|301204|27,193740–27,194426|28,273400–28,274253|0,00085612|

Les intervalles entre seuils se resserrent fortement. Le champ non forcé a un équilibre x=0 dont le Jacobien a une valeur propre réelle positive 0,57623, et des équilibres x=±1 dont deux valeurs propres ont partie réelle positive 0,26080. C'est un calcul local pour l'ODE **sans forçage**, pas une preuve d'instabilité globale de sa version forcée. La présence de `−x³` dans une équation de troisième ordre ne garantit pas que toutes les trajectoires soient bornées. 

**Conclusion diagnostique.** Croissance explosive numériquement robuste pour les cinq conditions initiales de S30. L'échec ne disparaît pas en ajoutant une méthode implicite ou en serrant les tolérances, au moins sur les événements testés. Les intégrateurs ne prouvent ni une singularité mathématique exacte à un instant donné, ni le comportement de toutes les initialisations, ni l'existence ou l'absence d'attracteurs. Le terme « croissance explosive » désigne ici un constat numérique, distinct de la classe C3 « divergence » de la théorie.

## 5. Proposition candidate bornée — nouvelle ODE, non une réparation rétrospective

Pour éprouver une façon de créer à l'avenir une **autre** famille de jerk forcé, nous avons défini avant calcul :

\[
 x'=v,\quad v'=a,\quad
 a'=-0,7a-v-0,5x+\operatorname{clip}(1,5x-x^3,-2,2)+0,35\sin(1,2t+\phi).
\]

Cette équation coïncide avec l'originale quand \(|1,5x-x^3|\le 2\), mais modifie explicitement le terme de force au-delà. Ce n'est pas un écrêtage des observations, pas une réparation du solveur, pas une correction physique de l'équation originale. Le choix correspond à une partie linéaire stable avec entrée bornée; aucun réglage issu des résultats S31 n'a changé les paramètres.

### 5.1. Borne qualitative démontrée

Écrivons \(z=(x,v,a)^T\), \(z'=Az+bu\), avec

\[
 A=\begin{pmatrix}0&1&0\\0&0&1\\-1/2&-1&-7/10\end{pmatrix},\quad b=(0,0,1)^T,\quad |u|\le 2,35.
\]

Le polynôme caractéristique est \(s^3+0,7s^2+s+0,5\), coefficients positifs et \(0,7\cdot1>0,5\), donc Hurwitz; numériquement les racines sont -0,54592 et -0,07704±0,95391i. Le retour d'état borné est globalement lipschitzien (polynôme sur un ensemble borné et constant par morceaux ailleurs); les solutions sont donc définies globalement. On obtient exactement

\[
 P = \begin{pmatrix}149/40&99/20&1\\99/20&2263/200&109/20\\1&109/20&17/2\end{pmatrix},\quad
 A^TP+PA=-I.
\]

Les trois mineurs principaux successifs de P sont 149/40, 141167/8000, 131181/1600, tous positifs; \(P\succ0\). `proof_check.py` vérifie ces identités au moyen de fractions rationnelles, sans approximation numérique. Pour \(V=z^TPz\),

\[
 \dot V = -\|z\|^2+2z^TPbu
 \le -\|z\|\big(\|z\|-2(2,35)\|Pb\|\big).
\]

Posons \(R=2(2,35)\|Pb\|\). Si \(V>\lambda_{max}(P)R^2\), alors \(\|z\|>R\) et \(\dot V<0\). D'où, pour toute condition initiale finie,

\[
\|z(t)\|\le
\sqrt{\max(V(z_0),\lambda_{max}(P) R^2)/\lambda_{min}(P)}.
\]

La borne est une majoration conservatrice de l'état, pas une stabilité asymptotique de l'ODE forcée, une classification des régimes, ni une preuve de chaos. Numériquement, résolution Lyapunov : résidu norme infinie 1,51×10⁻¹⁴, \(R\approx47,689\), borne des états pour les vingt conditions initiales fixées ≈212,648.

### 5.2. Épreuve numérique à graines disjointes

20 nouvelles graines 311200..311219 (même loi initiale, aucune graine S30), trois configurations : RK45 parent, DOP853 stricte, Radau stricte. Tous les calculs exigent un horizon de 78,4 et la grille originale de sortie [40,78,4], 1537 points chacun, sans réduction de durée. Le contrôle préfixé exige :
- état produit fini pour toutes les sorties;
- écart-type des deux premières coordonnées >10⁻⁸;
- normes des états internes acceptés et sorties dans la borne Lyapunov;
- max écart absolu des x/v standardisés ≤0,01 par rapport à DOP853 stricte.

**Résultat : 60/60 simulations passent les critères numériques**, soit 20/20 graines satisfaisant les trois méthodes. Tous les tableaux complets des trois coordonnées de la grille de sortie sont archivés dans `bounded_trajectories.npz` (60 tableaux, non normalisés). Max écart standardisé vs DOP853 stricte : 0,000161805; max norme sur les sorties : 18,4433, nettement inférieure à la borne 212,6482. La borne mathématique n'est pas déduite de ces vingt simulations. 

Aucun flux d'observation, aucune acquisition adaptative ou classification S30 n'a été recréée à partir du candidat. Il est admissible numériquement selon ces contrôles, pas validé comme benchmark à lui seul.

## 6. Recommandation pour les prochains bancs

1. Avant d'entraîner ou d'évaluer une politique sur un générateur, qualifier chaque trajectoire : temps de chauffe atteint, horizon complet, normes finies, longueur, support et variance; journaliser séparément échec de solveur et échec d'éligibilité.
2. Prévoir un arrêt de garde à seuil d'état documenté et le comptabiliser comme insuffisance de support, jamais comme succès. Éprouver plusieurs intégrateurs et/ ou une solution connue. La garde doit agir **avant** normalisation, extraction d'estimateurs et qualification des classes.
3. Continuer à préserver les groupes S30 invalides au lieu de les réintroduire par un nouveau modèle; une nouvelle famille exige des graines et un protocole neufs dans un dossier séparé.
4. Un modèle borné peut présenter des dynamiques internes très diverses. Avant usage scientifique, vérifier indépendamment le régime latent et la pertinence de la mesure, sans sélectionner rétrospectivement les dynamiques favorables au pipeline.
5. Ne pas confondre la couverture des données sous une ODE avec la couverture des décisions du pipeline. S30 reste 25/30 groupes admissibles, non 30/30 grâce à S31-C.

## 7. Reproduction et références

Depuis le dossier racine de l'archive extraite (répertoire contenant S30 et S31) :

```bash
cd S31/solver
sha256sum -c GEL.sha256
sha256sum -c MANIFEST_SHA256
python proof_check.py
python replay.py --workers 2
```

Les scripts n'écrivent pas dans S30. Utiliser Python, NumPy, SciPy aux versions de `results.json` pour comparer les octets; des écarts multi-plateformes peuvent exiger une tolérance numérique explicitée. `replay.py` calcule dans un dossier temporaire, compare résultats JSON à l'octet et les tableaux NPZ par octets, puis supprime les temporaires. Le code original S30 est une dépendance d'**audit historique** du dossier d'expériences, non une dépendance du monolithe universel.

Documentation primaire pour l'usage des méthodes et événements : [SciPy solve_ivp](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html). Pour la résolution de l'équation de Lyapunov : [SciPy solve_continuous_lyapunov](https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.solve_continuous_lyapunov.html). La preuve rationnelle donnée ci-dessus ne dépend pas de SciPy. Les pages documentaires consultées peuvent présenter une version ultérieure; le logiciel effectivement utilisé ici est inscrit dans les résultats.


Rejeu complet : 
Le second calcul indépendant a reproduit exactement le JSON et le NPZ (60/60 tableaux identiques à l’octet, 2/2 fichiers identiques à l’octet). Voir `replay.log`. Le contrôle rationnel exact est conservé dans `proof_check.json`.
