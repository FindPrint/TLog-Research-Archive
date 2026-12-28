# S77-A — Perturbation contrôlée, confinement, retour et expansion finie

**Statut :** modèle synthétique exploratoire, 0/5 portes confirmatoires; aucune modification du monolithe ou de la théorie, aucun diagnostic physique universel. Les 29 champs restent distincts. C2/C3/C5/C6 désignent ici les quatre regroupements *candidats* H8 des champs hérités, non des estimations physiques certifiées. C7 est une référence de nul nommée; C8 une qualification d'observation. La moyenne des erreurs ci-dessous est un score de validation, non une moyenne des dimensions ou des ancres.

## Question et plan gelé

Une expérience contrôlée fournit-elle une information sur la réponse future qu'une seconde lecture redondante ne contient pas? La question est distincte de la reconnaissance rétrospective et de la classification d'une dynamique chaotique. Six familles simulées : spirale contractante, non-normal stable, rotation neutre, expansion linéaire faible, application de Baker généralisée, flot bistable. 48 groupes d'entraînement DEV, 12 groupes de référence REF sans intervention mesurée et 48 groupes HELD; initialisations indépendantes par branches RNG. Les deux sondes d'un système utilisent le même paramètre et la même direction/amplitude d'intervention, mais des états initiaux indépendants. Un modèle ne voit que les observations de la première sonde. L'autre sonde est l'oracle de la réponse future.

Chaque observation utilise 2w lectures scalaires pour w=48/96/192 créneaux. La lecture redondante est un deuxième bruit de mesure du même contrôle; la lecture perturbée observe la trajectoire alternative. La troisième vue applique un décalage et un gain à la deuxième lecture. Les vues partagent les mêmes réalisations de bruit. Les métadonnées déclarées du capteur, de la direction, du niveau de bruit et de l'intervention sont identiques dans les comparaisons simple/enrichi. La connaissance déclarée de calibration est simulée et son coût d'obtention n'est pas inclus. La référence `DIRECT` dispose de la séparation et du rayon vrais de la *première* sonde : **comparateur privilégié, pas un capteur au même budget**.

Oracles à h=16/64/192 : C1 événement de rayon >1,25 avant ou à h; C4 retour à une distance ≤ 0,5 distance initiale à h; C6 expansion à une distance ≥ 2 distance initiale à h. Ces axes sont des observations finies, non des classes disjointes ni des diagnostics asymptotiques; C1=échappement d'un rayon, non absence globale de confinement, C4=retour entre trajectoires, non ralentissement critique, C6=expansion de paire, non chaos. Le logarithme de réponse tangentielle du modèle est calculé séparément. La rotation neutre a exactement un exposant asymptotique idéal 0; ne pas interpréter le signe du bruit d'arrondi. L'application de Baker utilise des états entiers modulo 2^61−1 et une contraction verticale; l'exposant de la carte idéale vaut ln(q), alors que l'orbite arithmétique est finie; pas de prétention à une géométrie fractale asymptotique mesurée. Les paramètres du flot bistable ne permettent pas une étiquette asymptotique globale unique; elle reste absente.

Modèle Ridge multiréponse à pénalité fixe 8, 44 représentations × 3 vues × 3 fenêtres = 396 modèles (9 probabilités écrêtées par groupe/modèle). Médiane/variance, masques et vocabulaire DEV seulement; 29 champs qualifiés par l'API native `s57_qualified_battery`, sur la différence mesurée, statuts/supports conservés. Groupements littéraux C2/C3/C5/C6, ajouts/retraits et 29 ajouts individuels. `H7` est la variante à pondération 1/√taille de famille (le texte gelé emploie «H8 group weighting» pour cette idée; le nom effectif est H7). `C7` ajoute des rangs descriptifs, issus des 12 REF sans intervention par fenêtre/vue, et `H8` ajoute en outre des métadonnées de qualification. Aucun rang REF présenté comme p-valeur ou modèle généralisé du bruit. Le seuil de sélection C8 à 50 % compare des masques figés à partir du lot non étiqueté; il ne s'agit pas d'un seuil de décision prospectif, mais d'une comparaison rétrospective à couverture égale. Les égalités de rang utilisent un ordre stable et arbitraire.

## Portes principales préétablies

