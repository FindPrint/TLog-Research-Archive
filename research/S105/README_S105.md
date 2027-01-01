# S105 — Validation externe et identifiabilité des observations

1er janvier 2027 · Campagne de recherche exploratoire distincte du monolithe · TagPrint / FindPrint.

**V3.4.6 candidate inchangée.** SHA-256 `1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb` ([fichier Python unique](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s104-physical-identifiability-evidence/TLog_V3_4_6_Universel_Candidate.py)). L'archive S104 est préservée. Protocoles et seuils gelés localement avant les essais réservés, pas de préenregistrement tiers revendiqué. La théorie originale, C1–C8 et les 29 estimateurs restent intacts. La référence 4 demeure une hypothèse physique conditionnelle.

**Question principale.** Quelle observation complémentaire rend un mécanisme identifiable, quand les données seules, les 29 estimateurs ou leurs désaccords ne suffisent-ils pas ? Les quatre volets distinguent qualification externe, représentation temporelle/transversale, sélection d'observations et loi d'échelle stipulée.

| Volet | Périmètre | Conclusion principale |
|---|---|---|
| A | CVES, huit en-têtes préfixés et documents officiels | Arrêt avant tout signal : marqueurs et calibration non qualifiés |
| B | 172 mondes synthétiques, 2 580 batteries | 5/8 portes ; complément utile, pas de gain général des 29 et contrastes |
| C | 14 400 mondes C8, 1 200 mondes C7 | 3/5 et 3/3 portes ; garantie conditionnelle seulement |
| D | Modèle gaussien spectral, 360 mondes HELD | 6/6 portes sous hypothèses stipulées ; R=2p, référence commune 4 non universelle |

## A — Qualification physiologique externe : arrêt explicite avant le signal

