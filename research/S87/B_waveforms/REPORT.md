# S87-B — ECG brut réel : instantané simultané, chronologie et deux dérivations

**Étude méthodologique rétrospective, pas un dispositif clinique.** Les sorties ne certifient aucune fibrillation auriculaire, criticité, causalité ni dimension spatiale. Les références de rythme sont les annotations de corpus, pas une nouvelle expertise médicale. Une association du rythme présent n'est pas une prédiction prospective.

## Sources, gel et acquisition
PhysioNet [LTAFDB 1.0.0](https://doi.org/10.13026/C2QG6Q) (Long Term AF Database, 128 Hz, format ADC16), et [AFDB 1.0.0](https://doi.org/10.13026/C2MW2D) (MIT-BIH Atrial Fibrillation Database, 250 Hz, format212). Attribution ODC-BY 1.0 détaillée dans ATTRIBUTION.txt. Les identifiants DEV sont sélectionnés mécaniquement par la liste lexicographique de 84 enregistrements avec forme d'onde, chaque 5e : 17. La réserve AFDB est choisie sur la disponibilité .dat uniquement, 23 enregistrements; deux références annotation-only ne disposent pas de forme d'onde et sont exclues. Aucune lecture des signaux ou des étiquettes des 23 enregistrements HELD pour ajuster le modèle. Les fichiers .dat entiers et les .hea/.atr ont une empreinte officielle; aucun hash de plage partielle n'est assimilé à une vérification du fichier entier. Tous les coefficients, prétraitements et critères sont gelés sur DEV, 156 modèles, sans nouvelle calibration HELD. ZIP pré-HELD vérifié distant à l'octet avant accès : be4d829029584b8938e8192e59b33f9064bc5241f2f5d5d9ff79280c7a9ec86d. Monolithe V3.3.0 SHA exact 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3 inchangé.

La tension brute représente des codes ADC entiers signés. Les gains AFDB indiqués à zéro ne permettent pas d'affirmer une conversion mV commune; la différence de fréquence native, de gain, de matériel et de population peut expliquer un échec de transfert. Les deux dérivations sont simultanées et complémentaires potentielles, jamais déclarées statistiquement indépendantes. Les vraies mesures passées sont choisies par index natif t−ceil(k×fs/64), sans interpolation; les pas arrondis AFDB ne forment pas exactement une grille temporelle uniforme. Les quantités dynamiques F3 restent par pas, pas par seconde physique. Tous les échantillons sont strictement antérieurs au repère t; ni RR, ni QRS, ni ID, ni temps absolu, ni annotation ne sont des variables d’entrée.

## Comparaison d'acquisition
- **B=2** : un vrai instantané simultané de deux dérivations, deux instants mono-dérivation proches, et copie de la dernière valeur. Même nombre de scalaires. Aucun estimateur de dimension n'est estimable scientifiquement sur deux points.
- **B=128/256/512** : mono-dérivation à 64 Hz nominal, deux dérivations à 32 Hz nominal (même coût scalaire total et durée presque égale), copie redondante mono-dérivation au même budget et cadence que la paire, permutations de l'ordre joint conservant les couples synchrones et l'amplitude. Une permutation ne crée pas d'information indépendante.
- **Sous-étude F3** : toutes les 120 minutes, 29 champs par dérivation, supports 64/128/256 points par dérivation de paire, avec statuts et estimands distincts. Comparateurs simples refaits sur les mêmes repères DEV avant gel; H4 et H8 projeté au niveau des seuls 29 champs, regroupements typés. C7 et C8 sont des tests de nul/observabilité transversaux, pas des classes de diagnostic. Les estimands calculables ne sont pas forcément appropriés à la physiologie. Les permutations retirent l'ordre physique; les quantités temporelles restantes décrivent une séquence arbitraire.
- Représentation de 1 à 10 : nombre de composants PCA95 de matrices de retards d'un canal, pas dimension du cœur ni dimension spatiale, aucune référence 4 déduite de ces valeurs.

Les cibles sont descriptif AFIB au repère vs autre rythme annoté et présence d'un marqueur AFIB dans les 10 minutes futures parmi les repères non-AFIB. La seconde n'est pas nécessairement la première apparition clinique. Les repères sont espacés de 20 minutes, indépendants de la sélection des classes; les fenêtres restent dépendantes au sein d'un enregistrement. On compare Brier par enregistrement (poids égal), non nombre arbitraire de fenêtres; les intervalles bootstrap rééchantillonnent les enregistrements entiers. Une famille de 12 duels par cible, seuil gain .01, borne conservatrice positive et support minimal (≥10 enregistrements, ≥10 positives de ≥3 enregistrements). Pas de seuil ajusté en réserve. Les AUC sont descriptives, pas des prescriptions cliniques.

## Résultats et conclusion
**2/24 portes**, toutes deux relatives à la comparaison prospective de F3 enrichi avec un modèle simple déjà faible. **Aucun modèle enrichi principal ne surpasse la prévalence DEV seule**, aucune adoption. Les résultats ne démontrent ni une utilité clinique ni que des instantanés spatiaux puissent remplacer la chronologie.

| Cohorte | Enregistrements | Repères admis | AFIB courant | NonAF prospectifs | AFIB +10min | Sous-étude F3 | Rejet |
|---|---:|---:|---:|---:|---:|---:|---|
|DEV|17|1116|730|386|28|179|{'no_reference': 56}|
|HELD|23|687|273|414|51|114|{}|

Les 51 marqueurs futurs HELD appartiennent à 18 enregistrements; dans la sous-étude F3, 12 positifs sur 9 enregistrements (19 enregistrements éligibles). La prévalence descriptive diffère entre DEV et HELD; les métriques de transfert reflètent aussi les effets instrumentaux et de population.

### Comparaison à budget identique : valeurs brutes et chronologie
|Budget, méthode|Brier courant|Brier futur|
|---|---:|---:|
|2/pair/simple|0.33610|0.40959|
|2/one/simple|0.31671|0.21837|
|2/dup/simple|0.31766|0.20333|
|128/one/simple|0.47093|0.45511|
|128/pair/simple|0.49568|0.43717|
|128/dup/simple|0.48487|0.47179|
|128/pair_shuffle/simple|0.54006|0.42165|
|128/one_shuffle/simple|0.48787|0.48458|
|256/one/simple|0.48991|0.52878|
|256/pair/simple|0.48514|0.50620|
|256/dup/simple|0.44918|0.55880|
|256/pair_shuffle/simple|0.53449|0.50413|
|256/one_shuffle/simple|0.49321|0.53810|
|512/one/simple|0.48487|0.58105|
|512/pair/simple|0.49776|0.55413|
|512/dup/simple|0.46235|0.60771|
|512/pair_shuffle/simple|0.54116|0.54992|
|512/one_shuffle/simple|0.48516|0.61470|

Prévalence DEV seule (tous repères admissibles): Brier courant 0,31665, futur 0,15495. Instantané simultané B=2 vs deux instants d'une dérivation : le gain est négatif dans les deux cibles. Courant −0,01939 [−0,03666 ; −0,00340]; futur −0,19122 [−0,30733 ; −0,07403]. Ce résultat comparatif ne prouve pas une absence générale d'information spatiale : les codes ADC non harmonisés et le choix des capteurs demeurent des limites. À B=256, la paire chronologique ne démontre pas un gain conservateur sur le mono, le duplicat ou la permutation jointe. On compare un détecteur fixe transféré et des mesures complémentaires potentielles, pas une quantité absolue d'information.

### Les 29 champs sur les mêmes repères
|Budget et méthode paire|Courant|Futur|
|---|---:|---:|
|128/simple/f3subset|0.48163|0.20509|
|128/all29|0.52227|0.21681|
|128/H4|0.52117|0.21318|
|128/H8_projection|0.52066|0.21193|
|128/typed|0.52381|0.21525|
|256/simple/f3subset|0.39385|0.34489|
|256/all29|0.44865|0.29465|
|256/H4|0.43836|0.29408|
|256/H8_projection|0.44899|0.29673|
|256/typed|0.43651|0.30371|
|512/simple/f3subset|0.43192|0.47392|
|512/all29|0.40805|0.38080|
|512/H4|0.40398|0.37396|
|512/H8_projection|0.41036|0.38513|
|512/typed|0.39586|0.39180|

À B=256 futur, la paire enrichie +29 fait 0,29465 contre 0,34489 (gain 0,05025; IC [0,00234;0,14589]); H8 projeté 0,29673 (gain 0,04816; IC [0,00062;0,14173]). H4, 0,29408, ne passe pas l'IC conservateur. Les 29 champs sur paire dupliquée font 0,28938, donc le gain de la deuxième dérivation n'est pas démontré. Chronologie +29 vs permutation jointe: gain 0,06040, IC [−0,01177;0,16421], incertain. Et la **prévalence DEV seule** à mêmes repères fait Brier 0,13278, nettement meilleure. AUC prospective +29 0,5818 vs simple 0,6265 (descriptive, non pondérée par groupe), donc amélioration de Brier local ne signifie pas meilleure discrimination.
Courant, modèle simple à mêmes repères fait 0,39385; +29 0,44865, H8 0,44899; prévalence 0,31519. Aucun gain confirmatoire. La comparaison des horizons conserve les résultats négatifs; ajouter des descripteurs n'est pas un remplacement de mesures indépendantes.

### Portes et incertitudes conservées
|Cible|Comparaison|Gain (Brier contrôle − méthode)|IC conservateur|Porte|
|---|---|---:|---|---|
|current|29_pair_chrono|+0.02240|[-0.07386;+0.11927]|FAIL|
|current|29_pair_vs_dup|-0.10280|[-0.29943;+0.06705]|FAIL|
|current|29_pair_vs_simple|-0.05480|[-0.17560;+0.06382]|FAIL|
|current|H4_vs_simple|-0.04451|[-0.15508;+0.06918]|FAIL|
|current|H8_vs_simple|-0.05514|[-0.16945;+0.06311]|FAIL|
|current|one_chrono|+0.00329|[-0.04039;+0.04967]|FAIL|
|current|pair_chrono|+0.04935|[-0.07574;+0.16172]|FAIL|
|current|pair_vs_dup|-0.03597|[-0.10804;+0.02922]|FAIL|
|current|pair_vs_one|+0.00477|[-0.11782;+0.13004]|FAIL|
|current|snapshot_pair_vs_2time|-0.01939|[-0.03666;-0.00340]|FAIL|
|current|snapshot_pair_vs_dup|-0.01844|[-0.03466;-0.00320]|FAIL|
|current|typed_vs_simple|-0.04265|[-0.16121;+0.07959]|FAIL|
|future|29_pair_chrono|+0.06040|[-0.01177;+0.16421]|FAIL|
|future|29_pair_vs_dup|-0.00527|[-0.07992;+0.07740]|FAIL|
|future|29_pair_vs_simple|+0.05025|[+0.00234;+0.14589]|PASS|
|future|H4_vs_simple|+0.05081|[-0.00081;+0.14275]|FAIL|
|future|H8_vs_simple|+0.04816|[+0.00062;+0.14173]|PASS|
|future|one_chrono|+0.00932|[-0.01723;+0.04503]|FAIL|
|future|pair_chrono|-0.00206|[-0.06366;+0.07177]|FAIL|
|future|pair_vs_dup|+0.05260|[-0.02724;+0.11437]|FAIL|
|future|pair_vs_one|+0.02259|[-0.06393;+0.10757]|FAIL|
|future|snapshot_pair_vs_2time|-0.19122|[-0.30733;-0.07403]|FAIL|
|future|snapshot_pair_vs_dup|-0.20627|[-0.32131;-0.08774]|FAIL|
|future|typed_vs_simple|+0.04118|[-0.01705;+0.13970]|FAIL|

Deux portes prospectives relatives seulement. L'absence de comparaison au seuil de risque clinique, l'échec du comparateur de prévalence, la source différente et les faibles nombres de positifs interdisent toute adoption. Aucun monolithe modifié.

## Observabilité, statuts et coordonnées de représentation 1–10
- Budget 128 : {'AVAILABLE_CATEGORY': 798, 'AVAILABLE_POINT': 20904, 'NON_ESTIMABLE': 1440}. Les copies du champ dans le contrôle dupliqué sont comptées comme vues, non comme acquisitions indépendantes.
- Budget 256 : {'AVAILABLE_CATEGORY': 798, 'AVAILABLE_POINT': 21584, 'NON_ESTIMABLE': 760}. Les copies du champ dans le contrôle dupliqué sont comptées comme vues, non comme acquisitions indépendantes.
- Budget 512 : {'AVAILABLE_CATEGORY': 798, 'AVAILABLE_POINT': 21562, 'NON_ESTIMABLE': 782}. Les copies du champ dans le contrôle dupliqué sont comptées comme vues, non comme acquisitions indépendantes.
La PCA95 des matrices de retards n'est pas invariante au nombre de colonnes de représentation. Sur 114 fenêtres HELD admissibles, m=4 donne 65/114 rang 4; m=8 donne 51/114 rang 7, et m=10 donne 48/114 rang 8. Ce constat de construction ne définit aucune dimension physique autour de 4; on ne moyenne pas les dimensions. Les 29 champs doivent rester qualifiés selon support et ordre.

## Limites finales
Un instantané de tension synchronisé est une vraie mesure multi-canaux, pas une information spatiale exhaustive. L'ECG corporel mesure des projections électriques; la géométrie du cœur, les causalités et les classes physiques ne sont pas déterminées par ces deux nombres. La population et le matériel des deux bases diffèrent. Les labels AFIB sont des annotations, les signaux ne sont pas évalués cliniquement, les comparaisons de sources n'ont pas contrôlé tous les facteurs. Cette étude ne peut pas établir un diagnostic ni une anticipation utilisable; il faut une calibration instrumentale indépendante et des réserves prospectives supplémentaires.

### Résultat secondaire à préserver
Sans élargir les portes confirmatoires, la lecture descriptive de toutes les 156 configurations révèle un gain courant sur la dérivation unique au budget macro 512 : H4 Brier 0,24901, +29 0,25191, contre prévalence 0,31519. Des gains modestes subsistent aussi pour certains modèles mono méso et duplicat macro. Cette observation n'est pas le duel primaire paire et ne justifie pas une sélection de modèle après consultation de la réserve. **Aucune** des 78 configurations prospectives ne bat sa propre prévalence DEV; le meilleur Brier brut 0,15724 (simple, duplicat B128, sous-étude F3) est encore supérieur à 0,13278. Une représentation temporelle suffisante et une calibration instrumentale peuvent être nécessaires; il faut une nouvelle réserve pour vérifier ce signal descriptif.

## Contrôles de provenance et de décodage
40 fichiers .dat entiers : 729 722 880 octets LTAFDB et 632 555 160 octets AFDB, total 1 362 278 040 octets, 40 SHA-256 officiels comparés. Les 80 fichiers .hea/.atr des enregistrements retenus ont été comparés séparément aux empreintes officielles. Contrôle indépendant WFDB 4.3.0 : 2 040/2 040 codes ADC DEV et 2 760/2 760 HELD aux indices début/milieu/fin; 4 800/4 800 exactement conformes. Contrôle exhaustif du sous-ensemble compact : 1 142 784 codes DEV et 703 488 HELD, soit 1 846 272 codes ADC, comparés à la lecture originale, 1 803/1 803 grilles vérifiées. Rejeu indépendant d'un groupe F3 méso fixé par enregistrement : 17 DEV +23 HELD exacts. Les CSV privés contiennent 571 392 lignes DEV et 351 744 HELD de 2 codes ADC chacune, sans cible ou RR.

## Reproductibilité et accès
Rejeu à partir des champs typés conservés : 156 modèles DEV ajustés à nouveau, 3 fichiers (coefficients, résultats privés, agrégats publics) exactement identiques à l'octet. L'audit brut indépendant porte sur un groupe méso prédéterminé par enregistrement (40 groupes); toutes les valeurs ADC et toutes les grilles de l'extrait CSV ont été comparées exhaustivement. Ce contrôle est un rejeu logiciel, pas une nouvelle cohorte; l'intégralité des batteries brutes n'est pas revendiquée comme recalculée deux fois. Les formes d'onde privées sont fournies en deux vrais CSV compressés, documentation et SHA-256 de contenu inclus. Les sources originales complètes sont récupérables par les URLs officielles et leurs hashes; les archives publiques ne contiennent aucun résultat individuel, aucune forme d'onde ni poids de modèle ajusté. Pour poursuivre, il faut calibrer indépendamment les unités/mesures et tester une représentation multicanal sur de nouvelles cohortes, sans déduire un régime de la référence 4.