W=96, H=64. Score de Brier plus bas = meilleur. Gain ≥0,01, IC95% inférieur >0 et p Holm ≤0,05 pour chacune des cinq comparaisons. 4 000 rééchantillonnages de groupes, 19 999 inversions de signe appariées. Les répétitions de vues/horizons ne sont pas traitées comme groupes indépendants. La porte 5 exige également une erreur de classification non croissante. Les tests de signe randomisés demandent une hypothèse d'échangeabilité/symétrie; les p-valeurs rapportées ne certifient pas une loi universelle.

| Comparaison | Gain Brier | IC95% | p Holm | Porte |
|---|---:|---|---:|---|
| Perturbée SIMPLE face à redondante SIMPLE, 2w lectures | +0,009096 | [−0,005718; +0,024167] | 0,6165 | non |
| Perturbée +29 face à SIMPLE (score joint C1/C4/C6) | +0,008224 | [−0,007850; +0,026863] | 0,7064 | non |
| Perturbée +C6 face à 29 sans C6, cible expansion | +0,009713 | [−0,019763; +0,042880] | 0,85035 | non |
| Perturbée C6 + rangs de référence face à C6 seul, expansion | −0,015868 | [−0,032978; −0,000435] | 1 | non |
| C8 challenge face à confiance, couverture identique 50 % | −0,036731 | [−0,085024; +0,009991] | 1 | non |

C8 : risque de décision au seuil 0,5 sur 48 vues choisies (144 décisions) 0,09028 confiance contre 0,15278 challenge déclaré. Certains défauts de capteur sont cachés; le niveau de défi n'est pas un oracle complet. Les égalités de qualité et le tri batch limitent la portée opérationnelle.

### Contrôles substantiels et limites

- Dans la réserve, positifs par h : C1 [0,1,8], C4 [3,8,16], C6 [10,18,20]. C1 à 16 est sans cas positif, à 64 n'en a qu'un : ne pas lire le faible Brier comme une reconnaissance de l'échappement. Aucun seuil a posteriori ajusté. Les seuils C1/C4/C6 sont des définitions de banc, pas des lois physiques.
- Contrôle simple à W96/H64 : lecture redondante 0,107823; perturbée 0,098727; perturbée décalée 0,100363. Enrichi 29 champs : 0,126013/0,090503/0,114177. Le gain local de la perturbation contrôlée disparaît en présence de distorsion pour l'enrichi; sans validation des portes. `DIRECT` privilégié vaut 0,042417 sur vue perturbée; preuve que la différence entre observabilité et réponse physique vraie importe dans ce banc, pas un résultat au même budget.
- C6 MaxLyapunov natif est positif à W96 dans 6/8 spirales contractantes, 8/8 systèmes non-normaux stables et 7/8 rotations neutres sous observation contrôlée, malgré leurs exposants idéaux non positifs. À H64, deux systèmes non-normaux stables sur huit ont une expansion finie réelle de la paire ≥2, contre aucune des huit rotations et aucune des huit spirales contractantes. Tous les huit Baker dépassent 2 à H64, mais trois expansions linéaires faibles et cinq flots bistables aussi. Une expansion finie ne démontre pas le chaos.
- Comparaison du seuil tangent log2 et expansion de paire : 1/48, 0/48, 2/48 désaccords aux trois horizons. Les petits signes numériques de la rotation neutre ne sont pas interprétés.
- Métrologie : à W96 perturbée, seulement 9/48 CorrelationD2 et 3/48 SpectralDimension estimables; absent ≠ zéro. Les catégories restent catégories.

### Neuf orientations (score joint, vue contrôlée)

| W→H | SIMPLE | RAW29 | DIRECT privilégié | H7 pondéré | H8 qualifié |
|---|---:|---:|---:|---:|---:|
|48→16|0,04762|0,04366|0,02347|0,04516|0,04438|
|48→64|0,10530|0,12159|0,07218|0,10548|0,12234|
|48→192|0,15495|0,18094|0,14933|0,15947|0,19444|
|96→16|0,05218|0,05612|0,03856|0,05040|0,05385|
|96→64|0,09873|0,09050|0,04242|0,08797|0,10343|
|96→192|0,13496|0,15541|0,11156|0,13125|0,15848|
|192→16|0,05306|0,05767|0,04708|0,05260|0,06009|
|192→64|0,09930|0,08372|0,06400|0,08719|0,08703|
|192→192|0,12906|0,11555|0,10602|0,11679|0,12196|

Le nombre de lectures croît avec W; seules les vues à W identique sont comparables à budget d'acquisition égal. Ces neuf comparaisons sont descriptives, sans attribution causale aux estimateurs.