CVES v1.0.0 (DOI [10.13026/C2DW96](https://doi.org/10.13026/C2DW96), PhysioNet, ODC-BY-1.0) est une piste d'étude distincte de PRCP. La qualification a été gelée avant inspection des en-têtes. L'index compte 136 entrées tilt mais 68 chemins uniques, chacun en double. Sur huit en-têtes choisis déterministement, tous déclarent 500 Hz / format 16 / dix canaux / unités ECG mV, pression mmHg et Doppler cm/s. Aucun ne déclare un angle physique, bien qu'un marqueur NU soit présent dans les huit. Le dictionnaire indique des phases sans résolution du code numérique, de sa polarité ou de l'origine indépendante des événements. Incohérences documentaires à résoudre : inclinaison 80° dans les protocoles vs 70° dans l'article, repos 5/10 min, facteur de conversion BFV 41 déclaré dans le tableur mais non appliqué explicitement dans la section correspondante du notebook; calibration amont possible. L'ABP et le TCD sont annoncés à 100/50 Hz respectivement, export à 500 Hz, donc le comptage de lignes n'est pas un budget de mesure indépendant.

**Arrêt gelé : NOT_QUALIFIED_STOP_BEFORE_WAVEFORMS.** Aucun signal humain téléchargé, aucun événement évalué, aucune batterie de mesures, aucun fit et aucune estimation d'effectif éligible. Ne pas transformer cette qualification non aboutie en échec prédictif du modèle. Les tests (25 assertions d'audit, 48 de décodage CSV fictif) et les rejeux JSON exacts sont archivés. Le script de conversion local ne certifie pas les unités réelles ni ne construit d'étiquettes. Le CSV fourni est uniquement synthétique. La validation externe réelle demeure ouverte.

[Rapport A et recette CSV](A/README_S105_A.md).

## B — Signatures des 29 estimateurs, orientation et transversal

172 mondes (32 DEV, 60 CAL, 64 HELD, 16 NOVEL), 2 580 batteries ordonnées, 74 820 valeurs demandées au registre, deux canaux et trois fenêtres emboîtées (48, 96, 144), 288 mesures scalaires par acquisition. Aucun moyennage des ancres de dimensions différentes ; contrastes de champs comparables, orientations explicites et disponibilités séparées. Comparaison simple transversale sur couples synchrones non ordonnés ; les 29 appels F3 historiques sont volontairement non qualifiés sans chronologie déclarée. Une géométrie de nuage multivarié véritable est un estimand distinct, non testé ici. Pas de pseudo-temps.

- Sur les 64 mondes réservés, l'acquisition complémentaire temporelle bat le second canal redondant : Brier LR/ET 0,010051/0,005025 contre 0,25/0,25. Le choix aléatoire donne 0,152707/0,146259.
- Pour les 32 mondes de couplage instantané, les couples transversaux complémentaires discriminent le signe sans ordre (Brier 0,006992/0,015243). Pour les 32 mondes de phase, ils ont exactement le même multiensemble des deux signes ; la lecture transversale reste au hasard (0,25/0,250022), alors que la lecture temporelle capture l'orientation (0,012405/0,000336).
- À deux canaux constants, +29 donne 0,010075/0,024989, puis les contrastes signés supplémentaires 0,014126/0,147016 : aucun gain général sur le comparateur simple, malgré l'atlas de 36 736 couples orientés. Les familles restent distinctes. Les résultats moins favorables sur le mécanisme NOVEL sont conservés ; aucun nul adapté à ce mécanisme n'est certifié.
- C7 : 4/64 faux groupes (6,25 %, borne supérieure CP95 13,73 %), 33/64 vrais groupes identifiés dans les deux signes (51,56 %). C8 : 35 836/41 088 slots numériques joints qualifiés (87,22 %), 64 aliases exacts de capteur inversé ; ce biais renverse les décisions des meilleurs modèles. L'inversion de polarité déclarée inconnue conduit à ne pas qualifier l'interprétation physique signée.

**5/8 portes passent.** Les deux gains des caractéristiques +29 et signées et la porte de faux positifs C7 échouent. La source originale et les résultats de réserve sont préservés; un défaut de variable au moment du rendu des métriques secondaires a nécessité une reprise R1 bornée, sans modification du gel, des données, des scores, des seuils ou des modèles. Voir le rapport B pour le détail de l'audit et de la parité.

Audit : 373 282 assertions, rejeu intégral exact de 16 DEV, 30 CAL, 32 HELD et 8 NOVEL, plus reconstruction de 128 paires. La reprise du calcul des métriques sur toutes les données et les sceaux figés est identique à l'octet près. [Rapport B](B/README_FR.md).

## C — Acquisition minimax et nuls conditionnels

Un catalogue gelé de 32 hypothèses, six acquisitions possibles, deux mesures après une observation initiale, six bras de 2 400 mondes. La sélection à coût égal agit sur l'ensemble compatible avec les lectures et leur résolution déclarée, sans fusion des ancres. Dans le bras nominal à contexte inconnu : fixe 1 395/2 400 décisions exactes, aléatoire 965, contexte simple 621, gloutonne 1 680, minimax 1 621. Toutes conservent l'hypothèse vraie. Le minimax améliore le fixe, mais pas le glouton. Même une politique optimale à deux pas laisse jusqu'à trois cibles dans certaines branches. Les propriétés sont conditionnelles au catalogue et à la borne de résolution. Sous contexte erroné, biais caché ou gain dérivant, le risque retenu du minimax atteint respectivement 93,82 %, 26,83 % et 13,43 %. Dans le bras probabiliste nominal, 2 384/2 400 cibles restent couvertes, mais cinq décisions exclusives sont fausses. C8 : 3/5 portes ; pas d'adoption.

C7 : randomisation conditionnelle sur 500 assignations possibles avec trois strates. Le maxT sur cinq endpoints a une taille exacte ≤ 5 % sous l'hypothèse nulle aiguë et l'assignation uniforme. Sur 400 mondes nominaux, 21 rejets (5,25 %, compatible avec la taille exacte, pas une garantie empirique ponctuelle ≤ 5 %); sélection cachée 103/400 (25,75 %). Sous deux nuls aigus vrais et trois effets additifs, 8/400 rejets d'un nul vrai; domination par le maximum du sous-ensemble nul sous hypothèses précises, pas preuve d'un contrôle fort général de l'outil. Trois portes C7 quantitatives passent. 108 595 assertions indépendantes et deux exécutions JSON exactes.

[Rapport C](C/README_S105_C.md).

## D — Référence conditionnelle : modèle gaussien spectral indépendant des marches S104

Champ gaussien quadratique stipulé, raideur du mode \(\Omega(k)^p\), \(p=1,2,3\), \(\Omega(k)=|k|^2\). La variance d'un mode est \(|k|^{-2p}\). La variance intégrée sur l'anneau \(1/b\leq |k|\leq2/b\) est proportionnelle à \(b^{2p-D}\), d'où \(R=2p\). Le signe de la pente du log-ratio est opposé à TLog canonique. À \(D=R\), la variance par anneau est constante mais l'intégrale cumulée croît comme \(\ln b\). Il s'agit d'un seuil d'intégrabilité infrarouge, distinct d'une dimension critique supérieure d'une théorie interactive. S105 ne constitue pas une expérience physique réelle.

90 groupes TRAIN, 360 groupes HELD, dimensions spatiales connues 1–10, quatre nouvelles échelles et une dispersion anisotrope. Estimations TRAIN : 1,99629 / 3,99923 / 5,99631 ; R commun = 3,99728 par équilibrage des opérateurs. La référence correcte prédit les pentes réservées avec MAE 0,01081–0,01741, R4 forcée pour p1/p3 avec MAE voisine de 2. Pour les trois cas marginaux, le modèle cumulatif logarithmique bat la puissance pure et l'affine sur les quatre nouvelles échelles ; une puissance avec offset libre n'a pas été testée et peut approcher un logarithme. Le filtre caché \(Y_k=X_k/|k|\) reproduit exactement la loi conditionnelle du champ d'ordre p+1 et déplace R apparente de 2 à 4 ou de 4 à 6. Une correction est possible uniquement si le transfert instrumental est indépendamment connu. Un mélange d'opérateurs donne un crossover et le modèle d'une référence unique échoue. Six portes conditionnelles passent, 3 346 assertions indépendantes, 10 911 744 amplitudes simulées et rejeux exacts.

[Rapport D](D/README_FR.md) · [Atlas spectral](D/S105_D_atlas.svg).

## Synthèse scientifique et limites

1. **L'acquisition prime sur la transformation.** Deux mécanismes statistiquement indistinguables pour une vue donnée resteront indistinguables par tout calcul déterministe qui en dépend. Une autre mesure, indépendante et qualifiée, peut lever l'alias ; ajouter des contrastes ne le fait pas nécessairement.
2. **Le transversal n'est ni un substitut systématique au temps, ni sans information.** Les couples synchrones non ordonnés portent ici le signe du couplage instantané, mais pas celui d'une orientation chronologique. La connaissance du support décide des estimands admissibles. C1/C4 ne sont pas certifiées par des proxies seuls ; C7/C8 ne doivent pas être transformées en score de régime.
3. **R=4 peut émerger à tort d'un agrégat.** La moyenne de références 2,4,6 sur une grille équilibrée est proche de 4 alors qu'elle est fausse pour deux opérateurs sur trois. Même un ajustement R apparent précis peut être dû au transfert instrumental. Une loi d'échelle exacte dans une famille de modèles n'est pas une loi physique universelle.
4. **Le meilleur choix dépend de ce qui est déclaré.** La couverture simultanée d'une famille d'hypothèses ou la randomisation conditionnelle ont des garanties mathématiques sous leurs hypothèses, pas lorsque le capteur, l'assignation ou le contexte est faux. Le gain de précision moyenne et le contrôle au pire cas sont des objectifs différents.

**Décision de version :** aucune nouvelle version logicielle. Ne pas intégrer la sélection adaptative, un seuil 4 universel, une synthèse pondérée des 29, une calibration de capteur arbitraire ou un modèle physiologique sur la base de S105. Piste suivante : trouver des observations indépendantes réellement datées et calibrées, et tester une géométrie de nuage explicitement distincte des estimands temporels. Pas de validation clinique, de diagnostic, de causalité, ni d'anticipation d'événement établie.

Les [archives et empreintes](ASSETS.md) contiennent les preuves, scripts, gels, résultats négatifs et recettes. Les archives publiques n'incluent aucun enregistrement physiologique individuel. Les documents et en-têtes éditeur nécessaires à A sont récupérables séparément auprès de leur fournisseur ; aucune donnée source personnelle n'a été copiée dans la sauvegarde.