### Familles et 29 champs individuels

À W96/H64 perturbée, ajout des champs C2/C3/C5/C6 au simple : Brier 0,10790 / 0,09694 / 0,09175 / 0,09384. Retrait respectif de ces familles du modèle 29 : 0,08737 / 0,09177 / 0,09533 / 0,09889. Les gains sont locaux et parfois contraires suivant l'ajout/retrait; aucune classification physique ne s'en déduit. Les 29 ajouts individuels sont archivés intégralement dans `results.json`. GraphDimension est le meilleur ajout descriptif (0,085680), suivi de MaxLyapunov (0,094732) et SpectralRegime (0,094739); aucun de ces rangs post-hoc n'est une nouvelle porte. Hurst et DFA_Dim ont ici le même score (0,101067); SpectralBeta et SpectralDimensionBruteInfo aussi (0,098922), cohérent avec leurs dépendances algébriques. La pondération H7 améliore localement le score joint mais reste un choix de représentation. Ce banc n'inclut ni mesure de criticité thermodynamique, ni validation réelle ni indépendance interdomaines.

## Incident de rapport R0/R1 et rejeu

Le protocole (`protocol.json`), code original `s77a.py`, monolithe et ajustement actualisé sont gelés avant l'ouverture HELD. L'ajustement DEV/REF est rejoué exactement; le checkpoint actualisé est sauvegardé en dépôt privé (`d6cd0011c291d8b5191e090c774aed48259326d9`) avant GO. Après calcul de la réserve R0 et de toutes ses prédictions, l'écriture du rapport seul a échoué (KeyError 192 : variable w masquée dans un comptage descriptif MaxLyapunov). Le journal original est conservé. Correction R1 datée 2026-12-28 02:54:43 UTC : chaîne `["windows"][w]` remplacée uniquement à ce comptage par `["windows"]["96"]`, fenêtre principale prévue; `R0_R1_reporting.diff` démontre l'unique ligne. Les oracles, résultats prédits, portes et seuils sont inchangés; aucun réentraînement ni nouveau tirage HELD. Les empreintes historiques HELD et predictions sont vérifiées après correction. Aucun succès rétroactif revendiqué. `s77a_R1_reporting.py` est une copie séparée, non le code pré-gelé.

## Reproduction

Python avec les dépendances du monolithe. Récupérer la source exacte sous `monolith.py` : https://raw.githubusercontent.com/FindPrint/TLog-Research-Archive/cee14ec7401efb2139bb3e23cb3829dfe0e87161/TLog_V3_2_5_Universel_Candidate.py ; SHA-256 `e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc`. Ce fichier externe n'est pas dupliqué dans l'archive publique. Vérifier `MANIFEST.sha256`, puis `sha256sum -c PRE_DEV.sha256` et `sha256sum -c FIT_FROZEN.sha256` avec la source présente.

Rejeu avec l'environnement décrit dans `environment.json` :

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python s77a_R1_reporting.py replay --workers 2 --token 59f36062235b88fbd1bf7858b5d8e63afeb245a24445f776524eaa940f1ad476
python audit_s77a.py
```

Pour régénérer DEV/REF, utiliser un répertoire **séparé**, sans HELD, avec code R0, protocole, monolithe; `python s77a.py dev --workers 3`, puis `python s77a.py refit`; ne pas écraser les preuves originales. Pour lire les sorties, les champs de résultats JSON sont documentés par le code et le protocole; l'audit indépendant vérifie les oracles, l'ordre des caractéristiques, la normalisation, les équations normales Ridge, les prédictions et les cinq portes. La reproductibilité numérique exacte est attestée dans l'environnement testé uniquement. Pour l'incident R0, l'exception est reproduite par `results(HELD, predictions)` et non en réentraînant les modèles. R1 peut recalculer `results.json` à partir des deux JSON gelés sans réécrire la réserve.

## Vérifications finales

Le rejeu de 54 batteries sur six groupes est exact, ainsi que les 171 072 prédictions et toutes les sorties. Audit indépendant interne : 7 247 assertions, 396 modèles, écart maximal oracle 9,77e-15 et prédiction 0. Revue indépendante externe au générateur : 338 714 contrôles, 396 modèles et 0/5 portes confirmés. Le journal public R0 a seulement son chemin absolu de travail masqué; original conservé distinctement, SHA-256 `f9a87c3ca34df098d872de7815968ef7c25cb02c2659730726247d7b891d3ffd`.
